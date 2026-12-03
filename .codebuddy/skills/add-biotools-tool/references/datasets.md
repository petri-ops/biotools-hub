# Current datasets and reuse patterns

## Existing public datasets

Read the live source of truth in `biotools/data/datasets/*.yaml`. As of the
latest work these include:

- `fastq-pe-ecoli`: ENA DRR205447 E. coli paired FASTQ (real).
- `fasta-ecoli-reference`: NCBI RefSeq E. coli K-12 GCF_000005845.2.
- `bam-rnaseq-airway` / `bam-indexed-airway`: Bioconductor airway GSE52778 BAM.
- `gtf-yeast`: public SGD yeast GTF.
- `fasta-sars-cov2` / `protein-spike-sars-cov2`: NCBI RefSeq SARS-CoV-2.
- `matrix-pbmc3k`: public PBMC count matrix.
- `counts-gse122709`: GEO GSE122709 raw gene counts + derived coldata.
- `genes-gse122709`: top expressed genes derived from GSE122709 counts.
- `bed-yeast`: real BED intervals derived from SGD GTF.
- `structure-1crn`: small public protein structure.

Always verify current manifests before reuse; counts may change as tools are
added.

## Reuse patterns

### FASTQ / FASTA tools

Use `fastq-pe-ecoli` or `fasta-ecoli-reference`. Add per-input `dataset`
overrides when a kit needs both reference and reads. This pattern was used for
sequencing QC and alignment tools.

### BAM tools

Use `bam-indexed-airway`. The dataset carries a real BAM plus a samtools-derived
BAI at the matching nested path. `DatasetManager.prepare` copies index
sidecars; `runtime/common.py` mounts them into containers. This pattern enabled
bcftools, deeptools, and MACS3 practice kits.

### Count-matrix / enrichment tools

Use `counts-gse122709` for expression matrices and coldata. `genes-gse122709`
contains a deterministic top-300 gene list derived from the same public
matrix. Derivation scripts are in `scripts/derive_gse122709_*.py`.

### Interval tools

Use `bed-yeast` derived from the public SGD GTF via
`scripts/derive_yeast_bed.py`.

### Database / index tools

Do not fabricate small “databases”. Mark as external-data-required with real
download source and command. Examples: kraken2, bracken, metaphlan, busco,
cellranger, STAR, HISAT2, Salmon, BWA index, VEP, snpEff, GATK bundle.

## Dataset manifest checklist

```yaml
schema_version: "1.0"
id: <stable-id>
title: <title>
description: <description>
format: <fastq|fasta|bam|count_matrix|bed|...>
omics: [<taxonomy ids>]
stages: [<taxonomy ids>]
source:
  type: <ncbi|ena|bioconductor|other>
  url: https://...
  license: ...
  provenance: ...
  citation: ...
files:
  - name: <post-unpack-path>
    url: https://...
    sha256: <64 hex>
    size_bytes: <int>
    unpack: <none|gzip|tar.gz>
```

Raw data never enters Git. Derived metadata files may be committed when they
are small, deterministic, and accompanied by a script.
