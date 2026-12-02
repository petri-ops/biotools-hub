# 练习数据：真实公开数据 + 固定校验

目标：让每个工具都有“拿真实数据跑通一次”的路径，同时不让仓库变成数据仓库。

## 1. 设计

```text
biotools/data/datasets/*.yaml     # 数据清单：URL、sha256、size、license、provenance
biotools/data/practice/*.yaml     # 工具练习单：哪个工具、哪个数据集、哪些输入、预期指标
        ↓
biotools data fetch <dataset>      # 下载、校验、解包到 .cache/datasets/
biotools practice prepare <tool>   # 复制到 practice_runs/<tool>/inputs/，生成 README + run.sh
biotools practice run <tool>       # 实际运行并检查预期指标
```

数据本身**不进入 Git**。仓库只保存可审计的清单和校验值。

## 2. 为什么按“格式原型”组织

同一个真实数据集可以服务多个工具：

| 格式 | 数据集 | 可练习工具 |
|---|---|---|
| FASTQ PE | E. coli WGS（ENA DRR205447） | fastqc, fastp, seqkit, cutadapt, megahit |
| FASTA | E. coli K-12 参考基因组 | minimap2, quast, prokka |
| FASTA | SARS-CoV-2 参考基因组 | 格式/组装练习 |
| protein FASTA | SARS-CoV-2 spike | mmseqs2, colabfold |
| GTF | 酵母 Ensembl 113 | 注释/计数练习 |
| 10x MTX | PBMC 3k | scanpy |
| BAM + GTF | airway RNA-seq 子集 | samtools, featurecounts |
| PDB | 1CRN | 结构格式练习 |

这比“每个工具一份数据”更轻、更容易维护；新工具优先复用已有格式数据集。

## 3. 云端数据策略

### 3.1 当前：直接使用公开云源

清单直接指向长期公开的源：

- ENA / SRA：FASTQ
- NCBI RefSeq/GenBank：参考序列、蛋白
- Ensembl FTP：GTF/FASTA
- 10x Genomics：单细胞矩阵
- RCSB PDB：结构
- Bioconductor / GEO：RNA-seq 子集

每次下载都校验：

- `sha256`
- `size_bytes`
- 公开 `https://` URL
- license + provenance（accession/DOI/来源页）

这样不需要自建云存储，也不会把受控数据复制到第三方。

### 3.2 可选：镜像/归档

对于需要长期稳定访问的派生小数据，建议：

1. **Zenodo**：带 DOI、版本化，最适合论文引用。
2. **GitHub Releases**：适合 < 100 MB 的小包，部署简单。
3. **机构 S3/OSS**：适合大文件或内部协作。

清单预留了 `mirrors` 字段；`DatasetManager` 后续会按 `url → mirror` 顺序回退。镜像包也必须记录 sha256。

### 3.3 不做什么

- 不把 FASTQ/BAM/VCF/矩阵提交进 Git。
- 不把临床受控数据、受 GDPR/HIPAA 约束的数据作为公开练习数据。
- 不用随机序列或手写 JSON 冒充工具输出。
- 不承诺“数据永远可用”；清单中的 accession 和校验值用于发现失效。

## 4. 数据清单格式

```yaml
schema_version: "1.0"
id: fastq-pe-ecoli
title: E. coli ST131 WGS paired-end reads
description: ...
format: fastq
omics: [genomics, microbiomics]
stages: [qc_preprocessing, alignment_assembly]
source:
  type: ena
  accession: DRR205447
  url: https://www.ebi.ac.uk/ena/browser/view/DRR205447
  license: "ENA public data"
  provenance: "ENA DRR205447; study PRJDB9189; sample SAMD00200833"
files:
  - name: R1.fastq.gz
    url: https://ftp.sra.ebi.ac.uk/...
    sha256: "64 hex"
    size_bytes: 1390324
    unpack: none
```

`unpack` 支持 `none`、`gzip`、`tar.gz`、`zip`；解包使用安全路径检查。

## 5. 练习单格式

```yaml
schema_version: "1.0"
tool: fastp
dataset: fastq-pe-ecoli
title: fastp：真实双端 FASTQ 质控与修剪
description: ...
inputs:
  - {name: r1, path: R1.fastq.gz, type: file}
  - {name: r2, path: R2.fastq.gz, type: file}
params: {threads: 2}
expect:
  status: success
  metrics:
    after_reads: "after_reads > 0"
    q30_after: "q30_after > 0"
steps:
  - {title: 准备, text: ...}
  - {title: 运行, text: ...}
runtime: short
notes: ...
```

### 多数据集练习

`dataset` 是默认数据集；每个 input 可以用 `dataset` 覆盖，支持两个及以上数据集：

```yaml
tool: minimap2
dataset: fasta-ecoli-reference       # 默认
inputs:
  - {name: reference, path: ecoli_ref.fna, type: file}
  - {name: reads, path: R1.fastq.gz, type: file, dataset: fastq-pe-ecoli}
```

`biotools practice prepare minimap2` 会同时下载/校验两个数据集，把两个输入复制到同一 workspace，并生成完整命令。这样比顶层 `datasets: [A, B]` 更明确，尤其适合“多个 FASTQ + 参考 + GTF/VCF”的工具。

`biotools practice run` 会：

1. 下载并校验数据。
2. 只复制该练习需要的文件到 `practice_runs/<tool>/inputs/`。
3. 生成 `README.md` 和 `run.sh`。
4. 按 spec 运行工具。
5. 用 `expect.metrics` 的安全表达式检查指标，输出 PASS/FAIL。

## 6. 当前覆盖

- 8 个真实公开数据集
- 13 个工具练习包：fastqc、fastp、seqkit、cutadapt、minimap2、quast、megahit、prokka、samtools、featurecounts、scanpy、mmseqs2、colabfold
- 覆盖 50 个真实可运行工具中的 13 个（`demo_qc` 不计）
- 已用真实 E. coli 数据实际跑通 `seqkit`（`num_seqs > 0`, `sum_len > 0`）
- 云端 notebook：12 个（colabfold 标记为 local/HPC；scanpy 仅 Colab）
- 本地部署：CLI、Docker Compose、Dev Container、SSH/SLURM

```bash
biotools practice coverage
```

剩余 37 个工具按数据依赖分四类补齐：

| 类型 | 工具示例 | 需要补充 |
|---|---|---|
| 已有格式可复用 | bwa, hisat2, star, salmon, bedtools, multiqc, nanoplot | 复用 FASTQ/参考/BAM；需要真实输出目录或索引 |
| 需要 count matrix / coldata | deseq2, edger, clusterprofiler, gseapy | 真实公共 RNA-seq 计数矩阵 + 分组表 |
| 需要 VCF / 变异数据 | bcftools, gatk, vep, snpeff, plink2, mageck | 小型真实 BAM/VCF/基因型/筛选计数 |
| 需要专用小数据或数据库 | bismark, methylkit, macs3, squidpy, xcms, kraken2, bracken, metaphlan, busco, cellranger, starsolo, flye, hifiasm, orthofinder | 甲基化/ChIP/空间/质谱/长读长/10x 数据，或最小参考数据库 |

数据库型工具（Kraken2、MetaPhlAn、BUSCO 等）即使输入数据很小，也需要较大的参考库。这类练习会分成：

- `data`: 真实输入小数据；
- `database`: 数据源、版本、大小、下载方式；
- `smoke`: 是否只需要最小数据库做格式/流程验证。

没有可公开小数据的工具不会伪造数据，会在练习状态中明确标记为 `dry_run_only` 或 `database_required`。

## 7. 常用命令

```bash
biotools data list
biotools data show fastq-pe-ecoli
biotools data fetch fastq-pe-ecoli
biotools practice list
biotools practice show fastp
biotools practice prepare fastp
biotools practice run fastp
biotools practice run seqkit --dry-run
biotools practice notebooks          # 生成 Colab/Binder notebook
biotools practice coverage
```

缓存位置：`.cache/datasets/<dataset-id>/`；工作区：`practice_runs/<tool>/`。

## 8. 许可与安全

- 数据许可记录在 `source.license`；使用前请再次核对原始数据条款。
- 不下发密钥、不访问受控数据库；下载只使用公开 URL。
- 练习数据仅用于学习、封装演示与回归测试，不用于临床/生产结论。
- 如果数据源失效，优先更新清单/accession，而不是提交一份来路不明的副本。
