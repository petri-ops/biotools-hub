#!/usr/bin/env python3
"""Scanpy single-cell wrapper: QC, normalization, clustering, markers, UMAP."""

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scanpy as sc

inputs = json.loads(os.environ["BIOTOOLS_INPUTS_JSON"])
params = json.loads(os.environ["BIOTOOLS_PARAMS_JSON"])
outdir = Path(os.environ["BIOTOOLS_OUTDIR"])
sample = os.environ.get("BIOTOOLS_SAMPLE", "sample")
outdir.mkdir(parents=True, exist_ok=True)

input_path = Path(inputs["input"])
if input_path.is_dir():
    adata = sc.read_10x_mtx(input_path, var_names="gene_symbols", cache=False)
elif input_path.suffix.lower() == ".h5ad":
    adata = sc.read_h5ad(input_path)
elif input_path.suffix.lower() in (".csv", ".tsv"):
    sep = "," if input_path.suffix.lower() == ".csv" else "\t"
    frame = pd.read_csv(input_path, sep=sep, index_col=0)
    adata = sc.AnnData(frame.T)
elif input_path.suffix.lower() in (".h5", ".hdf5"):
    adata = sc.read_10x_h5(input_path)
else:
    raise SystemExit(f"unsupported scRNA input: {input_path}")
adata.var_names_make_unique()
adata.obs_names_make_unique()

min_genes = int(params.get("min_genes") or 200)
min_cells = int(params.get("min_cells") or 3)
max_pct_mito = float(params.get("max_pct_mito") or 20)
n_top_genes = int(params.get("n_top_genes") or 2000)
n_neighbors = int(params.get("n_neighbors") or 15)
resolution = float(params.get("resolution") or 1.0)
n_pcs = int(params.get("n_pcs") or 30)
batch_key = params.get("batch_key") or None

adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
sc.pp.calculate_qc_metrics(
    adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True
)
sc.pp.filter_cells(adata, min_genes=min_genes)
sc.pp.filter_genes(adata, min_cells=min_cells)
if "pct_counts_mt" in adata.obs:
    adata = adata[adata.obs["pct_counts_mt"] < max_pct_mito].copy()
if adata.n_obs < 10:
    raise SystemExit("fewer than 10 cells remain after QC")

sc.pp.normalize_total(adata, target_sum=1e4)
sc.pp.log1p(adata)
sc.pp.highly_variable_genes(adata, n_top_genes=min(n_top_genes, adata.n_vars))
adata.raw = adata
adata = adata[:, adata.var["highly_variable"]].copy()
sc.pp.scale(adata, max_value=10)
sc.tl.pca(adata, n_comps=min(n_pcs, max(2, adata.n_vars - 1)), svd_solver="arpack")

use_rep = "X_pca"
if batch_key and batch_key in adata.obs.columns:
    try:
        sc.external.pp.harmony_integrate(adata, batch_key)
        use_rep = "X_pca_harmony"
    except Exception:
        use_rep = "X_pca"

sc.pp.neighbors(adata, n_neighbors=n_neighbors, use_rep=use_rep)
sc.tl.umap(adata)
try:
    sc.tl.leiden(
        adata,
        resolution=resolution,
        key_added="leiden",
        flavor="igraph",
        n_iterations=2,
        directed=False,
    )
except Exception:
    sc.tl.leiden(adata, resolution=resolution, key_added="leiden")

sc.tl.rank_genes_groups(adata, "leiden", method="wilcoxon")
markers = sc.get.rank_genes_groups_df(adata, group=None)
adata.write_h5ad(outdir / "scanpy_processed.h5ad")
adata.obs[["leiden"]].to_csv(outdir / "scanpy_clusters.csv")
markers.to_csv(outdir / "scanpy_markers.csv", index=False)

summary = {
    "sample": sample,
    "cells": int(adata.n_obs),
    "genes": int(adata.n_vars),
    "median_genes": float(np.median(adata.obs["n_genes_by_counts"])),
    "median_counts": float(np.median(adata.obs["total_counts"])),
    "median_pct_mito": (
        float(np.median(adata.obs["pct_counts_mt"]))
        if "pct_counts_mt" in adata.obs
        else None
    ),
    "clusters": int(adata.obs["leiden"].nunique()),
    "batch_key": batch_key,
    "use_rep": use_rep,
    "resolution": resolution,
}
(outdir / "scanpy_qc.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
)

fig, ax = plt.subplots(figsize=(7, 6))
sc.pl.umap(adata, color="leiden", ax=ax, show=False, frameon=False, title="Leiden clusters")
fig.tight_layout()
fig.savefig(outdir / "scanpy_umap.png", dpi=150)
plt.close(fig)
