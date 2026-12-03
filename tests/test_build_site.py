from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_build_site_script_exists():
    script = ROOT / "scripts" / "build_site.py"
    assert script.is_file()
    text = script.read_text(encoding="utf-8")
    assert "BIOTOOLS / HUB" in text
    assert "treemap" in text.lower()
    assert "build_explanation" in text


def test_link_checker_script_exists():
    script = ROOT / "scripts" / "check_site_links.py"
    assert script.is_file()


def test_build_site_includes_cloud_runners():
    script = ROOT / "scripts" / "build_site.py"
    text = script.read_text(encoding="utf-8")
    assert "mybinder.org/v2/gh/petri-ops/biotools-hub" in text
    assert "colab.research.google.com/github/petri-ops/biotools-hub" in text
    assert "notebook_exists" in text


def test_db_required_tools_documented():
    script = ROOT / "scripts" / "build_site.py"
    text = script.read_text(encoding="utf-8")
    assert "DB_REQUIRED" in text
    for tool in ("kraken2", "metaphlan", "busco", "vep", "cellranger"):
        assert f'"{tool}":' in text
    assert "EXTERNAL DATA REQUIRED" in text
