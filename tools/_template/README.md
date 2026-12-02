# Example Tool

> 这是模板，复制为 `tools/<id>/README.md` 后填写。

## 用途

一句话说明工具解决什么问题。

## 安装

```bash
# Bioconda
conda install -c bioconda your-tool

# 容器
docker pull quay.io/biocontainers/your-tool
```

## 输入

| 名称 | 类型 | 格式 | 必填 |
|---|---|---|---|
| reads | file | fastq | 是 |

## 运行

```bash
biotools run example-tool --reads reads.fastq.gz
```

## 输出

- `{sample}.json`：核心指标

## 测试数据

见 `tests/real_data.yaml`。只使用真实公开小数据，记录 URL、sha256、license、provenance。

## 限制

- 依赖版本
- 平台限制
- 不适用场景
