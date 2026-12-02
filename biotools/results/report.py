"""Markdown and self-contained HTML report rendering."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from ..core.models import ToolSpec
from ..core.util import atomic_write, human_size, iso_now
from .explain import build_explanation
from .metrics import MetricResult, ResultRecord

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"

_GRADE_LABELS = {
    "pass": "通过",
    "warn": "需关注",
    "fail": "未通过",
    "error": "运行失败",
}
_STATUS_LABELS = {
    "success": "成功",
    "failed": "失败",
    "dry_run": "仅渲染（未执行）",
    "partial": "部分成功",
    "running": "运行中",
}


def _md_escape(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def _environment(autoescape: bool) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]) if autoescape else False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["human_size"] = human_size
    env.filters["md"] = _md_escape
    env.filters["grade_label"] = lambda g: _GRADE_LABELS.get(g, g)
    env.filters["status_label"] = lambda s: _STATUS_LABELS.get(s, s)
    return env


def build_context(
    spec: ToolSpec,
    manifest: dict[str, Any],
    metrics: list[MetricResult],
    results: list[ResultRecord],
    rule_outcome: Any,
    *,
    previews: dict[str, dict[str, Any]] | None = None,
    llm: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "spec": spec,
        "run": manifest,
        "metrics": metrics,
        "results": results,
        "explanation": build_explanation(spec),
        "triggered": rule_outcome.triggered,
        "rule_errors": rule_outcome.errors,
        "grade": rule_outcome.grade,
        "previews": previews or {},
        "llm": llm,
        "generated_at": iso_now(),
        "grade_label": _GRADE_LABELS.get(rule_outcome.grade, rule_outcome.grade),
        "status_label": _STATUS_LABELS.get(manifest.get("status"), manifest.get("status")),
    }


def render_markdown(context: dict[str, Any]) -> str:
    env = _environment(autoescape=False)
    return env.get_template("report.md.j2").render(**context)


def render_html(context: dict[str, Any]) -> str:
    env = _environment(autoescape=True)
    return env.get_template("report.html.j2").render(**context)


def write_reports(
    context: dict[str, Any],
    run_dir: Path,
    *,
    markdown_name: str = "report.md",
    html_name: str = "report.html",
) -> tuple[Path, Path]:
    md_path = run_dir / markdown_name
    html_path = run_dir / html_name
    atomic_write(md_path, render_markdown(context))
    atomic_write(html_path, render_html(context))
    return md_path, html_path
