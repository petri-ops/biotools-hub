# 组学与分析阶段分类

## 组学维度

| ID | 名称 | 说明 |
|---|---|---|
| `genomics` | 基因组学 | DNA 序列、变异、组装、注释、群体遗传与 pangenome |
| `transcriptomics` | 转录组学 | RNA-seq、isoform、融合基因、RNA 编辑与表达调控 |
| `single_cell` | 单细胞组学 | scRNA-seq、scATAC-seq、多模态单细胞与轨迹推断 |
| `spatial` | 空间组学 | 空间转录组、空间蛋白组、组织成像与邻域分析 |
| `imaging` | 影像组学与显微成像 | 组织切片、细胞成像、图像分割与表型提取 |
| `epigenomics` | 表观组学 | DNA 甲基化、染色质可及性、组蛋白修饰、3D 基因组 |
| `proteomics` | 蛋白质组学 | 质谱蛋白质组、翻译后修饰、互作组与结构蛋白质组 |
| `metabolomics` | 代谢组学 | LC-MS/GC-MS 非靶向与靶向代谢组、脂质组、代谢流 |
| `lipidomics` | 脂质组学 | 脂质种类鉴定、定量、差异分析与脂质通路 |
| `metagenomics` | 宏基因组学 | 鸟枪法宏基因组、宏转录组、病毒组与功能挖掘 |
| `microbiomics` | 微生物组学 | 16S/ITS 扩增子、菌群多样性、群落统计与生态分析 |
| `multiomics` | 多组学整合 | 多模态数据整合、网络推断、多组学因子分析与联合建模 |
| `immunomics` | 免疫组学 | TCR/BCR 免疫组库、HLA 分型、新抗原与免疫浸润 |
| `pharmacogenomics` | 药物基因组学 | 药物代谢基因型、药物靶点与精准用药 |
| `population_genomics` | 群体遗传学 | GWAS、选择信号、群体结构、亲缘关系与多基因评分 |
| `crispr_screens` | CRISPR 筛选 | 文库设计、sgRNA 计数、基因必需性与组合筛选 |
| `phylogenomics` | 系统发育与比较基因组 | 多序列比对、树推断、直系同源与比较基因组 |
| `structural_biology` | 结构生物学 | 蛋白/核酸结构预测、比对、对接与分子动力学 |
| `systems_biology` | 系统生物学 | 网络、通路、通量、扰动响应与机制建模 |
| `clinical_genomics` | 临床基因组学 | 遗传病诊断、肿瘤精准医学、药物基因组与临床报告 |
| `agricultural_genomics` | 农业基因组学 | 作物/畜禽基因组、育种选择、泛基因组与表型组 |
| `epitranscriptomics` | 表观转录组学 | m6A、RNA 修饰、RNA 结构与 RNA 编辑 |
| `interactomics` | 互作组学 | 蛋白-蛋白、蛋白-DNA、药物-靶点与微生物-宿主互作 |

## 分析阶段

| ID | 名称 | 说明 |
|---|---|---|
| `study_design` | 研究设计与样本规划 | 实验设计、样本量/功效、随机化与批次规划 |
| `data_acquisition` | 数据获取与格式转换 | 公共数据库下载、原始数据转换、元数据整理 |
| `qc_preprocessing` | 质控与预处理 | 原始数据质控、去接头、修剪、去污染、去宿主 |
| `alignment_assembly` | 比对与组装 | 序列比对、de novo 组装、 polishing 与 scaffolding |
| `quantification` | 定量 | 基因/转录本/蛋白/代谢物/菌群丰度定量 |
| `variant_calling` | 变异检测 | SNV/indel、CNV、SV、STR、线粒体与体细胞变异 |
| `variant_annotation` | 变异注释与解读 | 功能注释、致病性预测、临床分级与用药提示 |
| `differential_analysis` | 差异与关联分析 | 差异表达、差异甲基化、差异丰度、GWAS 关联 |
| `functional_analysis` | 功能富集与通路 | GO/KEGG/Reactome 富集、GSEA、网络与机制解释 |
| `epigenomic_analysis` | 表观遗传分析 | peak calling、甲基化 calling、染色质状态、Hi-C |
| `singlecell_analysis` | 单细胞分析 | 细胞质控、整合、聚类、注释、轨迹、通讯、克隆 |
| `spatial_analysis` | 空间分析 | 空间域识别、邻域富集、细胞共定位、去卷积 |
| `microbiome_analysis` | 微生物组分析 | 物种/功能注释、多样性、差异丰度、群落构建 |
| `proteomics_analysis` | 蛋白质组分析 | 肽段/蛋白鉴定、定量、PTM 定位与差异蛋白 |
| `metabolomics_analysis` | 代谢组分析 | 峰检测、对齐、注释、统计与通路映射 |
| `gwas_analysis` | GWAS 与多基因评分 | 关联检验、精细定位、共定位、孟德尔随机化与 PRS |
| `cnv_sv_analysis` | CNV/SV 分析 | 拷贝数、结构变异、融合与复杂重排 |
| `structure_analysis` | 结构与分子建模 | 结构预测、比对、对接、复合物建模与分子动力学 |
| `phylogenetic_analysis` | 系统发育分析 | 多序列比对、树推断、分歧时间与比较基因组 |
| `integration` | 多组学整合 | 跨组学联合降维、因子分析、相似性网络与联合聚类 |
| `network_analysis` | 网络与系统分析 | 共表达网络、PPI、调控网络、网络传播与模块识别 |
| `ml_modeling` | 机器学习与建模 | 特征选择、分类/回归、生存模型、可解释性与验证 |
| `statistical_testing` | 统计检验与建模 | 假设检验、混合模型、贝叶斯、多重校正与功效 |
| `visualization` | 可视化 | 基因组浏览器、热图、火山图、UMAP、空间图与交互图 |
| `reporting` | 报告与交付 | 自动报告、可交互仪表盘、结果归档与复现说明 |
| `workflow_orchestration` | 流程编排 | 流程定义、调度、容器化、云/HPC 执行 |
| `reproducibility` | 环境与可复现性 | 环境锁定、容器、版本管理、基准测试与审计 |
| `data_resource` | 数据库与参考资源 | 序列、变异、表达、结构、通路、药物与元数据资源 |
| `benchmarking` | 基准评测与质量控制 | 真值评估、工具比较、指标基准与不确定性量化 |
| `interpretation` | 结果解读与决策 | 证据分级、生物学解释、临床/育种决策支持 |

## 研究维度

| ID | 名称 | 说明 |
|---|---|---|
| `experimental_design` | 实验设计 | 对照、随机化、分层、混杂控制与样本代表性 |
| `sample_size_power` | 样本量与功效 | 效应量、统计功效、多重比较与资源预算 |
| `batch_effect` | 批次效应 | 批次识别、校正、混杂与过度校正 |
| `normalization` | 归一化 | 测序深度、组成性、技术偏差与尺度选择 |
| `multiple_testing` | 多重检验 | FDR、Bonferroni、置换检验与分层假设 |
| `reproducibility` | 可复现性 | 版本锁定、容器、随机种子、参数与数据血缘 |
| `benchmarking` | 基准评测 | 真值、指标、交叉验证与工具选择 |
| `interpretability` | 可解释性 | 效应量、不确定性、机制证据与因果推断 |
| `clinical_translation` | 临床转化 | 证据分级、指南、报告规范与监管要求 |
| `data_governance` | 数据治理 | 隐私、伦理、访问控制、审计与数据共享 |
