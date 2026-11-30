"""Build and verify the desktop installer on the target machine."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import sys
import tempfile
import tomllib
from zipfile import ZIP_DEFLATED, ZipFile

DESKTOP = Path(__file__).resolve().parent
ROOT = DESKTOP.parent
TARGETS = {
    ("Darwin", "arm64"): ("darwin/arm64", "*.dmg"),
    ("Linux", "x86_64"): ("linux/amd64", "*.deb"),
    ("Windows", "AMD64"): ("windows/amd64", "*-setup-*.exe"),
    ("Windows", "x86_64"): ("windows/amd64", "*-setup-*.exe"),
}


def run(*args, **kwargs):
    return subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def preset_sources():
    catalog = json.loads((DESKTOP / "presets.json").read_text(encoding="utf-8"))
    ids = [item["id"] for item in catalog]
    tracked = run("git", "ls-files", "--", "config/test/*.yml", cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    expected = {f"config/test/{key}.yml" for key in ids}
    if len(ids) != len(expected) or expected != set(tracked):
        raise RuntimeError("Preset catalog does not match the tracked sample YAML files.")
    return {key: ROOT / "config" / "test" / f"{key}.yml" for key in ids}


def build(target):
    project_version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    configured = json.loads((DESKTOP / "mygo.json").read_text(encoding="utf-8"))
    version = run(sys.executable, ROOT / "generator.py", "--version", capture_output=True, text=True).stdout.split()[-1]
    if version != project_version or configured["version"] != project_version:
        raise RuntimeError("Generator, project and desktop versions differ.")
    (DESKTOP / "build").mkdir(exist_ok=True)
    archive_path = DESKTOP / "build" / "libra-templates.zip"
    tracked = run("git", "ls-files", "-z", "--", "templates", cwd=ROOT, capture_output=True).stdout
    with ZipFile(archive_path, "w", ZIP_DEFLATED) as archive:
        for raw in tracked.split(b"\0"):
            if raw:
                path = Path(os.fsdecode(raw))
                file = ROOT / path
                if file.is_symlink() or not file.is_file():
                    raise RuntimeError(f"Invalid tracked template: {path}")
                archive.write(file, path.relative_to("templates"))
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir", "--name", "libra-engine",
        "--distpath", DESKTOP / "resources", "--workpath", DESKTOP / "build" / "pyinstaller",
        "--specpath", DESKTOP / "build", "--paths", ROOT, "--add-data", f"{archive_path.name}:.",
        DESKTOP / "engine.py", cwd=ROOT)
    presets = DESKTOP / "resources" / "libra-presets"
    presets.mkdir(parents=True, exist_ok=True)
    for source in preset_sources().values():
        if source.is_symlink() or not source.is_file():
            raise RuntimeError(f"Invalid preset source: {source}")
        shutil.copyfile(source, presets / source.name)
    run("go", "tool", "mygo", "build", "-platform", target, cwd=DESKTOP)


@contextmanager
def installed_app(installer, area):
    installed = area / "installed"
    if installer.suffix == ".dmg":
        mount = area / "mounted"
        mount.mkdir()
        run("hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", mount, installer)
        try:
            source, = mount.glob("*.app")
            installed.mkdir()
            app = installed / source.name
            run("ditto", source, app)
        finally:
            run("hdiutil", "detach", mount)
        run("codesign", "--verify", "--deep", "--strict", app)
        metadata = plistlib.loads((app / "Contents" / "Info.plist").read_bytes())
        yield app / "Contents" / "MacOS" / metadata["CFBundleExecutable"]
    elif installer.suffix == ".deb":
        run("dpkg-deb", "-x", installer, installed)
        executable, = (p for p in installed.rglob("libra-boot-low-desktop") if p.is_file() and not p.is_symlink())
        yield executable
    else:
        run(installer, "/S", f"/D={installed}", timeout=120)
        uninstaller = next((p for p in installed.glob("*.exe") if p.name.lower().startswith("uninstall")), None)
        try:
            yield installed / "Libra Boot Low.exe"
        finally:
            if uninstaller:
                run(uninstaller, "/S", timeout=120)


def verify(installer):
    with tempfile.TemporaryDirectory(prefix="libra-install-") as folder:
        area = Path(folder)
        config = area / "测试 文件.yml"
        shutil.copyfile(ROOT / "config/test/t1000.yml", config)
        output, reports, result_path = area / "生成 产物", area / "reports", area / "receipt.json"
        output.mkdir()
        env = os.environ.copy()
        env["PATH"] = str(area / "empty-path")
        with installed_app(installer, area) as launcher:
            resources = launcher.parents[1] / "Resources" if installer.suffix == ".dmg" else launcher.parent
            bundled = resources / "libra-presets"
            samples = preset_sources()
            if {p.name for p in bundled.iterdir()} != {p.name for p in samples.values()}:
                raise RuntimeError("Installed preset directory does not match the catalog.")
            for source in samples.values():
                if (bundled / source.name).read_bytes() != source.read_bytes():
                    raise RuntimeError(f"Installed preset differs from source: {source.name}")
            run(launcher, "--verify-package", bundled / "t1000.yml", output, reports, result_path,
                cwd=area, env=env, timeout=240)
        result = json.loads(result_path.read_text(encoding="utf-8"))
        manifest = json.loads((output / ".manifest.json").read_text(encoding="utf-8"))
        expected = set(result["paths"])
        actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file() and p.name != ".manifest.json"}
        if result["status"] != "success" or manifest["modules"] != ["t1000"] or actual != expected:
            raise RuntimeError("Installed generator did not produce the expected output.")

        sys.path.insert(0, str(ROOT))
        from generator import Generator
        reference = area / "source-cli"
        engine = Generator(str(config), str(reference), report_dir=area / "source-reports")
        if not engine.validate():
            raise RuntimeError("Source generator rejected the verification fixture.")
        engine.generate()
        reference_files = {p.relative_to(reference).as_posix() for p in reference.rglob("*")
                           if p.is_file() and p.name != ".manifest.json"}
        if actual != reference_files or any((output / name).read_bytes() != (reference / name).read_bytes()
                                            for name in sorted(expected)):
            raise RuntimeError("Packaged and source generator outputs differ.")
        return {"module": "t1000", "generated_files": len(actual), "preview_writes": 0,
                "source_output_parity": True, "bundled_presets": len(samples),
                "launcher": "package payload outside checkout"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("build", "verify"))
    args = parser.parse_args()
    target, pattern = TARGETS[(platform.system(), platform.machine())]
    if args.phase == "build":
        build(target)
        return
    path = DESKTOP / "dist" / target.replace("/", "-")
    installer, = path.glob(pattern)
    result = verify(installer)
    release = DESKTOP / "build" / "artifacts"
    release.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(installer, release / installer.name)
    with installer.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    (release / "SHA256SUMS").write_text(f"{sha}  {installer.name}\n", encoding="utf-8")
    commit = run("git", "rev-parse", "HEAD", cwd=ROOT, capture_output=True, text=True).stdout.strip()
    worktree = run("git", "status", "--porcelain", cwd=ROOT, capture_output=True).stdout
    (release / "verification.json").write_text(json.dumps(
        dict(result, platform=target, commit=commit, working_tree_dirty=bool(worktree),
             installer=installer.name, sha256=sha), indent=2
    ) + "\n", encoding="utf-8")
    print(f"Verified {installer.name}: {result['generated_files']} files, SHA-256 {sha}")


if __name__ == "__main__":
    main()
