"""Derive an indexed E. coli BAM from public ENA DRR205447 reads.

Runs bowtie2-build + bowtie2 + samtools sort/index inside biocontainers to
produce a small real alignment BAM for variant-calling practice. Deterministic
from public data; no hand-written/synthetic alignments.
"""

from __future__ import annotations

import base64
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "datasets"
TARGET_DIR = ROOT / "biotools" / "data" / "derived"

REF = CACHE / "fasta-ecoli-reference" / "ecoli_ref.fna"
R1 = CACHE / "fastq-pe-ecoli" / "R1.fastq.gz"
R2 = CACHE / "fastq-pe-ecoli" / "R2.fastq.gz"


def host(path: Path) -> str:
    text = str(path).replace("\\", "/")
    return "/mnt/d/" + text[3:] if text.startswith("D:/") else text


def main() -> None:
    for path in (REF, R1, R2):
        if not path.is_file():
            raise SystemExit(f"missing {path}; run: biotools data fetch <dataset>")
    work = CACHE / "fasta-ecoli-reference"
    wh = host(work)
    script = (
        "set -e\n"
        f"cd {wh}\n"
        "docker run --rm -v " + wh + ":" + wh + " -w " + wh + " "
        "quay.io/biocontainers/bowtie2:2.5.5--h63e9258_2 "
        f"bash -lc 'bowtie2-build ecoli_ref.fna ecoli_idx >/dev/null 2>&1 && "
        "bowtie2 -x ecoli_idx -1 /mnt/d/1.WorkDir/biotools/.cache/datasets/fastq-pe-ecoli/R1.fastq.gz "
        "-2 /mnt/d/1.WorkDir/biotools/.cache/datasets/fastq-pe-ecoli/R2.fastq.gz "
        "-p 4 2>/dev/null | samtools sort -@ 4 -o ecoli_aligned.bam -'\n"
    )
    # bowtie2 image lacks samtools; use samtools image after SAM is written.
    script = (
        "set -e\n"
        f"cd {wh}\n"
        "docker run --rm -v " + wh + ":" + wh + " -v " + host(CACHE / "fastq-pe-ecoli") + ":/reads:ro -w " + wh + " "
        "quay.io/biocontainers/bowtie2:2.5.5--h63e9258_2 "
        "bash -lc 'bowtie2-build ecoli_ref.fna ecoli_idx >/dev/null 2>&1 && "
        "bowtie2 -x ecoli_idx -1 /reads/R1.fastq.gz -2 /reads/R2.fastq.gz -p 4 -S ecoli_aligned.sam 2>/dev/null'\n"
        "docker run --rm -v " + wh + ":" + wh + " -w " + wh + " "
        "quay.io/biocontainers/samtools:1.21--h96c455f_1 "
        "bash -lc 'samtools view -bS ecoli_aligned.sam | samtools sort -@ 4 -o ecoli_aligned.bam - && samtools index ecoli_aligned.bam'\n"
    )
    encoded = base64.b64encode(script.encode("utf-8")).decode("ascii")
    result = subprocess.run(
        ["wsl", "-d", "Ubuntu", "--", "bash", "-lc",
         f"printf '%s' {encoded} | base64 -d > /tmp/bt_derive_bam.sh && bash /tmp/bt_derive_bam.sh"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr[-1000:])
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("ecoli_aligned.bam", "ecoli_aligned.bam.bai"):
        source = work / name
        target = TARGET_DIR / name
        target.write_bytes(source.read_bytes())
        print(name, source.stat().st_size, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
