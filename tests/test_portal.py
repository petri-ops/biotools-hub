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
    assert (out / "reports" / "seqkit" / "report.html").is_file()
    assert (out / "api" / "reports.json").is_file()
    assert (out / "api" / "tools.json").is_file()
    assert (out / "api" / "datasets.json").is_file()
    assert (out / "search-index.json").is_file()
    assert (out / "sitemap.xml").is_file()
    assert "/tools/fastp/report/" in (out / "sitemap.xml").read_text(encoding="utf-8")
    assert (out / ".nojekyll").is_file()

    home_check = (out / "index.html").read_text(encoding="utf-8")
    assert 'class="site-sidebar"' in home_check
    assert "sidebar-tool-search" in home_check
    assert "可运行工具" in home_check
    assert "全部工具（363）" in home_check

    tool_page = (out / "tools" / "fastp" / "index.html").read_text(encoding="utf-8")
    assert "fastp" in tool_page
    assert "Q30" in tool_page
    assert "command-stack" in tool_page
    assert "真实数据一键运行" in tool_page
    assert "用自己的数据" in tool_page
    assert "biotools run fastp" in tool_page
    assert "build-command" not in tool_page
    assert "真实数据练习" in tool_page
    assert "biotools practice run fastp" in tool_page
    assert "mybinder.org" in tool_page
    assert "colab.research.google.com" in tool_page
    assert "打开完整报告" in tool_page
    assert "../../tools/fastp/report/" in tool_page
    assert 'class="tool-nav"' not in tool_page
    assert 'class="tool-report"' in tool_page
    assert "结果 · 指标含义" in tool_page
    assert "原理 · 结果 · 应用" not in tool_page
    assert "运行后会看到什么（报告预览）" not in tool_page
    assert "ghcr.io/petri-ops/biotools-hub:latest" in tool_page
    assert "docker run --rm" in tool_page
    assert "封装定义（spec）" in tool_page
    assert "ParamType.INT" not in tool_page
    assert "<th>必填</th>" not in tool_page
    assert 'data-tool-id="fastp"' in tool_page
    assert 'data-active="true"' in tool_page
    assert 'class="container tool-hero"' in tool_page
    assert 'class="container tool-layout"' in tool_page
    assert "toc-link" not in tool_page
    assert 'id="run"' in tool_page
    assert "运行与安装" in tool_page
    assert "安装方式（Docker / Conda / pip…）" in tool_page
    assert 'id="install"' not in tool_page

    report_page = (out / "tools" / "fastp" / "report" / "index.html").read_text(encoding="utf-8")
    assert "fastp · 报告" in report_page
    assert "一体化 FASTQ 质控与修剪工具" in report_page
    assert "k-mer" in report_page
    assert "运行后填充" in report_page
    assert "解读规则" in report_page
    assert 'class="topbar"' not in report_page
    assert "report-doc" in report_page
    assert "Layer 1" not in report_page
    assert "报告章节" not in report_page

    home_page = (out / "index.html").read_text(encoding="utf-8")
    assert "一条命令启动本地运行环境" in home_page
    assert "ghcr.io/petri-ops/biotools-hub:latest" in home_page

    scanpy_page = (out / "tools" / "scanpy" / "index.html").read_text(encoding="utf-8")
    assert "colab.research.google.com" in scanpy_page
    assert "mybinder.org" not in scanpy_page

    colabfold_page = (out / "tools" / "colabfold" / "index.html").read_text(encoding="utf-8")
    assert "mybinder.org" not in colabfold_page
    assert "colab.research.google.com" not in colabfold_page

    seqkit_page = (out / "tools" / "seqkit" / "index.html").read_text(encoding="utf-8")
    assert 'class="report-panel"' in seqkit_page
    assert "打开完整报告" in seqkit_page
    seqkit_report = (out / "tools" / "seqkit" / "report" / "index.html").read_text(encoding="utf-8")
    assert "查看该工具的真实运行报告" in seqkit_report
    assert "../../../reports/seqkit/report.html" in seqkit_report

    api = json.loads((out / "api" / "tools.json").read_text(encoding="utf-8"))
    assert len(api["tools"]) >= 350
    fastp = next(tool for tool in api["tools"] if tool["id"] == "fastp")
    assert fastp["explanation"]["source"] == "curated"
    assert "q30_after" in fastp["explanation"]["metric_notes"]

    datasets_api = json.loads((out / "api" / "datasets.json").read_text(encoding="utf-8"))
    assert "fastq-pe-ecoli" in datasets_api["datasets"]
    assert "fastp" in datasets_api["practices"]

    reports_api = json.loads((out / "api" / "reports.json").read_text(encoding="utf-8"))
    assert any(item["tool"] == "seqkit" for item in reports_api["reports"])

    catalog = (out / "catalog" / "index.html").read_text(encoding="utf-8")
    assert "filter-omics" in catalog
    assert "fastp" in catalog
    assert "catalog-page-size" in catalog
    assert "catalog-pagination" in catalog
    assert "catalog-prev" in catalog
    assert "catalog-next" in catalog

    matrix = (out / "matrix" / "index.html").read_text(encoding="utf-8")
    assert "组学 × 分析阶段" in matrix
