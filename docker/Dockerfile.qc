FROM condaforge/miniforge3:latest

# QC flavor: preinstalled, version-locked QC/preprocessing tools.
# The biotools CLI stays on the host; this image is the analysis environment.
RUN mamba create -n qc -c bioconda -c conda-forge \
      fastp=0.23.4 fastqc=0.12.1 cutadapt=4.9 trimmomatic=0.39 \
      filtlong=0.3.1 nanoplot=1.41.0 multiqc=1.21 jellyfish=2.2.6 \
      sourmash=4.9.4 -y \
    && conda clean -afy

ENV PATH=/opt/conda/envs/qc/bin:$PATH

ENTRYPOINT ["/bin/bash"]
