FROM python:3.12-slim AS core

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

# docker-outside-of-docker variant: adds the Docker CLI so the CLI can launch
# biocontainers images on the host daemon. Requires -v /var/run/docker.sock.
FROM core AS dod
USER root
# Docker CLI only (no daemon); talks to the host socket mounted at runtime.
ARG DOCKER_CLI_VERSION=27.5.1
RUN curl -fsSL "https://download.docker.com/linux/static/stable/x86_64/docker-${DOCKER_CLI_VERSION}.tgz" \
      | tar -xz -C /usr/local/bin --strip-components=1 docker/docker \
    && chmod +x /usr/local/bin/docker
ENV BIOTOOLS_DISABLE_CONTAINER=0
