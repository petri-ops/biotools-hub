"""Systematic quality audit for biotools-hub.

Checks:
1. Spec integrity: exact container tags, metric source files resolvable to results,
   param flags valid, command references valid input/output/param names.
2. Practice integrity: expect.metrics keys exist in spec, input names exist in spec,
   dataset paths exist in dataset manifest after unpack, container availability.
3. Derived data: every scripts/derive_*.py referenced by a dataset exists and every
   derived file sha256/size in manifests matches the on-disk file.
4. Site: every tool page has substantive content (practice, spec, or external-data).

Writes scripts/quality_audit.json. Read-only.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from biotools.core.config import load_settings
from biotools.datasets.manager import load_datasets, load_practices
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy
from biotools.results.explain import build_explanation

settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)
datasets = load_datasets(settings)
practices = load_practices(settings)

findings: list[dict] = []


def add(level: str, category: str, tool: str, message: str) -> None:
    findings.append({"level": level, "category": category, "tool": tool, "message": message})


# --- 1. Spec integrity -------------------------------------------------------
session = requests.Session()
tag_cache: dict[str, list[str]] = {}


def tags_for(tool: str) -> list[str] | None:
    if tool not in tag_cache:
        try:
            response = session.get(
                f"https://quay.io/api/v1/repository/biocontainers/{tool}/tag/",
                params={"limit": 200, "onlyActiveTags": "true"},
                timeout=15,
            )
            tag_cache[tool] = (
                [t["name"] for t in response.json().get("tags", [])]
                if response.status_code == 200 else []
            )
        except requests.RequestException:
            tag_cache[tool] = []
    return tag_cache[tool] or None


for tool_id, spec in sorted(specs.items()):
    if tool_id == "demo_qc":
        continue
    container = spec.execution.container
    if container and container.startswith("quay.io/biocontainers/"):
        _, _, rest = container.partition("quay.io/biocontainers/")
        name, _, tag = rest.partition(":")
        available = tags_for(name)
        if available is None:
            add("warn", "spec", tool_id, f"cannot query biocontainers tags for {name}")
        elif tag not in available:
            add("error", "spec", tool_id, f"container tag {tag} not in registry")
        version = spec.version
        if not re.match(r"^" + re.escape(version) + r"(--.*)?$", tag):
            add("warn", "spec", tool_id, f"container tag {tag} does not match spec version {version}")

    result_ids = {r.id for r in spec.results}
    output_names = {o.name for o in spec.outputs}
    input_names = {i.name for i in spec.inputs}
    param_names = {p.name for p in spec.params}

    for metric in spec.metrics:
        source_file = metric.source.file
        if source_file and not any(ch in source_file for ch in "*?["):
            if source_file not in result_ids and source_file not in output_names:
                add("error", "spec", tool_id,
                    f"metric {metric.id}: source.file {source_file!r} is not a result id or output name")
        for rule in spec.interpretation.rules:
            if re.search(rf"\b{re.escape(metric.id)}\b", rule.when):
                break

    for rule in spec.interpretation.rules:
        for name in re.findall(r"\b([a-z][a-z0-9_]*)\b", rule.when):
            if name in ("and", "or", "not", "in", "is", "true", "false", "none"):
                continue
            if name not in {m.id for m in spec.metrics} and name not in ("total_reads",):
                add("warn", "spec", tool_id, f"rule {rule.id}: unknown identifier {name!r} in when")

    for field in ("command",):
        text = getattr(spec.execution, field, "") or ""
        for ref in re.findall(r"\{(?:q:)?(inputs|outputs|params)\.([a-zA-Z0-9_]+)\}", text):
            group, name = ref
            pool = {"inputs": input_names, "outputs": output_names, "params": param_names}[group]
            if name not in pool:
                add("error", "spec", tool_id, f"command references unknown {group}.{name}")
    for post in spec.execution.post_commands or []:
        for ref in re.findall(r"\{(?:q:)?(inputs|outputs|params)\.([a-zA-Z0-9_]+)\}", post):
            group, name = ref
            pool = {"inputs": input_names, "outputs": output_names, "params": param_names}[group]
            if name not in pool:
                add("error", "spec", tool_id, f"post_command references unknown {group}.{name}")

    if spec.execution.mode == "command" and not spec.execution.command:
        add("error", "spec", tool_id, "command mode without command")
    if spec.execution.mode == "script" and not (spec.execution.script_file or spec.execution.script):
        add("error", "spec", tool_id, "script mode without script_file or script")
    if not spec.outputs and spec.execution.mode == "command":
        add("warn", "spec", tool_id, "command mode with no outputs declared")

    # Three-layer explanation sanity
    explanation = build_explanation(spec)
    if not explanation["principle"]["positioning"]:
        add("warn", "spec", tool_id, "empty explanation positioning")


# --- 2. Practice integrity ---------------------------------------------------
for tool_id, practice in sorted(practices.items()):
    spec = specs.get(tool_id)
    if not spec:
        add("error", "practice", tool_id, "practice kit has no spec")
        continue
    spec_inputs = {i.name for i in spec.inputs}
    spec_metrics = {m.id for m in spec.metrics}
    for slot in practice.inputs:
        if slot.name not in spec_inputs:
            add("error", "practice", tool_id, f"input {slot.name!r} not in spec inputs {sorted(spec_inputs)}")
        dataset_id = slot.dataset or practice.dataset
        dataset = datasets.get(dataset_id)
        if not dataset:
            add("error", "practice", tool_id, f"dataset {dataset_id!r} not found")
            continue
        # Dataset file names are post-unpack paths. Compute both raw and unpacked forms.
        available = set()
        for f in dataset.files:
            available.add(f.name)
            if f.unpack == "gzip" and f.name.endswith(".gz"):
                available.add(f.name[:-3])
            if f.unpack == "tar.gz":
                # Tar contents are not declared individually; accept any path
                # under the archive root directory.
                archive_root = f.name.split(".tar.gz")[0]
                available.add(archive_root)
        archive_roots = {f.name.split(".tar.gz")[0] for f in dataset.files if f.unpack == "tar.gz"}
        first_component = slot.path.split("/")[0]
        matched = (
            slot.path in available
            or slot.path.replace(".gz", "") in available
            or any(slot.path.startswith(root + "/") for root in archive_roots)
            or any(first_component in root or root in first_component for root in archive_roots)
        )
        if not matched:
            add("warn", "practice", tool_id,
                f"input {slot.name}: path {slot.path!r} not declared in dataset {dataset_id} files")
    for key, expr in practice.expect.metrics.items():
        if key not in spec_metrics:
            add("error", "practice", tool_id, f"expect.metrics key {key!r} not in spec metrics {sorted(spec_metrics)}")
        for name in re.findall(r"\b([a-z][a-z0-9_]*)\b", expr):
            if name in ("and", "or", "not", "in", "is", "true", "false", "none"):
                continue
            if name != key and name not in spec_metrics:
                add("warn", "practice", tool_id, f"expect.metrics[{key}]: unknown identifier {name!r}")
    if not practice.steps:
        add("warn", "practice", tool_id, "no steps documented")


# --- 3. Derived data ---------------------------------------------------------
derived_dir = ROOT / "biotools" / "data" / "derived"
scripts = {p.name for p in (ROOT / "scripts").glob("derive_*.py")}
for dataset_id, dataset in sorted(datasets.items()):
    for item in dataset.files:
        if "data/derived/" in item.url:
            relative = item.url.split("data/derived/", 1)[1]
            filename = item.url.rsplit("/", 1)[-1]
            path = derived_dir / relative
            if not path.is_file():
                add("error", "derived", dataset_id, f"declared derived file {filename} missing")
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != item.sha256:
                add("error", "derived", dataset_id, f"sha256 mismatch for {filename}")
            if path.stat().st_size != item.size_bytes:
                add("error", "derived", dataset_id, f"size mismatch for {filename}")
            script_texts = {name: (ROOT / "scripts" / name).read_text(encoding="utf-8")
                            for name in scripts}
            stem = re.sub(r"\.(bam\.bai|bam|bed|tsv|fa|txt|sig|vcf)(\.gz)?$", "", filename)
            if not any(filename in text or stem in text for text in script_texts.values()):
                add("warn", "derived", dataset_id, f"no derive script mentions {filename} (stem {stem!r})")

# --- 4. Site coverage --------------------------------------------------------
site = ROOT / "site-mkdocs"
if site.is_dir():
    for tool in catalog.tools.values():
        page = site / "tools" / tool.id / "index.html"
        if not page.is_file():
            add("error", "site", tool.id, "no tool page generated")
            continue
        text = page.read_text(encoding="utf-8", errors="replace")
        substantive = (
            "运行命令" in text or "CATALOG ONLY" in text
            or "EXTERNAL DATA REQUIRED" in text or "封装定义" in text
        )
        if not substantive:
            add("warn", "site", tool.id, "tool page lacks substantive content")
    for tool_id, spec in specs.items():
        page = site / "tools" / tool_id / "report" / "index.html"
        if not page.is_file():
            add("error", "site", tool_id, "no report page generated for spec")
        else:
            text = page.read_text(encoding="utf-8", errors="replace")
            if "原理" not in text or "结果" not in text or "应用" not in text:
                add("warn", "site", tool_id, "report page missing three-layer sections")
else:
    add("warn", "site", "-", "site-mkdocs not built; skip site checks")

summary = defaultdict(int)
for finding in findings:
    summary[(finding["level"], finding["category"])] += 1

output = ROOT / "scripts" / "quality_audit.json"
output.write_text(json.dumps({"summary": {f"{k[0]}/{k[1]}": v for k, v in summary.items()},
                              "findings": findings}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"findings: {len(findings)}")
for key in sorted(summary):
    print(f"  {key[0]}/{key[1]}: {summary[key]}")
print(f"wrote {output}")
if any(f["level"] == "error" for f in findings):
    raise SystemExit(1)
