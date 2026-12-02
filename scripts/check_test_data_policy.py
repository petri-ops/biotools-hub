#!/usr/bin/env python3
"""Enforce the real-public-data-only policy for tool tests.

Rules:
- every tools/<id>/tests/real_data.yaml must declare real datasets;
- each dataset needs https URL, sha256, size, license, provenance;
- synthetic/random/generated/dummy data is rejected;
- raw sequencing/binary data must not be committed under tools/.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from biotools.core.config import load_settings  # noqa: E402
from biotools.datasets.manager import load_datasets, load_practices  # noqa: E402
TOOLS = ROOT / "tools"
RAW_SUFFIXES = {
    ".fastq",
    ".fq",
    ".fasta",
    ".fa",
    ".fna",
    ".bam",
    ".cram",
    ".sam",
    ".vcf",
    ".bcf",
    ".bed",
    ".bigwig",
    ".bw",
    ".mzml",
    ".mzxml",
    ".raw",
    ".h5ad",
    ".h5",
    ".rds",
    ".mtx",
    ".gz",
    ".bz2",
    ".xz",
    ".zip",
    ".tar",
}
BAD_WORDS = ("synthetic", "random", "generated", "dummy", "fake", "manufactured")
SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")


def _error(errors: list[str], path: Path, message: str) -> None:
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def check_manifest(path: Path, errors: list[str]) -> bool:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception as exc:  # noqa: BLE001
        _error(errors, path, f"cannot parse YAML: {exc}")
        return False
    if not isinstance(data, dict):
        _error(errors, path, "manifest must be a mapping")
        return False
    tool = str(data.get("tool") or "").strip()
    expected = path.parent.parent.name
    if tool != expected:
        _error(errors, path, f"tool must be {expected!r}, got {tool!r}")
    execution = str(data.get("execution") or "full").strip().lower()
    if execution not in ("full", "dry_run_only"):
        _error(errors, path, "execution must be full or dry_run_only")
    datasets = data.get("datasets") or {}
    if execution == "full":
        if not isinstance(datasets, dict) or not datasets:
            _error(errors, path, "full execution requires a non-empty datasets mapping")
            datasets = {}
    elif not isinstance(datasets, dict):
        _error(errors, path, "datasets must be a mapping")
        datasets = {}
    for name, item in datasets.items():
        label = f"datasets.{name}"
        if not isinstance(item, dict):
            _error(errors, path, f"{label} must be a mapping")
            continue
        url = str(item.get("url") or "").strip()
        if not url.startswith("https://"):
            _error(errors, path, f"{label}.url must be a public https URL")
        lowered = url.lower()
        if any(word in lowered for word in BAD_WORDS) or "example.com" in lowered or "localhost" in lowered:
            _error(errors, path, f"{label}.url looks synthetic/placeholder")
        digest = str(item.get("sha256") or "").strip()
        if not SHA256_RE.match(digest):
            _error(errors, path, f"{label}.sha256 must be 64 hex characters")
        try:
            size = int(item.get("size_bytes"))
            if size <= 0:
                raise ValueError
        except (TypeError, ValueError):
            _error(errors, path, f"{label}.size_bytes must be a positive integer")
        for field in ("license", "provenance"):
            if not str(item.get(field) or "").strip():
                _error(errors, path, f"{label}.{field} is required")
        provenance = str(item.get("provenance") or "").lower()
        if any(word in provenance for word in BAD_WORDS):
            _error(errors, path, f"{label}.provenance looks synthetic")
    return not any(str(path.relative_to(ROOT)) in error for error in errors)


def check_raw_files(errors: list[str]) -> None:
    if not TOOLS.is_dir():
        return
    for path in TOOLS.rglob("*"):
        if not path.is_file():
            continue
        if "_template" in path.parts:
            continue
        if path.suffix.lower() in RAW_SUFFIXES:
            _error(errors, path, "raw test data must not be committed; declare a URL+sha256 instead")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    errors: list[str] = []
    warnings: list[str] = []
    manifests = []
    if TOOLS.is_dir():
        for path in sorted(TOOLS.glob("*/tests/real_data.yaml")):
            if path.parent.parent.name == "_template":
                continue
            manifests.append(path)
            check_manifest(path, errors)
    check_raw_files(errors)

    datasets = {}
    practices = {}
    try:
        settings = load_settings()
        datasets = load_datasets(settings)
        practices = load_practices(settings)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"dataset registry: {exc}")
    for dataset in datasets.values():
        for file in dataset.files:
            if file.size_bytes > 50 * 1024 * 1024:
                warnings.append(
                    f"{dataset.id}/{file.name}: {file.size_bytes / 1024 / 1024:.1f} MB "
                    "exceeds the 50 MB recommendation"
                )
    for tool, practice in practices.items():
        if not practice.expect.metrics and practice.expect.status == "success":
            warnings.append(f"{tool}: success practice has no expected metric checks")

    result = {
        "manifests": len(manifests),
        "datasets": len(datasets),
        "practices": len(practices),
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    if args.json:
        import json

        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"tool real-data manifests: {len(manifests)}")
        print(f"dataset registry: {len(datasets)} datasets")
        print(f"practice kits: {len(practices)} tools")
        if errors:
            print(f"policy violations: {len(errors)}")
            for error in errors:
                print(f"  ! {error}")
        else:
            print("policy OK: all declared datasets are real/public and checksum-pinned")
        for warning in warnings:
            print(f"  warning: {warning}")
        if not manifests:
            print("note: no tool tests configured yet; template is at tools/_template/tests/real_data.yaml")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
