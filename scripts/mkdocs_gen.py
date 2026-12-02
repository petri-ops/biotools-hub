"""Generate biotools-hub content for MkDocs Material.

Invoked by mkdocs-gen-files at build time. Reads the same registry, dataset and
practice manifests as the legacy portal builder, so both sites stay in sync.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mkdocs_gen_files

from biotools.core.config import Settings, load_settings
from biotools.datasets.manager import load_datasets, load_practices
from biotools.portal.build import GHCR_IMAGE, build_tool_nav, load_reports
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy
from biotools.results.explain import build_explanation

ROOT = Path(__file__).resolve().parent.parent
settings: Settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)
datasets = load_datasets(settings)
practices = load_practices(settings)
reports = load_reports(settings)


def write(path: str, text: str) -> None:
    with mkdocs_gen_files.open(path, "w") as handle:
        handle.write(text.rstrip() + "\n")


def md_escape(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def build_index() -> str:
    stats = catalog.stats()
    lines = [
        "# biotools-hub",
        "",
        "生信工具全景目录、统一封装运行时与真实数据练习。",
        "",
        f"- **{stats['total']}** 个目录条目 · **{stats['by_wrapper'].get('runnable', 0)}** 个可运行封装",
        f"- **{len(practices)}** 个真实练习包 · **{len(datasets)}** 个公开数据集",
        "",
        "## 快速开始",
        "",
        "```bash",
        "pip install biotools-hub",
        "biotools practice coverage",
        "biotools practice run fastp",
        "```",
        "",
        "## 导航",
        "",
        "- [工具目录](catalog/) — 全部工具与筛选",
        "- [可运行工具](runnable/) — 带 spec 的封装",
        "- [真实数据](datasets/) — 数据集与练习包",
        "- [文档](docs/spec/) — 封装规范、数据规范、测试与部署",
        "",
    ]
    return "\n".join(lines)


def write_catalog() -> None:
    omics_labels = {item.id: item.label for item in taxonomy.omics}
    stage_labels = {item.id: item.label for item in taxonomy.stages}
    tools = sorted(catalog.tools.values(), key=lambda tool: tool.name.lower())
    lines = [
        "# 工具目录",
        "",
        f"共 {len(tools)} 个条目。按名称、组学、阶段检索。",
        "",
        "| 工具 | 用途 | 组学 | 阶段 | 封装 |",
        "|---|---|---|---|---|",
    ]
    for tool in tools:
        name = f"[{tool.name}](../tools/{tool.id}/)"
        omics = "、".join(omics_labels.get(item, item) for item in tool.omics[:3]) or "-"
        stages = "、".join(stage_labels.get(item, item) for item in tool.stages[:3]) or "-"
        spec = specs.get(tool.id)
        lines.append(
            f"| {name} | {md_escape(tool.summary)} | {omics} | {stages} | "
            f"{'可运行' if spec else tool.wrapper.status} |"
        )
    write("catalog.md", "\n".join(lines))


def write_runnable() -> None:
    spec_map = {spec.id: spec for spec in specs.values()}
    lines = [
        "# 可运行工具",
        "",
        f"共 {len(spec_map)} 个可运行封装（含 demo_qc）。",
        "",
        "| 工具 | 版本 | 练习 | 容器镜像 |",
        "|---|---|---|---|",
    ]
    for tool_id, spec in sorted(spec_map.items()):
        practice = "有" if tool_id in practices else "-"
        container = spec.execution.container or "-"
        lines.append(
            f"| [{tool_id}](../tools/{tool_id}/) | v{spec.version} | {practice} | `{container}` |"
        )
    write("runnable.md", "\n".join(lines))


def write_tool_page(tool_id: str, spec: Any | None) -> None:
    tool = catalog.tools[tool_id]
    explanation = build_explanation(spec) if spec else None
    practice = practices.get(tool_id)
    example_report = reports.get(tool_id)
    lines = [f"# {tool.name}", "", f"*{tool.id}* · v{spec.version if spec else '-'}", "", tool.summary, ""]

    if spec:
        quick = f"biotools practice run {tool_id}" if practice else f"biotools run {tool_id} -i ..."
        lines += [
            "## 运行",
            "",
            "```bash",
            quick,
            "```",
            "",
        ]
        if practice:
            lines += [
                f"真实数据练习：`{practice.dataset}`。",
                "",
                f"用自有数据：`biotools run {tool_id} -i <input> ...`（`<...>` 为占位符，先 `--dry-run` 确认）。",
                "",
            ]
        if spec.execution.container:
            lines += [
                "## 安装",
                "",
                f"spec 声明工具容器 `{spec.execution.container}`；宿主机安装 CLI + Docker 后自动调用。",
                "",
                f"瘦核心镜像：`{GHCR_IMAGE}`（CLI + seqkit 演示）。",
                "",
            ]
        lines += [
            "## 封装定义",
            "",
            f"- 输入：{len(spec.inputs)} · 参数：{len(spec.params)} · 输出：{len(spec.outputs)} · 指标：{len(spec.metrics)}",
            "",
            "[查看完整报告与解读](report/)",
            "",
        ]
    else:
        lines += [
            "## 目录条目",
            "",
            "该条目目前只有目录元数据，尚未提供可运行 spec。",
            "",
            f"- 类型：{tool.tool_type} · 封装状态：{tool.wrapper.status}",
            f"- 组学：{'、'.join(tool.omics) or '-'}",
            f"- 阶段：{'、'.join(tool.stages) or '-'}",
            f"- 主页：{tool.homepage or '-'}",
            "",
            "可参考 [封装规范](../../docs/spec/) 补齐 spec 后纳入统一运行时。",
            "",
        ]

    if example_report:
        lines += [
            "## 真实运行实例",
            "",
            f"- 数据集：`{example_report.get('dataset')}` · 质控：`{example_report.get('grade')}`",
            f"- [打开报告 HTML](../reports/{tool_id}/report.html)",
            "",
        ]
    write(f"tools/{tool_id}.md", "\n".join(lines))


def write_report_page(tool_id: str, spec: Any) -> None:
    tool = catalog.tools[tool_id]
    explanation = build_explanation(spec)
    principle = explanation["principle"]
    application = explanation["application"]
    lines = [
        f"# {tool.name} · 报告",
        "",
        f"*{tool_id}* · v{spec.version} · {tool.summary}",
        "",
        "## 原理",
        "",
        principle["positioning"],
        "",
        principle["problem"],
        "",
        principle["mechanism"],
        "",
        "### 处理流程",
        "",
    ]
    lines += [f"{index}. {step}" for index, step in enumerate(principle["workflow"], 1)]
    lines += ["", "## 结果", "", "| 指标 | 参考 | 含义 |", "|---|---|---|"]
    for metric in spec.metrics:
        lines.append(
            f"| {metric.label} | {metric.reference or '-'} | "
            f"{md_escape(explanation['metric_notes'].get(metric.id, '-'))} |"
        )
    lines += ["", "### 解读规则", ""]
    for rule in spec.interpretation.rules:
        lines.append(f"- **{rule.title}** `{rule.level}`：{rule.message}")
    if not spec.interpretation.rules:
        lines.append("暂无解读规则。")
    lines += ["", "## 应用", "", "### 适用场景", ""]
    lines += [f"- {item}" for item in application["use_cases"]]
    lines += ["", "### 使用边界", ""]
    lines += [f"- {item}" for item in application["boundaries"]]
    lines += ["", f"**上下游衔接**：{application['upstream_downstream']}", ""]
    reports_dir = ROOT / "biotools" / "data" / "reports" / tool_id
    if reports_dir.is_dir():
        for name in ("report.html", "report.md", "run.json", "manifest.json"):
            source = reports_dir / name
            if source.is_file():
                with mkdocs_gen_files.open(f"reports/{tool_id}/{name}", "w") as handle:
                    handle.write(source.read_text(encoding="utf-8"))
        lines += [
            f"- [真实运行报告 HTML](../../reports/{tool_id}/report.html)",
            "",
        ]
    write(f"tools/{tool_id}/report.md", "\n".join(lines))


def write_datasets() -> None:
    lines = ["# 真实练习数据", "", "只用真实公开小数据，保留 URL、sha256、license 与 provenance。", ""]
    for dataset_id, dataset in sorted(datasets.items()):
        lines += [
            f"## [{dataset.title}](../datasets/{dataset_id}/)",
            "",
            f"- ID：`{dataset.id}` · 格式：`{dataset.format}` · 来源：{dataset.source.provenance}",
            f"- License：{dataset.source.license}",
            "",
        ]
        write(
            f"datasets/{dataset_id}.md",
            "\n".join(
                [
                    f"# {dataset.title}",
                    "",
                    dataset.description,
                    "",
                    f"- 来源：{dataset.source.provenance}",
                    f"- License：{dataset.source.license}",
                    f"- 总大小：{dataset.total_size:,} bytes",
                    "",
                    "| 文件 | URL | sha256 |",
                    "|---|---|---|",
                    *[
                        f"| `{item.name}` | [下载]({item.url}) | `{item.sha256}` |"
                        for item in dataset.files
                    ],
                    "",
                    "```bash",
                    f"biotools data fetch {dataset.id}",
                    "```",
                    "",
                ]
            ),
        )
    write("datasets.md", "\n".join(lines))


def write_docs() -> None:
    sources = [
        ("spec", "封装规范", ROOT / "docs" / "SPEC.md"),
        ("data", "数据规范", ROOT / "docs" / "DATA.md"),
        ("deployment", "部署方式", ROOT / "docs" / "DEPLOYMENT.md"),
        ("survey", "DeepSeek 调研", ROOT / "docs" / "SURVEY.md"),
        ("testing", "真实数据测试", ROOT / "docs" / "TESTING.md"),
        ("contributing", "贡献指南", ROOT / "CONTRIBUTING.md"),
        ("security", "安全策略", ROOT / "SECURITY.md"),
        ("changelog", "更新日志", ROOT / "CHANGELOG.md"),
    ]
    lines = ["# 文档", ""]
    for slug, title, path in sources:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        text = text.replace("](DATA.md)", "](../data/)")
        text = text.replace("](SPEC.md)", "](../spec/)")
        text = text.replace("](CODE_OF_CONDUCT.md)", "](https://github.com/petri-ops/biotools-hub/blob/main/CODE_OF_CONDUCT.md)")
        text = text.replace("](CONTRIBUTING.md)", "](../contributing/)")
        text = text.replace("](DEPLOYMENT.md)", "](../deployment/)")
        text = text.replace("](TESTING.md)", "](../testing/)")
        text = text.replace("](SURVEY.md)", "](../survey/)")
        write(f"docs/{slug}.md", text)
        lines.append(f"- [{title}](../docs/{slug}/)")
    write("docs/index.md", "\n".join(lines))


write("index.md", build_index())
write_catalog()
write_runnable()
write_datasets()
write_docs()
for tool_id, tool in sorted(catalog.tools.items()):
    spec = specs.get(tool_id)
    write_tool_page(tool_id, spec)
    if spec:
        write_report_page(tool_id, spec)
