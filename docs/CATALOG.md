# 生信工具全景目录

共 **363** 个工具条目，覆盖 **23** 个组学维度、**30** 个分析阶段；其中 **51** 个带有可运行的标准封装。

> 本目录是调研与封装入口，不替代工具官方文档。`wrapper=runnable` 表示存在 `registry/specs/<id>.yaml`，可在本地/SSH/SLURM 后端执行并生成解读报告。

## 统计

| 维度 | 数量 |
|---|---|
| 工具总数 | 363 |
| 可运行封装 | 51 |
| CLI / Library / Workflow / Web / Resource | 201 / 111 / 19 / 3 / 29 |

## 组学覆盖概览

| 组学 | 工具数 | 覆盖阶段数 | 主要阶段 |
|---|---|---|---|
| 基因组学 (`genomics`) | 118 | 24 | 质控与预处理 (28)、比对与组装 (26)、变异注释与解读 (19)、基准评测与质量控制 (19)、CNV/SV 分析 (15) |
| 转录组学 (`transcriptomics`) | 80 | 24 | 定量 (21)、质控与预处理 (17)、可视化 (17)、差异与关联分析 (11)、比对与组装 (10) |
| 单细胞组学 (`single_cell`) | 47 | 17 | 单细胞分析 (24)、可视化 (13)、定量 (11)、多组学整合 (10)、质控与预处理 (9) |
| 空间组学 (`spatial`) | 18 | 10 | 空间分析 (11)、多组学整合 (6)、可视化 (6)、机器学习与建模 (5)、差异与关联分析 (4) |
| 影像组学与显微成像 (`imaging`) | 2 | 2 | 空间分析 (2)、机器学习与建模 (2) |
| 表观组学 (`epigenomics`) | 41 | 19 | 表观遗传分析 (22)、质控与预处理 (13)、可视化 (11)、比对与组装 (9)、差异与关联分析 (7) |
| 蛋白质组学 (`proteomics`) | 29 | 19 | 蛋白质组分析 (13)、定量 (6)、数据库与参考资源 (6)、差异与关联分析 (5)、代谢组分析 (5) |
| 代谢组学 (`metabolomics`) | 18 | 15 | 代谢组分析 (11)、定量 (5)、蛋白质组分析 (5)、数据获取与格式转换 (4)、机器学习与建模 (4) |
| 脂质组学 (`lipidomics`) | 2 | 5 | 代谢组分析 (2)、定量 (1)、差异与关联分析 (1)、功能富集与通路 (1)、可视化 (1) |
| 宏基因组学 (`metagenomics`) | 52 | 15 | 微生物组分析 (18)、质控与预处理 (16)、功能富集与通路 (15)、基准评测与质量控制 (10)、比对与组装 (7) |
| 微生物组学 (`microbiomics`) | 24 | 16 | 微生物组分析 (11)、系统发育分析 (7)、质控与预处理 (6)、定量 (5)、统计检验与建模 (4) |
| 多组学整合 (`multiomics`) | 59 | 17 | 可视化 (23)、机器学习与建模 (14)、功能富集与通路 (13)、环境与可复现性 (13)、多组学整合 (11) |
| 免疫组学 (`immunomics`) | 15 | 11 | 单细胞分析 (8)、结果解读与决策 (6)、多组学整合 (4)、定量 (3)、变异检测 (3) |
| 药物基因组学 (`pharmacogenomics`) | 9 | 8 | 结果解读与决策 (5)、结构与分子建模 (4)、机器学习与建模 (4)、变异注释与解读 (3)、报告与交付 (2) |
| 群体遗传学 (`population_genomics`) | 31 | 15 | GWAS 与多基因评分 (22)、质控与预处理 (8)、机器学习与建模 (6)、比对与组装 (4)、变异注释与解读 (4) |
| CRISPR 筛选 (`crispr_screens`) | 8 | 7 | 差异与关联分析 (6)、结果解读与决策 (4)、研究设计与样本规划 (1)、质控与预处理 (1)、功能富集与通路 (1) |
| 系统发育与比较基因组 (`phylogenomics`) | 11 | 8 | 系统发育分析 (10)、多组学整合 (3)、统计检验与建模 (3)、比对与组装 (2)、功能富集与通路 (2) |
| 结构生物学 (`structural_biology`) | 14 | 6 | 结构与分子建模 (14)、机器学习与建模 (10)、数据库与参考资源 (2)、数据获取与格式转换 (1)、可视化 (1) |
| 系统生物学 (`systems_biology`) | 10 | 7 | 网络与系统分析 (7)、功能富集与通路 (6)、可视化 (5)、数据库与参考资源 (4)、多组学整合 (1) |
| 临床基因组学 (`clinical_genomics`) | 51 | 16 | CNV/SV 分析 (16)、结果解读与决策 (16)、变异注释与解读 (15)、变异检测 (13)、数据库与参考资源 (6) |
| 农业基因组学 (`agricultural_genomics`) | 4 | 4 | 机器学习与建模 (4)、GWAS 与多基因评分 (3)、研究设计与样本规划 (2)、统计检验与建模 (2) |
| 表观转录组学 (`epitranscriptomics`) | 2 | 2 | 变异检测 (2)、变异注释与解读 (1) |
| 互作组学 (`interactomics`) | 1 | 2 | 结构与分子建模 (1)、机器学习与建模 (1) |

完整组学×阶段矩阵见 [`catalog_matrix.tsv`](catalog_matrix.tsv)。

## 域清单

### crispr_screens（8）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [BAGEL2](https://github.com/hart-lab/bagel) (`bagel2`) | 基于贝叶斯模型的 CRISPR 筛选基因必需性评分 | CRISPR 筛选 | 差异与关联分析、结果解读与决策 | cli | None |
| [Chronos](https://github.com/broadinstitute/chronos) (`chronos`) | 基于细胞群体动态模型的 CRISPR 筛选基因必需性推断 | CRISPR 筛选 | 差异与关联分析、机器学习与建模 | cli | None |
| CRISPRa (`crispra`) | CRISPR 激活筛选分析流程，支持 sgRNA 计数与靶基因排序 | CRISPR 筛选 | 差异与关联分析 | workflow | None |
| [drugZ](https://github.com/hart-lab/drugz) (`drugz`) | 基于 CRISPR 筛选的基因-药物协同/拮抗效应分析 | CRISPR 筛选、药物基因组学 | 差异与关联分析、结果解读与决策 | cli | None |
| FlashFry (`flashfry`) | 高效 sgRNA 设计、脱靶评估与文库构建 | CRISPR 筛选 | 研究设计与样本规划 | cli | None |
| [JACKS](https://github.com/felicityallen/JACKS) (`jacks`) | 从 CRISPR 筛选中推断 sgRNA 敲除效率与基因效应 | CRISPR 筛选 | 差异与关联分析、结果解读与决策 | cli | None |
| [MAGeCK](https://sourceforge.net/projects/mageck/) (`mageck`) | CRISPR 敲除/激活筛选的 sgRNA 计数、基因排序与必需性分析 | CRISPR 筛选、基因组学 | 差异与关联分析、功能富集与通路、结果解读与决策 | cli | runnable |
| [MAGeCK-VISPR](https://bitbucket.org/liulab/mageck-vispr) (`mageck-vispr`) | MAGeCK 的可视化与质控流程，生成筛选分析报告 | CRISPR 筛选 | 质控与预处理、报告与交付 | workflow | None |

### databases（25）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [AlphaFold DB](https://alphafold.ebi.ac.uk/) (`alphafold_db`) | DeepMind 预测的蛋白结构数据库，覆盖数百万蛋白 | 结构生物学、蛋白质组学 | 数据库与参考资源、结构与分子建模 | resource | None |
| [cBioPortal](https://www.cbioportal.org/) (`cbioportal`) | 癌症基因组数据可视化与探索平台，整合 TCGA/ICGC 等队列 | 临床基因组学、多组学整合 | 数据库与参考资源、可视化、结果解读与决策 | resource | None |
| [CELLxGENE](https://cellxgene.cziscience.com/) (`cellxgene`) | 单细胞数据探索、下载与标准化门户 | 单细胞组学、空间组学 | 数据库与参考资源、数据获取与格式转换、可视化 | resource | None |
| [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) (`clinvar`) | 临床变异-疾病关联与致病性解读的公共数据库 | 临床基因组学 | 数据库与参考资源、变异注释与解读、结果解读与决策 | resource | None |
| [COSMIC](https://cancer.sanger.ac.uk/cosmic) (`cosmic`) | 癌症体细胞突变与临床相关变异数据库 | 临床基因组学、基因组学 | 数据库与参考资源、变异注释与解读、结果解读与决策 | resource | None |
| [dbSNP](https://www.ncbi.nlm.nih.gov/snp/) (`dbsnp`) | 单核苷酸变异与短 indel 的公共目录 | 基因组学、群体遗传学 | 数据库与参考资源、变异注释与解读 | resource | None |
| [ENA](https://www.ebi.ac.uk/ena/) (`ena`) | 欧洲核苷酸档案馆，提供原始测序数据与元数据 | 基因组学、转录组学、宏基因组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [Ensembl](https://www.ensembl.org/) (`ensembl`) | 脊椎动物基因组注释、比较基因组与变异资源 | 基因组学、转录组学 | 数据库与参考资源、变异注释与解读 | resource | None |
| [GDC](https://gdc.cancer.gov/) (`gdc`) | NCI 基因组数据共享平台，提供 TCGA 等癌症多组学数据 | 临床基因组学、多组学整合、基因组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [Gene Ontology](https://geneontology.org/) (`go`) | 基因本体与注释资源，支持功能富集与语义分析 | 多组学整合、基因组学、转录组学 | 数据库与参考资源、功能富集与通路 | resource | None |
| [GEO](https://www.ncbi.nlm.nih.gov/geo/) (`geo`) | 基因表达综合数据库，收录芯片/RNA-seq/单细胞表达数据 | 转录组学、单细胞组学、表观组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [gnomAD](https://gnomad.broadinstitute.org/) (`gnomad`) | 大规模人群等位基因频率与变异约束资源 | 群体遗传学、临床基因组学 | 数据库与参考资源、变异注释与解读、结果解读与决策 | resource | None |
| [GTDB](https://gtdb.ecogenomic.org/) (`gtdb`) | 基因组分类数据库，提供标准化原核分类与参考树 | 宏基因组学、微生物组学 | 数据库与参考资源、变异注释与解读 | resource | None |
| [GTEx](https://gtexportal.org/) (`gtex`) | 人类多组织基因表达与 eQTL 资源 | 转录组学、群体遗传学、多组学整合 | 数据库与参考资源、GWAS 与多基因评分 | resource | None |
| [Human Cell Atlas](https://www.humancellatlas.org/) (`hca`) | 人类细胞图谱，整合单细胞转录组与空间数据 | 单细胞组学、空间组学、转录组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [KEGG](https://www.kegg.jp/) (`kegg`) | 京都基因与基因组百科全书，提供通路、疾病与药物资源 | 多组学整合、系统生物学 | 数据库与参考资源、功能富集与通路 | resource | None |
| [MetaboLights](https://www.ebi.ac.uk/metabolights/) (`metabolights`) | 代谢组学实验数据与元数据公共仓库 | 代谢组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [MGnify](https://www.ebi.ac.uk/metagenomics/) (`mgnify`) | 宏基因组/微生物组数据与分析结果资源 | 宏基因组学、微生物组学 | 数据库与参考资源、微生物组分析 | resource | None |
| [NCBI](https://www.ncbi.nlm.nih.gov/) (`ncbi`) | 美国国家生物技术信息中心，提供序列、变异、文献与 SRA 等资源 | 基因组学、转录组学、宏基因组学、多组学整合 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [PDB](https://www.rcsb.org/) (`pdb`) | 实验解析的生物大分子三维结构数据库 | 结构生物学、蛋白质组学 | 数据库与参考资源、结构与分子建模 | resource | None |
| [PRIDE](https://www.ebi.ac.uk/pride/) (`pride`) | 蛋白质组学原始数据与鉴定结果的主要公共仓库 | 蛋白质组学 | 数据库与参考资源、数据获取与格式转换 | resource | None |
| [Reactome](https://reactome.org/) (`reactome`) | 人工审编的通路数据库，支持富集、网络与可视化 | 多组学整合、系统生物学 | 数据库与参考资源、功能富集与通路 | resource | None |
| [RefSeq](https://www.ncbi.nlm.nih.gov/refseq/) (`refseq`) | NCBI 非冗余参考序列数据库，覆盖基因组/转录本/蛋白 | 基因组学、转录组学、蛋白质组学 | 数据库与参考资源、变异注释与解读 | resource | None |
| [STRING](https://string-db.org/) (`string`) | 蛋白-蛋白互作与功能关联数据库，覆盖多物种 | 蛋白质组学、系统生物学 | 数据库与参考资源、网络与系统分析 | resource | None |
| [UCSC Genome Browser](https://genome.ucsc.edu/) (`ucsc`) | 基因组浏览器与参考序列/注释资源，支持多物种可视化 | 基因组学、表观组学、转录组学 | 数据库与参考资源、可视化 | resource | None |

### epigenomics（24）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [ArchR](https://www.archrproject.com/) (`archr`) | 大规模单细胞 ATAC-seq 分析框架，覆盖 QC、聚类、peak 与轨迹 | 单细胞组学、表观组学 | 单细胞分析、表观遗传分析、可视化 | library | None |
| [Bismark](https://github.com/FelixKrueger/Bismark) (`bismark`) | Bisulfite-seq 比对与 DNA 甲基化 calling 的经典流程 | 表观组学 | 比对与组装、表观遗传分析、定量 | cli | runnable |
| BSMap (`bsmap`) | Bisulfite-seq 比对与甲基化水平估计工具 | 表观组学 | 比对与组装、表观遗传分析 | cli | None |
| [bsseq](https://bioconductor.org/packages/bsseq/) (`bsseq`) | Bisulfite-seq 数据存储、平滑与差异甲基化统计框架 | 表观组学 | 表观遗传分析、差异与关联分析、统计检验与建模 | library | None |
| [bwameth](https://github.com/brentp/bwa-meth) (`bwameth`) | 基于 BWA-MEM 的 bisulfite 比对器，速度快、兼容性好 | 表观组学 | 比对与组装 | cli | None |
| [ChAMP](https://bioconductor.org/packages/ChAMP/) (`champ`) | Illumina 甲基化芯片的综合分析流程与批处理接口 | 表观组学 | 质控与预处理、差异与关联分析、功能富集与通路 | library | None |
| [ChIPseeker](https://bioconductor.org/packages/ChIPseeker/) (`chipseeker`) | peak 注释、基因组分布与富集分析 | 表观组学 | 表观遗传分析、功能富集与通路、可视化 | library | None |
| [Chromap](https://github.com/haowenz/chromap) (`chromap`) | 快速染色质-profiling 比对器，支持 ATAC/ChIP/Hi-C | 表观组学、基因组学 | 比对与组装 | cli | None |
| [cooler](https://open2c.github.io/cooler/) (`cooler`) | 多分辨率 Hi-C contact matrix 的存储格式与命令行工具 | 表观组学 | 表观遗传分析、可视化、数据获取与格式转换 | cli | None |
| [cooltools](https://cooltools.readthedocs.io/) (`cooltools`) | Hi-C 特征分析工具集，覆盖 compartment、TAD、loop 与绝缘 | 表观组学 | 表观遗传分析、可视化 | library | None |
| [deepTools](https://deeptools.readthedocs.io/) (`deeptools`) | 覆盖度、相关性、热图与 motif 富集的表观组分析工具集 | 表观组学、转录组学 | 表观遗传分析、可视化、质控与预处理 | cli | runnable |
| [dmrseq](https://bioconductor.org/packages/dmrseq/) (`dmrseq`) | 基于广义线性模型的差异甲基化区域检测与注释 | 表观组学 | 差异与关联分析、表观遗传分析 | library | None |
| [Genrich](https://github.com/jsh58/Genrich) (`genrich`) | 面向 ATAC-seq/ChIP-seq 的 peak calling，支持多重复合并 | 表观组学 | 表观遗传分析 | cli | None |
| [HiCExplorer](https://hicexplorer.readthedocs.io/) (`hicexplorer`) | Hi-C 数据处理、校正、TAD/compartment 分析与可视化套件 | 表观组学 | 表观遗传分析、可视化 | cli | None |
| [HOMER](http://homer.ucsd.edu/homer/) (`homer`) | motif 发现、peak 注释、ChIP/ATAC 分析与基因组工具套件 | 表观组学、基因组学 | 表观遗传分析、功能富集与通路 | cli | None |
| [Juicer](https://github.com/aidenlab/juicer) (`juicer`) | Hi-C 数据比对、去重与 contact map 生成的经典流程 | 表观组学 | 比对与组装、表观遗传分析 | workflow | None |
| [MACS3](https://macs3-project.github.io/MACS/) (`macs3`) | ChIP-seq/ATAC-seq peak calling 的事实标准，支持多种模型 | 表观组学、基因组学 | 表观遗传分析、变异检测 | cli | runnable |
| [methylKit](https://bioconductor.org/packages/methylKit/) (`methylkit`) | Bisulfite-seq 甲基化差异分析、聚类与注释的 R 工具包 | 表观组学 | 表观遗传分析、差异与关联分析、可视化 | library | runnable |
| [minfi](https://bioconductor.org/packages/minfi/) (`minfi`) | Illumina 450K/EPIC 甲基化芯片的预处理、QC 与差异分析 | 表观组学 | 质控与预处理、表观遗传分析、差异与关联分析 | library | None |
| [Mustache](https://github.com/ay-lab/mustache) (`mustache`) | 多尺度 Hi-C 结构变异与 loop 检测 | 表观组学 | 表观遗传分析、CNV/SV 分析 | cli | None |
| [pairtools](https://pairtools.readthedocs.io/) (`pairtools`) | Hi-C/Micro-C 配对读长的解析、过滤、排序与统计 | 表观组学 | 比对与组装、质控与预处理、表观遗传分析 | cli | None |
| [Phantom Peak Qualtools](https://github.com/kundajelab/phantompeakqualtools) (`phantompeakqualtools`) | ChIP-seq 质量指标（NSC/RSC）与片段长度估计 | 表观组学 | 质控与预处理、基准评测与质量控制 | cli | None |
| [SeSAMe](https://bioconductor.org/packages/sesame/) (`sesame`) | Illumina 甲基化芯片的预处理、QC、归一化与拷贝数分析 | 表观组学 | 质控与预处理、表观遗传分析 | library | None |
| [Signac](https://stuartlab.org/signac/) (`signac`) | Seurat 生态的单细胞 ATAC-seq/多组学染色质分析工具 | 单细胞组学、表观组学 | 单细胞分析、表观遗传分析、多组学整合 | library | None |

### genomics_assembly（25）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Bandage](https://github.com/rrwick/Bandage) (`bandage`) | 组装图可视化与 GFA 交互浏览工具 | 基因组学、宏基因组学 | 可视化 | cli | None |
| [BUSCO](https://busco.ezlab.org/) (`busco`) | 基于保守单拷贝直系同源基因评估组装/注释完整性 | 基因组学、转录组学 | 基准评测与质量控制、质控与预处理 | cli | runnable |
| [Canu](https://github.com/marbl/canu) (`canu`) | 长读长组装器，适合高噪声 Nanopore/PacBio 数据 | 基因组学 | 比对与组装 | cli | None |
| [compleasm](https://github.com/huangnengCSU/compleasm) (`compleasm`) | 快速 BUSCO 兼容的组装完整性评估工具 | 基因组学 | 基准评测与质量控制 | cli | None |
| [Flye](https://github.com/fenderglass/Flye) (`flye`) | 长读长 de novo 组装器，支持 Nanopore/PacBio/HiFi 与元组装 | 基因组学、宏基因组学 | 比对与组装 | cli | runnable |
| [GenomeScope 2.0](https://github.com/tbenavi1/genomescope2.0) (`genomescope2`) | 从 k-mer 分布估计基因组大小、杂合度与重复比例 | 基因组学 | 研究设计与样本规划、基准评测与质量控制 | cli | None |
| [Hifiasm](https://github.com/chhylp123/hifiasm) (`hifiasm`) | 基于 HiFi 读长的高质量单倍型解析组装器，支持 Hi-C 定相 | 基因组学 | 比对与组装 | cli | runnable |
| [Jellyfish](https://github.com/gmarcais/Jellyfish) (`jellyfish`) | 快速 k-mer 计数与统计，用于基因组特征与组装评估 | 基因组学 | 质控与预处理、基准评测与质量控制 | cli | None |
| [KMC](https://github.com/refresh-bio/KMC) (`kmc`) | 高性能 k-mer 计数工具，适合大规模基因组与宏基因组 | 基因组学、宏基因组学 | 质控与预处理、基准评测与质量控制 | cli | None |
| [LINKS](https://github.com/warrenlr/LINKS) (`links`) | 利用长读长或配对读长进行基因组 scaffolding | 基因组学 | 比对与组装 | cli | None |
| [Medaka](https://github.com/nanoporetech/medaka) (`medaka`) | Nanopore 组装/共识序列的神经网络 polishing 工具 | 基因组学 | 比对与组装 | cli | None |
| [Merqury](https://github.com/marbl/merqury) (`merqury`) | 基于 k-mer 的组装质量、QV 与 completeness 评估 | 基因组学 | 基准评测与质量控制 | cli | None |
| [Minigraph-Cactus](https://github.com/ComparativeGenomicsToolkit/cactus) (`minigraph-cactus`) | 构建变异图/泛基因组，支持从单倍型组装到 pangenome 图 | 基因组学、群体遗传学 | 比对与组装、多组学整合 | workflow | None |
| [NextDenovo](https://github.com/Nextomics/NextDenovo) (`nextdenovo`) | 面向 Nanopore/PacBio 的纠错与组装流程 | 基因组学 | 比对与组装 | cli | None |
| [ODGI](https://github.com/pangenome/odgi) (`odgi`) | 泛基因组图的高效表示、操作、统计与可视化 | 基因组学、群体遗传学 | 比对与组装、可视化 | cli | None |
| [PGGb](https://github.com/pangenome/pggb) (`pggb`) | 基于 pangenome graph 的多样本序列图构建流程 | 基因组学、群体遗传学 | 比对与组装、多组学整合 | workflow | None |
| [Pilon](https://github.com/broadinstitute/pilon) (`pilon`) | 利用短读长对组装进行纠错与 gap 填补 | 基因组学 | 比对与组装 | cli | None |
| [QUAST](https://github.com/ablab/quast) (`quast`) | 基因组组装质量评估，统计 contig/N50/错配等指标 | 基因组学、宏基因组学 | 基准评测与质量控制、质控与预处理 | cli | runnable |
| [Racon](https://github.com/lbcb-sci/racon) (`racon`) | 利用长读长对组装进行快速共识纠错 | 基因组学 | 比对与组装 | cli | None |
| [RagTag](https://github.com/malonge/RagTag) (`ragtag`) | 基于参考序列的 contig 定向、排序与 scaffolding | 基因组学 | 比对与组装 | cli | None |
| [Raven](https://github.com/lbcb-sci/raven) (`raven`) | 快速长读长组装器，以低内存与高 contiguity 为特点 | 基因组学 | 比对与组装 | cli | None |
| [SALSA](https://github.com/marbl/SALSA) (`salsa`) | 基于 Hi-C 的 scaffold 纠错与染色体级组装 | 基因组学 | 比对与组装 | cli | None |
| [SPAdes](https://github.com/ablab/spades) (`spades`) | 短读长 de novo 组装器，含 isolate、meta、rna 等多种模式 | 基因组学、宏基因组学、转录组学 | 比对与组装 | cli | None |
| [wtdbg2](https://github.com/ruanjue/wtdbg2) (`wtdbg2`) | 基于模糊布鲁因图的快速长读长组装器 | 基因组学 | 比对与组装 | cli | None |
| [Yak](https://github.com/lh3/yak) (`yak`) | 基于 k-mer 的组装质量评估与 QV 估计 | 基因组学 | 基准评测与质量控制 | cli | None |

### genomics_variants（36）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [AlphaMissense](https://github.com/google-deepmind/alphamissense) (`alphamissense`) | DeepMind 的错义变异致病性预测资源与模型 | 临床基因组学、基因组学 | 变异注释与解读、结果解读与决策 | resource | None |
| [ANNOVAR](https://annovar.openbioinformatics.org/) (`annovar`) | 变异注释工具，覆盖基因、区域、保守性与数据库注释 | 基因组学、临床基因组学 | 变异注释与解读 | cli | None |
| [BCFtools](https://samtools.github.io/bcftools/) (`bcftools`) | VCF/BCF 变异处理工具集，支持 mpileup/call、过滤、统计与注释 | 基因组学、临床基因组学、群体遗传学 | 变异检测、变异注释与解读、质控与预处理 | cli | runnable |
| [BEDTools](https://bedtools.readthedocs.io/) (`bedtools`) | 基因组区间运算工具集，覆盖 intersect、merge、coverage 等 | 基因组学、表观组学、转录组学 | 比对与组装、表观遗传分析、变异注释与解读 | cli | runnable |
| [Bowtie 2](https://bowtie-bio.sourceforge.net/bowtie2/) (`bowtie2`) | 短读长比对器，适合较长短读长与已有 Bowtie 生态的流程 | 基因组学、转录组学、表观组学 | 比对与组装 | cli | None |
| [BWA](https://github.com/lh3/bwa) (`bwa`) | Burrows-Wheeler 短读长比对器，DNA-seq 比对的事实标准之一 | 基因组学、临床基因组学、群体遗传学 | 比对与组装 | cli | runnable |
| [BWA-MEM2](https://github.com/bwa-mem2/bwa-mem2) (`bwa-mem2`) | BWA-MEM 的加速实现，兼容命令行并显著缩短比对时间 | 基因组学 | 比对与组装 | cli | None |
| [CADD](https://cadd.bihealth.org/) (`cadd`) | 整合多类证据的变异有害性评分资源与离线工具 | 基因组学、临床基因组学 | 变异注释与解读、结果解读与决策 | resource | None |
| [cn.MOPS](https://bioconductor.org/packages/cn.mops/) (`cn_mops`) | 基于泊松混合模型的拷贝数变异检测，支持多样本 | 基因组学、临床基因组学 | CNV/SV 分析 | library | None |
| [CNVkit](https://cnvkit.readthedocs.io/) (`cnvkit`) | 基于捕获/全基因组测序的拷贝数变异检测与可视化 | 基因组学、临床基因组学 | CNV/SV 分析 | cli | None |
| [Control-FREEC](https://github.com/BoevaLab/FREEC) (`control-freec`) | 肿瘤拷贝数与杂合性缺失检测，支持配对/非配对样本 | 基因组学、临床基因组学 | CNV/SV 分析 | cli | None |
| [CuteSV](https://github.com/tjiangHIT/cuteSV) (`cutesv`) | 长读长结构变异检测，兼顾精度、速度与 SV 类型覆盖 | 基因组学 | CNV/SV 分析 | cli | None |
| [DeepVariant](https://github.com/google/deepvariant) (`deepvariant`) | 基于深度学习的 germline 变异检测器，Google 开源 | 基因组学、临床基因组学 | 变异检测 | cli | None |
| [DELLY](https://github.com/dellytools/delly) (`delly`) | 整合双端与分裂读长的结构变异检测器，支持 germline/somatic | 基因组学、临床基因组学 | CNV/SV 分析 | cli | None |
| [Ensembl VEP](https://www.ensembl.org/info/docs/tools/vep/index.html) (`vep`) | 变异功能注释与后果预测，支持缓存、插件与临床注释 | 基因组学、临床基因组学、群体遗传学 | 变异注释与解读 | cli | runnable |
| [ExpansionHunter](https://github.com/Illumina/ExpansionHunter) (`expansionhunter`) | 从短读长测序中估计短串联重复扩增 | 临床基因组学、基因组学 | 变异检测、变异注释与解读 | cli | None |
| [FACETS](https://github.com/mskcc/facets) (`facets`) | 肿瘤拷贝数与等位特异的拷贝数分析，联合正常污染估计 | 临床基因组学、基因组学 | CNV/SV 分析 | library | None |
| [FreeBayes](https://github.com/freebayes/freebayes) (`freebayes`) | 贝叶斯单体型变异检测器，适合多样本与无参考面板场景 | 基因组学 | 变异检测 | cli | None |
| [GATK](https://gatk.broadinstitute.org/) (`gatk`) | Broad 基因组分析工具包，HaplotypeCaller 等变异检测流程的行业标准 | 基因组学、临床基因组学 | 变异检测、质控与预处理 | cli | runnable |
| [ichorCNA](https://github.com/broadinstitute/ichorCNA) (`ichorcna`) | 从低覆盖 WGS/ctDNA 数据估计肿瘤分数与拷贝数 | 临床基因组学、基因组学 | CNV/SV 分析 | library | None |
| [InterVar](https://github.com/WGLab/InterVar) (`intervar`) | 按 ACMG/AMP 指南对临床变异进行自动分级与解读 | 临床基因组学、基因组学 | 变异注释与解读、结果解读与决策 | cli | None |
| [LUMPY](https://github.com/arq5x/lumpy-sv) (`lumpy`) | 概率框架结构变异检测器，常与 smoove 组合使用 | 基因组学 | CNV/SV 分析 | cli | None |
| [Manta](https://github.com/Illumina/manta) (`manta`) | 快速结构变异与 indel 检测器，Illumina 官方流程组件 | 基因组学、临床基因组学 | CNV/SV 分析 | cli | None |
| [Minimap2](https://github.com/lh3/minimap2) (`minimap2`) | 长读长与 spliced 比对器，Nanopore/PacBio/HiFi 分析核心工具 | 基因组学、转录组学 | 比对与组装、定量 | cli | runnable |
| [Mutect2](https://gatk.broadinstitute.org/hc/en-us/articles/360037593851-Mutect2) (`mutect2`) | GATK 中的 somatic SNV/indel 检测器，肿瘤-正常配对分析常用 | 基因组学、临床基因组学 | 变异检测 | cli | None |
| [PureCN](https://bioconductor.org/packages/PureCN/) (`purecn`) | 肿瘤纯度、倍性与克隆性拷贝数分析，面向靶向 panel | 临床基因组学、基因组学 | CNV/SV 分析 | library | None |
| [SAMtools](https://www.htslib.org/) (`samtools`) | SAM/BAM/CRAM 处理工具集；本封装提供 flagstat 质控指标 | 基因组学、转录组学、表观组学、宏基因组学 | 比对与组装、质控与预处理、基准评测与质量控制 | cli | runnable |
| [Sequenza](https://bioconductor.org/packages/sequenza/) (`sequenza`) | 肿瘤纯度、倍性与拷贝数推断，支持 WGS/WES | 临床基因组学、基因组学 | CNV/SV 分析 | library | None |
| [Smoove](https://github.com/brentp/smoove) (`smoove`) | 面向人群规模 SV calling 的 LUMPY 封装流程 | 基因组学、群体遗传学 | CNV/SV 分析 | cli | None |
| [Sniffles](https://github.com/fritzsedlazeck/Sniffles) (`sniffles`) | 长读长结构变异检测器，支持 Nanopore/PacBio 与 SV 分型 | 基因组学、临床基因组学 | CNV/SV 分析 | cli | None |
| [SnpEff](https://pcingola.github.io/SnpEff/) (`snpeff`) | 快速变异注释与功能后果预测，内置多物种数据库 | 基因组学、临床基因组学 | 变异注释与解读 | cli | runnable |
| [SpliceAI](https://github.com/Illumina/SpliceAI) (`spliceai`) | 基于深度学习的剪接位点变异效应预测 | 基因组学、临床基因组学 | 变异注释与解读、结果解读与决策 | cli | None |
| [Strelka2](https://github.com/Illumina/strelka) (`strelka2`) | 快速准确的 germline 与 somatic 小变异检测器 | 基因组学、临床基因组学 | 变异检测 | cli | None |
| [STRling](https://github.com/quinlan-lab/STRling) (`strling`) | 从短读长中检测短串联重复扩增，强调罕见病筛查 | 临床基因组学、基因组学 | 变异检测 | cli | None |
| [SVIM](https://github.com/eldariont/svim) (`svim`) | 长读长结构变异检测器，支持单样本与多样本模式 | 基因组学 | CNV/SV 分析 | cli | None |
| [VarScan 2](https://github.com/dkoboldt/varscan) (`varscan2`) | 基于深度与等位频率的 somatic/germline 变异与 CNV 检测 | 基因组学、临床基因组学 | 变异检测、CNV/SV 分析 | cli | None |

### gwas_population（18）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [ADMIXTURE](https://dalexander.github.io/admixture/) (`admixture`) | 最大似然群体祖先成分估计与群体结构分析 | 群体遗传学 | GWAS 与多基因评分、质控与预处理 | cli | None |
| [bigsnpr](https://github.com/privefl/bigsnpr) (`bigsnpr`) | 大规模 SNP 数据的内存高效分析，含 PCA、PRS 与 GWAS 工具 | 群体遗传学 | GWAS 与多基因评分、质控与预处理、机器学习与建模 | library | None |
| BOLT-LMM (`bolt-lmm`) | 基于线性混合模型的高效 GWAS，适合大型队列 | 群体遗传学 | GWAS 与多基因评分 | cli | None |
| [coloc](https://chr1swallace.github.io/coloc/) (`coloc`) | 共定位分析，评估两个性状共享因果变异的后验概率 | 群体遗传学、多组学整合 | GWAS 与多基因评分、多组学整合 | library | None |
| [FINEMAP](http://www.christianbenner.com/) (`finemap`) | GWAS 区域精细定位，推断因果变异与可信集 | 群体遗传学 | GWAS 与多基因评分、结果解读与决策 | cli | None |
| [GCTA](https://yanglab.westlake.edu.cn/software/gcta/) (`gcta`) | 复杂性状遗传力、GREML、选择信号与孟德尔随机化工具 | 群体遗传学 | GWAS 与多基因评分、统计检验与建模 | cli | None |
| [GLIMPSE](https://github.com/odelaneau/GLIMPSE) (`glimpse`) | 低覆盖 WGS 基因型填充与单倍型定相 | 群体遗传学、临床基因组学 | 质控与预处理、GWAS 与多基因评分 | cli | None |
| [LDpred2](https://github.com/privefl/bigsnpr) (`ldpred2`) | 基于贝叶斯 LD 校正的多基因评分，bigsnpr 生态组件 | 群体遗传学 | GWAS 与多基因评分、机器学习与建模 | library | None |
| [LDSC](https://github.com/bulik/ldsc) (`ldsc`) | LD 分数回归，用于遗传力/遗传相关性估计与 GWAS 校正 | 群体遗传学 | GWAS 与多基因评分、统计检验与建模 | cli | None |
| [MAGMA](https://cncr.nl/research/magma/) (`magma`) | 基于 GWAS 汇总统计的基因/通路水平关联分析 | 群体遗传学、多组学整合 | GWAS 与多基因评分、功能富集与通路 | cli | None |
| [PLINK 1.9](https://www.cog-genomics.org/plink/) (`plink`) | 经典 GWAS/群体遗传数据格式转换、质控、关联与 IBD 分析 | 群体遗传学、基因组学 | GWAS 与多基因评分、质控与预处理、数据获取与格式转换 | cli | None |
| [PLINK 2.0](https://www.cog-genomics.org/plink/2.0/) (`plink2`) | PLINK 的现代实现，支持更复杂表型、GPU 与高效 GLM | 群体遗传学、基因组学 | GWAS 与多基因评分、质控与预处理 | cli | runnable |
| [PRSice-2](https://www.prsice.info/) (`prsice2`) | 多基因风险评分计算与阈值优化，支持表型关联评估 | 群体遗传学、临床基因组学 | GWAS 与多基因评分、机器学习与建模 | cli | None |
| [Regenie](https://github.com/rgcgithub/regenie) (`regenie`) | 面向大规模队列的全基因组关联分析，支持稀有变异与基因型交互 | 群体遗传学、基因组学 | GWAS 与多基因评分 | cli | None |
| [SHAPEIT5](https://github.com/odelaneau/shapeit5) (`shapeit5`) | 大规模全基因组单倍型定相与基因型填充流程 | 群体遗传学、基因组学 | 质控与预处理、GWAS 与多基因评分 | cli | None |
| [susieR](https://github.com/stephenslab/susieR) (`susier`) | 贝叶斯精细定位与可信集构建，支持多信号与功能注释 | 群体遗传学、多组学整合 | GWAS 与多基因评分、结果解读与决策 | library | None |
| [TwoSampleMR](https://mrcieu.github.io/TwoSampleMR/) (`twosamplemr`) | 两样本孟德尔随机化，推断暴露与结局的因果关系 | 群体遗传学、多组学整合 | GWAS 与多基因评分、多组学整合、结果解读与决策 | library | None |
| [VCFtools](https://vcftools.github.io/) (`vcftools`) | VCF 质控、过滤、统计与格式转换的经典工具 | 群体遗传学、基因组学 | 质控与预处理、GWAS 与多基因评分 | cli | None |

### microbiome（35）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [ABRicate](https://github.com/tseemann/abricate) (`abricate`) | 批量 resistance/virulence 基因筛查，整合多个数据库 | 宏基因组学、临床基因组学 | 功能富集与通路、结果解读与决策 | cli | None |
| [AMRFinderPlus](https://github.com/ncbi/amr) (`amrfinderplus`) | NCBI 抗微生物药物耐药基因与毒力因子注释 | 宏基因组学、临床基因组学 | 功能富集与通路、结果解读与决策 | cli | runnable |
| [ANCOM-BC2](https://bioconductor.org/packages/ANCOMBC/) (`ancombc2`) | 微生物组组成性数据的偏差校正差异丰度分析 | 微生物组学 | 差异与关联分析、统计检验与建模 | library | None |
| [antiSMASH](https://antismash.secondarymetabolites.org/) (`antismash`) | 细菌/真菌次级代谢产物生物合成基因簇识别与注释 | 宏基因组学、基因组学 | 功能富集与通路、变异注释与解读、结果解读与决策 | cli | None |
| [Bakta](https://github.com/oschwengers/bakta) (`bakta`) | 原核基因组快速注释，提供比 Prokka 更新的数据库 | 宏基因组学、基因组学 | 变异注释与解读、功能富集与通路 | cli | None |
| [Bracken](https://github.com/jenniferlu717/Bracken) (`bracken`) | 基于 Kraken 输出估计物种/属水平丰度的贝叶斯重估计工具 | 宏基因组学、微生物组学 | 微生物组分析、定量 | cli | runnable |
| [CheckM2](https://github.com/chklovski/CheckM2) (`checkm2`) | 基于机器学习的 MAG 完整度与污染度评估 | 宏基因组学 | 基准评测与质量控制、微生物组分析 | cli | runnable |
| [CheckV](https://bitbucket.org/berkeleylab/checkv) (`checkv`) | 病毒基因组完整度、污染度与基因组长度评估 | 宏基因组学 | 基准评测与质量控制、微生物组分析 | cli | None |
| [DADA2](https://benjjneb.github.io/dada2/) (`dada2`) | 扩增子序列去噪、ASV 推断与物种分类 | 微生物组学 | 质控与预处理、微生物组分析、定量 | library | None |
| [decontam](https://bioconductor.org/packages/decontam/) (`decontam`) | 基于阴性对照与 DNA 浓度的微生物组污染识别 | 微生物组学、宏基因组学 | 质控与预处理、微生物组分析 | library | None |
| [DIAMOND](https://github.com/bbuchfink/diamond) (`diamond`) | 超快蛋白序列比对器，常用于宏基因组功能注释 | 宏基因组学、蛋白质组学 | 功能富集与通路、比对与组装 | cli | None |
| [eggNOG-mapper](https://github.com/eggnogdb/eggnog-mapper) (`eggnog-mapper`) | 基于 eggNOG 正交群的功能注释与 GO/KEGG 映射 | 宏基因组学、基因组学、转录组学 | 功能富集与通路、变异注释与解读 | cli | None |
| [geNomad](https://github.com/apcamargo/genomad) (`genomad`) | 从宏基因组/组装中识别质粒与病毒序列并进行分类 | 宏基因组学 | 微生物组分析、功能富集与通路 | cli | None |
| [GTDB-Tk](https://github.com/Ecogenomics/GTDBTk) (`gtdb-tk`) | 基于 GTDB 参考树的 MAG 分类学注释 | 宏基因组学 | 微生物组分析、变异注释与解读 | cli | None |
| [HUMAnN](https://github.com/biobakery/humann) (`humann`) | 宏基因组/宏转录组功能通路与基因家族丰度分析 | 宏基因组学、微生物组学 | 功能富集与通路、定量 | cli | None |
| [KofamScan](https://github.com/takaram/kofam_scan) (`kofamscan`) | 基于 KOfam HMM 的 KEGG 直系同源功能注释 | 宏基因组学、基因组学 | 功能富集与通路、变异注释与解读 | cli | None |
| [Kraken 2](https://github.com/DerrickWood/kraken2) (`kraken2`) | 基于 k-mer 的快速宏基因组物种分类与丰度估计 | 宏基因组学、微生物组学 | 微生物组分析、定量、质控与预处理 | cli | runnable |
| [LEfSe](https://github.com/SegataLab/lefse) (`lefse`) | 微生物组差异丰度分析，结合 Kruskal-Wallis 与 LDA 效应量 | 微生物组学 | 差异与关联分析、微生物组分析 | cli | None |
| [MaAsLin 2](https://huttenhower.sph.harvard.edu/maaslin/) (`maaslin2`) | 多变量线性混合模型微生物组关联分析 | 微生物组学、宏基因组学 | 差异与关联分析、统计检验与建模 | library | None |
| [MaxBin 2.0](https://sourceforge.net/projects/maxbin2/) (`maxbin2`) | 基于多覆盖度与四核苷酸频率的宏基因组 binning | 宏基因组学 | 微生物组分析 | cli | None |
| [MEGAHIT](https://github.com/voutcn/megahit) (`megahit`) | 快速低内存的宏基因组 de novo 组装器 | 宏基因组学 | 比对与组装 | cli | runnable |
| [MetaBAT 2](https://bitbucket.org/berkeleylab/metabat) (`metabat2`) | 基于覆盖度与四核苷酸频率的宏基因组 binning | 宏基因组学 | 微生物组分析、比对与组装 | cli | runnable |
| [MetaPhlAn](https://github.com/biobakery/MetaPhlAn) (`metaphlan`) | 基于标记基因的宏基因组物种/菌株水平相对丰度分析 | 宏基因组学、微生物组学 | 微生物组分析、定量 | cli | runnable |
| [MLST](https://github.com/tseemann/mlst) (`mlst`) | 多位点序列分型与序列型鉴定 | 微生物组学、宏基因组学 | 微生物组分析、结果解读与决策 | cli | None |
| [MMseqs2](https://github.com/soedinglab/MMseqs2) (`mmseqs2`) | 超快序列搜索与聚类，支持蛋白/核酸与大规模数据库 | 宏基因组学、基因组学、蛋白质组学 | 功能富集与通路、比对与组装、基准评测与质量控制 | cli | runnable |
| [MOB-suite](https://github.com/phac-nml/mob-suite) (`mob-suite`) | 质粒重建、分型、宿主范围与可移动性分析 | 宏基因组学、基因组学 | 微生物组分析、功能富集与通路 | cli | None |
| [phyloseq](https://bioconductor.org/packages/phyloseq/) (`phyloseq`) | 微生物组丰度表、分类与元数据的统一分析与可视化框架 | 微生物组学 | 微生物组分析、统计检验与建模、可视化 | library | None |
| [PICRUSt2](https://github.com/picrust/picrust2) (`picrust2`) | 从 16S ASV 推断功能通路与酶丰度 | 微生物组学、宏基因组学 | 功能富集与通路、微生物组分析 | cli | None |
| [Prokka](https://github.com/tseemann/prokka) (`prokka`) | 快速原核基因组/宏基因组 contig 注释流程 | 宏基因组学、基因组学 | 变异注释与解读、功能富集与通路 | cli | runnable |
| [QIIME 2](https://qiime2.org/) (`qiime2`) | 微生物组扩增子/宏基因组分析平台，插件化流程与可视化 | 微生物组学、宏基因组学 | 微生物组分析、质控与预处理、可视化、报告与交付 | workflow | None |
| [RGI](https://github.com/arpcard/rgi) (`rgi`) | 基于 CARD 数据库的抗微生物药物耐药基因注释 | 宏基因组学、临床基因组学 | 功能富集与通路、结果解读与决策 | cli | None |
| [SemiBin2](https://github.com/BigDataBiology/SemiBin) (`semibin2`) | 基于半监督深度学习的宏基因组 binning | 宏基因组学 | 微生物组分析、机器学习与建模 | cli | None |
| [Snippy](https://github.com/tseemann/snippy) (`snippy`) | 细菌全基因组 SNP 检测、核心基因组比对与快速分型 | 基因组学、微生物组学 | 变异检测、系统发育分析、比对与组装 | cli | None |
| [sourmash](https://sourmash.readthedocs.io/) (`sourmash`) | 基于 MinHash 的大规模序列比较、分类与相似性检索 | 宏基因组学、基因组学 | 微生物组分析、基准评测与质量控制、数据获取与格式转换 | cli | None |
| [VirSorter2](https://github.com/jiarong/VirSorter2) (`virsorter2`) | 基于多分类器的病毒序列识别与质量控制 | 宏基因组学 | 微生物组分析、功能富集与通路 | cli | None |

### multiomics_ml（22）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Cytoscape](https://cytoscape.org/) (`cytoscape`) | 生物网络可视化与分析的桌面平台，支持大量网络应用 | 系统生物学、多组学整合 | 网络与系统分析、可视化 | cli | None |
| [Enrichr](https://maayanlab.cloud/Enrichr/) (`enrichr`) | 多数据库基因集富集分析 Web 服务与 R/Python 客户端 | 多组学整合、基因组学、转录组学 | 功能富集与通路、结果解读与决策 | web | None |
| [fgsea](https://bioconductor.org/packages/fgsea/) (`fgsea`) | 快速预排序基因集富集分析，支持多通路与多表型 | 转录组学、多组学整合 | 功能富集与通路、统计检验与建模 | library | None |
| [g:Profiler](https://biit.cs.ut.ee/gprofiler/) (`gprofiler`) | 多物种基因集功能富集与通路分析 Web/API 工具 | 多组学整合、基因组学、转录组学 | 功能富集与通路、结果解读与决策、可视化 | web | None |
| [GSEA](https://www.gsea-msigdb.org/gsea/) (`gsea`) | 基因集富集分析官方桌面/命令行软件 | 转录组学、多组学整合 | 功能富集与通路、统计检验与建模、可视化 | cli | None |
| [iClusterPlus](https://bioconductor.org/packages/iClusterPlus/) (`iclusterplus`) | 基于联合潜变量的多组学聚类与亚型发现 | 多组学整合 | 多组学整合、机器学习与建模 | library | None |
| [igraph](https://igraph.org/) (`igraph`) | 高性能图分析与社区发现库，提供 R/Python/C 接口 | 系统生物学、多组学整合 | 网络与系统分析、可视化 | library | None |
| [lifelines](https://lifelines.readthedocs.io/) (`lifelines`) | Python 生存分析库，支持 Kaplan-Meier、Cox 与参数模型 | 临床基因组学、多组学整合 | 机器学习与建模、统计检验与建模、可视化 | library | None |
| [LightGBM](https://lightgbm.readthedocs.io/) (`lightgbm`) | 高效梯度提升框架，适合大规模高维组学表格数据 | 多组学整合、基因组学、转录组学 | 机器学习与建模、基准评测与质量控制 | library | None |
| [mixOmics](https://github.com/mixOmicsTeam/mixOmics) (`mixomics`) | 多组学数据整合、稀疏 PLS、DIABLO 与跨组学特征选择 | 多组学整合 | 多组学整合、机器学习与建模、可视化 | library | None |
| [MOFA+](https://github.com/bioFAM/MOFA2) (`mofaplus`) | 面向大规模多组学数据的 GPU 加速因子分析框架 | 多组学整合 | 多组学整合、机器学习与建模、可视化 | library | None |
| [MOFA2](https://bioconductor.org/packages/MOFA2/) (`mofa2`) | 多组学因子分析，推断共享与特异潜在因子 | 多组学整合 | 多组学整合、机器学习与建模、可视化 | library | None |
| [NetworkX](https://networkx.org/) (`networkx`) | Python 通用图论与网络分析库，适合生物网络建模 | 系统生物学、多组学整合 | 网络与系统分析、机器学习与建模、可视化 | library | None |
| [ReactomePA](https://bioconductor.org/packages/ReactomePA/) (`reactomepa`) | 基于 Reactome 通路的富集、网络与可视化分析 | 多组学整合、系统生物学 | 功能富集与通路、网络与系统分析、可视化 | library | None |
| [scikit-learn](https://scikit-learn.org/) (`scikit-learn`) | Python 机器学习基础库，覆盖分类、回归、聚类、降维与评估 | 多组学整合、基因组学、转录组学、蛋白质组学、代谢组学 | 机器学习与建模、统计检验与建模、基准评测与质量控制 | library | None |
| [SHAP](https://shap.readthedocs.io/) (`shap`) | 基于博弈论的特征归因，解释组学预测模型 | 多组学整合、基因组学、转录组学 | 机器学习与建模、结果解读与决策、可视化 | library | None |
| [SNFtool](https://cran.r-project.org/package=SNFtool) (`snf`) | 相似性网络融合，将多组学相似性矩阵整合为统一网络 | 多组学整合 | 多组学整合、网络与系统分析、机器学习与建模 | library | None |
| [statsmodels](https://www.statsmodels.org/) (`statsmodels`) | Python 统计建模与检验库，覆盖 GLM、混合模型与多重校正 | 多组学整合、临床基因组学 | 统计检验与建模、机器学习与建模 | library | None |
| [STRINGdb](https://string-db.org/) (`stringdb`) | 蛋白-蛋白互作网络检索、置信度评分与功能富集 | 蛋白质组学、系统生物学、多组学整合 | 网络与系统分析、功能富集与通路、数据库与参考资源 | library | None |
| [survival](https://cran.r-project.org/package=survival) (`survival`) | R 生存分析核心包，Cox 模型、KM 与竞争风险 | 临床基因组学、多组学整合 | 统计检验与建模、机器学习与建模 | library | None |
| [WGCNA](https://horvath.genetics.ucla.edu/html/CoexpressionNetwork/Rpackages/WGCNA/) (`wgcna`) | 加权基因共表达网络构建、模块识别与性状关联 | 转录组学、多组学整合、系统生物学 | 网络与系统分析、多组学整合、功能富集与通路 | library | None |
| [XGBoost](https://xgboost.readthedocs.io/) (`xgboost`) | 梯度提升树模型，广泛用于组学分类/回归与特征重要性分析 | 多组学整合、基因组学、转录组学 | 机器学习与建模、基准评测与质量控制 | library | None |

### phylogenomics（11）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [BEAST 2](https://www.beast2.org/) (`beast2`) | 贝叶斯系统发育与分歧时间推断框架 | 系统发育与比较基因组 | 系统发育分析、统计检验与建模 | cli | None |
| [FastTree](http://www.microbesonline.org/fasttree/) (`fasttree`) | 近似最大似然树推断，适合大规模比对 | 系统发育与比较基因组、微生物组学 | 系统发育分析 | cli | None |
| [HyPhy](https://www.hyphy.org/) (`hyphy`) | 分子进化假设检验、选择压力与系统发育比较方法 | 系统发育与比较基因组 | 系统发育分析、统计检验与建模 | cli | None |
| [IQ-TREE 2](http://www.iqtree.org/) (`iqtree2`) | 最大似然系统发育树推断，支持模型选择、bootstrap 与分区分析 | 系统发育与比较基因组、基因组学、微生物组学 | 系统发育分析、统计检验与建模、基准评测与质量控制 | cli | runnable |
| [MAFFT](https://mafft.cbrc.jp/alignment/software/) (`mafft`) | 快速多序列比对，支持自动策略与大规模序列集 | 系统发育与比较基因组、基因组学、微生物组学 | 比对与组装、系统发育分析 | cli | runnable |
| [OrthoFinder](https://github.com/davidemms/OrthoFinder) (`orthofinder`) | 直系同源群推断、物种树构建与比较基因组分析 | 系统发育与比较基因组、基因组学 | 系统发育分析、多组学整合、功能富集与通路 | cli | runnable |
| [Panaroo](https://github.com/gtonkinhill/panaroo) (`panaroo`) | 细菌泛基因组构建、基因存在缺失与核心基因组分析 | 系统发育与比较基因组、微生物组学 | 多组学整合、系统发育分析、功能富集与通路 | cli | None |
| [RAxML-NG](https://github.com/amkozlov/raxml-ng) (`raxml-ng`) | 最大似然树推断与 bootstrap 分析，RAxML 的现代实现 | 系统发育与比较基因组 | 系统发育分析 | cli | None |
| [Roary](https://sanger-pathogens.github.io/Roary/) (`roary`) | 细菌泛基因组快速构建与核心基因比对 | 系统发育与比较基因组、微生物组学 | 多组学整合、系统发育分析 | cli | None |
| [TreeTime](https://github.com/neherlab/treetime) (`treetime`) | 时间标定系统发育、祖先状态重建与分子钟分析 | 系统发育与比较基因组、微生物组学 | 系统发育分析、结果解读与决策 | cli | None |
| [trimAl](https://github.com/inab/trimal) (`trimal`) | 多序列比对的自动修剪与质量过滤 | 系统发育与比较基因组 | 比对与组装、质控与预处理 | cli | None |

### proteomics_metabolomics（21）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Comet](https://github.com/UWPR/Comet) (`comet`) | 开源肽段数据库搜索引擎，兼容 SEQUEST 参数与输出 | 蛋白质组学 | 蛋白质组分析 | cli | None |
| [DIA-NN](https://github.com/vdemichev/DiaNN) (`dia-nn`) | 数据非依赖采集（DIA）蛋白质组定量与库生成 | 蛋白质组学 | 蛋白质组分析、定量、差异与关联分析 | cli | None |
| [FragPipe](https://fragpipe.nesvilab.org/) (`fragpipe`) | 基于 MSFragger 的蛋白质组学图形化/命令行流程 | 蛋白质组学 | 蛋白质组分析、定量、差异与关联分析 | workflow | None |
| [lipidr](https://bioconductor.org/packages/lipidr/) (`lipidr`) | 脂质组数据预处理、差异分析与脂质类别富集 | 代谢组学、脂质组学 | 代谢组分析、差异与关联分析、功能富集与通路 | library | None |
| [matchms](https://matchms.readthedocs.io/) (`matchms`) | 质谱谱图相似度、过滤与谱库匹配的 Python 库 | 代谢组学、蛋白质组学 | 代谢组分析、机器学习与建模 | library | None |
| [MaxQuant](https://www.maxquant.org/) (`maxquant`) | 基于高分辨质谱的蛋白质组定量与 PTM 分析，Andromeda 搜索引擎 | 蛋白质组学 | 蛋白质组分析、定量、差异与关联分析 | cli | None |
| [MetaboAnalyst](https://www.metaboanalyst.ca/) (`metaboanalyst`) | 代谢组统计、通路富集与可视化的 Web 平台 | 代谢组学 | 代谢组分析、统计检验与建模、功能富集与通路、可视化 | web | None |
| [MetFrag](https://github.com/ipb-halle/MetFragRelaunched) (`metfrag`) | 基于碎片谱与数据库检索的代谢物结构注释 | 代谢组学 | 代谢组分析、结果解读与决策 | cli | None |
| MS-DIAL (`msdial`) | 覆盖代谢组、脂质组与蛋白组的质谱数据处理软件 | 代谢组学、脂质组学、蛋白质组学 | 代谢组分析、定量、可视化 | cli | None |
| [msconvert / ProteoWizard](https://proteowizard.sourceforge.io/) (`msconvert`) | 质谱原始格式转换、峰拾取与元数据处理的通用工具 | 蛋白质组学、代谢组学 | 数据获取与格式转换、蛋白质组分析、代谢组分析 | cli | None |
| [MSFragger](https://msfragger.nesvilab.org/) (`msfragger`) | 超快肽段搜索与开放搜索工具，FragPipe 生态核心 | 蛋白质组学 | 蛋白质组分析、差异与关联分析 | cli | None |
| [MZmine 3](https://mzmine.github.io/) (`mzmine3`) | 开源 LC-MS/GC-MS 代谢组数据处理与可视化平台 | 代谢组学 | 代谢组分析、定量、可视化 | cli | None |
| [OpenMS](https://www.openms.org/) (`openms`) | 开源质谱数据处理与蛋白质组学算法框架，含大量 CLI 工具 | 蛋白质组学、代谢组学 | 蛋白质组分析、代谢组分析、定量 | library | None |
| [PeptideShaker](https://compomics.github.io/projects/peptide-shaker.html) (`peptideshaker`) | 肽段/蛋白鉴定结果整合、FDR 控制与可视化 | 蛋白质组学 | 蛋白质组分析、统计检验与建模、报告与交付 | cli | None |
| [Percolator](https://github.com/percolator/percolator) (`percolator`) | 基于半监督学习的肽段/PSM 错误发现率控制 | 蛋白质组学 | 蛋白质组分析、统计检验与建模 | cli | None |
| [pyOpenMS](https://pyopenms.readthedocs.io/) (`pyopenms`) | OpenMS 的 Python 绑定，用于自定义质谱数据处理流程 | 蛋白质组学、代谢组学 | 蛋白质组分析、代谢组分析、机器学习与建模 | library | None |
| [Pyteomics](https://pyteomics.readthedocs.io/) (`pyteomics`) | 质谱数据格式解析、肽段计算与搜索结果的 Python 工具包 | 蛋白质组学、代谢组学 | 数据获取与格式转换、蛋白质组分析 | library | None |
| [SearchGUI](https://compomics.github.io/projects/searchgui.html) (`searchgui`) | 多搜索引擎（X!Tandem/Comet/MS-GF+/OMSSA）统一肽段鉴定界面 | 蛋白质组学 | 蛋白质组分析 | cli | None |
| [SIRIUS](https://bio.informatik.uni-jena.de/software/sirius/) (`sirius`) | 基于同位素模式与碎片树的代谢物分子式与结构预测 | 代谢组学 | 代谢组分析、结果解读与决策 | cli | None |
| [Skyline](https://skyline.ms/) (`skyline`) | 靶向蛋白质组/代谢组方法开发、定量与 QA 的桌面工具 | 蛋白质组学、代谢组学 | 蛋白质组分析、定量、可视化 | cli | None |
| [XCMS](https://bioconductor.org/packages/xcms/) (`xcms`) | LC-MS 非靶向代谢组峰检测、对齐、分组与统计的 R 框架 | 代谢组学 | 代谢组分析、定量、差异与关联分析 | library | runnable |

### qc_preprocessing（18）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [BBDuk](https://jgi.doe.gov/data-and-tools/software-tools/bbtools/) (`bbduk`) | BBTools 中的去接头、质量修剪与污染序列过滤工具 | 基因组学、转录组学、宏基因组学 | 质控与预处理 | cli | None |
| [Chopper](https://github.com/wdecoster/chopper) (`chopper`) | 高效 Nanopore 读长过滤与修剪，NanoFilt 的现代替代 | 基因组学 | 质控与预处理 | cli | None |
| [Cutadapt](https://cutadapt.readthedocs.io/) (`cutadapt`) | 去除测序接头、引物与低质量末端，支持双端与多类别接头 | 基因组学、转录组学、表观组学、微生物组学 | 质控与预处理 | cli | runnable |
| Demo QC（内置演示） (`demo_qc`) | 内置 mock 工具，用于验证统一封装、指标提取与报告生成，不执行真实分析 | 基因组学 | 质控与预处理 | cli | runnable |
| [fastp](https://github.com/OpenGene/fastp) (`fastp`) | 一体化 FASTQ 质控、接头修剪、质量过滤与 HTML/JSON 报告 | 基因组学、转录组学、表观组学、宏基因组学 | 质控与预处理 | cli | runnable |
| [FastQ Screen](https://www.bioinformatics.babraham.ac.uk/projects/fastq_screen/) (`fastq_screen`) | 将读长比对到多个参考基因组以识别污染与物种来源 | 基因组学、转录组学、宏基因组学 | 质控与预处理、基准评测与质量控制 | cli | None |
| [FastQC](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/) (`fastqc`) | 测序读长质量控制，输出 HTML/文本报告与逐碱基质量统计 | 基因组学、转录组学、表观组学、宏基因组学 | 质控与预处理、基准评测与质量控制 | cli | runnable |
| [Filtlong](https://github.com/rrwick/Filtlong) (`filtlong`) | 基于质量与长度的 Nanopore 读长过滤与优先级抽样 | 基因组学 | 质控与预处理 | cli | None |
| [KneadData](https://github.com/biobakery/kneaddata) (`kneaddata`) | 宏基因组/转录组人源宿主去除与质量过滤流程 | 宏基因组学、微生物组学 | 质控与预处理 | cli | None |
| [MultiQC](https://multiqc.info/) (`multiqc`) | 汇总多个 QC/分析工具日志为统一交互式 HTML 报告 | 基因组学、转录组学、表观组学、蛋白质组学、代谢组学、宏基因组学 | 质控与预处理、报告与交付、基准评测与质量控制 | cli | runnable |
| [NanoFilt](https://github.com/wdecoster/nanofilt) (`nanofilt`) | 按长度与质量过滤 Nanopore 读长 | 基因组学、转录组学 | 质控与预处理 | cli | None |
| [NanoPlot](https://github.com/wdecoster/NanoPlot) (`nanoplot`) | Oxford Nanopore/PacBio 长读长数据质控与可视化 | 基因组学、转录组学 | 质控与预处理、可视化 | cli | runnable |
| [Porechop](https://github.com/rrwick/Porechop) (`porechop`) | Nanopore 读长接头与嵌合读长去除 | 基因组学 | 质控与预处理 | cli | None |
| [pycoQC](https://github.com/a-slide/pycoQC) (`pycoqc`) | 从 Nanopore sequencing_summary.txt 生成交互式质控报告 | 基因组学 | 质控与预处理、报告与交付 | cli | None |
| [Rasusa](https://github.com/mbhall88/rasusa) (`rasusa`) | 按目标覆盖度或读长数量对长读长数据进行随机下采样 | 基因组学、宏基因组学 | 质控与预处理、数据获取与格式转换 | cli | None |
| [SeqKit](https://bioinf.shenwei.me/seqkit/) (`seqkit`) | FASTA/FASTQ 序列工具包，统计、过滤、剪切、转换与抽样 | 基因组学、转录组学、宏基因组学 | 质控与预处理、数据获取与格式转换 | cli | runnable |
| [SortMeRNA](https://github.com/sortmerna/sortmerna) (`sortmerna`) | 从 RNA-seq/宏转录组中去除 rRNA 读长 | 转录组学、宏基因组学 | 质控与预处理 | cli | None |
| [Trimmomatic](https://github.com/usadellab/Trimmomatic) (`trimmomatic`) | 经典双端/单端 FASTQ 质量修剪与接头去除工具 | 基因组学、转录组学、表观组学 | 质控与预处理 | cli | catalog_only |

### singlecell（29）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [alevin-fry](https://github.com/COMBINE-lab/alevin-fry) (`alevin-fry`) | 快速、轻量的单细胞定量工具，支持 splici/spliced 索引 | 单细胞组学、转录组学 | 定量 | cli | None |
| [AnnData](https://anndata.readthedocs.io/) (`anndata`) | 单细胞数据矩阵与注释的标准容器，支持 h5ad 与视图/拼接 | 单细胞组学、空间组学、多组学整合 | 数据获取与格式转换、多组学整合、单细胞分析 | library | None |
| [Azimuth](https://satijalab.org/azimuth/) (`azimuth`) | 基于 Seurat 的参考映射与自动细胞注释框架 | 单细胞组学 | 单细胞分析、结果解读与决策 | library | None |
| [Cell Ranger](https://www.10xgenomics.com/support/software/cell-ranger) (`cellranger`) | 10x Genomics 官方单细胞/单核 RNA-seq 比对、计数与质控流程 | 单细胞组学、转录组学 | 定量、质控与预处理、报告与交付 | workflow | runnable |
| [Cell Ranger ATAC](https://www.10xgenomics.com/support/software/cell-ranger-atac) (`cellranger-atac`) | 10x Genomics 单细胞 ATAC-seq 比对、peak calling 与质控流程 | 单细胞组学、表观组学 | 定量、表观遗传分析 | workflow | None |
| [CellRank](https://cellrank.readthedocs.io/) (`cellrank`) | 基于 Markov 链的单细胞命运推断与状态转移分析 | 单细胞组学 | 单细胞分析、机器学习与建模、可视化 | library | None |
| [CellTypist](https://www.celltypist.org/) (`celltypist`) | 基于逻辑回归的自动化细胞类型注释与标签迁移 | 单细胞组学、免疫组学 | 单细胞分析、结果解读与决策 | library | None |
| [CopyKAT](https://github.com/navinlabcode/copykat) (`copykat`) | 基于单细胞表达谱的肿瘤细胞与拷贝数推断 | 单细胞组学、临床基因组学 | CNV/SV 分析、单细胞分析 | library | None |
| [DecontX](https://bioconductor.org/packages/decontX/) (`decontx`) | 贝叶斯方法估计并去除单细胞数据中的污染 | 单细胞组学、宏基因组学 | 质控与预处理 | library | None |
| [DoubletFinder](https://github.com/chris-mcginnis-ucsf/DoubletFinder) (`doubletfinder`) | 基于人工模拟双细胞的单细胞双细胞识别 | 单细胞组学 | 质控与预处理、单细胞分析 | library | None |
| [EmptyDrops](https://bioconductor.org/packages/DropletUtils/) (`emptydrops`) | 基于空液滴背景分布的细胞 barcode 判定 | 单细胞组学 | 质控与预处理 | library | None |
| [Harmony](https://github.com/immunogenomics/harmony) (`harmony`) | 快速单细胞数据批次整合与降维对齐 | 单细胞组学、多组学整合 | 多组学整合 | library | None |
| [inferCNV](https://github.com/broadinstitute/inferCNV) (`infercnv`) | 从单细胞转录组推断肿瘤细胞拷贝数变异 | 单细胞组学、临床基因组学 | CNV/SV 分析、单细胞分析 | library | None |
| [kb-python](https://github.com/pachterlab/kb_python) (`kb-python`) | kallisto|bustools 单细胞定量流程，支持 10x 与多模态 | 单细胞组学、转录组学 | 定量 | cli | None |
| [Monocle 3](https://cole-trapnell-lab.github.io/monocle3/) (`monocle3`) | 单细胞轨迹推断、伪时间与差异表达分析 | 单细胞组学 | 单细胞分析、差异与关联分析、可视化 | library | None |
| [Numbat](https://github.com/kharchenkolab/numbat) (`numbat`) | 利用等位基因表达与连锁不平衡推断单细胞拷贝数与克隆结构 | 单细胞组学、临床基因组学 | CNV/SV 分析、单细胞分析 | library | None |
| [Scanpy](https://scanpy.readthedocs.io/) (`scanpy`) | Python 单细胞分析生态核心，覆盖 QC、整合、聚类、注释与可视化 | 单细胞组学、转录组学、空间组学 | 单细胞分析、多组学整合、差异与关联分析、可视化 | library | runnable |
| [scater](https://bioconductor.org/packages/scater/) (`scater`) | 单细胞数据质控、归一化与降维可视化的 Bioconductor 工具 | 单细胞组学 | 质控与预处理、单细胞分析、可视化 | library | None |
| [scDblFinder](https://bioconductor.org/packages/scDblFinder/) (`scdblfinder`) | 快速单细胞双细胞检测，支持多种建库方案 | 单细胞组学、多组学整合 | 质控与预处理、单细胞分析 | library | None |
| [scran](https://bioconductor.org/packages/scran/) (`scran`) | 单细胞差异表达、归一化与细胞周期/基因集评分的 Bioconductor 工具 | 单细胞组学 | 单细胞分析、差异与关联分析、统计检验与建模 | library | None |
| [Scrublet](https://github.com/swolock/scrublet) (`scrublet`) | 基于模拟双细胞的 Python 单细胞双细胞检测 | 单细胞组学 | 质控与预处理 | library | None |
| [scVelo](https://scvelo.readthedocs.io/) (`scvelo`) | 基于 RNA 速率的单细胞动力学与轨迹推断 | 单细胞组学、转录组学 | 单细胞分析、机器学习与建模、可视化 | library | None |
| [scvi-tools](https://scvi-tools.org/) (`scvi-tools`) | 基于变分推断的单细胞与空间组学概率建模工具箱 | 单细胞组学、空间组学、多组学整合 | 多组学整合、机器学习与建模、差异与关联分析 | library | None |
| [Seurat](https://satijalab.org/seurat/) (`seurat`) | R 单细胞分析生态核心，覆盖质控、整合、聚类、注释与空间分析 | 单细胞组学、空间组学、转录组学 | 单细胞分析、多组学整合、差异与关联分析、可视化 | library | None |
| [SingleR](https://bioconductor.org/packages/SingleR/) (`singler`) | 基于参考表达谱相关性的单细胞类型注释 | 单细胞组学、免疫组学 | 单细胞分析、结果解读与决策 | library | None |
| [Slingshot](https://bioconductor.org/packages/slingshot/) (`slingshot`) | 基于聚类图的单细胞轨迹与谱系推断 | 单细胞组学 | 单细胞分析、可视化 | library | None |
| [SoupX](https://github.com/constantAmateur/SoupX) (`soupx`) | 从 10x 数据中估计并去除环境 RNA 污染 | 单细胞组学 | 质控与预处理 | library | None |
| [STARsolo](https://github.com/alexdobin/STAR/blob/master/docs/STARsolo.md) (`starsolo`) | STAR 内置的单细胞 RNA-seq 定量模块，支持 10x/BD 等多种 barcode 方案 | 单细胞组学、转录组学 | 定量、质控与预处理 | cli | runnable |
| [Velocyto](https://velocyto.org/) (`velocyto`) | 从 RNA-seq/单细胞数据中提取剪接/未剪接 RNA 速率信息 | 单细胞组学、转录组学 | 定量、单细胞分析 | cli | None |

### spatial（12）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [BayesSpace](https://bioconductor.org/packages/BayesSpace/) (`bayesspace`) | 基于空间先验的贝叶斯聚类与空间域识别 | 空间组学 | 空间分析 | library | None |
| [cell2location](https://github.com/BayraktarLab/cell2location) (`cell2location`) | 贝叶斯空间去卷积，估计组织切片中各细胞类型丰度 | 空间组学、单细胞组学 | 空间分析、多组学整合、机器学习与建模 | library | None |
| [CellCharter](https://github.com/CSOgroup/cellcharter) (`cellcharter`) | 可扩展的空间聚类与邻域分析框架 | 空间组学、单细胞组学 | 空间分析、机器学习与建模 | library | None |
| [Cellpose](https://www.cellpose.org/) (`cellpose`) | 通用细胞与细胞核分割模型，支持多种成像模态 | 空间组学、影像组学与显微成像 | 空间分析、机器学习与建模 | library | None |
| [Giotto](https://github.com/drieslab/Giotto) (`giotto-tools`) | R 空间组学分析框架，支持空间表达、邻域与细胞通讯 | 空间组学、单细胞组学 | 空间分析、可视化 | library | None |
| [Space Ranger](https://www.10xgenomics.com/support/software/space-ranger) (`spaceranger`) | 10x Genomics Visium 空间转录组比对、计数与组织图像配准流程 | 空间组学、转录组学 | 定量、空间分析、报告与交付 | workflow | None |
| [SpaceXR](https://github.com/dmcable/spacexr) (`spacexr`) | RCTD 空间转录组细胞类型去卷积与双细胞检测 | 空间组学、单细胞组学 | 空间分析、多组学整合 | library | None |
| [SpatialDE](https://github.com/Teichlab/SpatialDE) (`spatialde`) | 识别空间可变基因与空间表达模式 | 空间组学、转录组学 | 空间分析、差异与关联分析 | library | None |
| [Squidpy](https://squidpy.readthedocs.io/) (`squidpy`) | Python 空间组学分析工具箱，覆盖邻域、共定位、空间统计与可视化 | 空间组学、单细胞组学、转录组学 | 空间分析、单细胞分析、可视化 | library | runnable |
| [StarDist](https://github.com/stardist/stardist) (`stardist`) | 基于星形凸多边形的细胞核/细胞实例分割 | 空间组学、影像组学与显微成像 | 空间分析、机器学习与建模 | library | None |
| [Vitessce](https://vitessce.io/) (`vitessce`) | 面向单细胞与空间组学的交互式可视化组件与仪表盘 | 空间组学、单细胞组学 | 可视化、报告与交付 | library | None |
| [Xenium Ranger](https://www.10xgenomics.com/support/software/xenium-ranger) (`xeniumranger`) | 10x Genomics Xenium 原位成像数据的解码、配准与细胞分割流程 | 空间组学、单细胞组学 | 定量、空间分析 | workflow | None |

### specialized（21）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Aldy](https://github.com/0xTCG/aldy) (`aldy`) | 药物代谢基因的等位基因分型与表型推断 | 药物基因组学 | 变异注释与解读、结果解读与决策 | cli | None |
| [arcasHLA](https://github.com/RabadanLab/arcasHLA) (`arcashla`) | 从 RNA-seq 中快速进行 HLA 分型与丰度估计 | 免疫组学、临床基因组学 | 变异检测、定量 | cli | None |
| breedR (`breedr`) | 动植物育种试验设计与空间/遗传效应混合模型分析 | 农业基因组学 | 研究设计与样本规划、统计检验与建模、机器学习与建模 | library | None |
| [HLA-HD](https://www.genome.med.kyoto-u.ac.jp/HLA-HD/) (`hlahd`) | 从 WGS/WES/RNA-seq 中进行高精度 HLA 分型 | 免疫组学、临床基因组学 | 变异检测、结果解读与决策 | cli | None |
| [Immcantation](https://immcantation.readthedocs.io/) (`immcantation`) | B 细胞受体/抗体序列分析套件，覆盖克隆、系统发育与突变 | 免疫组学 | 单细胞分析、系统发育分析、多组学整合 | workflow | None |
| [immunarch](https://immunarch.com/) (`immunarch`) | R 免疫组库数据分析与可视化，支持多样本比较 | 免疫组学 | 单细胞分析、统计检验与建模、可视化 | library | None |
| [immunedeconv](https://github.com/omnideconv/immunedeconv) (`immunedeconv`) | 从 bulk 转录组估计免疫细胞浸润的统一 R 接口 | 免疫组学、转录组学 | 多组学整合、结果解读与决策、统计检验与建模 | library | None |
| [MHCflurry](https://github.com/openvax/mhcflurry) (`mhcflurry`) | 开源 MHC I 类肽段结合亲和力与呈递预测 | 免疫组学 | 变异注释与解读、机器学习与建模 | library | None |
| [MiXCR](https://github.com/milaboratory/mixcr) (`mixcr`) | 免疫组库 TCR/BCR 序列比对、克隆组装与多样性分析 | 免疫组学 | 定量、单细胞分析、统计检验与建模 | cli | None |
| [NetMHCpan](https://services.healthtech.dtu.dk/service.php?NetMHCpan-4.1) (`netmhcpan`) | 基于神经网络的 MHC I 类肽段结合与呈递预测 | 免疫组学 | 变异注释与解读、机器学习与建模、结果解读与决策 | cli | None |
| [OptiType](https://github.com/FRED-2/OptiType) (`optitype`) | 基于整数规划的 HLA I 类分型，适合 WES/RNA-seq | 免疫组学、临床基因组学 | 变异检测 | cli | None |
| [PharmCAT](https://pharmcat.org/) (`pharmcat`) | 药物基因组学临床分型与用药建议报告工具 | 药物基因组学、临床基因组学 | 变异注释与解读、结果解读与决策、报告与交付 | cli | None |
| [PharmGKB](https://www.pharmgkb.org/) (`pharmgkb`) | 药物-基因-变异证据与临床指南资源 | 药物基因组学、临床基因组学 | 数据库与参考资源、结果解读与决策 | resource | None |
| [pVACseq](https://github.com/griffithlab/pVACtools) (`pvacseq`) | 从肿瘤变异与 HLA 分型预测新抗原并排序 | 免疫组学、临床基因组学 | 变异注释与解读、结果解读与决策、机器学习与建模 | cli | None |
| [PyPGx](https://github.com/sbslee/pypgx) (`pypgx`) | 药物基因组星号等位基因分型、表型与报告生成 | 药物基因组学、临床基因组学 | 变异注释与解读、结果解读与决策、报告与交付 | library | None |
| [rrBLUP](https://cran.r-project.org/package=rrBLUP) (`rrblup`) | 岭回归 BLUP 基因组预测与 GWAS 的 R 工具包 | 农业基因组学、群体遗传学 | GWAS 与多基因评分、机器学习与建模 | library | None |
| [scirpy](https://scirpy.scverse.org/) (`scirpy`) | 单细胞 TCR/BCR 数据整合、克隆型定义与克隆型网络分析 | 免疫组学、单细胞组学 | 单细胞分析、网络与系统分析、多组学整合 | library | None |
| [scRepertoire](https://bioconductor.org/packages/scRepertoire/) (`screpertoire`) | 单细胞 TCR/BCR 与表达数据整合分析 | 免疫组学、单细胞组学 | 单细胞分析、多组学整合、可视化 | library | None |
| [sommer](https://cran.r-project.org/package=sommer) (`sommer`) | 混合模型与基因组预测框架，适合动植物育种数据 | 农业基因组学、群体遗传学 | GWAS 与多基因评分、机器学习与建模、统计检验与建模 | library | None |
| [TASSEL](https://tassel.bitbucket.io/) (`tassel`) | 作物/动物 GWAS、连锁不平衡与基因组预测工具 | 农业基因组学、群体遗传学 | GWAS 与多基因评分、机器学习与建模、研究设计与样本规划 | cli | None |
| [TRUST4](https://github.com/liulab-dfci/TRUST4) (`trust4`) | 从 bulk/单细胞 RNA-seq 中快速组装 TCR/BCR 序列 | 免疫组学、单细胞组学、转录组学 | 单细胞分析、定量 | cli | None |

### structural_biology（12）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [AlphaFold 3](https://github.com/google-deepmind/alphafold3) (`alphafold3`) | DeepMind 的蛋白-核酸-配体复合物结构预测模型 | 结构生物学、互作组学 | 结构与分子建模、机器学习与建模 | cli | None |
| [AutoDock Vina](https://vina.scripps.edu/) (`autodock-vina`) | 分子对接与结合构象搜索，广泛用于虚拟筛选 | 结构生物学、药物基因组学 | 结构与分子建模、机器学习与建模 | cli | None |
| [ColabFold](https://github.com/sokrypton/ColabFold) (`colabfold`) | 基于 AlphaFold2/ESMFold 的快速蛋白结构预测与复合物建模 | 结构生物学、蛋白质组学 | 结构与分子建模、机器学习与建模 | cli | runnable |
| [DeepChem](https://deepchem.io/) (`deepchem`) | 面向药物发现与分子机器学习的深度学习框架 | 药物基因组学、结构生物学 | 机器学习与建模、结构与分子建模 | library | None |
| [ESMFold](https://github.com/facebookresearch/esm) (`esmfold`) | 基于 ESM-2 语言模型的端到端蛋白结构预测 | 结构生物学 | 结构与分子建模、机器学习与建模 | library | None |
| [Foldseek](https://github.com/steineggerlab/foldseek) (`foldseek`) | 超快蛋白结构相似性搜索与结构数据库比对 | 结构生物学、蛋白质组学 | 结构与分子建模、基准评测与质量控制 | cli | None |
| [Gnina](https://github.com/gnina/gnina) (`gnina`) | 基于深度学习的分子对接与打分工具 | 结构生物学、药物基因组学 | 结构与分子建模、机器学习与建模 | cli | None |
| [GROMACS](https://www.gromacs.org/) (`gromacs`) | 高性能分子动力学模拟，适合蛋白/膜/小分子体系 | 结构生物学 | 结构与分子建模、机器学习与建模 | cli | None |
| [OpenMM](https://openmm.org/) (`openmm`) | 可编程分子动力学引擎，支持 GPU 与自定义力场 | 结构生物学 | 结构与分子建模、机器学习与建模 | library | None |
| [PyMOL](https://pymol.org/) (`pymol`) | 分子结构可视化、比对、突变与图像制作 | 结构生物学 | 结构与分子建模、可视化 | cli | None |
| [PyRosetta](https://www.pyrosetta.org/) (`pyrosetta`) | Rosetta 分子建模与蛋白设计的 Python 接口 | 结构生物学 | 结构与分子建模、机器学习与建模 | library | None |
| [RDKit](https://www.rdkit.org/) (`rdkit`) | 化学信息学工具包，分子描述符、指纹、构象与反应处理 | 药物基因组学、代谢组学、结构生物学 | 结构与分子建模、机器学习与建模、数据获取与格式转换 | library | None |

### transcriptomics（25）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Arriba](https://github.com/suhrig/arriba) (`arriba`) | 快速准确的 RNA-seq 融合基因检测与可视化 | 转录组学、临床基因组学 | CNV/SV 分析、变异检测 | cli | None |
| [Bambu](https://bioconductor.org/packages/bambu/) (`bambu`) | 基于长读长的转录本发现与定量，含新颖 isoform 检测 | 转录组学 | 定量、差异与关联分析 | library | None |
| [clusterProfiler](https://bioconductor.org/packages/clusterProfiler/) (`clusterprofiler`) | R 功能富集与通路分析框架，覆盖 GO/KEGG/Reactome/GSEA | 转录组学、多组学整合、系统生物学 | 功能富集与通路、统计检验与建模、可视化 | library | runnable |
| [DESeq2](https://bioconductor.org/packages/DESeq2/) (`deseq2`) | 负二项广义线性模型的 RNA-seq 差异表达分析标准工具 | 转录组学、表观组学、宏基因组学 | 差异与关联分析、统计检验与建模、可视化 | library | runnable |
| [edgeR](https://bioconductor.org/packages/edgeR/) (`edger`) | 基于负二项模型的差异表达与表达数据分析工具 | 转录组学、表观组学、宏基因组学 | 差异与关联分析、统计检验与建模 | library | runnable |
| [featureCounts](https://subread.sourceforge.net/) (`featurecounts`) | Subread 中的高效 read-level 基因/外显子计数工具 | 转录组学、表观组学 | 定量 | cli | runnable |
| [FLAIR](https://github.com/BrooksLabUCSC/flair) (`flair`) | 长读长 RNA-seq 的 isoform 校正、注释与定量流程 | 转录组学 | 比对与组装、定量、变异检测 | cli | None |
| [GSEApy](https://gseapy.readthedocs.io/) (`gseapy`) | Python 基因集富集分析，支持 GSEA/Enrichr/GSVA 与本地 GMT | 转录组学、多组学整合 | 功能富集与通路、统计检验与建模、可视化 | library | runnable |
| [HISAT2](https://daehwankimlab.github.io/hisat2/) (`hisat2`) | 基于图索引的 RNA-seq 剪接比对器，内存占用低 | 转录组学 | 比对与组装 | cli | runnable |
| [HTSeq](https://htseq.readthedocs.io/) (`htseq`) | 基于 Python 的比对结果计数与通用基因组数据分析 | 转录组学、基因组学 | 定量 | library | None |
| [IsoQuant](https://github.com/ablab/IsoQuant) (`isoquant`) | 长读长 RNA-seq 的 isoform 发现、定量与差异分析 | 转录组学 | 定量、差异与关联分析 | cli | None |
| [kallisto](https://pachterlab.github.io/kallisto/) (`kallisto`) | 基于伪比对的快速转录本定量工具 | 转录组学、单细胞组学 | 定量 | cli | None |
| [LeafCutter](https://github.com/davidaknowles/leafcutter) (`leafcutter`) | 基于剪接 junction 的差异剪接分析，支持 bulk 与单细胞 | 转录组学 | 差异与关联分析 | cli | None |
| [limma](https://bioconductor.org/packages/limma/) (`limma`) | 线性模型与经验贝叶斯框架，支持芯片、RNA-seq 与蛋白组差异分析 | 转录组学、蛋白质组学、代谢组学 | 差异与关联分析、统计检验与建模 | library | None |
| [Oarfish](https://github.com/COMBINE-lab/oarfish) (`oarfish`) | 基于长读长的转录本定量，支持 Nanopore/PacBio | 转录组学 | 定量 | cli | None |
| [REDItools](https://github.com/BioinfoUNIBA/REDItools) (`reditools`) | RNA 编辑位点检测与注释，支持多种编辑类型 | 表观转录组学、转录组学 | 变异检测、变异注释与解读 | cli | None |
| [rMATS](https://github.com/Xinglab/rmats-turbo) (`rmats`) | 多样本差异可变剪接分析，覆盖 SE/RI/A3SS/A5SS/MXE | 转录组学 | 差异与关联分析 | cli | None |
| [RSEM](https://deweylab.github.io/RSEM/) (`rsem`) | 基于 EM 的转录本定量，兼容 bowtie/STAR 比对结果 | 转录组学 | 定量 | cli | None |
| [Salmon](https://combine-lab.github.io/salmon/) (`salmon`) | 基于选择性比对的转录本定量，快速且支持 GC/序列偏差校正 | 转录组学、单细胞组学 | 定量 | cli | runnable |
| SPRINT (`sprint`) | 从 RNA-seq 中检测 A-to-I RNA 编辑事件 | 表观转录组学、转录组学 | 变异检测 | cli | None |
| [STAR](https://github.com/alexdobin/STAR) (`star`) | 高精度 RNA-seq 剪接比对器，支持单细胞 STARsolo 模式 | 转录组学、单细胞组学 | 比对与组装、定量 | cli | runnable |
| [STAR-Fusion](https://github.com/STAR-Fusion/STAR-Fusion) (`star-fusion`) | 基于 STAR 比对的 RNA-seq 融合基因检测 | 转录组学、临床基因组学 | CNV/SV 分析、变异检测 | cli | None |
| [StringTie](https://github.com/gpertea/stringtie) (`stringtie`) | 从 RNA-seq 比对结果组装与定量转录本，支持 merge 模式 | 转录组学 | 比对与组装、定量 | cli | None |
| [Trinity](https://github.com/trinityrnaseq/trinityrnaseq) (`trinity`) | 无参考 RNA-seq de novo 转录本组装与定量流程 | 转录组学 | 比对与组装、定量 | workflow | None |
| [tximport](https://bioconductor.org/packages/tximport/) (`tximport`) | 将 Salmon/kallisto/RSEM 转录本定量汇总为基因水平矩阵 | 转录组学 | 定量、差异与关联分析 | library | None |

### visualization_workflow（21）

| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |
|---|---|---|---|---|---|
| [Bioconda](https://bioconda.github.io/) (`bioconda`) | 生物信息学 Conda 软件频道，提供大量工具的预编译包 | 多组学整合 | 环境与可复现性、数据获取与格式转换 | resource | None |
| [circlize](https://jokergoo.github.io/circlize_book/book/) (`circlize`) | R 环形基因组/多组学可视化框架 | 基因组学、多组学整合 | 可视化 | library | None |
| [Common Workflow Language](https://www.commonwl.org/) (`cwl`) | 描述命令行工具与工作流的开放标准，强调可移植性 | 多组学整合 | 流程编排、环境与可复现性 | workflow | None |
| [ComplexHeatmap](https://bioconductor.org/packages/ComplexHeatmap/) (`complexheatmap`) | R 复杂热图与多图层注释可视化框架 | 多组学整合、转录组学、表观组学 | 可视化、报告与交付 | library | None |
| [Conda](https://docs.conda.io/) (`conda`) | 跨平台包与环境管理器，Bioconda 生态的基础 | 多组学整合 | 环境与可复现性、数据获取与格式转换 | cli | None |
| [Docker](https://www.docker.com/) (`docker`) | 容器化运行时，封装工具依赖并保证环境一致性 | 多组学整合 | 环境与可复现性、流程编排 | cli | None |
| [ggplot2](https://ggplot2.tidyverse.org/) (`ggplot2`) | R 图形语法可视化框架，组学图表的事实标准之一 | 多组学整合、基因组学、转录组学 | 可视化、报告与交付 | library | None |
| [IGV](https://igv.org/) (`igv`) | 基因组浏览器，用于 BAM/VCF/BED/BigWig 的交互式检查 | 基因组学、转录组学、表观组学 | 可视化、质控与预处理 | cli | None |
| [Jupyter](https://jupyter.org/) (`jupyter`) | 交互式计算笔记本环境，支持 Python/R/Julia 与可视化 | 多组学整合 | 报告与交付、可视化、环境与可复现性 | workflow | None |
| [Mamba](https://mamba.readthedocs.io/) (`mamba`) | Conda 的快速兼容实现，显著加速环境求解 | 多组学整合 | 环境与可复现性、数据获取与格式转换 | cli | None |
| [Matplotlib](https://matplotlib.org/) (`matplotlib`) | Python 基础绘图库，支持出版级静态图与自定义布局 | 多组学整合 | 可视化、报告与交付 | library | None |
| [Nextflow](https://www.nextflow.io/) (`nextflow`) | 数据流式工作流引擎，支持容器化、云与 HPC 执行 | 多组学整合 | 流程编排、环境与可复现性 | workflow | None |
| [nf-core](https://nf-co.re/) (`nf-core`) | 社区维护的 Nextflow 最佳实践流程集合 | 多组学整合、基因组学、转录组学、表观组学、蛋白质组学 | 流程编排、环境与可复现性、基准评测与质量控制 | workflow | None |
| [pheatmap](https://cran.r-project.org/package=pheatmap) (`pheatmap`) | 简单易用的 R 热图绘制包，支持聚类与注释 | 多组学整合、转录组学 | 可视化 | library | None |
| [Pixi](https://pixi.sh/) (`pixi`) | 基于 Conda 生态的快速跨平台项目环境与锁文件管理器 | 多组学整合 | 环境与可复现性、流程编排 | cli | None |
| [Plotly](https://plotly.com/) (`plotly`) | 交互式可视化库，支持 Python/R/JS 与 Web 仪表盘 | 多组学整合 | 可视化、报告与交付 | library | None |
| [Quarto](https://quarto.org/) (`quarto`) | 科学出版与可复现报告系统，支持 R/Python/Julia 与多格式输出 | 多组学整合 | 报告与交付、环境与可复现性、可视化 | cli | None |
| [seaborn](https://seaborn.pydata.org/) (`seaborn`) | 基于 Matplotlib 的统计可视化库，适合分布/回归/热图 | 多组学整合 | 可视化、统计检验与建模 | library | None |
| [Singularity / Apptainer](https://apptainer.org/) (`singularity`) | HPC 友好的无守护进程容器运行时，广泛用于生信流程 | 多组学整合 | 环境与可复现性、流程编排 | cli | None |
| [Snakemake](https://snakemake.readthedocs.io/) (`snakemake`) | 基于 Python 的声明式工作流管理系统，强调可复现性 | 多组学整合 | 流程编排、环境与可复现性 | workflow | None |
| [WDL](https://openwdl.org/) (`wdl`) | 面向生物信息学的可读工作流描述语言，Cromwell 等引擎执行 | 多组学整合 | 流程编排、环境与可复现性 | workflow | None |

## 可运行封装

| 工具 | 模式 | 指标数 | 规则数 | 说明 |
|---|---|---|---|---|
| `amrfinderplus` | command | 1 | 2 | NCBI 抗微生物药物耐药基因与毒力因子注释 |
| `bcftools` | command | 3 | 3 | mpileup/call 变异检测，输出压缩 VCF、索引与 bcftools stats |
| `bedtools` | command | 1 | 2 | 基因组区间交集、合并与覆盖统计；本封装运行 intersect |
| `bismark` | command | 3 | 3 | Bisulfite-seq 比对与 DNA 甲基化 calling，输出 BAM 与甲基化报告 |
| `bracken` | command | 2 | 2 | 基于 Kraken 报告重估计物种/属水平丰度 |
| `busco` | command | 5 | 3 | 基于保守单拷贝直系同源基因评估组装/注释完整性 |
| `bwa` | command | 5 | 4 | Burrows-Wheeler 短读长比对，输出排序 BAM 与 flagstat 质控指标 |
| `cellranger` | command | 7 | 5 | 10x Genomics 单细胞 RNA-seq 比对、计数与质控流程 |
| `checkm2` | command | 3 | 3 | 基于机器学习的 MAG 完整度与污染度评估 |
| `clusterprofiler` | script | 4 | 3 | GO/KEGG 功能富集与可视化，输出富集表、汇总与点图 |
| `colabfold` | command | 4 | 3 | 基于 AlphaFold2/ESMFold 的快速蛋白结构预测，输出 PDB 与置信度 |
| `cutadapt` | command | 4 | 2 | 去除测序接头、引物与低质量末端，支持双端与多类别接头 |
| `deeptools` | command | 2 | 2 | 从 BAM 生成标准化覆盖度轨道（BigWig），用于 ChIP/ATAC/RNA 可视化 |
| `demo_qc` | command | 4 | 3 | 内置 mock 工具，用于演示统一封装、指标提取、规则解读与报告生成 |
| `deseq2` | script | 5 | 4 | 负二项 GLM 的 RNA-seq 差异表达分析，输出结果表、标准化计数与 PCA |
| `edger` | script | 5 | 3 | 负二项 quasi-likelihood GLM 差异表达，输出结果表、CPM 与 MDS |
| `fastp` | command | 6 | 4 | 一体化 FASTQ 质控、接头修剪、质量过滤与 HTML/JSON 报告 |
| `fastqc` | command | 6 | 5 | 测序读长质量控制，输出逐碱基质量、GC、接头与过表达序列统计 |
| `featurecounts` | command | 4 | 4 | Subread 的高效 read-level 基因计数，输出计数矩阵与 assignment 汇总 |
| `flye` | command | 3 | 3 | 长读长 de novo 组装，输出组装序列、contig 信息与日志 |
| `gatk` | command | 1 | 2 | GATK germline 变异检测，输出 VCF 与变异计数 |
| `gseapy` | script | 4 | 3 | 基因集富集分析（GSEA/Enrichr），输出富集表、汇总与条形图 |
| `hifiasm` | command | 2 | 2 | HiFi 读长单倍型解析组装，输出 GFA 与转换后的 FASTA |
| `hisat2` | command | 3 | 3 | 基于图索引的 RNA-seq 剪接比对，输出排序 BAM 与比对统计 |
| `iqtree2` | command | 3 | 2 | 最大似然系统发育树推断，输出树文件、日志与模型信息 |
| `kraken2` | command | 1 | 2 | 基于 k-mer 的宏基因组物种分类，输出分类报告与逐 read 结果 |
| `macs3` | command | 2 | 2 | ChIP-seq/ATAC-seq peak calling，输出 narrowPeak、summits 与报告 |
| `mafft` | command | 2 | 2 | 快速多序列比对，输出对齐 FASTA 与序列数统计 |
| `mageck` | command | 3 | 3 | CRISPR 筛选 sgRNA 计数与基因排序，输出基因/sgRNA 汇总 |
| `megahit` | command | 2 | 2 | 快速低内存的宏基因组 de novo 组装，输出 contigs 与统计 |
| `metabat2` | command | 2 | 3 | 基于覆盖度与四核苷酸频率的宏基因组 binning |
| `metaphlan` | command | 2 | 2 | 基于标记基因的宏基因组物种相对丰度分析 |
| `methylkit` | script | 4 | 3 | Bisulfite-seq 差异甲基化分析，输出差异表、样本甲基化与汇总 |
| `minimap2` | command | 4 | 3 | 长读长与 spliced 比对，输出排序 BAM 与比对统计 |
| `mmseqs2` | command | 1 | 2 | 超快序列搜索与聚类；本封装运行 easy-search 输出 m8 比对表 |
| `multiqc` | command | 3 | 2 | 汇总多个 QC/分析工具日志为统一交互式 HTML 报告 |
| `nanoplot` | command | 5 | 4 | Oxford Nanopore/PacBio 长读长数据质控与可视化 |
| `orthofinder` | command | 1 | 2 | 直系同源群推断、物种树构建与比较基因组分析 |
| `plink2` | command | 3 | 3 | 大规模 GWAS 关联分析，输出 GLM 结果与质控日志 |
| `prokka` | command | 3 | 2 | 快速原核基因组/contig 注释，输出 GFF、蛋白序列与统计 |
| `quast` | command | 5 | 4 | 基因组组装质量评估，统计 contig/N50/GC/错配等指标 |
| `salmon` | command | 3 | 2 | 基于选择性比对的转录本定量，输出 TPM/NumReads 与 mapping 统计 |
| `samtools` | command | 5 | 3 | BAM/CRAM 工具集；本封装运行 flagstat 生成比对层面质控指标 |
| `scanpy` | script | 6 | 4 | Python 单细胞分析：QC、归一化、HVG、PCA、整合、聚类、UMAP 与 marker |
| `seqkit` | command | 6 | 3 | FASTA/FASTQ 序列统计、过滤、转换与抽样工具包 |
| `snpeff` | command | 1 | 2 | 变异功能注释与后果预测，输出注释 VCF、CSV 统计与变异计数 |
| `squidpy` | script | 4 | 3 | 空间组学邻域富集、Moran's I 与空间可视化 |
| `star` | command | 5 | 4 | 高精度 RNA-seq 剪接比对，输出排序 BAM、剪接位点与基因计数 |
| `starsolo` | command | 6 | 3 | STAR 内置单细胞定量，输出 10x 兼容矩阵、barcode/feature 与汇总 |
| `vep` | command | 1 | 2 | 变异功能注释与后果预测，输出注释 VCF 与变异计数 |
| `xcms` | script | 4 | 3 | LC-MS 非靶向代谢组峰检测、对齐、分组与特征表导出 |

## 使用

```bash
biotools catalog list --stage variant_calling
biotools catalog show fastp
biotools run fastp -i r1=R1.fq.gz -i r2=R2.fq.gz -p threads=8
biotools run fastp --dry-run -i r1=R1.fq.gz
biotools docs build
```
