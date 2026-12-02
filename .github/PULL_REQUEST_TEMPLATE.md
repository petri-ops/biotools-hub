## 变更内容

<!-- 一句话说明这个 PR 做什么 -->

## 类型

- [ ] 新增工具目录条目
- [ ] 新增/修改 ToolSpec
- [ ] 运行时/CLI
- [ ] 门户/文档
- [ ] CI/工程化
- [ ] 修复 bug

## 验证

- [ ] `pytest` 通过
- [ ] `biotools catalog validate` 通过
- [ ] `biotools spec validate --all` 通过
- [ ] `biotools portal build --out site` 通过
- [ ] `python scripts/check_test_data_policy.py` 通过

## 真实数据测试

- [ ] 本 PR 涉及工具运行测试，且只使用真实公开小数据
- [ ] 已在 `tools/<id>/tests/real_data.yaml` 记录 URL、sha256、size、license、provenance
- [ ] 未提交任何原始 FASTQ/BAM/VCF/矩阵数据
- [ ] 没有使用随机/合成/手写 fixture 冒充工具输出
- [ ] 如果没有可公开分发的真实数据，已明确标记 `execution: dry_run_only`

数据来源与 accession/DOI：

```text
...
```

实际运行命令与结果摘要：

```text
...
```

## 风险与限制

- 平台/版本/数据库依赖：
- license/再分发限制：
- 对现有目录/spec 的兼容性：
