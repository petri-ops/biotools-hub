"""Analyze catalog-only tools: exact biocontainers match + catalog metadata.

Writes scripts/backlog_analysis.json for batch planning. Read-only; does not
modify registry.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from biotools.core.config import load_settings
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy

session = requests.Session()
settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)


def best_tag(tool: str) -> tuple[str | None, str | None]:
    """Return (tag, version) for the newest stable-looking biocontainers tag."""
    try:
        response = session.get(
            f"https://quay.io/api/v1/repository/biocontainers/{tool}/tag/",
            params={"limit": 200, "onlyActiveTags": "true"},
            timeout=12,
        )
        if response.status_code != 200:
            return None, None
        tags = [item["name"] for item in response.json().get("tags", [])]
        if not tags:
            return None, None
        stable = [tag for tag in tags if not re.search(r"(dev|alpha|beta|rc)", tag, re.I)]
        chosen = (stable or tags)[0]
        version = chosen.split("--")[0]
        return chosen, version
    except requests.RequestException:
        return None, None


rows = []
for tool in sorted(catalog.tools.values(), key=lambda item: item.id):
    if tool.id in specs:
        continue
    tag, version = best_tag(tool.id)
    rows.append(
        {
            "id": tool.id,
            "name": tool.name,
            "version": version,
            "container": f"quay.io/biocontainers/{tool.id}:{tag}" if tag else None,
            "omics": tool.omics,
            "stages": tool.stages,
            "home": tool.homepage,
            "install": str(tool.install),
        }
    )

output = ROOT / "scripts" / "backlog_analysis.json"
output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
with_container = sum(1 for row in rows if row["container"])
print(f"catalog-only: {len(rows)}, exact biocontainers: {with_container}, no-image: {len(rows) - with_container}")
print(f"wrote {output}")
