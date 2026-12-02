"""Deterministic three-layer explanation assembly for tool reports.

The narrative is derived only from trusted ``ToolSpec`` fields (summary, taxonomy,
inputs/outputs, params, metrics, rules and disclaimer).  No LLM call and no
invented biology is involved.  Optional curated overrides in
``ToolSpec.explanation`` and ``MetricSpec.meaning`` take precedence.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

from ..core.config import DATA_DIR
from ..core.models import ToolSpec
from ..core.util import load_yaml

_MODE_LABELS = {
    "command": "命令行调用",
    "script": "脚本分析",
    "python": "Python 入口",
}
_TYPE_LABELS = {
    "cli": "命令行工具",
    "library": "程序库",
    "workflow": "工作流",
    "web": "在线服务",
    "resource": "数据资源",
}


@lru_cache(maxsize=1)
def _taxonomy_labels() -> tuple[dict[str, str], dict[str, str]]:
    path = DATA_DIR / "registry" / "taxonomy.yaml"
    if not path.is_file():
        return {}, {}
    raw = load_yaml(path) or {}
    omics = {item["id"]: item.get("label", item["id"]) for item in raw.get("omics", [])}
    stages = {item["id"]: item.get("label", item["id"]) for item in raw.get("stages", [])}
    return omics, stages


def _labels(ids: list[str], kind: str) -> list[str]:
    omics, stages = _taxonomy_labels()
    table = omics if kind == "omics" else stages
    return [table.get(item, item) for item in ids]


def _join(values: list[str], fallback: str) -> str:
    return "、".join(values) if values else fallback


def _formats(slots: list[Any]) -> list[str]:
    seen: list[str] = []
    for slot in slots:
        fmt = getattr(slot, "format", None)
        if fmt and fmt not in seen:
            seen.append(fmt)
    return seen


def _metric_rules(spec: ToolSpec, metric_id: str) -> list[Any]:
    return [
        rule
        for rule in spec.interpretation.rules
        if re.search(rf"\b{re.escape(metric_id)}\b", rule.when)
    ]


def _metric_meaning(spec: ToolSpec, metric: Any) -> str:
    if metric.meaning:
        return metric.meaning
    if metric.description:
        return metric.description
    parts = [f"{metric.label}：从 {metric.source.file or '结果文件'} 提取"]
    if metric.reference:
        parts.append(f"参考阈值 {metric.reference}")
    if metric.higher_is_better is True:
        parts.append("数值越高越好")
    elif metric.higher_is_better is False:
        parts.append("数值越低越好")
    related = _metric_rules(spec, metric.id)
    if related:
        parts.append("相关规则：" + "、".join(rule.title for rule in related[:3]))
    return "，".join(parts) + "。"


def build_explanation(spec: ToolSpec) -> dict[str, Any]:
    """Build the three-layer narrative for a spec.

    Returns a dict with ``principle``, ``metric_notes`` and ``application``
    keys. Curated values in ``spec.explanation`` override derived ones.
    """
    curated = spec.explanation
    omics = _labels(spec.omics, "omics")
    stages = _labels(spec.stages, "stages")
    input_formats = _formats(spec.inputs)
    output_formats = _formats(spec.outputs)
    mode_label = _MODE_LABELS.get(spec.execution.mode, spec.execution.mode)
    type_label = _TYPE_LABELS.get(spec.tool_type, spec.tool_type)

    positioning = curated.positioning or spec.summary or f"{spec.name}（{type_label}）"
    problem = curated.problem or (
        f"{spec.name}面向{_join(omics, '多种组学')}数据，用于"
        f"{_join(stages, '相关分析')}环节。{positioning}。"
    )

    param_notes = [item.name for item in spec.params[:6]]
    mechanism = curated.mechanism or (
        f"以{mode_label}方式运行，读取{_join(input_formats, '输入数据')}，"
        f"产出{_join(output_formats, '结果文件')}"
        + (f"；通过 {'、'.join(param_notes)} 等参数控制处理行为。" if param_notes else "。")
    )
    if not curated.mechanism and spec.metrics:
        metrics_text = "、".join(item.label for item in spec.metrics[:5])
        mechanism += f"结果由 {metrics_text} 等指标刻画，判定依据来自 spec 中声明的解读规则。"
    if not curated.mechanism and spec.notes:
        mechanism += f" 补充说明：{spec.notes}"

    workflow = list(curated.workflow)
    if not workflow:
        inputs_text = "、".join(
            f"{item.name}（{item.format or item.type}）" for item in spec.inputs[:8]
        )
        outputs_text = "、".join(
            f"{item.name}（{item.format or item.type}）" for item in spec.outputs[:8]
        )
        results_text = "、".join(
            f"{item.id}（{item.description or item.format}）" for item in spec.results[:8]
        )
        if inputs_text:
            workflow.append(f"输入：{inputs_text}")
        if spec.execution.mode == "script" and spec.execution.script_file:
            workflow.append(f"处理：运行脚本 {spec.execution.script_file}")
        elif spec.execution.command:
            workflow.append(f"处理：{mode_label}，使用 spec 声明的命令模板")
        else:
            workflow.append(f"处理：{mode_label}")
        if outputs_text:
            workflow.append(f"输出：{outputs_text}")
        if results_text:
            workflow.append(f"结果文件：{results_text}")

    references = [
        {"label": "项目主页", "url": spec.homepage},
        {"label": "代码仓库", "url": spec.repo},
        {"label": "官方文档", "url": spec.docs},
    ]
    references = [item for item in references if item["url"]]

    use_cases = list(curated.use_cases)
    if not use_cases:
        use_cases.append(positioning)
        use_cases.append(
            f"适用组学：{_join(omics, '多种组学')}；适用分析阶段：{_join(stages, '相关阶段')}。"
        )
        if spec.tags:
            use_cases.append("常见标签：" + "、".join(spec.tags[:10]) + "。")

    boundaries = list(curated.boundaries)
    if not boundaries:
        boundaries.append(spec.interpretation.disclaimer)
        for rule in spec.interpretation.rules:
            if rule.level in ("warning", "critical"):
                detail = rule.suggestion or rule.message
                boundaries.append(f"触发「{rule.title}」时需复核：{detail}")
        if spec.notes:
            boundaries.append(f"封装说明：{spec.notes}")

    upstream_downstream = curated.upstream_downstream or (
        f"上游需提供{_join(input_formats, '相应格式')}输入；"
        f"产出{_join(output_formats, '结果文件')}，可作为后续分析或报告的输入。"
    )

    caveats = list(curated.caveats)
    if not caveats:
        caveats = [
            "解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。",
            "指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。",
            "本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。",
        ]

    return {
        "principle": {
            "positioning": positioning,
            "problem": problem,
            "mechanism": mechanism,
            "workflow": workflow,
            "domains": {"omics": omics, "stages": stages},
            "references": references,
            "tool_type": type_label,
        },
        "metric_notes": {
            metric.id: _metric_meaning(spec, metric) for metric in spec.metrics
        },
        "application": {
            "use_cases": use_cases,
            "boundaries": boundaries,
            "upstream_downstream": upstream_downstream,
            "caveats": caveats,
        },
        "source": "curated" if any(
            (
                curated.positioning,
                curated.problem,
                curated.mechanism,
                curated.workflow,
                curated.use_cases,
                curated.boundaries,
                curated.upstream_downstream,
                curated.caveats,
            )
        ) else "rule_engine",
    }
