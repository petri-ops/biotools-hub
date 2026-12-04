"""Derive a real multiple sequence alignment for MSA/phylogenetics practice.

Downloads a public protein sequence collection (GitHub gist by maxall41) and
aligns a subset with MAFFT in a biocontainer. Deterministic from public data;
the sequences are real deposited antibody fragments, not synthetic data.

Caveat: the source collection is not a single homologous family. The derived
MSA is for format/trimming/tree-rendering workflow validation only, not for
biological inference.
"""

from __future__ import annotations

import base64
import hashlib
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (
    "https://gist.githubusercontent.com/maxall41/98c985ce206b7f3d7308f113e95f733c/"
    "raw/fold.fasta"
)
CACHE = ROOT / ".cache" / "datasets" / "protein-msa-raw"
TARGET = ROOT / "biotools" / "data" / "derived" / "protein_msa.fa"
MAX_SEQS = 20


def host(path: Path) -> str:
    text = str(path).replace("\\", "/")
    return "/mnt/d/" + text[3:] if text.startswith("D:/") else text


def main() -> None:
    text = requests.get(SOURCE, timeout=30).text
    records = [(">" + chunk).strip() for chunk in text.split(">") if chunk.strip()]
    # Keep sequences of reasonable length for a small MSA.
    records = [
        rec for rec in records
        if len("".join(rec.splitlines()[1:])) >= 80
    ][:MAX_SEQS]
    if len(records) < 4:
        raise SystemExit("not enough usable sequences")
    CACHE.mkdir(parents=True, exist_ok=True)
    raw = CACHE / "proteins.fa"
    raw.write_text("\n".join(records) + "\n", encoding="utf-8")

    wh = host(CACHE)
    script = (
        "set -e\n"
        f"cd {wh}\n"
        "docker run --rm -v " + wh + ":" + wh + " -w " + wh + " "
        "quay.io/biocontainers/mafft:7.470--h516909a_0 "
        "bash -lc 'mafft --auto proteins.fa > protein_msa.fa 2>/dev/null'\n"
    )
    encoded = base64.b64encode(script.encode("utf-8")).decode("ascii")
    result = subprocess.run(
        ["wsl", "-d", "Ubuntu", "--", "bash", "-lc",
         f"printf '%s' {encoded} | base64 -d > /tmp/bt_msa.sh && bash /tmp/bt_msa.sh"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr[-1000:])
    data = (CACHE / "protein_msa.fa").read_bytes()
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"wrote {TARGET} ({len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}, {len(records)} sequences)")


if __name__ == "__main__":
    main()
