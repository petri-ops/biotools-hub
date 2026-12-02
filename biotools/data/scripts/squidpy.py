#!/usr/bin/env python3
"""Squidpy spatial wrapper: neighborhood enrichment, Moran's I and plots."""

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
import squidpy as sq

inputs = json.loads(os.environ["BIOTOOLS_INPUTS_JSON"])
params = json.loads(os.environ["BIOTOOLS_PARAMS_JSON"])
outdir = Path(os.environ["BIOTOOLS_OUTDIR"])
sample = os.environ.get("BIOTOOLS_SAMPLE", "sample")
outdir.mkdir(parents=True, exist_ok=True)

adata = sc.read_h5ad(inputs["input"])
if "spatial" not in adata.obsm:
    raise SystemExit("h5ad must contain spatial coordinates in adata.obsm['spatial']")

cluster_key = params.get("cluster_key") or "leiden"
if cluster_key not in adata.obs.columns:
    sc.pp.neighbors(adata, n_neighbors=15)
    sc.tl.leiden(adata, resolution=1.0, key_added=cluster_key)

n_neighs = int(params.get("n_neighs") or 6)
n_rings = int(params.get("n_rings") or 1)
n_genes = int(params.get("n_genes") or 200)
n_perms = int(params.get("n_perms") or 100)
threads = int(params.get("threads") or 4)

sq.gr.spatial_neighbors(
    adata, coord_type="generic", n_neighs=n_neighs, n_rings=n_rings
)
sq.gr.nhood_enrichment(
    adata, cluster_key=cluster_key, n_perms=n_perms, n_jobs=threads, seed=42
)
zscore = adata.uns[f"{cluster_key}_nhood_enrichment"]["zscore"]
labels = adata.obs[cluster_key].astype("category").cat.categories.astype(str)
pd.DataFrame(zscore, index=labels, columns=labels).to_csv(
    outdir / "squidpy_nhood_zscore.csv"
)

genes = adata.var_names[: min(n_genes, adata.n_vars)].tolist()
sq.gr.spatial_autocorr(
    adata,
    mode="moran",
    genes=genes,
    n_perms=min(n_perms, 100),
    n_jobs=threads,
    seed=42,
)
moran = adata.uns["moranI"].copy()
moran.to_csv(outdir / "squidpy_moran.csv")
moran_sig = moran[moran["pval_norm"] < 0.05] if "pval_norm" in moran else moran

summary = {
    "sample": sample,
    "spots": int(adata.n_obs),
    "genes": int(adata.n_vars),
    "clusters": int(adata.obs[cluster_key].nunique()),
    "cluster_key": cluster_key,
    "n_neighs": n_neighs,
    "moran_genes": int(len(moran)),
    "moran_significant": int(len(moran_sig)),
    "top_moran_gene": str(moran.index[0]) if len(moran) else "",
}
(outdir / "squidpy_summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
)

try:
    fig, ax = plt.subplots(figsize=(7, 6))
    sc.pl.spatial(adata, color=cluster_key, ax=ax, show=False, frameon=False)
    fig.tight_layout()
    fig.savefig(outdir / "squidpy_spatial.png", dpi=150)
    plt.close(fig)
except Exception:
    pass
