# 整合镜像方案（Flavor Images）

## 背景与原则

核心镜像 `ghcr.io/petri-ops/biotools-hub:latest` 是瘦核心：只有 Python、CLI 和 seqkit 演示工具。
其他工具通过 spec 的 `execution.container` 精确调用 biocontainers 镜像——这是现行默认路径，
适合"按需下载、一次一个工具"。

但当一次分析需要连续使用同一领域的多个工具时（例如 QC → 比对 → 定量），
反复拉取镜像、切换环境很麻烦。整合镜像（flavor）把这些工具预装到一个镜像里，
用户 `docker run` 一次即可跑完整流程。

**原则**：
1. **只装已验证工具**：进入 flavor 的工具必须有精确镜像 tag + 真实练习包 + 审计通过（`quality_audit.json` 零 error）。
2. **按领域切分，不做全能镜像**：每个 flavor 对应一组分析阶段，控制体积在 3–8 GB。
3. **版本策略**：flavor 内工具取 bioconda 当前兼容版本（精确版本由每个 spec 的 biocontainers 镜像单独保证）。flavor 是可选加速环境，不替代 spec 的版本锁定。
4. **数据库不入库**：大数据库（Kraken2/BUSCO/VEP 等）仍通过挂载卷提供，不烤进镜像。
5. **与 spec 共存**：flavor 只是可选加速路径；spec 的 `container` 字段不变，CLI 默认仍走单工具容器。

## 可信工具清单（34 个）

来自 `quality_audit.json` 零 error + `practice coverage` 的 41 个练习包中，筛选有精确容器镜像的：

| Flavor | 工具（已验证） | 主要阶段 |
|---|---|---|
| **qc** | fastp, fastqc, cutadapt, trimmomatic, filtlong, nanoplot, multiqc, fastq_screen, jellyfish, sourmash | QC / 预处理 |
| **alignment** | bwa-mem2, bowtie2, minimap2, chromap, spades, megahit, quast, samtools, prokka | 比对 / 组装 |
| **quant** | htseq, stringtie, kallisto, featurecounts, salmon, deeptools | 定量 / 覆盖度 |
| **variant** | bcftools, freebayes, snippy, vcftools, plink, gatk, bwa | 变异 / 群体遗传 |
| **phylo** | mafft, trimal, fasttree, iqtree2, mafft | 多序列比对 / 系统发育 |
| **report** | multiqc, scanpy, seurat | 报告 / 可视化（脚本型除外） |

> 注：`report` flavor 中 scanpy/seurat 是脚本型（无容器），暂不纳入首批 flavor。
> `variant` 中的 gatk/bwa 无练习包（需大型资源），仅列为实现参考，首批不含。

## 已实现的 flavor（3 个）

已发布到 GHCR，tag `2026.12`，CI workflow 自动构建：

| Flavor | 镜像 | Dockerfile | CI |
|---|---|---|---|
| qc | `ghcr.io/petri-ops/biotools-qc:2026.12` | `docker/Dockerfile.qc` | `.github/workflows/flavor-qc.yml` |
| alignment | `ghcr.io/petri-ops/biotools-alignment:2026.12` | `docker/Dockerfile.alignment` | `.github/workflows/flavor-alignment.yml` |
| variant | `ghcr.io/petri-ops/biotools-variant:2026.12` | `docker/Dockerfile.variant` | `.github/workflows/flavor-variant.yml` |

下面保留原方案细节作为参考：

### 1. `qc` — 测序数据与质控
```dockerfile
FROM condaforge/miniforge3:latest
RUN mamba create -n qc -c bioconda -c conda-forge \
      fastp=0.23.4 fastqc=0.12.1 cutadapt=4.9 trimmomatic=0.39 \
      filtlong=0.3.1 nanoplot=1.41.0 multiqc=1.21 jellyfish=2.2.6 \
      sourmash=4.9.4 -y && conda clean -afy
ENV PATH=/opt/conda/envs/qc/bin:$PATH
ENTRYPOINT ["/bin/bash"]
```
flavor 镜像只提供工具环境，不内置 biotools CLI（CLI 留在宿主机，避免版本与依赖冲突）。
体积预估：3–4 GB。

### 2. `alignment` — 比对、组装与注释
```dockerfile
FROM condaforge/miniforge3:latest
RUN mamba create -n align -c bioconda -c conda-forge \
      bwa-mem2=2.3 bowtie2=2.5.5 minimap2=2.28 chromap=0.3.2 \
      spades=4.3.0 megahit=1.2.9 quast=5.2.0 samtools=1.21 prokka=1.14.6 -y \
    && conda clean -afy
ENV PATH=/opt/conda/envs/align/bin:$PATH
```
体积预估：5–6 GB。

### 3. `variant` — 变异检测与群体遗传
```dockerfile
FROM condaforge/miniforge3:latest
RUN mamba create -n variant -c bioconda -c conda-forge \
      bcftools=1.21 freebayes=1.3.10 snippy=4.6.0 vcftools=0.1.17 \
      plink=1.90 samtools=1.21 bwa=0.7.18 -y \
    && conda clean -afy
ENV PATH=/opt/conda/envs/variant/bin:$PATH
```
体积预估：4–5 GB。

## 构建与发布

每个 flavor 一个 Dockerfile：`docker/Dockerfile.<flavor>`，一个 CI workflow `flavor-<name>.yml`，
推送到 `ghcr.io/petri-ops/biotools-<flavor>:<version>`。

构建参数 `BIOTOOLS_FLAVOR_VERSION` 锁定整体版本（如 `2026.12`），便于复现。

## 使用方式

```bash
# 单工具（现行默认）
biotools run fastp -i r1=<fastq> ...

# 领域流程（新 flavor，可选）
docker run --rm -v $PWD/data:/data:ro -v $PWD/runs:/runs \
  ghcr.io/petri-ops/biotools-qc:2026.12 \
  bash -c "fastp ... && fastqc ... && multiqc ..."
```

## 待定

- `quant` / `phylo` flavor 是否纳入首批（取决于需求）。
- 脚本型工具（scanpy/seurat/deseq2）是否单独做一个 `r-python` flavor（需 R/Python 依赖，体积更大）。
- flavor 的 CI 构建时间较长，可能需要单独的 workflow 而非主 CI。
