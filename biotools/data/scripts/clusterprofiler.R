#!/usr/bin/env Rscript
# clusterProfiler GO enrichment wrapper.

suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) stop("R package 'jsonlite' is required")
  if (!requireNamespace("clusterProfiler", quietly = TRUE)) stop("Bioconductor package 'clusterProfiler' is required")
  library(jsonlite)
  library(clusterProfiler)
})

inputs <- fromJSON(Sys.getenv("BIOTOOLS_INPUTS_JSON"), simplifyVector = TRUE)
params <- fromJSON(Sys.getenv("BIOTOOLS_PARAMS_JSON"), simplifyVector = TRUE)
outdir <- Sys.getenv("BIOTOOLS_OUTDIR")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

orgdb <- if (is.null(params$orgdb)) "org.Hs.eg.db" else params$orgdb
if (!requireNamespace(orgdb, quietly = TRUE)) stop("OrgDb package not installed: ", orgdb)
suppressPackageStartupMessages(library(orgdb, character.only = TRUE))

read_genes <- function(path) {
  if (grepl("\\.csv$", path, ignore.case = TRUE)) {
    df <- read.csv(path, check.names = FALSE)
    genes <- df[[1]]
  } else {
    genes <- readLines(path, warn = FALSE)
  }
  genes <- trimws(genes)
  unique(genes[nzchar(genes)])
}

genes <- read_genes(inputs$gene_list)
if (length(genes) < 1) stop("gene list is empty")
universe <- NULL
if (!is.null(inputs$universe) && nzchar(inputs$universe)) {
  universe <- read_genes(inputs$universe)
}

key_type <- if (is.null(params$key_type)) "ENSEMBL" else params$key_type
ontology <- if (is.null(params$ontology)) "BP" else params$ontology
p_cut <- if (is.null(params$pvalue_cutoff)) 0.05 else params$pvalue_cutoff
q_cut <- if (is.null(params$qvalue_cutoff)) 0.2 else params$qvalue_cutoff
readable <- if (is.null(params$readable)) TRUE else params$readable

ego <- enrichGO(
  gene = genes,
  universe = universe,
  OrgDb = get(orgdb),
  keyType = key_type,
  ont = ontology,
  pAdjustMethod = "BH",
  pvalueCutoff = p_cut,
  qvalueCutoff = q_cut,
  readable = readable
)
df <- as.data.frame(ego)
write.csv(df, file.path(outdir, "clusterprofiler_go.csv"), row.names = FALSE)

summary <- list(
  terms = nrow(df),
  significant_terms = if (nrow(df) == 0) 0 else sum(df$p.adjust < p_cut, na.rm = TRUE),
  top_term = if (nrow(df) == 0) "" else as.character(df$Description[1]),
  min_padj = if (nrow(df) == 0) NA else min(df$p.adjust, na.rm = TRUE),
  ontology = ontology,
  key_type = key_type
)
write_json(summary, file.path(outdir, "clusterprofiler_summary.json"), auto_unbox = TRUE, pretty = TRUE, na = "null")

if (nrow(df) > 0) {
  p <- tryCatch(dotplot(ego, showCategory = min(20, nrow(df))), error = function(e) NULL)
  if (!is.null(p)) {
    png(file.path(outdir, "clusterprofiler_dotplot.png"), width = 1100, height = 900)
    print(p)
    dev.off()
  }
}
