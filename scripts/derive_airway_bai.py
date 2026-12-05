"""Derive the BAI index for the public airway SRR1039508 BAM subset.

Uses samtools 1.21 in a biocontainer. Deterministic from the public BAM; the
index is metadata, not raw sequencing data.
"""

from __future__ import annotations

import base64
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "datasets" / "bam-indexed-airway"
BAM = CACHE / "airway" / "inst" / "extdata" / "SRR1039508_subset.bam"
TARGET = ROOT / "biotools" / "data" / "derived" / "SRR1039508_subset.bam.bai"


def host(path: Path) -> str:
    text = str(path).replace("\\", "/")
    return "/mnt/d/" + text[3:] if text.startswith("D:/") else text


def main() -> None:
    if not BAM.is_file():
        raise SystemExit("missing BAM; run: biotools data fetch bam-indexed-airway")
    wh = host(BAM.parent)
    script = (
        "set -e\n"
        f"cd {wh}\n"
        "docker run --rm -v " + wh + ":" + wh + " -w " + wh + " "
        "quay.io/biocontainers/samtools:1.21--h96c455f_1 "
        "bash -lc 'samtools index SRR1039508_subset.bam SRR1039508_subset.bam.bai'\n"
    )
    encoded = base64.b64encode(script.encode("utf-8")).decode("ascii")
    result = subprocess.run(
        ["wsl", "-d", "Ubuntu", "--", "bash", "-lc",
         f"printf '%s' {encoded} | base64 -d > /tmp/bt_bai.sh && bash /tmp/bt_bai.sh"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr[-800:])
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes((BAM.parent / "SRR1039508_subset.bam.bai").read_bytes())
    print(f"wrote {TARGET} ({TARGET.stat().st_size} bytes, sha256={hashlib.sha256(TARGET.read_bytes()).hexdigest()})")


if __name__ == "__main__":
    main()
