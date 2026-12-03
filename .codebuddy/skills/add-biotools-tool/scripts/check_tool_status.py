#!/usr/bin/env python3
"""Print tool coverage status for a biotools-hub repo.

Usage: python .codebuddy/skills/add-biotools-tool/scripts/check_tool_status.py [tool-id]
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from biotools.core.config import load_settings
from biotools.datasets.manager import load_practices
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy

settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)
practices = load_practices(settings)
reports_dir = ROOT / "biotools" / "data" / "reports"

tool_id = sys.argv[1] if len(sys.argv) > 1 else None
ids = [tool_id] if tool_id else sorted(catalog.tools)

for current in ids:
    spec = specs.get(current)
    practice = practices.get(current)
    report = (reports_dir / current / "manifest.json").is_file()
    status = []
    status.append("catalog")
    status.append("spec" if spec else "no-spec")
    status.append("practice" if practice else "external-data-or-catalog-only")
    status.append("report" if report else "no-report")
    if spec and spec.execution.container:
        status.append(spec.execution.container)
    print(f"{current:18s} {' | '.join(status)}")

if not tool_id:
    print(
        f"\nsummary: {len(catalog.tools)} catalog, {len(specs)} specs, "
        f"{len(practices)} practices, "
        f"{len(list(reports_dir.glob('*/manifest.json')))} published reports"
    )
