"""Derive a real BED interval file from the public yeast GTF (SGD)."""

from __future__ import annotations

import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / ".cache" / "datasets" / "gtf-yeast" / "yeast.gtf.gz"
TARGET = ROOT / "biotools" / "data" / "derived" / "yeast_exons.bed"


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit("missing GTF; run: biotools data fetch gtf-yeast")
    rows = []
    opener = gzip.open if SOURCE.name.endswith(".gz") else open
    with opener(SOURCE, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9 or parts[2] != "exon":
                continue
            chrom, start, end, strand = parts[0], parts[3], parts[4], parts[6]
            try:
                rows.append(f"{chrom}\t{int(start) - 1}\t{end}\texon\t0\t{strand}")
            except ValueError:
                continue
    data = ("\n".join(rows[:20000]) + "\n").encode("utf-8")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"wrote {TARGET} ({len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}, {len(rows[:20000])} intervals)")
    for name, prefix in (("bed_chrI", "chrI"), ("bed_chrII", "chrII")):
        subset = [line for line in rows[:20000] if line.split("\t")[0] == prefix]
        if not subset:
            subset = rows[:100]
        target = TARGET.with_name(f"{name}.bed")
        payload = ("\n".join(subset) + "\n").encode("utf-8")
        target.write_bytes(payload)
        print(f"wrote {target} ({len(subset)} intervals, sha256={hashlib.sha256(payload).hexdigest()})")


if __name__ == "__main__":
    main()
