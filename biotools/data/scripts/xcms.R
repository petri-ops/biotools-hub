#!/usr/bin/env Rscript
# XCMS LC-MS untargeted metabolomics wrapper.

suppressPackageStartupMessages({
  if (!requireNamespace("jsonlite", quietly = TRUE)) stop("R package 'jsonlite' is required")
  if (!requireNamespace("xcms", quietly = TRUE)) stop("Bioconductor package 'xcms' is required")
  library(jsonlite)
  library(xcms)
})

inputs <- fromJSON(Sys.getenv("BIOTOOLS_INPUTS_JSON"), simplifyVector = TRUE)
params <- fromJSON(Sys.getenv("BIOTOOLS_PARAMS_JSON"), simplifyVector = TRUE)
outdir <- Sys.getenv("BIOTOOLS_OUTDIR")
sample_name <- Sys.getenv("BIOTOOLS_SAMPLE")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

files <- list.files(
  inputs$mzml_dir,
  pattern = "\\.(mzML|mzXML|mzml|mzxml)$",
  full.names = TRUE,
  ignore.case = TRUE
)
if (length(files) < 1) stop("no mzML/mzXML files found in ", inputs$mzml_dir)

ppm <- if (is.null(params$ppm)) 10 else params$ppm
pw_min <- if (is.null(params$peak_width_min)) 10 else params$peak_width_min
pw_max <- if (is.null(params$peak_width_max)) 60 else params$peak_width_max
snthresh <- if (is.null(params$snthresh)) 10 else params$snthresh
min_fraction <- if (is.null(params$min_fraction)) 0.5 else params$min_fraction
bw <- if (is.null(params$bw)) 2 else params$bw
threads <- if (is.null(params$threads)) 1 else as.integer(params$threads)

raw <- readMSData(files, mode = "onDisk", msLevel. = 1)
cwp <- CentWaveParam(
  ppm = ppm,
  peakwidth = c(pw_min, pw_max),
  snthresh = snthresh,
  prefilter = c(3, 1000)
)
xdata <- findChromPeaks(raw, param = cwp)
xdata <- tryCatch(
  adjustRtime(xdata, param = ObiwarpParam(binSize = bw)),
  error = function(e) xdata
)
xdata <- groupChromPeaks(
  xdata,
  param = PeakDensityParam(
    sampleGroups = seq_along(files),
    minFraction = min_fraction,
    bw = bw
  )
)
xdata <- fillChromPeaks(xdata, param = FillChromPeaksParam())

ft <- featureValues(xdata, value = "into")
write.csv(ft, file.path(outdir, "xcms_features.csv"), row.names = TRUE)

missing_rate <- if (length(ft) == 0) 1 else sum(is.na(ft)) / length(ft)
summary <- list(
  sample = sample_name,
  samples = length(files),
  features = nrow(ft),
  missing_rate = missing_rate,
  median_intensity = if (length(ft) == 0) NA else median(ft, na.rm = TRUE),
  ppm = ppm,
  peak_width = c(pw_min, pw_max)
)
write_json(summary, file.path(outdir, "xcms_summary.json"), auto_unbox = TRUE, pretty = TRUE, na = "null")

tryCatch({
  png(file.path(outdir, "xcms_bpc.png"), width = 1000, height = 700)
  plot(xdata, type = "bpc")
  dev.off()
}, error = function(e) {
  if (dev.cur() > 1) dev.off()
})
