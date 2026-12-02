# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Multi-page static portal generator: home, catalog, tool detail, coverage matrix, docs, JSON API, sitemap.
- Real-public-data-only testing policy, `tools/_template`, and CI policy checker.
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
