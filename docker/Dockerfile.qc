FROM condaforge/miniforge3:latest

RUN mamba create -n qc -c bioconda -c conda-forge \
      fastp=0.23.4 fastqc=0.12.1 cutadapt=4.9 trimmomatic=0.39 \
      filtlong=0.3.1 nanoplot=1.41.0 multiqc=1.21 jellyfish=2.2.6 \
      sourmash=4.9.4 -y \
    && conda clean -afy

ENV PATH=/opt/conda/envs/qc/bin:$PATH

COPY --from=ghcr.io/petri-ops/biotools-hub:latest /usr/local/bin/biotools /usr/local/bin/biotools
ENV BIOTOOLS_DISABLE_CONTAINER=1

ENTRYPOINT ["biotools"]
