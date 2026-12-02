"""DeepSeek-driven discovery, verification and enrichment pipeline."""

from __future__ import annotations

import json
import math
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..core.config import Settings
from ..core.errors import CatalogError, LLMError, SurveyError
from ..core.models import CatalogTool, Taxonomy
from ..core.util import atomic_write, dump_json, dump_yaml, iso_now, load_yaml, sha256_text
from ..deepseek import ChatResult, DeepSeekClient, client_from_settings, parse_json_content
from ..registry.loader import load_catalog, load_taxonomy
from .prompts import discovery_messages, enrichment_messages, verification_messages

OMICS_ALIASES = {
    "genomic": "genomics",
    "genome": "genomics",
    "dna": "genomics",
    "transcriptomic": "transcriptomics",
    "rna": "transcriptomics",
    "scrna": "single_cell",
    "single-cell": "single_cell",
    "single cell": "single_cell",
    "singlecell": "single_cell",
    "spatial_transcriptomics": "spatial",
    "spatial-transcriptomics": "spatial",
    "epigenetic": "epigenomics",
    "epigenetics": "epigenomics",
    "chromatin": "epigenomics",
    "proteomic": "proteomics",
    "protein": "proteomics",
    "metabolomic": "metabolomics",
    "metabolic": "metabolomics",
    "metagenomic": "metagenomics",
    "metagenome": "metagenomics",
    "microbiome": "microbiomics",
    "microbial": "microbiomics",
    "multi-omics": "multiomics",
    "multiomics": "multiomics",
    "immunology": "immunomics",
    "immune": "immunomics",
    "pharmacogenomic": "pharmacogenomics",
    "pgx": "pharmacogenomics",
    "gwas": "population_genomics",
    "population": "population_genomics",
    "crispr": "crispr_screens",
    "phylogenetic": "phylogenomics",
    "structural": "structural_biology",
    "systems": "systems_biology",
    "clinical": "clinical_genomics",
    "agricultural": "agricultural_genomics",
    "lipid": "lipidomics",
    "imaging": "imaging",
}

STAGE_ALIASES = {
    "qc": "qc_preprocessing",
    "quality_control": "qc_preprocessing",
    "preprocessing": "qc_preprocessing",
    "trimming": "qc_preprocessing",
    "alignment": "alignment_assembly",
    "assembly": "alignment_assembly",
    "quantification": "quantification",
    "quant": "quantification",
    "variant_calling": "variant_calling",
    "variant calling": "variant_calling",
    "annotation": "variant_annotation",
    "variant_annotation": "variant_annotation",
    "differential_expression": "differential_analysis",
    "differential": "differential_analysis",
    "enrichment": "functional_analysis",
    "pathway": "functional_analysis",
    "functional": "functional_analysis",
    "peak_calling": "epigenomic_analysis",
    "methylation": "epigenomic_analysis",
    "clustering": "singlecell_analysis",
    "single-cell": "singlecell_analysis",
    "trajectory": "singlecell_analysis",
    "spatial": "spatial_analysis",
    "microbiome": "microbiome_analysis",
    "proteomics": "proteomics_analysis",
    "metabolomics": "metabolomics_analysis",
    "gwas": "gwas_analysis",
    "cnv": "cnv_sv_analysis",
    "sv": "cnv_sv_analysis",
    "integration": "integration",
    "network": "network_analysis",
    "machine_learning": "ml_modeling",
    "ml": "ml_modeling",
    "statistics": "statistical_testing",
    "visualization": "visualization",
    "reporting": "report",
    "report": "reporting",
    "workflow": "workflow_orchestration",
    "reproducibility": "reproducibility",
    "database": "data_resource",
    "benchmarking": "benchmarking",
    "interpretation": "interpretation",
    "structure": "structure_analysis",
    "phylogeny": "phylogenetic_analysis",
}

ALLOWED_TYPES = {"cli", "library", "web", "workflow", "resource"}
ALLOWED_MATURITY = {"emerging", "established", "legacy", "unknown"}
ALLOWED_MAINTENANCE = {"active", "stable", "dormant", "unknown"}
INSTALL_KEYS = {"bioconda", "conda", "pip", "cargo", "npm", "container", "url"}


@dataclass
class SurveyOptions:
    domains: list[str] | None = None
    limit: int = 20
    verify: bool = True
    enrich: bool = True
    offline: bool = False
    dry_run: bool = False
    concurrency: int = 4
    use_cache: bool = True
    out_dir: Path | None = None
    max_tools: int | None = None


@dataclass
class SurveyResult:
    candidates: list[dict[str, Any]]
    usage: dict[str, Any]
    out_dir: Path
    catalog_path: Path | None = None
    report_path: Path | None = None
    plan: dict[str, Any] | None = None
    warnings: list[str] = field(default_factory=list)


def load_domains(settings: Settings) -> list[dict[str, Any]]:
    raw = load_yaml(settings.survey_domains_file)
    domains = raw.get("domains") or []
    if not domains:
        raise SurveyError(f"no survey domains in {settings.survey_domains_file}")
    return domains


def _select_domains(domains: list[dict[str, Any]], selected: list[str] | None) -> list[dict[str, Any]]:
    if not selected:
        return domains
    by_id = {domain["id"]: domain for domain in domains}
    missing = [item for item in selected if item not in by_id]
    if missing:
        raise SurveyError(f"unknown survey domains: {missing}")
    return [by_id[item] for item in selected]


def _clean_id(value: str, name: str) -> str:
    text = str(value or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if not text:
        text = "tool-" + sha256_text(name)[:8]
    if text[0].isdigit():
        text = "tool-" + text
    return text[:64]


def _clean_url(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip().rstrip(".,;)")
    if not text.startswith(("http://", "https://")):
        return None
    if "example.com" in text or "your-" in text:
        return None
    return text


def _map_ids(
    values: Any,
    allowed: set[str],
    aliases: dict[str, str],
    fallback: list[str],
) -> list[str]:
    if isinstance(values, str):
        values = [values]
    result: list[str] = []
    for value in values or []:
        key = str(value).strip().lower().replace(" ", "_")
        key = aliases.get(key, key)
        if key in allowed and key not in result:
            result.append(key)
    return result or list(fallback)


def normalize_candidate(
    raw: dict[str, Any],
    domain: dict[str, Any],
    taxonomy: Taxonomy,
) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    name = str(raw.get("name") or "").strip()
    if not name:
        return None
    tool_id = _clean_id(raw.get("id") or name, name)
    omics = _map_ids(raw.get("omics"), taxonomy.omics_ids(), OMICS_ALIASES, domain["omics"])
    stages = _map_ids(raw.get("stages"), taxonomy.stage_ids(), STAGE_ALIASES, domain["stages"])
    tool_type = str(raw.get("type") or "cli").strip().lower()
    if tool_type not in ALLOWED_TYPES:
        tool_type = "cli"
    install_raw = raw.get("install") if isinstance(raw.get("install"), dict) else {}
    install = {
        key: str(value).strip()
        for key, value in install_raw.items()
        if key in INSTALL_KEYS and value and str(value).strip()
    }
    input_formats = raw.get("input_formats") or []
    output_formats = raw.get("output_formats") or []
    if isinstance(input_formats, str):
        input_formats = [input_formats]
    if isinstance(output_formats, str):
        output_formats = [output_formats]
    maturity = str(raw.get("maturity") or "established").lower()
    if maturity not in ALLOWED_MATURITY:
        maturity = "unknown"
    maintenance = str(raw.get("maintenance") or "unknown").lower()
    if maintenance not in ALLOWED_MAINTENANCE:
        maintenance = "unknown"
    aliases = raw.get("aliases") or []
    if isinstance(aliases, str):
        aliases = [aliases]
    tags = raw.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return {
        "id": tool_id,
        "name": name,
        "summary": str(raw.get("summary") or raw.get("why") or "").strip(),
        "aliases": [str(item) for item in aliases if str(item).strip()],
        "omics": omics,
        "stages": stages,
        "type": tool_type,
        "language": str(raw.get("language") or "").strip() or None,
        "license": str(raw.get("license") or "").strip() or None,
        "homepage": _clean_url(raw.get("homepage")),
        "repo": _clean_url(raw.get("repo")),
        "install": install,
        "input_formats": [str(item) for item in input_formats],
        "output_formats": [str(item) for item in output_formats],
        "maturity": maturity,
        "maintenance": maintenance,
        "tags": [str(item) for item in tags],
        "source_domains": [domain["id"]],
        "verification": "unverified",
        "verification_reason": "",
        "wrapper_draft": None,
        "enrichment_status": "pending",
        "notes": str(raw.get("why") or "").strip(),
    }


def _merge_candidates(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    name_to_id: dict[str, str] = {}
    for item in candidates:
        name_key = item["name"].strip().lower()
        existing_id = name_to_id.get(name_key)
        target_id = existing_id or item["id"]
        existing = by_id.get(target_id)
        if existing is None:
            by_id[target_id] = item
            name_to_id[name_key] = target_id
            continue
        existing["omics"] = sorted(set(existing["omics"]) | set(item["omics"]))
        existing["stages"] = sorted(set(existing["stages"]) | set(item["stages"]))
        existing["aliases"] = sorted(set(existing["aliases"]) | set(item["aliases"]))
        existing["tags"] = sorted(set(existing["tags"]) | set(item["tags"]))
        existing["source_domains"] = sorted(
            set(existing["source_domains"]) | set(item["source_domains"])
        )
        if len(item.get("summary", "")) > len(existing.get("summary", "")):
            existing["summary"] = item["summary"]
        for key in ("homepage", "repo", "license", "language"):
            if not existing.get(key) and item.get(key):
                existing[key] = item[key]
        for key, value in item.get("install", {}).items():
            existing.setdefault("install", {}).setdefault(key, value)
    return sorted(by_id.values(), key=lambda item: item["name"].lower())


class _Cache:
    def __init__(self, cache_dir: Path, enabled: bool):
        self.cache_dir = cache_dir
        self.enabled = enabled
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def key(self, model: str, messages: list[dict[str, str]], **kwargs: Any) -> str:
        payload = {"model": model, "messages": messages, **kwargs}
        return sha256_text(json.dumps(payload, ensure_ascii=False, sort_keys=True))

    def get(self, key: str) -> ChatResult | None:
        if not self.enabled:
            return None
        path = self.cache_dir / f"{key}.json"
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return ChatResult(
            content=data["content"],
            model=data.get("model", ""),
            usage=data.get("usage", {}),
        )

    def put(self, key: str, result: ChatResult) -> None:
        if not self.enabled:
            return
        atomic_write(
            self.cache_dir / f"{key}.json",
            dump_json({"content": result.content, "model": result.model, "usage": result.usage}),
        )


def _usage_add(total: dict[str, Any], usage: dict[str, Any]) -> None:
    for key, value in (usage or {}).items():
        if isinstance(value, (int, float)):
            total[key] = total.get(key, 0) + value


def _chat(
    client: DeepSeekClient,
    cache: _Cache,
    semaphore: threading.Semaphore,
    *,
    model: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    json_mode: bool = True,
    thinking: bool | None = None,
    reasoning_effort: str | None = None,
) -> ChatResult:
    key = cache.key(
        model,
        messages,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        thinking=thinking,
        reasoning_effort=reasoning_effort,
    )
    cached = cache.get(key)
    if cached is not None:
        return cached
    with semaphore:
        result = client.chat(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
            thinking=thinking,
            reasoning_effort=reasoning_effort,
        )
    cache.put(key, result)
    return result


def _discover(
    settings: Settings,
    taxonomy: Taxonomy,
    domains: list[dict[str, Any]],
    client: DeepSeekClient,
    cache: _Cache,
    options: SurveyOptions,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[str]]:
    usage: dict[str, Any] = {}
    warnings: list[str] = []
    semaphore = threading.Semaphore(max(1, options.concurrency))
    omics_labels = {item.id: item.label for item in taxonomy.omics}
    stage_labels = {item.id: item.label for item in taxonomy.stages}

    def one(domain: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
        messages = discovery_messages(
            domain,
            omics_labels=omics_labels,
            stage_labels=stage_labels,
            limit=options.limit,
        )
        result = _chat(
            client,
            cache,
            semaphore,
            model=settings.model_discover,
            messages=messages,
            temperature=0.2,
            max_tokens=8192,
            thinking=settings.thinking_discover,
            reasoning_effort=settings.reasoning_effort,
        )
        data = parse_json_content(result.content)
        tools = data.get("tools", []) if isinstance(data, dict) else data
        return domain, tools if isinstance(tools, list) else [], result.usage

    with ThreadPoolExecutor(max_workers=max(1, options.concurrency)) as pool:
        results = list(pool.map(one, domains))
    candidates: list[dict[str, Any]] = []
    for domain, tools, item_usage in results:
        _usage_add(usage, item_usage)
        for raw in tools:
            normalized = normalize_candidate(raw, domain, taxonomy)
            if normalized:
                candidates.append(normalized)
        if not tools:
            warnings.append(f"domain {domain['id']}: discovery returned no tools")
    return _merge_candidates(candidates), usage, warnings


def _verify(
    settings: Settings,
    candidates: list[dict[str, Any]],
    client: DeepSeekClient,
    cache: _Cache,
    options: SurveyOptions,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[str]]:
    usage: dict[str, Any] = {}
    warnings: list[str] = []
    semaphore = threading.Semaphore(max(1, options.concurrency))
    by_id = {item["id"]: item for item in candidates}
    accepted: list[str] = []
    batches = [candidates[i : i + 8] for i in range(0, len(candidates), 8)]

    def verify_batch(batch: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        result = _chat(
            client,
            cache,
            semaphore,
            model=settings.model_verify,
            messages=verification_messages(batch),
            temperature=0.0,
            max_tokens=8192,
            thinking=settings.thinking_verify,
            reasoning_effort=settings.reasoning_effort,
        )
        data = parse_json_content(result.content)
        items = data.get("results", []) if isinstance(data, dict) else data
        return (items if isinstance(items, list) else []), result.usage

    with ThreadPoolExecutor(max_workers=max(1, options.concurrency)) as pool:
        verdict_batches = list(pool.map(verify_batch, batches))
    for items, item_usage in verdict_batches:
        _usage_add(usage, item_usage)
        for item in items:
            if not isinstance(item, dict):
                continue
            tool_id = item.get("id")
            target = by_id.get(tool_id)
            if target is None:
                continue
            verdict = str(item.get("verdict", "uncertain")).lower()
            target["verification_reason"] = str(item.get("reason", ""))[:500]
            if verdict == "reject":
                target["verification"] = "reject"
                continue
            target["verification"] = "confirmed" if verdict == "confirmed" else "uncertain"
            corrections = item.get("corrections") or {}
            for key in ("homepage", "repo", "summary", "license", "type"):
                value = corrections.get(key)
                if value:
                    if key in ("homepage", "repo"):
                        value = _clean_url(value)
                    if key == "type" and str(value).lower() not in ALLOWED_TYPES:
                        continue
                    if value:
                        target[key] = value
            accepted.append(tool_id)
    verified = [item for item in candidates if item["verification"] != "reject"]
    rejected = len(candidates) - len(verified)
    if rejected:
        warnings.append(f"verification rejected {rejected} candidate(s)")
    return verified, usage, warnings


def _enrich(
    settings: Settings,
    candidates: list[dict[str, Any]],
    client: DeepSeekClient,
    cache: _Cache,
    options: SurveyOptions,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[str]]:
    usage: dict[str, Any] = {}
    warnings: list[str] = []
    semaphore = threading.Semaphore(max(1, options.concurrency))
    selected = [
        item for item in candidates if item.get("verification") in ("confirmed", "uncertain", "curated")
    ]
    by_id = {item["id"]: item for item in selected}
    batches = [selected[i : i + 3] for i in range(0, len(selected), 3)]

    def enrich_batch(batch: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        result = _chat(
            client,
            cache,
            semaphore,
            model=settings.model_enrich,
            messages=enrichment_messages(batch),
            temperature=0.1,
            max_tokens=8192,
            thinking=settings.thinking_enrich,
            reasoning_effort=settings.reasoning_effort,
        )
        data = parse_json_content(result.content)
        items = data.get("tools", []) if isinstance(data, dict) else data
        return (items if isinstance(items, list) else []), result.usage

    with ThreadPoolExecutor(max_workers=max(1, options.concurrency)) as pool:
        enriched_batches = list(pool.map(enrich_batch, batches))
    for items, item_usage in enriched_batches:
        _usage_add(usage, item_usage)
        for item in items:
            if not isinstance(item, dict):
                continue
            target = by_id.get(item.get("id"))
            if target is not None:
                target["wrapper_draft"] = item
                target["enrichment_status"] = "drafted"
    for item in selected:
        if item.get("enrichment_status") != "drafted":
            item["enrichment_status"] = "failed"
            warnings.append(f"enrichment failed for {item['id']}")
    return candidates, usage, warnings


def _offline_candidates(
    settings: Settings,
    domains: list[dict[str, Any]],
    taxonomy: Taxonomy,
    limit: int,
) -> list[dict[str, Any]]:
    catalog = load_catalog(settings, taxonomy)
    merged: dict[str, dict[str, Any]] = {}
    for domain in domains:
        seed = set(domain.get("seed_tools") or [])
        matches = [
            tool
            for tool in catalog.tools.values()
            if tool.id in seed
            or (set(tool.omics) & set(domain["omics"]) and set(tool.stages) & set(domain["stages"]))
        ]
        for tool in matches[:limit]:
            item = merged.get(tool.id)
            if item is None:
                item = {
                    "id": tool.id,
                    "name": tool.name,
                    "summary": tool.summary,
                    "aliases": list(tool.aliases),
                    "omics": list(tool.omics),
                    "stages": list(tool.stages),
                    "type": tool.tool_type,
                    "language": tool.language,
                    "license": tool.license,
                    "homepage": tool.homepage,
                    "repo": tool.repo,
                    "install": tool.install.model_dump(exclude_none=True),
                    "input_formats": list(tool.io_formats.input_formats),
                    "output_formats": list(tool.io_formats.output_formats),
                    "maturity": tool.maturity,
                    "maintenance": tool.maintenance,
                    "tags": list(tool.tags),
                    "source_domains": [],
                    "verification": "curated",
                    "verification_reason": "offline baseline from curated catalog",
                    "wrapper_draft": None,
                    "enrichment_status": "not_run",
                    "notes": "",
                }
                merged[tool.id] = item
            if domain["id"] not in item["source_domains"]:
                item["source_domains"].append(domain["id"])
    return sorted(merged.values(), key=lambda item: item["name"].lower())


def _catalog_dict(candidate: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": candidate["id"],
        "name": candidate["name"],
        "summary": candidate.get("summary", ""),
        "aliases": candidate.get("aliases", []),
        "omics": candidate["omics"],
        "stages": candidate["stages"],
        "type": candidate.get("type", "cli"),
        "lang": candidate.get("language"),
        "license": candidate.get("license"),
        "home": candidate.get("homepage"),
        "repo": candidate.get("repo"),
        "install": candidate.get("install", {}),
        "io": {
            "in": candidate.get("input_formats", []),
            "out": candidate.get("output_formats", []),
        },
        "maturity": candidate.get("maturity", "established"),
        "maintenance": candidate.get("maintenance", "unknown"),
        "tags": candidate.get("tags", []),
        "wrapper": "catalog_only",
        "review_status": (
            "curated" if candidate.get("verification") == "curated" else "llm_draft"
        ),
    }


def _write_outputs(
    settings: Settings,
    options: SurveyOptions,
    domains: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    usage: dict[str, Any],
    warnings: list[str],
    mode: str,
) -> SurveyResult:
    out_dir = (options.out_dir or Path.cwd() / "survey" / "out").expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)
    valid_candidates: list[dict[str, Any]] = []
    invalid: list[dict[str, Any]] = []
    for candidate in candidates:
        try:
            CatalogTool.model_validate(_catalog_dict(candidate))
            valid_candidates.append(candidate)
        except Exception as exc:
            invalid.append({"id": candidate.get("id"), "error": str(exc)})

    candidates_path = out_dir / "candidates.json"
    atomic_write(
        candidates_path,
        dump_json(
            {
                "schema_version": "1.0",
                "generated_at": iso_now(),
                "mode": mode,
                "domains": [domain["id"] for domain in domains],
                "count": len(valid_candidates),
                "usage": usage,
                "warnings": warnings,
                "invalid": invalid,
                "candidates": valid_candidates,
            }
        ),
    )
    catalog_path = out_dir / "catalog_draft.yaml"
    atomic_write(
        catalog_path,
        dump_yaml(
            {
                "schema_version": "1.0",
                "domain": "llm_survey",
                "tools": [_catalog_dict(item) for item in valid_candidates],
            }
        ),
    )
    usage_path = out_dir / "usage.json"
    atomic_write(usage_path, dump_json(usage))

    verified = sum(1 for item in valid_candidates if item.get("verification") == "confirmed")
    uncertain = sum(1 for item in valid_candidates if item.get("verification") == "uncertain")
    curated = sum(1 for item in valid_candidates if item.get("verification") == "curated")
    enriched = sum(1 for item in valid_candidates if item.get("enrichment_status") == "drafted")
    lines = [
        "# DeepSeek 工具调研报告",
        "",
        f"- 生成时间：{iso_now()}",
        f"- 模式：`{mode}`",
        f"- 领域：{len(domains)}",
        f"- 有效候选：{len(valid_candidates)}",
        f"- 已核验：{verified}，待复核：{uncertain}，人工目录基线：{curated}",
        f"- 已生成封装草案：{enriched}",
        f"- 无效条目：{len(invalid)}",
        f"- Token 用量：`{json.dumps(usage, ensure_ascii=False)}`",
        "",
        "## 领域覆盖",
        "",
        "| 领域 | omics | stages | 候选数 |",
        "|---|---|---|---|",
    ]
    for domain in domains:
        count = sum(1 for item in valid_candidates if domain["id"] in item.get("source_domains", []))
        lines.append(
            f"| {domain['label']} | {', '.join(domain['omics'])} | "
            f"{', '.join(domain['stages'])} | {count} |"
        )
    lines.extend(["", "## 候选工具", "", "| 工具 | 类型 | omics | 核验 | 封装草案 |", "|---|---|---|---|---|"])
    for item in sorted(valid_candidates, key=lambda x: x["name"].lower()):
        lines.append(
            f"| {item['name']} (`{item['id']}`) | {item.get('type')} | "
            f"{', '.join(item['omics'])} | {item.get('verification')} | "
            f"{item.get('enrichment_status')} |"
        )
    if warnings:
        lines.extend(["", "## 警告", ""] + [f"- {warning}" for warning in warnings])
    if invalid:
        lines.extend(["", "## 未通过目录校验的条目", ""])
        for item in invalid:
            lines.append(f"- `{item['id']}`: {item['error'][:300]}")
    lines.extend(
        [
            "",
            "## 下一步",
            "",
            "1. 人工抽查 `candidates.json` 中的主页、安装方式与用途。",
            "2. 运行 `biotools survey promote --ids <id,...>` 将确认条目合并到正式目录。",
            "3. 对需要运行的条目补齐 `registry/specs/<id>.yaml`，再执行 `biotools spec validate --all`。",
        ]
    )
    report_path = out_dir / "report.md"
    atomic_write(report_path, "\n".join(lines) + "\n")
    all_warnings = list(warnings)
    if invalid:
        all_warnings.append(f"{len(invalid)} candidate(s) failed catalog validation")
    return SurveyResult(
        candidates=valid_candidates,
        usage=usage,
        out_dir=out_dir,
        catalog_path=catalog_path,
        report_path=report_path,
        warnings=all_warnings,
    )


def plan_survey(settings: Settings, options: SurveyOptions) -> dict[str, Any]:
    domains = _select_domains(load_domains(settings), options.domains)
    discovery_calls = len(domains)
    expected = len(domains) * options.limit
    verify_calls = math.ceil(expected / 8) if options.verify else 0
    enrich_calls = math.ceil(expected / 3) if options.enrich else 0
    return {
        "domains": [domain["id"] for domain in domains],
        "expected_candidates": expected,
        "calls": {
            "discover": discovery_calls,
            "verify": verify_calls,
            "enrich": enrich_calls,
            "total": discovery_calls + verify_calls + enrich_calls,
        },
        "models": {
            "discover": settings.model_discover,
            "verify": settings.model_verify,
            "enrich": settings.model_enrich,
        },
        "rough_token_estimate": {
            "input": discovery_calls * 3000 + verify_calls * 4000 + enrich_calls * 3000,
            "output": discovery_calls * 4000 + verify_calls * 2000 + enrich_calls * 2500,
        },
        "note": "实际调用数与 token 用量取决于模型返回数量；已启用结果缓存。",
    }


def run_survey(
    settings: Settings,
    options: SurveyOptions,
    *,
    client: DeepSeekClient | None = None,
) -> SurveyResult:
    taxonomy = load_taxonomy(settings)
    domains = _select_domains(load_domains(settings), options.domains)
    if options.dry_run:
        out_dir = (options.out_dir or Path.cwd() / "survey" / "out").expanduser()
        out_dir.mkdir(parents=True, exist_ok=True)
        plan = plan_survey(settings, options)
        atomic_write(out_dir / "plan.json", dump_json(plan))
        return SurveyResult([], {}, out_dir, plan=plan)

    if options.offline:
        candidates = _offline_candidates(settings, domains, taxonomy, options.limit)
        return _write_outputs(settings, options, domains, candidates, {}, [], "offline")

    client = client or client_from_settings(settings)
    cache = _Cache(settings.cache_dir / "survey", options.use_cache)
    candidates, usage, warnings = _discover(
        settings, taxonomy, domains, client, cache, options
    )
    if options.max_tools:
        candidates = candidates[: options.max_tools]
    if options.verify and candidates:
        candidates, verify_usage, verify_warnings = _verify(
            settings, candidates, client, cache, options
        )
        _usage_add(usage, verify_usage)
        warnings.extend(verify_warnings)
    if options.enrich and candidates:
        candidates, enrich_usage, enrich_warnings = _enrich(
            settings, candidates, client, cache, options
        )
        _usage_add(usage, enrich_usage)
        warnings.extend(enrich_warnings)
    return _write_outputs(settings, options, domains, candidates, usage, warnings, "deepseek")


def promote_candidates(
    settings: Settings,
    *,
    draft_path: Path,
    ids: list[str] | None = None,
    target_name: str = "llm_survey.yaml",
) -> Path:
    raw = load_yaml(draft_path)
    tools = raw.get("tools") or []
    selected = []
    for item in tools:
        if ids and item.get("id") not in ids:
            continue
        tool = CatalogTool.model_validate(item)
        selected.append(tool)
    if not selected:
        raise CatalogError("no candidates selected for promotion")
    target = settings.catalog_dir / target_name
    existing: list[CatalogTool] = []
    if target.is_file():
        for item in load_yaml(target).get("tools") or []:
            existing.append(CatalogTool.model_validate(item))
    by_id = {tool.id: tool for tool in existing}
    added = 0
    for tool in selected:
        if tool.id in by_id:
            continue
        by_id[tool.id] = tool
        added += 1
    payload = {
        "schema_version": "1.0",
        "domain": "llm_survey",
        "tools": [tool.model_dump(by_alias=True, exclude_none=True) for tool in by_id.values()],
    }
    atomic_write(target, dump_yaml(payload))
    return target
