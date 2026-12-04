# MAFFT 分析报告

> **Run ID** `20261204_151627_mafft_mafft` · **状态** 成功 · **质控结论** 通过  
> 工具 `mafft` v7.470 · 后端 `local` · 样本 `mafft`  
> 生成时间 2026-12-04T07:16:27+00:00 · 耗时 0.7 秒 · 解释来源 rule_engine

快速多序列比对，输出对齐 FASTA 与序列数统计

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 2 项 |

**关键指标**

- 序列数：**20**（参考 >= 3）
- 比对长度：**371**

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

快速多序列比对，输出对齐 FASTA 与序列数统计

### 1.2 解决什么问题

MAFFT面向系统发育与比较基因组、基因组学、微生物组学数据，用于比对与组装、系统发育分析环节。快速多序列比对，输出对齐 FASTA 与序列数统计。

### 1.3 核心原理

以命令行调用方式运行，读取fasta，产出结果文件；通过 threads、maxiterate、ep、anysymbol 等参数控制处理行为。结果由 序列数、比对长度 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：fasta（fasta）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：aln（file）、count（file）、length（file）
4. 结果文件：aln（多序列比对结果）、count（序列数）、length（比对长度）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 系统发育与比较基因组、基因组学、微生物组学 |
| 分析阶段 | 比对与组装、系统发育分析 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://mafft.cbrc.jp/alignment/software/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | MAFFT (`mafft`) v7.470 |
| 运行 ID | `20261204_151627_mafft_mafft` |
| 样本 | mafft |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T07:16:27+00:00 |
| 结束时间 | 2026-12-04T07:16:27+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| fasta | `/mnt/d/1.WorkDir/biotools/practice_runs/mafft/inputs/fasta/protein_msa.fa` | fasta | 7.8 KB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |
| `maxiterate` | - |
| `ep` | - |
| `anysymbol` | False |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 序列数 (`sequences`) | **20** | >= 3 | 序列数：从 count 提取，参考阈值 >= 3，相关规则：序列数过少。 | - |
| 比对长度 (`alignment_length`) | **371** | - | 比对长度：从 length 提取，相关规则：比对长度偏短。 | bp |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `aln` | `/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/mafft.aln.fasta` | fasta | 8.1 KB | 多序列比对结果 |
| `count` | `/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/sequence_count.txt` | txt | 3 B | 序列数 |
| `length` | `/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/alignment_length.txt` | txt | 4 B | 比对长度 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_151627_mafft_mafft --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 快速多序列比对，输出对齐 FASTA 与序列数统计
- 适用组学：系统发育与比较基因组、基因组学、微生物组学；适用分析阶段：比对与组装、系统发育分析。

### 3.2 使用边界

- 多序列比对质量需结合 trimAl 修剪、比对可视化与树支持率评估。
- 触发「序列数过少」时需复核：检查 FASTA 输入、去冗余与同源筛选；过少序列不适合系统发育。
- 触发「比对长度偏短」时需复核：检查序列完整性、比对模式与是否包含过短片段。

### 3.3 上下游衔接

上游需提供fasta输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run mafft -i fasta=/mnt/d/1.WorkDir/biotools/practice_runs/mafft/inputs/fasta/protein_msa.fa -p threads=2 -p anysymbol=False --sample mafft --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft:/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft -v /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/mafft/inputs/fasta/protein_msa.fa:/mnt/d/1.WorkDir/biotools/practice_runs/mafft/inputs/fasta/protein_msa.fa -w /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft quay.io/biocontainers/mafft:7.470--h516909a_0 bash -lc 'mafft --auto --thread 2  /mnt/d/1.WorkDir/biotools/practice_runs/mafft/inputs/fasta/protein_msa.fa > /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/mafft.aln.fasta && grep -c '"'"'^>'"'"' /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/mafft.aln.fasta > /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/sequence_count.txt && awk '"'"'BEGIN{s=0;l=0}/^>/{if(n>0 && l>s)s=l;n++;l=0;next}{l+=length($0)}END{if(l>s)s=l;print s}'"'"' /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/mafft.aln.fasta > /mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/outputs/alignment_length.txt'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/mafft/runs/20261204_151627_mafft_mafft/stderr.log`

## 5. 说明与限制

多序列比对质量需结合 trimAl 修剪、比对可视化与树支持率评估。

- 指标由 `mafft` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。