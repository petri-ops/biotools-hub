#!/usr/bin/env Rscript
# DESeq2 differential expression wrapper.
# Inputs/params are provided as JSON through environment variables by biotools-hub.

suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) stop("R package 'jsonlite' is required")
  if (!requireNamespace("DESeq2", quietly = TRUE)) stop("Bioconductor package 'DESeq2' is required")
  library(jsonlite)
  library(DESeq2)
})

inputs <- fromJSON(Sys.getenv("BIOTOOLS_INPUTS_JSON"), simplifyVector = TRUE)
params <- fromJSON(Sys.getenv("BIOTOOLS_PARAMS_JSON"), simplifyVector = TRUE)
outdir <- Sys.getenv("BIOTOOLS_OUTDIR")
sample_name <- Sys.getenv("BIOTOOLS_SAMPLE")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

counts <- read.csv(inputs$counts, row.names = 1, check.names = FALSE)
coldata <- read.csv(inputs$coldata, row.names = 1, check.names = FALSE)
condition_col <- if (is.null(params$condition_column)) "condition" else params$condition_column
if (!condition_col %in% colnames(coldata)) stop("condition column not found: ", condition_col)

common <- intersect(colnames(counts), rownames(coldata))
if (length(common) < 2) stop("fewer than two shared samples between counts and coldata")
counts <- counts[, common, drop = FALSE]
coldata <- coldata[common, , drop = FALSE]
coldata[[condition_col]] <- factor(coldata[[condition_col]])
if (!is.null(params$reference_level) && nzchar(params$reference_level)) {
  coldata[[condition_col]] <- relevel(coldata[[condition_col]], ref = params$reference_level)
}
if (nlevels(coldata[[condition_col]]) < 2) stop("condition must have at least two levels")

dds <- DESeqDataSetFromMatrix(countData = round(as.matrix(counts)), colData = coldata,
                              design = as.formula(paste0("~", condition_col)))
keep <- rowSums(counts(dds) >= 10) >= min(3, ncol(dds))
dds <- dds[keep, ]
dds <- DESeq(dds, quiet = TRUE)
alpha <- if (is.null(params$alpha)) 0.05 else params$alpha
lfc_cut <- if (is.null(params$lfc_threshold)) 1.0 else params$lfc_threshold
res <- results(dds, alpha = alpha)
res_df <- as.data.frame(res)
res_df$gene_id <- rownames(res_df)
write.csv(res_df, file.path(outdir, "deseq2_results.csv"), row.names = FALSE)

norm <- counts(dds, normalized = TRUE)
write.csv(norm, file.path(outdir, "deseq2_normalized_counts.csv"), check.names = FALSE)

tested <- sum(!is.na(res_df$padj))
sig <- !is.na(res_df$padj) & res_df$padj < alpha & abs(res_df$log2FoldChange) >= lfc_cut
summary <- list(
  sample = sample_name,
  genes = nrow(res_df),
  tested = tested,
  significant = sum(sig),
  up = sum(sig & res_df$log2FoldChange > 0, na.rm = TRUE),
  down = sum(sig & res_df$log2FoldChange < 0, na.rm = TRUE),
  alpha = alpha,
  lfc_threshold = lfc_cut,
  condition_column = condition_col
)
write_json(summary, file.path(outdir, "deseq2_summary.json"), auto_unbox = TRUE, pretty = TRUE)

vsd <- vst(dds, blind = TRUE)
png(file.path(outdir, "deseq2_pca.png"), width = 900, height = 700)
print(plotPCA(vsd, intgroup = condition_col))
dev.off()
