"""Derive a real gene list from the GSE122709 count matrix for enrichment practice.

Reads the public GEO count matrix and writes the top expressed genes (by mean
count across the 15 PBMC samples) as a plain gene-symbol list. This is a
deterministic derivation from public data, not hand-written or synthetic data.
"""

from __future__ import annotations

import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (
    ROOT / ".cache" / "datasets" / "counts-gse122709" / "counts.txt.gz"
)
TARGET = ROOT / "biotools" / "data" / "derived" / "GSE122709_top_genes.txt"
TOP_N = 300


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(
            f"missing {SOURCE}; run: biotools data fetch counts-gse122709"
        )
    with gzip.open(SOURCE, "rt", encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        rows = []
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2:
                continue
            try:
                values = [float(value) for value in parts[1:]]
            except ValueError:
                continue
            rows.append((parts[0], sum(values) / len(values)))
    rows.sort(key=lambda pair: pair[1], reverse=True)
    genes = [gene for gene, _ in rows[:TOP_N]]
    data = ("\n".join(genes) + "\n").encode("utf-8")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"wrote {TARGET} ({len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}, {len(genes)} genes)")
    print("top:", ", ".join(genes[:8]))


if __name__ == "__main__":
    main()
