"""Regenerate the GSE122709 coldata TSV from its public GEO series matrix.

This is a derived metadata file (sample -> condition), not raw sequencing data.
Source: GEO GSE122709 series matrix, https://ftp.ncbi.nlm.nih.gov/geo/series/GSE122nnn/GSE122709/matrix/GSE122709_series_matrix.txt.gz
"""

from __future__ import annotations

import gzip
import hashlib
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE122nnn/GSE122709/matrix/"
    "GSE122709_series_matrix.txt.gz"
)
TARGET = ROOT / "biotools" / "data" / "derived" / "GSE122709_coldata.tsv"


def main() -> None:
    response = requests.get(SOURCE, timeout=60)
    response.raise_for_status()
    text = gzip.decompress(response.content).decode("utf-8")
    titles: list[str] = []
    conditions: list[str] = []
    for line in text.splitlines():
        if line.startswith("!Sample_title"):
            titles = [part.strip('"') for part in line.split("\t")[1:]]
        if line.startswith("!Sample_characteristics_ch1") and "condition:" in line:
            conditions = [part.strip('"').split(": ", 1)[1] for part in line.split("\t")[1:]]
    if not titles or len(titles) != len(conditions):
        raise SystemExit("could not parse matching sample titles and conditions")
    rows = ["sample\tcondition"] + [f"{s}\t{c}" for s, c in zip(titles, conditions)]
    data = ("\n".join(rows) + "\n").encode("utf-8")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"wrote {TARGET} ({len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()})")


if __name__ == "__main__":
    main()
