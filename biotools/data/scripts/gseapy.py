#!/usr/bin/env python3
"""GSEApy enrichment wrapper driven by biotools-hub env JSON."""

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

try:
    import gseapy as gp
except ImportError as exc:  # pragma: no cover - runtime environment guard
    raise SystemExit("gseapy is required: pip install gseapy") from exc

inputs = json.loads(os.environ["BIOTOOLS_INPUTS_JSON"])
params = json.loads(os.environ["BIOTOOLS_PARAMS_JSON"])
outdir = Path(os.environ["BIOTOOLS_OUTDIR"])
outdir.mkdir(parents=True, exist_ok=True)

method = (params.get("method") or "enrichr").lower()
gene_sets = params.get("gene_sets") or "KEGG_2021_Human"
p_cut = float(params.get("pvalue_cutoff") or 0.05)
threads = int(params.get("threads") or 4)
permutation_num = int(params.get("permutation_num") or 1000)
seed = int(params.get("seed") or 42)

gene_file = Path(inputs["gene_list"])
if gene_file.suffix.lower() in (".csv", ".tsv"):
    sep = "," if gene_file.suffix.lower() == ".csv" else "\t"
    frame = pd.read_csv(gene_file, sep=sep)
else:
    frame = pd.read_csv(gene_file, sep="\t", header=None)

if method == "prerank":
    if not inputs.get("gmt"):
        raise SystemExit("method=prerank requires inputs.gmt")
    if frame.shape[1] < 2:
        raise SystemExit("prerank requires a two-column ranked list: gene, score")
    ranked = frame.iloc[:, :2].copy()
    ranked.columns = ["gene", "score"]
    ranked = ranked.dropna().sort_values("score", ascending=False)
    result = gp.prerank(
        rnk=ranked,
        gene_sets=inputs["gmt"],
        outdir=None,
        permutation_num=permutation_num,
        seed=seed,
        threads=threads,
        verbose=False,
    )
else:
    genes = frame.iloc[:, 0].dropna().astype(str).tolist()
    result = gp.enrichr(
        gene_list=genes,
        gene_sets=gene_sets,
        outdir=None,
        verbose=False,
    )

table = result.res2d.copy()
table.to_csv(outdir / "gseapy_results.csv", index=False)

padj_col = next(
    (col for col in ("Adjusted P-value", "FDR q-val", "NOM p-val") if col in table.columns),
    None,
)
if padj_col is None:
    significant = 0
    min_padj = None
    top_term = ""
else:
    values = pd.to_numeric(table[padj_col], errors="coerce")
    significant = int((values < p_cut).sum())
    min_padj = float(values.min()) if values.notna().any() else None
    term_col = next((c for c in ("Term", "Name") if c in table.columns), None)
    top_term = str(table.loc[values.idxmin(), term_col]) if term_col and values.notna().any() else ""

summary = {
    "method": method,
    "terms": int(len(table)),
    "significant_terms": significant,
    "top_term": top_term,
    "min_padj": min_padj,
    "pvalue_cutoff": p_cut,
    "gene_sets": gene_sets,
}
(outdir / "gseapy_summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
)

if len(table) > 0 and padj_col is not None:
    try:
        top = table.head(15)
        term_col = next((c for c in ("Term", "Name") if c in top.columns), None)
        if term_col:
            values = pd.to_numeric(top[padj_col], errors="coerce")
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(top[term_col].astype(str)[::-1], -values[::-1], color="#1565c0")
            ax.set_xlabel(f"-log10({padj_col})")
            ax.set_title("GSEApy enrichment")
            fig.tight_layout()
            fig.savefig(outdir / "gseapy_dotplot.png", dpi=150)
            plt.close(fig)
    except Exception:
        pass
