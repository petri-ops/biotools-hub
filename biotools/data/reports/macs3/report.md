# MACS3 分析报告

> **Run ID** `20261203_150050_macs3_macs3` · **状态** 成功 · **质控结论** 需关注  
> 工具 `macs3` v3.0.2 · 后端 `local` · 样本 `macs3`  
> 生成时间 2026-12-03T07:00:51+00:00 · 耗时 0.9 秒 · 解释来源 rule_engine

ChIP-seq/ATAC-seq peak calling，输出 narrowPeak、summits 与报告

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 需关注 |
| 触发规则 | 1 条 |
| 核心指标 | 2 项 |

**关键指标**

- peak 数：**66**（参考 >= 1,000）
- summit 数：**66**

**主要结论**

- **peak 数偏少**（warning）：仅检出 66 个 peak。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

ChIP-seq/ATAC-seq peak calling，输出 narrowPeak、summits 与报告

### 1.2 解决什么问题

MACS3面向表观组学、基因组学数据，用于表观遗传分析、变异检测环节。ChIP-seq/ATAC-seq peak calling，输出 narrowPeak、summits 与报告。

### 1.3 核心原理

以命令行调用方式运行，读取bam，产出结果文件；通过 format、genome_size、qvalue、broad、nomodel、extsize 等参数控制处理行为。结果由 peak 数、summit 数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：treatment（bam）、control（bam）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：peaks（file）、summits（file）、xls（file）
4. 结果文件：peaks（peak 区间）、summits（summit 位点）、xls（peak 详细信息）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 表观组学、基因组学 |
| 分析阶段 | 表观遗传分析、变异检测 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://macs3-project.github.io/MACS/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | MACS3 (`macs3`) v3.0.2 |
| 运行 ID | `20261203_150050_macs3_macs3` |
| 样本 | macs3 |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T07:00:50+00:00 |
| 结束时间 | 2026-12-03T07:00:51+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| treatment | `/mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam` | bam | 630.6 KB |

**参数**

| 参数 | 值 |
|---|---|
| `format` | BAM |
| `genome_size` | hs |
| `qvalue` | 0.05 |
| `broad` | False |
| `nomodel` | True |
| `extsize` | 147 |
| `shift` | - |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| peak 数 (`peaks`) | **66** | >= 1,000 | peak 数：从 peaks 提取，参考阈值 >= 1,000，相关规则：peak 数偏少、peak 数异常偏多。 | - |
| summit 数 (`summits`) | **66** | - | summit 数：从 summits 提取。 | - |

### 2.3 规则解读

#### [warning] peak 数偏少

仅检出 66 个 peak。

**建议：** 检查比对率、去重、输入对照、基因组大小与 q 值阈值。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `peaks` | `/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs/macs3_peaks.narrowPeak` | narrowpeak | 4.4 KB | peak 区间 |
| `summits` | `/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs/macs3_summits.bed` | bed | 2.7 KB | summit 位点 |
| `xls` | `/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs/macs3_peaks.xls` | tsv | 6.0 KB | peak 详细信息 |

### 2.5 数据预览

#### `peaks`

不支持预览 .narrowpeak

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_150050_macs3_macs3 --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- ChIP-seq/ATAC-seq peak calling，输出 narrowPeak、summits 与报告
- 适用组学：表观组学、基因组学；适用分析阶段：表观遗传分析、变异检测。

### 3.2 使用边界

- peak 数量依赖测序深度、对照、基因组大小与阈值；需结合 FRiP、信号轨迹与重复性判断。
- 触发「peak 数偏少」时需复核：检查比对率、去重、输入对照、基因组大小与 q 值阈值。
- 触发「peak 数异常偏多」时需复核：检查背景、重复区、黑名单与对照设置；过度宽松的阈值会增加假阳性。

### 3.3 上下游衔接

上游需提供bam输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run macs3 -i treatment=/mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam -p format=BAM -p genome_size=hs -p qvalue=0.05 -p broad=False -p nomodel=True -p extsize=147 --sample macs3 --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3:/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3 -v /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam:/mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam -v /mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam.bai:/mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam.bai -w /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3 quay.io/biocontainers/macs3:3.0.2--py310h397c9d8_2 bash -lc 'if [ -n '"'"''"'"' ]; then
  macs3 callpeak -t /mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam -c  -f BAM -g hs -n macs3 --outdir /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs -q 0.05 --nomodel --extsize 147;
else
  macs3 callpeak -t /mnt/d/1.WorkDir/biotools/practice_runs/macs3/inputs/treatment/SRR1039508_subset.bam -f BAM -g hs -n macs3 --outdir /mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/outputs -q 0.05 --nomodel --extsize 147;
fi'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/macs3/runs/20261203_150050_macs3_macs3/stderr.log`

## 5. 说明与限制

peak 数量依赖测序深度、对照、基因组大小与阈值；需结合 FRiP、信号轨迹与重复性判断。

- 指标由 `macs3` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。