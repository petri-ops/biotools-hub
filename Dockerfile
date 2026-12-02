FROM python:3.12-slim

ARG BIOTOOLS_TOOLS="seqkit"

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends bash curl ca-certificates git bzip2 \
    && rm -rf /var/lib/apt/lists/*

# micromamba for pinned conda/bioconda tools
RUN curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest \
    | tar -xvj -C /usr/local bin/micromamba

COPY . /opt/biotools
WORKDIR /opt/biotools

RUN micromamba create -y -p /opt/conda \
        -c conda-forge -c bioconda \
        python=3.12 pip ${BIOTOOLS_TOOLS} \
    && /opt/conda/bin/python -m pip install --no-cache-dir . \
    && micromamba clean --all --yes

ENV PATH=/opt/conda/bin:$PATH
# Inside this image tools are preinstalled; do not wrap commands in a second
# docker run (there is no Docker daemon inside the image).
ENV BIOTOOLS_DISABLE_CONTAINER=1
ENTRYPOINT ["biotools"]
