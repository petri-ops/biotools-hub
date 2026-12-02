# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Multi-page static portal generator: home, catalog, tool detail, coverage matrix, docs, dataset pages, JSON API, sitemap.
- Real-public-data-only testing policy, `tools/_template`, and CI policy checker.
- Dataset registry with 8 real public datasets (FASTQ, FASTA, protein, GTF, 10x MTX, BAM+GTF, PDB), sha256-pinned and license/provenance recorded.
- Practice-kit runtime: `biotools data list/fetch`, `biotools practice list/prepare/run`; 13 tool practice manifests.
- First real end-to-end practice run: seqkit on E. coli ENA DRR205447, checks `num_seqs > 0` and `sum_len > 0`.
- Cloud learning: generated 12 Colab/Binder notebooks from practice manifests; Binder environment and portal buttons.
- Local deployment: Dockerfile, Docker Compose, Dev Container, `docs/DEPLOYMENT.md`; per-practice `cloud_targets` (colabfold local/HPC only, scanpy Colab only).
- Open-source repository files: MIT license, contributing guide, code of conduct, security policy, citation metadata.
- GitHub Actions for CI, GitHub Pages, release, link check and real-data policy.

## [0.1.0] - 2026-12-02

### Added

- 363-tool catalog across 23 omics dimensions and 29 analysis stages.
- 51 standard wrappers (50 real tools + built-in demo) with metrics and interpretation rules.
- Unified ToolSpec schema, command rendering, local/SSH/SLURM/mock backends.
- Markdown/HTML reports with rule-based and optional DeepSeek interpretation.
- DeepSeek survey pipeline (discover, verify, enrich) with cache and offline fallback.
- CLI: catalog/spec/run/report/runs/survey/doctor/demo/docs/package.
- Lightweight wheel packaging and tests.
