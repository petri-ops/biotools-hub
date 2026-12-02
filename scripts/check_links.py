#!/usr/bin/env python3
"""Check catalog homepage/repo URLs and write a review report.

Usage: python scripts/check_links.py [--out docs/link_check.tsv] [--workers 16]
"""

from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests

from biotools.core.config import load_settings
from biotools.registry.loader import load_catalog, load_taxonomy


def check(url: str) -> tuple[int | None, str, str]:
    headers = {"User-Agent": "biotools-hub-link-check/0.1"}
    try:
        response = requests.head(url, headers=headers, timeout=10, allow_redirects=True)
        if response.status_code in (403, 405, 400):
            response = requests.get(
                url, headers=headers, timeout=10, allow_redirects=True, stream=True
            )
        return response.status_code, response.url, ""
    except Exception as exc:  # noqa: BLE001
        return None, "", f"{type(exc).__name__}: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="docs/link_check.tsv")
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    settings = load_settings()
    catalog = load_catalog(settings, load_taxonomy(settings))
    entries = []
    for tool in catalog.tools.values():
        for field in ("homepage", "repo"):
            url = getattr(tool, field)
            if url:
                entries.append((tool.id, field, url))
    unique = {url for _, _, url in entries}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = dict(zip(sorted(unique), pool.map(check, sorted(unique))))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    broken = 0
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["tool", "field", "url", "status", "final_url", "error"])
        for tool_id, field, url in entries:
            status, final, error = results[url]
            if status is None or status >= 400:
                broken += 1
            writer.writerow([tool_id, field, url, status or "", final, error])
    print(f"checked {len(entries)} URLs ({len(unique)} unique)")
    print(f"non-2xx/3xx: {broken}")
    print(f"report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
