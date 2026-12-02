#!/usr/bin/env Rscript
# methylKit differential methylation wrapper.
# Input cytosine reports are expected as 6 columns:
# chr, start, end, strand, coverage, methylation_fraction (0-1).

suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) stop("R package 'jsonlite' is required")
  if (!requireNamespace("methylKit", quietly = TRUE)) stop("Bioconductor package 'methylKit' is required")
  library(jsonlite)
  library(methylKit)
})

inputs <- fromJSON(Sys.getenv("BIOTOOLS_INPUTS_JSON"), simplifyVector = TRUE)
params <- fromJSON(Sys.getenv("BIOTOOLS_PARAMS_JSON"), simplifyVector = TRUE)
outdir <- Sys.getenv("BIOTOOLS_OUTDIR")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

files <- as.character(inputs$cytosine_reports)
ids <- trimws(strsplit(as.character(params$sample_ids), ",")[[1]])
treat <- as.integer(trimws(strsplit(as.character(params$treatment), ",")[[1]]))
if (length(files) != length(ids)) stop("cytosine_reports and sample_ids must have the same length")
if (length(files) != length(treat)) stop("cytosine_reports and treatment must have the same length")
if (length(files) < 2) stop("at least two cytosine reports are required")

context <- if (is.null(params$context)) "CpG" else params$context
min_cov <- if (is.null(params$min_coverage)) 10 else as.integer(params$min_coverage)
difference <- if (is.null(params$difference)) 25 else as.numeric(params$difference)
qvalue <- if (is.null(params$qvalue)) 0.01 else as.numeric(params$qvalue)
threads <- if (is.null(params$threads)) 1 else as.integer(params$threads)

myobj <- methRead(
  as.list(files),
  sample.id = as.list(ids),
  assembly = "unknown",
  treatment = treat,
  context = context,
  pipeline = list(
    fraction = TRUE,
    chr.col = 1,
    start.col = 2,
    end.col = 3,
    strand.col = 4,
    coverage.col = 5,
    freqC.col = 6
  )
)
myobj <- filterByCoverage(myobj, lo.count = min_cov, lo.perc = NULL, hi.count = NULL, hi.perc = 99.9)
meth <- unite(myobj, destrand = FALSE)
diff <- calculateDiffMeth(meth, mc.cores = threads)
diff_df <- getDifference(diff, difference = difference, qvalue = qvalue)
write.csv(diff_df, file.path(outdir, "methylkit_diff.csv"), row.names = FALSE)

per_sample <- as.data.frame(percMethylation(meth))
write.csv(per_sample, file.path(outdir, "methylkit_per_sample.csv"), row.names = TRUE)

summary <- list(
  contexts = nrow(meth),
  tested = nrow(diff_df),
  significant = nrow(diff_df),
  hyper = if (nrow(diff_df) == 0) 0 else sum(diff_df$meth.diff > 0, na.rm = TRUE),
  hypo = if (nrow(diff_df) == 0) 0 else sum(diff_df$meth.diff < 0, na.rm = TRUE),
  min_coverage = min_cov,
  difference = difference,
  qvalue = qvalue,
  context = context
)
write_json(summary, file.path(outdir, "methylkit_summary.json"), auto_unbox = TRUE, pretty = TRUE, na = "null")
