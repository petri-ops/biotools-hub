"""Annotate tool specs with exact-version biocontainers images.

Only tags that exactly match the spec version (optionally with a ``--build``
suffix) are applied. Tools without an exact match are left untouched and
reported so a human can decide later. Existing spec formatting and comments
are preserved: this script inserts two lines into the ``execution`` block and
never rewrites the whole YAML document.

Usage:
    python scripts/sync_biocontainers.py            # report only
    python scripts/sync_biocontainers.py --write    # apply changes
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "biotools" / "data" / "registry" / "specs"
API = "https://quay.io/api/v1/repository/biocontainers/{tool}/tag/"


def exact_tag(tags: list[str], version: str) -> str | None:
    pattern = re.compile(r"^" + re.escape(version) + r"(--.*)?$")
    for tag in tags:
        if pattern.match(tag):
            return tag
    return None


def fetch_tags(session: requests.Session, tool: str) -> list[str] | None:
    try:
        response = session.get(
            API.format(tool=tool),
            params={"limit": 200, "onlyActiveTags": "true"},
            timeout=20,
        )
        if response.status_code != 200:
            return None
        return [item["name"] for item in response.json().get("tags", [])]
    except requests.RequestException:
        return None


def insert_container(text: str, image: str) -> str:
    """Insert container lines into the execution block, preserving formatting."""
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.rstrip() != "execution:":
            continue
        indent = "  "
        insertion = [
            f"{indent}container: {image}\n",
            f"{indent}container_runtime: docker\n",
        ]
        return "".join(lines[: index + 1] + insertion + lines[index + 1 :])
    raise ValueError("no execution block found")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write spec files")
    args = parser.parse_args()

    session = requests.Session()
    applied: list[tuple[str, str]] = []
    skipped: list[tuple[str, str, str]] = []
    for path in sorted(SPECS.glob("*.yaml")):
        tool = path.stem
        if tool == "demo_qc":
            continue
        text = path.read_text(encoding="utf-8")
        raw = yaml.safe_load(text)
        version = str(raw.get("version", "")).strip()
        if raw.get("execution", {}).get("container"):
            continue
        tags = fetch_tags(session, tool)
        if tags is None:
            skipped.append((tool, version, "repository unavailable"))
            continue
        tag = exact_tag(tags, version)
        if not tag:
            skipped.append((tool, version, "no exact tag"))
            continue
        image = f"quay.io/biocontainers/{tool}:{tag}"
        if args.write:
            path.write_text(insert_container(text, image), encoding="utf-8")
        applied.append((tool, image))

    print(f"applied {len(applied)}")
    for tool, image in applied:
        print(f"  {tool:18s} {image}")
    print(f"skipped {len(skipped)}")
    for tool, version, reason in skipped:
        print(f"  {tool:18s} {version:10s} {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
