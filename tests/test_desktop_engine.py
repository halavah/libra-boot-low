"""Acceptance checks for the generator contract used by the desktop app."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def call_engine(mode, config, output, reports, digest=None):
    args = [sys.executable, str(ROOT / "desktop" / "engine.py"), mode, str(config), str(output), str(reports)]
    if digest:
        args.append(digest)
    result = subprocess.run(args, cwd=output.parent, capture_output=True, encoding="utf-8", check=True)
    return json.loads(result.stdout)


@pytest.mark.parametrize("fixture", ["t1000", "t6000", "t6001"])
def test_desktop_preview_and_generate_match(tmp_path, fixture):
    config = ROOT / "config" / "test" / f"{fixture}.yml"
    output, reports = tmp_path / "输出 目录", tmp_path / "报告"
    output.mkdir()
    preview = call_engine("preview", config, output, reports)
    assert preview["status"] == "success", preview
    assert preview["paths"] and not list(output.iterdir()) and not reports.exists()
    result = call_engine("generate", config, output, reports, preview["digest"])
    assert result["status"] == "success", result
    assert result["paths"] == preview["paths"]
    assert all((output / file).is_file() for file in preview["paths"])
    assert (output / ".manifest.json").is_file() and list(reports.rglob("gen_*.txt"))


def test_desktop_blocks_stale_preview_and_existing_files(tmp_path):
    config = tmp_path / "配置 文件.yml"
    config.write_bytes((ROOT / "config/test/t1000.yml").read_bytes())
    output, reports = tmp_path / "out", tmp_path / "reports"
    output.mkdir()
    preview = call_engine("preview", config, output, reports)
    assert preview["status"] == "success", preview
    config.write_bytes(config.read_bytes() + b"\n# changed\n")
    stale = call_engine("generate", config, output, reports, preview["digest"])
    assert stale["status"] == "failure" and not list(output.iterdir()) and not reports.exists()
    existing = output / "user.txt"
    existing.write_text("keep", encoding="utf-8")
    assert call_engine("preview", config, output, reports)["status"] == "failure"
    assert existing.read_text() == "keep" and not reports.exists()


def test_desktop_invalid_yaml_does_not_write(tmp_path):
    broken = tmp_path / "broken.yml"
    broken.write_text("project: [", encoding="utf-8")
    output, reports = tmp_path / "out", tmp_path / "reports"
    output.mkdir()
    result = call_engine("preview", broken, output, reports)
    assert result["status"] == "failure" and result["message"]
    assert not list(output.iterdir()) and not reports.exists()


def test_partial_generation_lists_only_files_that_exist(tmp_path, monkeypatch):
    import yaml
    from desktop import engine
    from generator import Generator

    fixture = yaml.safe_load((ROOT / "config/test/t1000.yml").read_text(encoding="utf-8"))
    broken = {**fixture["modules"][0], "code": "broken"}
    fixture["modules"].append(broken)
    config = tmp_path / "test.yml"
    config.write_text(yaml.safe_dump(fixture), encoding="utf-8")
    output = tmp_path / "output"

    def generate_module(generator, module):
        target = output / f"{module['code']}.txt"
        generator.renderer_class(generator.template_dir).observe_output(target)
        if module["code"] == "broken":
            raise OSError("simulated write failure")
        output.mkdir(exist_ok=True)
        target.write_text("created", encoding="utf-8")

    monkeypatch.setattr(Generator, "_generate_module", generate_module)
    result = engine.inspect(config, output, tmp_path / "reports", None, dry_run=False)
    assert result["status"] == "partial_failure"
    assert result["paths"] == ["t1000.txt"]
    assert not (output / "broken.txt").exists()
