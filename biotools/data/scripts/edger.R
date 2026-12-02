#!/usr/bin/env Rscript
# edgeR differential expression wrapper using quasi-likelihood GLM.

suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) stop("R package 'jsonlite' is required")
  if (!requireNamespace("edgeR", quietly = TRUE)) stop("Bioconductor package 'edgeR' is required")
  library(jsonlite)
  library(edgeR)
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
if (length(common) < 2) stop("fewer than two shared samples")
counts <- counts[, common, drop = FALSE]
coldata <- coldata[common, , drop = FALSE]
coldata[[condition_col]] <- factor(coldata[[condition_col]])
if (!is.null(params$reference_level) && nzchar(params$reference_level)) {
  coldata[[condition_col]] <- relevel(coldata[[condition_col]], ref = params$reference_level)
}

y <- DGEList(counts = round(as.matrix(counts)), group = coldata[[condition_col]])
keep <- filterByExpr(y, group = y$samples$group)
y <- y[keep, , keep.lib.sizes = FALSE]
y <- calcNormFactors(y)
design <- model.matrix(as.formula(paste0("~", condition_col)), data = coldata)
y <- estimateDisp(y, design)
fit <- glmQLFit(y, design)
qlf <- glmQLFTest(fit, coef = 2)

alpha <- if (is.null(params$alpha)) 0.05 else params$alpha
lfc_cut <- if (is.null(params$lfc_threshold)) 1.0 else params$lfc_threshold
tt <- topTags(qlf, n = Inf, sort.by = "PValue")$table
tt$gene_id <- rownames(tt)
write.csv(tt, file.path(outdir, "edger_results.csv"), row.names = FALSE)
write.csv(cpm(y, normalized.lib.sizes = TRUE), file.path(outdir, "edger_cpm.csv"), check.names = FALSE)

sig <- tt$FDR < alpha & abs(tt$logFC) >= lfc_cut
summary <- list(
  sample = sample_name,
  genes = nrow(tt),
  tested = sum(!is.na(tt$FDR)),
  significant = sum(sig, na.rm = TRUE),
  up = sum(sig & tt$logFC > 0, na.rm = TRUE),
  down = sum(sig & tt$logFC < 0, na.rm = TRUE),
  alpha = alpha,
  lfc_threshold = lfc_cut
)
write_json(summary, file.path(outdir, "edger_summary.json"), auto_unbox = TRUE, pretty = TRUE)

png(file.path(outdir, "edger_mds.png"), width = 900, height = 700)
plotMDS(y, col = as.integer(y$samples$group))
dev.off()
