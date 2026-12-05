"""Derive PLINK binary files from the public 1000 Genomes chr22 VCF.

Uses the exact-version biocontainers plink 1.90 image to convert the real VCF
into .bed/.bim/.fam. Deterministic from public data.
"""

from __future__ import annotations

import base64
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VCF = ROOT / ".cache" / "datasets" / "vcf-1000g-chr22" / "chr22.vcf"
CACHE = ROOT / ".cache" / "datasets" / "plink-chr22"
TARGET = ROOT / "biotools" / "data" / "derived" / "plink_chr22"


def host(path: Path) -> str:
    text = str(path).replace("\\", "/")
    return "/mnt/d/" + text[3:] if text.startswith("D:/") else text


def main() -> None:
    if not VCF.is_file():
        raise SystemExit("missing VCF; run: biotools data fetch vcf-1000g-chr22")
    CACHE.mkdir(parents=True, exist_ok=True)
    hv, hc = host(VCF), host(CACHE)
    script = (
        "set -e\n"
        f"cp {hv} {hc}/chr22.vcf\n"
        f"docker run --rm -v {hc}:{hc} -w {hc} "
        "quay.io/biocontainers/plink:1.90--hb500b64_0 "
        "plink --vcf chr22.vcf --make-bed --out chr22 --allow-extra-chr 2>/dev/null\n"
    )
    encoded = base64.b64encode(script.encode("utf-8")).decode("ascii")
    result = subprocess.run(
        ["wsl", "-d", "Ubuntu", "--", "bash", "-lc",
         f"printf '%s' {encoded} | base64 -d > /tmp/bt_plink.sh && bash /tmp/bt_plink.sh"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr[-1000:])
    TARGET.mkdir(parents=True, exist_ok=True)
    # plink --make-bed produces chr22.bed, chr22.bim and chr22.fam.
    for suffix in (".bed", ".bim", ".fam"):
        source = CACHE / f"chr22{suffix}"
        target = TARGET / f"chr22{suffix}"
        target.write_bytes(source.read_bytes())
        print(suffix, source.stat().st_size, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
