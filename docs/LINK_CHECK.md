# 目录链接核验

`biotools` 目录中的主页/仓库链接可以用以下脚本批量检查：

```bash
python scripts/check_links.py --out docs/link_check.tsv --workers 20
```

最近一次检查覆盖 403 个 URL（401 个唯一地址），其中 **25 个**返回非 2xx/3xx。原因分三类：

1. **站点主动限制自动化访问**：Bioconductor、ReadTheDocs、10x Genomics（429）、Docker/MaxQuant（SSL 或反爬）等，链接本身通常有效。
2. **机构站点迁移**：已修正 geNomad、CheckV、mixOmics、HLA-HD、pVACseq 等主页。
3. **已失效的项目主页**：已从目录中移除 CRISPRa、FlashFry、BSmap、MS-DIAL、breedR、SPRINT、BOLT-LMM 的失效主页，保留工具条目；使用者应以论文/包管理器/官方文档为准。

完整结果见 [`link_check.tsv`](link_check.tsv)。

> 链接可访问不代表工具仍维护、参数仍有效。正式运行前请核对官方文档、版本与安装方式；`biotools survey` 只负责加速发现，不替代人工核验。
