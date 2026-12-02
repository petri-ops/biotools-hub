from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_mkdocs_config_exists():
    config = ROOT / "mkdocs.yml"
    assert config.is_file()
    text = config.read_text(encoding="utf-8")
    assert "name: material" in text
    assert "scripts/mkdocs_gen.py" in text


def test_mkdocs_gen_script_exists():
    script = ROOT / "scripts" / "mkdocs_gen.py"
    assert script.is_file()
    text = script.read_text(encoding="utf-8")
    assert "mkdocs_gen_files" in text
    assert "build_explanation" in text
