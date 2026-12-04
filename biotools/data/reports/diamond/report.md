# DIAMOND 分析报告

> **Run ID** `20261204_083946_diamond_diamond` · **状态** 成功 · **质控结论** 通过  
> 工具 `diamond` v2.2.9 · 后端 `local` · 样本 `diamond`  
> 生成时间 2026-12-04T00:39:47+00:00 · 耗时 0.9 秒 · 解释来源 rule_engine

高速蛋白序列比对与同源搜索工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 命中表：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

高速蛋白序列比对与同源搜索工具

### 1.2 解决什么问题

DIAMOND面向蛋白质组学、基因组学数据，用于功能富集与通路、比对与组装环节。高速蛋白序列比对与同源搜索工具。

### 1.3 核心原理

以命令行调用方式运行，读取fasta，产出结果文件；通过 threads 等参数控制处理行为。结果由 命中表 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：query（fasta）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：hits（file）、log（file）
4. 结果文件：hits（同源命中表）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 蛋白质组学、基因组学 |
| 分析阶段 | 功能富集与通路、比对与组装 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/bbuchfink/diamond
- 代码仓库：https://github.com/bbuchfink/diamond

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | DIAMOND (`diamond`) v2.2.9 |
| 运行 ID | `20261204_083946_diamond_diamond` |
| 样本 | diamond |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T00:39:46+00:00 |
| 结束时间 | 2026-12-04T00:39:47+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| query | `/mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa` | fasta | 1.3 KB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 命中表 (`hit_table`) | **1** | >= 1 | DIAMOND 命中表是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `hits` | `/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/diamond_hits.tsv` | tsv | 38 B | 同源命中表 |

### 2.5 数据预览

#### `hits`

| YP_009724390.1 | YP_009724390.1 | 100 | 0.0 | 
|---|---|---|---|---|

> 仅展示前 0 行，完整结果见上方文件。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_083946_diamond_diamond --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 高速蛋白序列比对与同源搜索工具
- 适用组学：蛋白质组学、基因组学；适用分析阶段：功能富集与通路、比对与组装。
- 常见标签：homology、protein、alignment。

### 3.2 使用边界

- 自比对仅验证流程，无生物学同源意义。
- 触发「未生成命中表」时需复核：检查蛋白 FASTA 与线程参数。

### 3.3 上下游衔接

上游需提供fasta输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run diamond -i query=/mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa -p threads=2 --sample diamond --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond:/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond -v /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa:/mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa -w /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond quay.io/biocontainers/diamond:2.2.9--he361c42_0 bash -lc 'diamond makedb --in /mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa -d /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/ref > /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/makedb.log 2>&1 && diamond blastp -d /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/ref -q /mnt/d/1.WorkDir/biotools/practice_runs/diamond/inputs/query/spike.fa -o /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/diamond_hits.tsv -f 6 qseqid sseqid pident evalue --threads 2 > /mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/outputs/blastp.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/diamond/runs/20261204_083946_diamond_diamond/stderr.log`

## 5. 说明与限制

自比对仅验证流程，无生物学同源意义。

- 指标由 `diamond` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。