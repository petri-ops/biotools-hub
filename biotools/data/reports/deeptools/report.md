# deepTools bamCoverage 分析报告

> **Run ID** `20261203_135633_deeptools_deeptools` · **状态** 成功 · **质控结论** 通过  
> 工具 `deeptools` v3.5.5 · 后端 `local` · 样本 `deeptools`  
> 生成时间 2026-12-03T05:56:45+00:00 · 耗时 12.2 秒 · 解释来源 rule_engine

从 BAM 生成标准化覆盖度轨道（BigWig），用于 ChIP/ATAC/RNA 可视化

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 2 项 |

**关键指标**

- 生成的轨道数：**1**（参考 >= 1）
- 轨道文件大小：**17,156**

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

从 BAM 生成标准化覆盖度轨道（BigWig），用于 ChIP/ATAC/RNA 可视化

### 1.2 解决什么问题

deepTools bamCoverage面向表观组学、转录组学数据，用于表观遗传分析、可视化、质控与预处理环节。从 BAM 生成标准化覆盖度轨道（BigWig），用于 ChIP/ATAC/RNA 可视化。

### 1.3 核心原理

以命令行调用方式运行，读取bam，产出结果文件；通过 threads、normalize、bin_size、extend_reads、ignore_duplicates 等参数控制处理行为。结果由 生成的轨道数、轨道文件大小 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：bam（bam）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：bw（file）
4. 结果文件：bw（标准化覆盖度轨道）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 表观组学、转录组学 |
| 分析阶段 | 表观遗传分析、可视化、质控与预处理 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://deeptools.readthedocs.io/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | deepTools bamCoverage (`deeptools`) v3.5.5 |
| 运行 ID | `20261203_135633_deeptools_deeptools` |
| 样本 | deeptools |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T05:56:33+00:00 |
| 结束时间 | 2026-12-03T05:56:45+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| bam | `/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam` | bam | 630.6 KB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |
| `normalize` | RPKM |
| `bin_size` | 50 |
| `extend_reads` | - |
| `ignore_duplicates` | True |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 生成的轨道数 (`tracks`) | **1** | >= 1 | 生成的轨道数：从 *.bw 提取，参考阈值 >= 1，相关规则：未生成覆盖度轨道。 | - |
| 轨道文件大小 (`track_size`) | **17,156** | - | 轨道文件大小：从 *.bw 提取，相关规则：轨道文件异常小。 | bytes |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `bw` | `/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/outputs/deeptools.bw` | bigwig | 16.8 KB | 标准化覆盖度轨道 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_135633_deeptools_deeptools --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 从 BAM 生成标准化覆盖度轨道（BigWig），用于 ChIP/ATAC/RNA 可视化
- 适用组学：表观组学、转录组学；适用分析阶段：表观遗传分析、可视化、质控与预处理。

### 3.2 使用边界

- 覆盖度轨道用于可视化；标准化方法（RPKM/CPM/BPM/SPMR）不可混用比较。
- 触发「未生成覆盖度轨道」时需复核：检查 BAM 索引、染色体命名、binSize 与输出路径权限。
- 触发「轨道文件异常小」时需复核：检查 BAM 是否为空、比对率与参考染色体是否匹配。

### 3.3 上下游衔接

上游需提供bam输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run deeptools -i bam=/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam -p threads=2 -p normalize=RPKM -p bin_size=50 -p ignore_duplicates=True --sample deeptools --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools:/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools -v /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam:/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam -v /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam.bai:/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam.bai -w /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools quay.io/biocontainers/deeptools:3.5.5--pyhdfd78af_0 bash -lc 'bamCoverage -b /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/inputs/bam/SRR1039508_subset.bam -o /mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/outputs/deeptools.bw -p 2 --normalizeUsing RPKM --binSize 50 --ignoreDuplicates'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/deeptools/runs/20261203_135633_deeptools_deeptools/stderr.log`

## 5. 说明与限制

覆盖度轨道用于可视化；标准化方法（RPKM/CPM/BPM/SPMR）不可混用比较。

- 指标由 `deeptools` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。