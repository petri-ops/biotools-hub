# Trimmomatic 分析报告

> **Run ID** `20261203_163047_trimmomatic_trimmomatic` · **状态** 成功 · **质控结论** 未通过  
> 工具 `trimmomatic` v0.35 · 后端 `local` · 样本 `trimmomatic`  
> 生成时间 2026-12-03T08:32:02+00:00 · 耗时 74.8 秒 · 解释来源 rule_engine

经典双端/单端 FASTQ 质量修剪与接头去除工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 未通过 |
| 触发规则 | 1 条 |
| 核心指标 | 1 项 |

**关键指标**

- 保留 R1 reads：**0**（参考 >= 0）

**主要结论**

- **无保留 reads**（critical）：修剪后没有保留 reads。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

经典双端/单端 FASTQ 质量修剪与接头去除工具

### 1.2 解决什么问题

Trimmomatic面向基因组学、转录组学数据，用于质控与预处理环节。经典双端/单端 FASTQ 质量修剪与接头去除工具。

### 1.3 核心原理

以命令行调用方式运行，读取fastq，产出结果文件；通过 threads、adapters、window、quality、min_len 等参数控制处理行为。结果由 保留 R1 reads 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：r1（fastq）、r2（fastq）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：r1（file）、r1_unpaired（file）、r2（file）、r2_unpaired（file）
4. 结果文件：r1（修剪后 R1）、r2（修剪后 R2）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、转录组学 |
| 分析阶段 | 质控与预处理 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：http://www.usadellab.org/cms/?page=trimmomatic
- 代码仓库：https://github.com/usadellab/Trimmomatic

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | Trimmomatic (`trimmomatic`) v0.35 |
| 运行 ID | `20261203_163047_trimmomatic_trimmomatic` |
| 样本 | trimmomatic |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T08:30:47+00:00 |
| 结束时间 | 2026-12-03T08:32:02+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| r1 | `/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz` | fastq | 1.3 MB |
| r2 | `/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz` | fastq | 1.6 MB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |
| `adapters` | /usr/local/share/trimmomatic/adapters/TruSeq3-PE.fa |
| `window` | 4 |
| `quality` | 15 |
| `min_len` | 36 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 保留 R1 reads (`kept_r1`) | **0** | >= 0 | 修剪后生成的 R1 文件存在性；实际 reads 数需自行统计 FASTQ 行数。 | - |

### 2.3 规则解读

#### [critical] 无保留 reads

修剪后没有保留 reads。

**建议：** 放宽质量/长度阈值或检查输入格式。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `r1` | `/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R1.fastq.gz` | fastq | 1.3 MB | 修剪后 R1 |
| `r2` | `/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R2.fastq.gz` | fastq | 1.4 MB | 修剪后 R2 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_163047_trimmomatic_trimmomatic --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 经典双端/单端 FASTQ 质量修剪与接头去除工具
- 适用组学：基因组学、转录组学；适用分析阶段：质控与预处理。
- 常见标签：qc、trimming、fastq。

### 3.2 使用边界

- 阈值需按文库类型与测序质量调整。
- 触发「无保留 reads」时需复核：放宽质量/长度阈值或检查输入格式。

### 3.3 上下游衔接

上游需提供fastq输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run trimmomatic -i r1=/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz -i r2=/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz -p threads=2 -p adapters=/usr/local/share/trimmomatic/adapters/TruSeq3-PE.fa -p window=4 -p quality=15 -p min_len=36 --sample trimmomatic --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic:/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic -v /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz -v /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz -w /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic quay.io/biocontainers/trimmomatic:0.35--hdfd78af_8 bash -lc 'if [ -n /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz ]; then
  trimmomatic PE -threads 2 -phred33 /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r2/R2.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R1.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R1_unpaired.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R2.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R2_unpaired.fastq.gz ILLUMINACLIP:/usr/local/share/trimmomatic/adapters/TruSeq3-PE.fa:2:30:10 SLIDINGWINDOW:4:15 MINLEN:36;
else
  trimmomatic SE -threads 2 -phred33 /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/inputs/r1/R1.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/outputs/trimmomatic_trim_R1.fastq.gz ILLUMINACLIP:/usr/local/share/trimmomatic/adapters/TruSeq3-PE.fa:2:30:10 SLIDINGWINDOW:4:15 MINLEN:36;
fi'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/trimmomatic/runs/20261203_163047_trimmomatic_trimmomatic/stderr.log`

## 5. 说明与限制

阈值需按文库类型与测序质量调整。

- 指标由 `trimmomatic` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。