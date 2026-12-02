from __future__ import annotations

import json
from pathlib import Path

from biotools.portal.build import PortalConfig, build_portal


def test_portal_build(settings, tmp_path: Path):
    config = PortalConfig(
        site_name="biotools-hub-test",
        repo_url="https://github.com/example/biotools-hub",
        base_url="https://example.github.io/biotools-hub",
    )
    out = build_portal(settings, tmp_path / "site", config)
    assert (out / "index.html").is_file()
    assert (out / "catalog" / "index.html").is_file()
    assert (out / "tools" / "fastp" / "index.html").is_file()
    assert (out / "matrix" / "index.html").is_file()
    assert (out / "docs" / "spec" / "index.html").is_file()
    assert (out / "datasets" / "index.html").is_file()
    assert (out / "datasets" / "fastq-pe-ecoli" / "index.html").is_file()
    assert (out / "api" / "tools.json").is_file()
    assert (out / "api" / "datasets.json").is_file()
    assert (out / "search-index.json").is_file()
    assert (out / "sitemap.xml").is_file()
    assert (out / ".nojekyll").is_file()

    tool_page = (out / "tools" / "fastp" / "index.html").read_text(encoding="utf-8")
    assert "fastp" in tool_page
    assert "Q30" in tool_page
    assert "input-r1" in tool_page
    assert "tool-data" in tool_page
    assert "真实数据练习" in tool_page
    assert "biotools practice run fastp" in tool_page
    assert "mybinder.org" in tool_page
    assert "colab.research.google.com" in tool_page

    scanpy_page = (out / "tools" / "scanpy" / "index.html").read_text(encoding="utf-8")
    assert "colab.research.google.com" in scanpy_page
    assert "mybinder.org" not in scanpy_page

    colabfold_page = (out / "tools" / "colabfold" / "index.html").read_text(encoding="utf-8")
    assert "mybinder.org" not in colabfold_page
    assert "colab.research.google.com" not in colabfold_page

    api = json.loads((out / "api" / "tools.json").read_text(encoding="utf-8"))
    assert len(api["tools"]) >= 350
    assert any(tool["id"] == "fastp" for tool in api["tools"])

    datasets_api = json.loads((out / "api" / "datasets.json").read_text(encoding="utf-8"))
    assert "fastq-pe-ecoli" in datasets_api["datasets"]
    assert "fastp" in datasets_api["practices"]

    catalog = (out / "catalog" / "index.html").read_text(encoding="utf-8")
    assert "filter-omics" in catalog
    assert "fastp" in catalog

    matrix = (out / "matrix" / "index.html").read_text(encoding="utf-8")
    assert "组学 × 分析阶段" in matrix
