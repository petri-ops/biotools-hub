"""Prompts for the DeepSeek-driven tool survey."""

from __future__ import annotations

import json
from typing import Any

DISCOVERY_SYSTEM = """你是生物信息学工具调研专家，熟悉各组学领域的经典工具、活跃项目与最佳实践。
你的任务是列出真实存在、可被独立验证的工具。要求：
1. 只列真实工具，不虚构名称、主页或安装方式；不确定的字段省略。
2. 优先近 5 年仍在维护、被广泛引用或进入 nf-core/Bioconda 等生态的工具。
3. 覆盖该领域的核心环节，避免只列明星工具。
4. 工具 id 使用小写字母、数字和连字符，例如 "fastp"、"deseq2"。
5. 只输出 JSON，不要 Markdown 代码块或解释。"""

VERIFY_SYSTEM = """你是生物信息学工具事实核查员。给定候选工具列表，请逐条判断：
- confirmed：工具真实存在，主页/仓库与用途匹配；
- uncertain：名称或用途合理，但主页/安装方式无法确认；
- reject：明显不存在、名称错误或与描述不符。
只输出 JSON。不要编造 URL。"""

ENRICH_SYSTEM = """你是生物信息学流程封装工程师。给定已确认的工具，请起草统一封装所需的客观信息：
- 命令行模板（只使用该工具真实存在的常用参数，不确定的参数不要写）；
- 输入/输出槽位与格式；
- 3-8 个最关键的质量/结果指标，以及从哪个输出文件提取；
- 2-6 条基于阈值的解读规则（阈值要保守，并注明是经验阈值）。
不确定的内容留空或写 "unknown"，不要编造。只输出 JSON。"""


def discovery_messages(
    domain: dict[str, Any],
    *,
    omics_labels: dict[str, str],
    stage_labels: dict[str, str],
    limit: int,
) -> list[dict[str, str]]:
    omics = ", ".join(f"{key}({omics_labels.get(key, key)})" for key in domain["omics"])
    stages = ", ".join(f"{key}({stage_labels.get(key, key)})" for key in domain["stages"])
    seeds = ", ".join(domain.get("seed_tools") or [])
    payload = {
        "domain": domain["label"],
        "domain_id": domain["id"],
        "omics": omics,
        "stages": stages,
        "focus": domain.get("focus", ""),
        "known_tools_to_avoid_duplicating": seeds,
        "count": limit,
        "output_schema": {
            "tools": [
                {
                    "id": "string",
                    "name": "string",
                    "aliases": ["string"],
                    "summary": "一句话中文描述",
                    "omics": ["taxonomy omics id"],
                    "stages": ["taxonomy stage id"],
                    "type": "cli|library|web|workflow|resource",
                    "language": "string",
                    "license": "string",
                    "homepage": "https://...",
                    "repo": "https://...",
                    "install": {
                        "bioconda": "package",
                        "pip": "package",
                        "conda": "package",
                        "container": "image",
                        "url": "https://...",
                    },
                    "input_formats": ["fastq"],
                    "output_formats": ["bam"],
                    "maturity": "emerging|established|legacy|unknown",
                    "maintenance": "active|stable|dormant|unknown",
                    "why": "为什么值得纳入",
                    "tags": ["string"],
                }
            ]
        },
    }
    return [
        {"role": "system", "content": DISCOVERY_SYSTEM},
        {
            "role": "user",
            "content": (
                f"请调研领域「{domain['label']}」，列出 {limit} 个工具。"
                f"如果 seed 工具已经覆盖某环节，请补充同环节的替代或互补工具。\n\n"
                + json.dumps(payload, ensure_ascii=False, indent=2)
            ),
        },
    ]


def verification_messages(candidates: list[dict[str, Any]]) -> list[dict[str, str]]:
    compact = [
        {
            "id": item["id"],
            "name": item["name"],
            "summary": item.get("summary", ""),
            "homepage": item.get("homepage"),
            "repo": item.get("repo"),
            "install": item.get("install", {}),
        }
        for item in candidates
    ]
    return [
        {"role": "system", "content": VERIFY_SYSTEM},
        {
            "role": "user",
            "content": (
                "请核验以下候选工具，逐条给出 verdict、reason 和 corrections。"
                "corrections 只允许修正 homepage/repo/summary/type/license，"
                "不要新增工具。\n\n"
                + json.dumps({"tools": compact}, ensure_ascii=False, indent=2)
                + '\n\n输出格式：{"results":[{"id":"...","verdict":"confirmed|uncertain|reject",'
                '"reason":"...","corrections":{"homepage":"..."}}]}'
            ),
        },
    ]


def enrichment_messages(candidates: list[dict[str, Any]]) -> list[dict[str, str]]:
    compact = [
        {
            "id": item["id"],
            "name": item["name"],
            "summary": item.get("summary", ""),
            "homepage": item.get("homepage"),
            "type": item.get("type"),
        }
        for item in candidates
    ]
    return [
        {"role": "system", "content": ENRICH_SYSTEM},
        {
            "role": "user",
            "content": (
                "为以下工具起草封装草案。输出 JSON："
                '{"tools":[{"id":"...","command_template":"tool ... {inputs.x} ...",'
                '"inputs":[{"name":"x","type":"file","format":"fastq","required":true}],'
                '"outputs":[{"name":"y","path":"{sample}.bam"}],'
                '"key_metrics":[{"id":"mapping_rate","label":"比对率","source_hint":"..."}],'
                '"interpretation_rules":[{"when":"mapping_rate < 90","level":"warning",'
                '"message":"比对率偏低"}],"notes":"..."}]}\n\n'
                + json.dumps({"tools": compact}, ensure_ascii=False, indent=2)
            ),
        },
    ]
