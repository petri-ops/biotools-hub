"""Optional DeepSeek-powered result interpretation with strict grounding."""

from __future__ import annotations

from typing import Any

from ..core.config import Settings
from ..core.errors import LLMError
from ..core.models import ToolSpec
from ..core.rules import RuleOutcome
from ..core.util import iso_now
from ..deepseek import client_from_settings, parse_json_content
from ..results.metrics import MetricResult

SYSTEM_PROMPT = """你是一名严谨的生物信息学分析质控专家。你的任务是解读一次工具运行的结果。
规则：
1. 只能使用用户提供的指标、规则、参数和结果文件信息；禁止编造任何数值、阈值或文献结论。
2. 如果信息不足以判断，请明确写“信息不足”，不要猜测。
3. 区分“数据质量结论”和“生物学结论”；没有下游分析时不要推断生物学机制。
4. 不使用临床诊断口吻；涉及临床场景时提示需要专业审阅。
5. 用中文输出，简洁、可操作。
只输出一个 JSON 对象，结构为：
{
  "summary": "2-4 句总体判断",
  "key_findings": [{"finding": "...", "evidence": "metric=value", "confidence": "high|medium|low"}],
  "caveats": ["..."],
  "next_steps": ["..."],
  "quality_grade": "pass|warn|fail"
}"""


def _build_payload(
    spec: ToolSpec,
    manifest: dict[str, Any],
    metrics: list[MetricResult],
    rule_outcome: RuleOutcome,
) -> dict[str, Any]:
    return {
        "tool": {
            "id": spec.id,
            "name": spec.name,
            "version": spec.version,
            "summary": spec.summary,
            "interpretation_disclaimer": spec.interpretation.disclaimer,
        },
        "run": {
            "status": manifest.get("status"),
            "backend": manifest.get("backend"),
            "sample": manifest.get("sample"),
            "params": manifest.get("params"),
            "warnings": manifest.get("warnings", []),
        },
        "metrics": [
            {
                "id": metric.id,
                "label": metric.label,
                "value": metric.value,
                "display": metric.display,
                "unit": metric.unit,
                "reference": metric.reference,
                "error": metric.error,
            }
            for metric in metrics
        ],
        "triggered_rules": [rule.as_dict() for rule in rule_outcome.triggered],
        "rule_errors": rule_outcome.errors,
        "result_files": [
            {
                "id": item.get("id"),
                "format": item.get("format"),
                "description": item.get("description"),
                "exists": item.get("exists"),
            }
            for item in manifest.get("outputs", [])
        ],
    }


def interpret_run(
    settings: Settings,
    spec: ToolSpec,
    manifest: dict[str, Any],
    metrics: list[MetricResult],
    rule_outcome: RuleOutcome,
) -> dict[str, Any]:
    client = client_from_settings(settings)
    model = spec.interpretation.llm.model or settings.deepseek_pro_model
    payload = _build_payload(spec, manifest, metrics, rule_outcome)
    extra = spec.interpretation.llm.prompt_extra.strip()
    user_content = (
        (extra + "\n\n" if extra else "")
        + "以下是本次运行的客观数据（JSON）：\n"
        + __import__("json").dumps(payload, ensure_ascii=False, indent=2)
    )
    result = client.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.1,
        max_tokens=spec.interpretation.llm.max_tokens,
        json_mode=True,
        thinking=settings.thinking_interpret,
        reasoning_effort=settings.reasoning_effort,
    )
    try:
        data = parse_json_content(result.content)
    except LLMError:
        data = {
            "summary": result.content.strip(),
            "key_findings": [],
            "caveats": ["模型未按 JSON 格式返回，以上为原始文本。"],
            "next_steps": [],
            "quality_grade": rule_outcome.grade,
        }
    if not isinstance(data, dict):
        raise LLMError("LLM interpretation must be a JSON object")
    findings = data.get("key_findings") or []
    cleaned_findings = []
    for item in findings:
        if isinstance(item, dict):
            cleaned_findings.append(
                {
                    "finding": str(item.get("finding", "")),
                    "evidence": str(item.get("evidence", "")),
                    "confidence": str(item.get("confidence", "medium")),
                }
            )
        elif isinstance(item, str):
            cleaned_findings.append(
                {"finding": item, "evidence": "", "confidence": "medium"}
            )
    return {
        "summary": str(data.get("summary", "")).strip(),
        "key_findings": cleaned_findings,
        "caveats": [str(item) for item in (data.get("caveats") or [])],
        "next_steps": [str(item) for item in (data.get("next_steps") or [])],
        "quality_grade": str(data.get("quality_grade", rule_outcome.grade)),
        "model": result.model,
        "generated_at": iso_now(),
        "usage": result.usage,
    }
