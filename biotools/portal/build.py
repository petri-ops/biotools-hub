"""Static portal generator (no Node required)."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

from ..core.config import Settings
from ..core.models import CatalogTool, ToolSpec
from ..core.util import atomic_write, dump_json, iso_now, load_yaml
from ..datasets.manager import load_datasets, load_practices
from ..datasets.models import DatasetSpec, PracticeSpec
from ..registry.loader import load_catalog, load_specs, load_taxonomy
from ..results.explain import build_explanation

PORTAL_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = PORTAL_DIR / "templates"
ASSET_DIR = PORTAL_DIR / "assets"
DOCS = [
    ("spec", "封装规范", "docs/SPEC.md"),
    ("data", "练习数据", "docs/DATA.md"),
    ("deployment", "部署方式", "docs/DEPLOYMENT.md"),
    ("survey", "DeepSeek 调研", "docs/SURVEY.md"),
    ("testing", "真实数据测试", "docs/TESTING.md"),
    ("contributing", "贡献指南", "CONTRIBUTING.md"),
    ("security", "安全策略", "SECURITY.md"),
    ("changelog", "更新日志", "CHANGELOG.md"),
]
TYPE_LABELS = {
    "cli": "CLI",
    "library": "Library",
    "workflow": "Workflow",
    "web": "Web",
    "resource": "Resource",
}
WRAPPER_LABELS = {
    "runnable": "可运行",
    "spec": "规范",
    "planned": "计划中",
    "catalog_only": "仅目录",
}
MATURITY_LABELS = {
    "emerging": "新兴",
    "established": "成熟",
    "legacy": "遗留",
    "unknown": "未知",
}
REVIEW_LABELS = {
    "curated": "人工整理",
    "needs_review": "待复核",
    "llm_draft": "LLM 草案",
}
INSTALL_LABELS = [
    ("bioconda", "Bioconda"),
    ("conda", "Conda"),
    ("pip", "pip"),
    ("cargo", "cargo"),
    ("npm", "npm"),
    ("container", "Container"),
    ("url", "官方下载"),
]
GHCR_IMAGE = "ghcr.io/petri-ops/biotools-hub:latest"


@dataclass
class PortalConfig:
    site_name: str = "biotools-hub"
    description: str = "生信工具全景目录、统一封装、执行与解读报告"
    repo_url: str = "https://github.com/petri-ops/biotools-hub"
    base_url: str = ""
    lang: str = "zh-CN"


def load_portal_config(path: str | Path | None = None) -> PortalConfig:
    config = PortalConfig()
    candidate = Path(path) if path else Path.cwd() / "portal.yaml"
    if candidate.is_file():
        raw = load_yaml(candidate)
        for field in ("site_name", "description", "repo_url", "base_url", "lang"):
            if raw.get(field):
                setattr(config, field, str(raw[field]))
    return config


def _json_for_html(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def _example_command(tool: CatalogTool, spec: ToolSpec | None) -> str | None:
    if spec is None:
        return f"biotools catalog show {tool.id}"
    parts = ["biotools", "run", tool.id]
    for slot in spec.inputs:
        placeholder = f"<{slot.format or 'path'}>"
        if slot.type == "files":
            placeholder = f"<{slot.format or 'path'},...>"
        parts.extend(["-i", f"{slot.name}={placeholder}"])
    for param in spec.params:
        if param.name == "threads" and param.default is not None:
            parts.extend(["-p", f"threads={param.default}"])
            break
    return " ".join(parts)


def _tool_view(
    tool: CatalogTool,
    spec: ToolSpec | None,
    omics_labels: dict[str, str],
    stage_labels: dict[str, str],
) -> dict[str, Any]:
    raw = tool.model_dump(by_alias=True, exclude_none=True)
    install = raw.get("install") or {}
    install_items = [
        {"key": key, "label": label, "value": str(install[key])}
        for key, label in INSTALL_LABELS
        if install.get(key)
    ]
    spec_data = spec.model_dump(by_alias=True, exclude_none=True) if spec else None
    docker_run = (
        f"docker run --rm -v $PWD/data:/data:ro -v $PWD/runs:/runs "
        f"{GHCR_IMAGE} run {tool.id}"
    )
    search_text = " ".join(
        [
            tool.id,
            tool.name,
            tool.summary,
            " ".join(tool.aliases),
            " ".join(tool.tags),
            " ".join(tool.omics),
            " ".join(tool.stages),
            tool.language or "",
        ]
    ).lower()
    return {
        **raw,
        "type_label": TYPE_LABELS.get(tool.tool_type, tool.tool_type),
        "wrapper_label": WRAPPER_LABELS.get(tool.wrapper.status, tool.wrapper.status),
        "maturity_label": MATURITY_LABELS.get(tool.maturity, tool.maturity),
        "review_label": REVIEW_LABELS.get(tool.review_status, tool.review_status),
        "install_items": install_items,
        "docker_run": docker_run,
        "ghcr_image": GHCR_IMAGE,
        "spec": spec_data,
        "example_command": _example_command(tool, spec),
        "search_text": search_text,
        "omics_display": [omics_labels.get(item, item) for item in tool.omics],
        "stages_display": [stage_labels.get(item, item) for item in tool.stages],
        "has_spec": spec is not None,
        "metrics_count": len(spec.metrics) if spec else 0,
        "rules_count": len(spec.interpretation.rules) if spec else 0,
    }


def _dataset_view(dataset: DatasetSpec, practices: dict[str, PracticeSpec]) -> dict[str, Any]:
    data = dataset.model_dump()
    data["total_size"] = dataset.total_size
    data["total_size_human"] = _human_size(dataset.total_size)
    data["fetch_command"] = f"biotools data fetch {dataset.id}"
    data["tools"] = sorted(
        tool
        for tool, practice in practices.items()
        if practice.dataset == dataset.id
        or any((slot.dataset or practice.dataset) == dataset.id for slot in practice.inputs)
    )
    return data


def _practice_view(practice: PracticeSpec, dataset: DatasetSpec) -> dict[str, Any]:
    return {
        **practice.model_dump(),
        "datasets": sorted(
            {slot.dataset or practice.dataset for slot in practice.inputs}
        ),
        "dataset_title": dataset.title,
        "dataset_format": dataset.format,
        "dataset_license": dataset.source.license,
        "fetch_command": f"biotools data fetch {dataset.id}",
        "run_command": f"biotools practice run {practice.tool}",
        "prepare_command": f"biotools practice prepare {practice.tool}",
    }


def load_reports(settings: Settings) -> dict[str, dict[str, Any]]:
    """Load published, sanitized real-run example reports."""
    root = settings.reports_dir
    reports: dict[str, dict[str, Any]] = {}
    if not root.is_dir():
        return reports
    for path in sorted(root.glob("*/manifest.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        tool_id = data.get("tool") or path.parent.name
        data["dir"] = f"reports/{tool_id}"
        data["report_url"] = f"reports/{tool_id}/report.html"
        reports[tool_id] = data
    return reports


NAV_GROUPS = [
    ("QC / 预处理", "qc_preprocessing"),
    ("比对 / 组装", "alignment_assembly"),
    ("定量", "quantification"),
    ("变异检测", "variant_calling"),
    ("变异注释", "variant_annotation"),
    ("差异 / 富集", "differential_analysis"),
    ("表观组", "epigenomic_analysis"),
    ("单细胞 / 空间", "singlecell_analysis"),
    ("微生物 / 宏基因组", "microbiome_analysis"),
    ("系统发育", "phylogenetic_analysis"),
    ("结构建模", "structure_analysis"),
    ("统计 / 可视化", "statistical_testing"),
]


def build_tool_nav(tools: list[dict[str, Any]]) -> dict[str, Any]:
    """Group runnable tools by analysis stage; keep all tools searchable."""
    runnable = [tool for tool in tools if tool.get("has_spec")]
    grouped: dict[str, list[dict[str, str]]] = {label: [] for label, _ in NAV_GROUPS}
    other: list[dict[str, str]] = []
    for tool in runnable:
        stages = set(tool.get("stages", []))
        placed = False
        for label, stage_id in NAV_GROUPS:
            if stage_id in stages:
                grouped[label].append({"id": tool["id"], "name": tool["name"]})
                placed = True
                break
        if not placed:
            other.append({"id": tool["id"], "name": tool["name"]})
    if other:
        grouped["其他"] = other
    return {
        "groups": [
            {"label": label, "tools": items}
            for label, items in grouped.items()
            if items
        ],
        "all": [
            {"id": tool["id"], "name": tool["name"], "search": tool.get("search_text", "")}
            for tool in tools
        ],
    }


def _human_size(num_bytes: int | float) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def _render_markdown(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )


def _base_context(
    config: PortalConfig,
    stats: dict[str, Any],
    *,
    root: str,
    page: str,
    title: str,
    description: str | None = None,
) -> dict[str, Any]:
    return {
        "site_name": config.site_name,
        "description": description or config.description,
        "repo_url": config.repo_url,
        "repo_slug": config.repo_url.removeprefix("https://github.com/").strip("/"),
        "base_url": config.base_url.rstrip("/"),
        "lang": config.lang,
        "root": root,
        "page": page,
        "title": title,
        "stats": stats,
        "generated_at": iso_now(),
    }


def _write_html(
    env: Environment,
    template: str,
    path: Path,
    context: dict[str, Any],
) -> None:
    atomic_write(path, env.get_template(template).render(**context))


def build_portal(
    settings: Settings,
    out_dir: str | Path = "site",
    config: PortalConfig | None = None,
) -> Path:
    taxonomy = load_taxonomy(settings)
    catalog_obj = load_catalog(settings, taxonomy)
    specs = load_specs(settings, catalog_obj)
    config = config or load_portal_config()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    stats = catalog_obj.stats()
    stats["omics_dimensions"] = len(taxonomy.omics)
    stats["stage_dimensions"] = len(taxonomy.stages)
    stats["runnable"] = stats["by_wrapper"].get("runnable", 0)
    datasets = load_datasets(settings)
    practices = load_practices(settings)
    reports = load_reports(settings)
    stats["datasets"] = len(datasets)
    stats["practice_kits"] = len(practices)
    stats["example_reports"] = len(reports)
    omics_items = [item.model_dump() for item in sorted(taxonomy.omics, key=lambda x: x.order)]
    stage_items = [item.model_dump() for item in sorted(taxonomy.stages, key=lambda x: x.order)]
    omics_labels = {item["id"]: item["label"] for item in omics_items}
    stage_labels = {item["id"]: item["label"] for item in stage_items}
    tools = [
        _tool_view(tool, specs.get(tool.id), omics_labels, stage_labels)
        for tool in sorted(catalog_obj.tools.values(), key=lambda t: t.name.lower())
    ]
    for tool in tools:
        practice = practices.get(tool["id"])
        tool["practice"] = (
            _practice_view(practice, datasets[practice.dataset]) if practice else None
        )
        spec = specs.get(tool["id"])
        tool["explanation"] = build_explanation(spec) if spec else None
        tool["example_report"] = reports.get(tool["id"])
    dataset_views = {
        dataset_id: _dataset_view(dataset, practices)
        for dataset_id, dataset in sorted(datasets.items())
    }
    practice_by_dataset: dict[str, list[dict[str, Any]]] = {}
    for tool in tools:
        if tool.get("practice"):
            for dataset_id in tool["practice"]["datasets"]:
                practice_by_dataset.setdefault(dataset_id, []).append(tool)

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["json_html"] = _json_for_html

    # Assets
    assets_out = out / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    for asset in ASSET_DIR.glob("*"):
        if asset.is_file():
            shutil.copy2(asset, assets_out / asset.name)

    docs_pages = []
    for slug, title, rel_path in DOCS:
        source = Path.cwd() / rel_path
        if not source.is_file():
            continue
        docs_pages.append(
            {
                "slug": slug,
                "title": title,
                "html": _render_markdown(source),
                "path": rel_path,
            }
        )

    common_nav = {
        "omics": omics_items,
        "stages": stage_items,
        "docs_pages": docs_pages,
        "tool_nav": build_tool_nav(tools),
    }

    # Home
    featured = [tool for tool in tools if tool["has_spec"]][:12]
    context = _base_context(
        config, stats, root="", page="home", title=config.site_name
    )
    context.update(
        common_nav,
        featured=featured,
        recent_tools=tools[:9],
        practice_tools=[tool for tool in tools if tool.get("practice")][:6],
        datasets=list(dataset_views.values())[:6],
        ghcr_image=GHCR_IMAGE,
    )
    _write_html(env, "index.html", out / "index.html", context)

    # Catalog
    context = _base_context(
        config,
        stats,
        root="../",
        page="catalog",
        title=f"工具目录 · {config.site_name}",
    )
    context.update(
        common_nav,
        tools=tools,
        total=len(tools),
    )
    _write_html(env, "catalog.html", out / "catalog" / "index.html", context)

    # Tool pages
    for tool in tools:
        context = _base_context(
            config,
            stats,
            root="../../",
            page="tool",
            title=f"{tool['name']} · {config.site_name}",
            description=tool.get("summary") or config.description,
        )
        context.update(
            common_nav,
            tool=tool,
            current_tool=tool["id"],
            tool_json=_json_for_html(
                {
                    "id": tool["id"],
                    "name": tool["name"],
                    "spec": tool["spec"],
                    "wrapper": tool.get("wrapper", {}),
                }
            ),
            omics_labels=[omics_labels.get(item, item) for item in tool.get("omics", [])],
            stage_labels=[stage_labels.get(item, item) for item in tool.get("stages", [])],
        )
        _write_html(
            env,
            "tool.html",
            out / "tools" / tool["id"] / "index.html",
            context,
        )
        if tool.get("explanation"):
            report_context = _base_context(
                config,
                stats,
                root="../../../",
                page="tool_report",
                title=f"{tool['name']} 报告 · {config.site_name}",
                description=tool.get("summary") or config.description,
            )
            report_context.update(
                common_nav, tool=tool, current_tool=tool["id"], minimal=True
            )
            _write_html(
                env,
                "tool_report.html",
                out / "tools" / tool["id"] / "report" / "index.html",
                report_context,
            )

    # Datasets
    datasets_context = _base_context(
        config,
        stats,
        root="../",
        page="datasets",
        title=f"真实练习数据 · {config.site_name}",
    )
    datasets_context.update(
        common_nav,
        datasets=list(dataset_views.values()),
        practices=practices,
    )
    _write_html(
        env, "datasets_index.html", out / "datasets" / "index.html", datasets_context
    )
    for dataset_id, dataset_view in dataset_views.items():
        context = _base_context(
            config,
            stats,
            root="../../",
            page="dataset",
            title=f"{dataset_view['title']} · {config.site_name}",
            description=dataset_view.get("description") or config.description,
        )
        context.update(
            common_nav,
            dataset=dataset_view,
            tools=practice_by_dataset.get(dataset_id, []),
        )
        _write_html(
            env,
            "dataset.html",
            out / "datasets" / dataset_id / "index.html",
            context,
        )

    # Copy published reports next to the tool pages that link to them.
    for tool_id in sorted(reports):
        source = settings.reports_dir / tool_id
        target = out / "reports" / tool_id
        target.mkdir(parents=True, exist_ok=True)
        for name in ("report.html", "report.md", "run.json", "manifest.json"):
            path = source / name
            if path.is_file():
                shutil.copy2(path, target / name)

    # Matrix
    matrix = catalog_obj.coverage_matrix()
    max_value = max(
        (value for row in matrix.values() for value in row.values()), default=1
    )
    matrix_rows = []
    for omics in sorted(taxonomy.omics, key=lambda x: x.order):
        cells = []
        for stage in sorted(taxonomy.stages, key=lambda x: x.order):
            count = matrix[omics.id][stage.id]
            cells.append(
                {
                    "stage": stage.id,
                    "label": stage.label,
                    "count": count,
                    "alpha": round(0.06 + 0.6 * (count / max_value), 3) if count else 0.02,
                }
            )
        matrix_rows.append(
            {
                "omics": omics.id,
                "label": omics.label,
                "total": sum(cell["count"] for cell in cells),
                "cells": cells,
            }
        )
    context = _base_context(
        config,
        stats,
        root="../",
        page="matrix",
        title=f"组学 × 阶段覆盖矩阵 · {config.site_name}",
    )
    context.update(
        common_nav,
        matrix_rows=matrix_rows,
        stage_labels=stage_items,
        max_value=max_value,
    )
    _write_html(env, "matrix.html", out / "matrix" / "index.html", context)

    # Docs
    docs_index_context = _base_context(
        config, stats, root="../", page="docs", title=f"文档 · {config.site_name}"
    )
    docs_index_context.update(common_nav, docs=docs_pages)
    _write_html(env, "docs_index.html", out / "docs" / "index.html", docs_index_context)
    for doc in docs_pages:
        context = _base_context(
            config,
            stats,
            root="../../",
            page="docs",
            title=f"{doc['title']} · {config.site_name}",
        )
        context.update(common_nav, doc=doc)
        _write_html(
            env,
            "docs.html",
            out / "docs" / doc["slug"] / "index.html",
            context,
        )

    # API
    api_dir = out / "api" / "tools"
    api_dir.mkdir(parents=True, exist_ok=True)
    atomic_write(
        out / "api" / "tools.json",
        dump_json(
            {
                "schema_version": "1.0",
                "generated_at": iso_now(),
                "stats": stats,
                "tools": tools,
            }
        ),
    )
    for tool in tools:
        atomic_write(api_dir / f"{tool['id']}.json", dump_json(tool))
    atomic_write(
        out / "api" / "datasets.json",
        dump_json(
            {
                "schema_version": "1.0",
                "generated_at": iso_now(),
                "datasets": dataset_views,
                "practices": {key: item.model_dump() for key, item in practices.items()},
            }
        ),
    )
    atomic_write(
        out / "api" / "reports.json",
        dump_json(
            {
                "schema_version": "1.0",
                "generated_at": iso_now(),
                "reports": [reports[key] for key in sorted(reports)],
            }
        ),
    )

    # Search index
    search_index = [
        {
            "id": tool["id"],
            "name": tool["name"],
            "summary": tool.get("summary", ""),
            "omics": tool.get("omics", []),
            "stages": tool.get("stages", []),
            "type": tool.get("type"),
            "wrapper": (tool.get("wrapper") or {}).get("status"),
            "practice": bool(tool.get("practice")),
            "tags": tool.get("tags", []),
        }
        for tool in tools
    ]
    atomic_write(out / "search-index.json", dump_json(search_index))

    # Sitemap / robots
    base = config.base_url.rstrip("/")
    if base:
        urls = [
            f"{base}/",
            f"{base}/catalog/",
            f"{base}/matrix/",
            f"{base}/docs/",
            f"{base}/datasets/",
        ]
        urls.extend(f"{base}/tools/{tool['id']}/" for tool in tools)
        urls.extend(
            f"{base}/tools/{tool['id']}/report/"
            for tool in tools
            if tool.get("explanation")
        )
        urls.extend(f"{base}/datasets/{dataset_id}/" for dataset_id in dataset_views)
        urls.extend(f"{base}/docs/{doc['slug']}/" for doc in docs_pages)
        sitemap = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        ]
        sitemap.extend(f"  <url><loc>{url}</loc></url>" for url in urls)
        sitemap.append("</urlset>")
        atomic_write(out / "sitemap.xml", "\n".join(sitemap) + "\n")
        atomic_write(
            out / "robots.txt",
            f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n",
        )

    # 404 and nojekyll
    context = _base_context(
        config, stats, root="", page="404", title=f"404 · {config.site_name}"
    )
    context.update(common_nav)
    _write_html(env, "404.html", out / "404.html", context)
    atomic_write(out / ".nojekyll", "")

    return out


def build_portal_from_config(
    settings: Settings,
    out_dir: str | Path = "site",
    **overrides: Any,
) -> Path:
    config = load_portal_config()
    for key, value in overrides.items():
        if value:
            setattr(config, key, value)
    return build_portal(settings, out_dir, config)
