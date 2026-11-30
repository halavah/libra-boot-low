"""Machine-readable entry point for the bundled Libra Boot Low generator."""
import argparse
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile
from uuid import uuid4

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from generator import Generator


def inspect(config, output, reports, templates, dry_run, expected_paths=None):
    paths = set()

    def observe(path):
        relative = path.resolve().relative_to(output).as_posix()
        if relative == "." or relative == ".manifest.json":
            raise ValueError("模板输出路径不可用。")
        if expected_paths is not None:
            if relative not in expected_paths:
                raise ValueError(f"生成路径不在预览计划中：{relative}")
            if relative not in paths and path.exists():
                raise ValueError(f"发现已有文件：{relative}")
        paths.add(relative)

    generator = Generator(str(config), str(output), dry_run=dry_run, report_dir=reports,
                          observe_output=observe, template_dir=templates)
    valid, errors = generator.config_loader.validate()
    if not valid:
        return {"status": "failure", "message": "\n".join(errors), "paths": [], "modules": []}
    generator.generate()
    modules = [{k: item[k] for k in ("module", "success", "message")} for item in generator.report.records]
    succeeded = sum(module["success"] for module in modules)
    status = "success" if modules and succeeded == len(modules) else "partial_failure" if succeeded else "failure"
    files = paths if dry_run else {name for name in paths if (output / name).is_file()}
    result = {"status": status, "paths": sorted(files), "modules": modules}
    if not dry_run:
        result["report"] = str(generator.report.report_file)
    return result


def run(mode, config, output, reports, expected_digest=None, templates=None):
    config, output, reports = (Path(value).resolve(strict=False) for value in (config, output, reports))
    if not config.is_file() or config.suffix.lower() not in (".yml", ".yaml"):
        raise ValueError("请选择可读取的 YAML 文件。")
    if not output.is_dir() or any(output.iterdir()):
        raise ValueError("请选择一个已经创建的空目录。")
    if reports.is_relative_to(output):
        raise ValueError("报告目录必须位于用户输出目录之外。")

    digest = hashlib.sha256(config.read_bytes()).hexdigest()
    if mode == "generate" and digest != expected_digest:
        raise ValueError("YAML 已变化或预览已失效。请重新预览。")
    plan = inspect(config, output, reports, templates, dry_run=True)
    plan["digest"] = digest
    if mode == "preview":
        return plan
    if plan["status"] != "success":
        return {**plan, "status": "failure", "paths": [], "message": plan.get("message") or "重新校验未通过，请检查模块后重新预览。"}
    if hashlib.sha256(config.read_bytes()).hexdigest() != digest or any(output.iterdir()):
        raise ValueError("配置或输出目录在生成前发生变化。请重新预览。")
    return inspect(config, output, reports / uuid4().hex, templates, dry_run=False,
                   expected_paths=set(plan["paths"]))


@contextmanager
def template_directory():
    if not getattr(sys, "frozen", False):
        yield None
        return
    with tempfile.TemporaryDirectory(prefix="libra-templates-") as directory:
        with ZipFile(Path(__file__).resolve().with_name("libra-templates.zip")) as archive:
            archive.extractall(directory)
        yield Path(directory)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preview", "generate"))
    parser.add_argument("config")
    parser.add_argument("output")
    parser.add_argument("reports")
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()

    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), template_directory() as templates:
            result = run(args.mode, args.config, args.output, args.reports, args.digest, templates)
    except Exception as error:
        result = {"status": "failure", "message": str(error), "paths": [], "modules": []}
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
