# HTSeq-count 分析报告

> **Run ID** `20261203_205513_htseq_htseq` · **状态** 成功 · **质控结论** 通过  
> 工具 `htseq` v2.1.2 · 后端 `local` · 样本 `htseq`  
> 生成时间 2026-12-03T12:55:14+00:00 · 耗时 1.2 秒 · 解释来源 rule_engine

从比对 BAM/ SAM 中按基因注释统计 reads 计数

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 计数基因数：**24**（参考 >= 0）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

从比对 BAM/ SAM 中按基因注释统计 reads 计数

### 1.2 解决什么问题

HTSeq-count面向转录组学、基因组学数据，用于定量环节。从比对 BAM/ SAM 中按基因注释统计 reads 计数。

### 1.3 核心原理

以命令行调用方式运行，读取bam、gtf，产出结果文件；通过 stranded 等参数控制处理行为。结果由 计数基因数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：bam（bam）、gtf（gtf）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：counts（file）、log（file）
4. 结果文件：counts（基因计数表）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 转录组学、基因组学 |
| 分析阶段 | 定量 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://htseq.readthedocs.io/
- 代码仓库：https://github.com/htseq/htseq

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | HTSeq-count (`htseq`) v2.1.2 |
| 运行 ID | `20261203_205513_htseq_htseq` |
| 样本 | htseq |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T12:55:13+00:00 |
| 结束时间 | 2026-12-03T12:55:14+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| bam | `/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam` | bam | 630.6 KB |
| gtf | `/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf` | gtf | 262.8 KB |

**参数**

| 参数 | 值 |
|---|---|
| `stranded` | no |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 计数基因数 (`genes_counted`) | **24** | >= 0 | 计数表中的行数，反映注释覆盖的基因数。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `counts` | `/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs/htseq_counts.txt` | tsv | 468 B | 基因计数表 |

### 2.5 数据预览

#### `counts`

| ENSG00000009724 | 38 | 
|---|---|---|
| ENSG00000116649 | 1004 | 
| ENSG00000120942 | 218 | 
| ENSG00000120948 | 2672 | 
| ENSG00000171819 | 4 | 
| ENSG00000171824 | 867 | 
| ENSG00000175262 | 0 | 
| ENSG00000198793 | 1542 | 
| ENSG00000207213 | 0 | 
| ENSG00000207451 | 0 | 
| ENSG00000215785 | 0 | 

> 仅展示前 10 行，完整结果见上方文件。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_205513_htseq_htseq --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 从比对 BAM/ SAM 中按基因注释统计 reads 计数
- 适用组学：转录组学、基因组学；适用分析阶段：定量。
- 常见标签：counting、rna-seq。

### 3.2 使用边界

- 计数受注释版本、链特异性与多重比对处理影响。
- 触发「未生成基因计数」时需复核：检查 BAM 排序方式、GTF 格式与链特异性参数。

### 3.3 上下游衔接

上游需提供bam、gtf输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run htseq -i bam=/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam -i gtf=/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf -p stranded=no --sample htseq --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq:/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq -v /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam:/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam -v /mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam.bai:/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam.bai -v /mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf:/mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf -w /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq quay.io/biocontainers/htseq:2.1.2--py311h0e292b2_3 bash -lc 'htseq-count -f bam -r pos -s no -t exon -i gene_id /mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/bam/SRR1039508_subset.bam /mnt/d/1.WorkDir/biotools/practice_runs/htseq/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf > /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs/htseq_counts.txt 2> /mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/outputs/htseq.log'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/htseq/runs/20261203_205513_htseq_htseq/stderr.log`

## 5. 说明与限制

计数受注释版本、链特异性与多重比对处理影响。

- 指标由 `htseq` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。