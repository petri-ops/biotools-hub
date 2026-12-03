"""Group catalog-only tools by stage for batch planning."""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from biotools.core.config import load_settings
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy

settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)
stage_labels = {item.id: item.label for item in taxonomy.stages}
omics_labels = {item.id: item.label for item in taxonomy.omics}

missing = [tool for tool in catalog.tools.values() if tool.id not in specs]
print(f"catalog-only: {len(missing)}")
by_stage: dict[str, list[str]] = defaultdict(list)
for tool in missing:
    for stage in tool.stages or ["unknown"]:
        by_stage[stage].append(tool.id)
for stage, ids in sorted(by_stage.items(), key=lambda item: -len(item[1])):
    print(f"\n## {stage_labels.get(stage, stage)} ({stage}) — {len(ids)}")
    print(", ".join(sorted(ids)[:60]))
