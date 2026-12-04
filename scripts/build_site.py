"""Build a biotools-hub site in the AIVC-Publish visual style.

Generates static HTML directly from the same registry, dataset, practice and
report data used by the legacy portal and MkDocs generators. Output defaults
to ``site-mkdocs`` so GitHub Pages configuration stays unchanged.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any

import markdown

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from biotools.core.config import Settings, load_settings
from biotools.data.derived.external_tools import EXTERNAL_TOOLS
from biotools.datasets.manager import load_datasets, load_practices
from biotools.portal.build import GHCR_IMAGE, build_tool_nav, load_reports
from biotools.registry.loader import load_catalog, load_specs, load_taxonomy
from biotools.results.explain import build_explanation

settings: Settings = load_settings()
taxonomy = load_taxonomy(settings)
catalog = load_catalog(settings, taxonomy)
specs = load_specs(settings, catalog)
datasets = load_datasets(settings)
practices = load_practices(settings)
reports = load_reports(settings)

TOOLS = sorted(catalog.tools.values(), key=lambda tool: tool.name.lower())
TOOL_VIEWS = [
    {
        "id": tool.id,
        "name": tool.name,
        "omics": tool.omics,
        "stages": tool.stages,
        "has_spec": tool.id in specs,
        "search_text": " ".join(
            [tool.id, tool.name, tool.summary, " ".join(tool.aliases), " ".join(tool.tags)]
        ).lower(),
    }
    for tool in TOOLS
]
NAV = build_tool_nav(TOOL_VIEWS)
GROUP_COLORS = [
    "#b5482f", "#4a7a8c", "#2f7d72", "#8e6f9e", "#b8860b", "#6b7280",
    "#a0522d", "#3f6f9c", "#7a8b3c", "#9c4f6f", "#4b6f5a", "#8a6d3b",
]

# Tools whose real execution needs a large external database/reference bundle.
# No practice kit: document requirements and give a directly runnable command.
DB_REQUIRED: dict[str, dict[str, str]] = {
    "kraken2": {
        "resource": "Kraken 2 微生物参考库（Standard 或 Core）",
        "size": "Standard ≈ 50–100 GB；Core ≈ 4 GB",
        "source": "https://benlangmead.github.io/aws-indexes/k2",
        "command": "kraken2 --db /path/to/kraken2-db --threads 8 --paired R1.fq.gz R2.fq.gz --report kraken2.report --output kraken2.out",
    },
    "bracken": {
        "resource": "Bracken kmer 分布数据库（由 Kraken 2 报告配套）",
        "size": "与 Kraken 2 库同量级（数十 GB）",
        "source": "https://ccb.jhu.edu/software/bracken/",
        "command": "bracken -d /path/to/kraken2-db -i kraken2.report -o bracken.out -r 150",
    },
    "metaphlan": {
        "resource": "MetaPhlAn 标记基因数据库",
        "size": "约 5–10 GB",
        "source": "https://github.com/biobakery/MetaPhlAn/wiki/MetaPhlAn-4.1",
        "command": "metaphlan reads.fq.gz --input_type fastq --nproc 8 --bowtie2db /path/to/metaphlan_db -o metaphlan.txt",
    },
    "busco": {
        "resource": "BUSCO 谱系数据集（如 eukaryota_odb10）",
        "size": "约 100 MB–数 GB（按谱系）",
        "source": "https://busco.ezlab.org/",
        "command": "busco -i assembly.fa -l eukaryota_odb10 -o busco_out -m genome -c 8",
    },
    "cellranger": {
        "resource": "10x Genomics 参考转录组（需 cellranger mkref 建索引）",
        "size": "约 5–20 GB",
        "source": "https://www.10xgenomics.com/support/software/cell-ranger/downloads",
        "command": "cellranger count --id=sample --transcriptome=/path/to/ref --fastqs=/path/to/fastqs --sample=sample",
    },
    "starsolo": {
        "resource": "STAR 基因组索引 + 10x barcode whitelist",
        "size": "索引约 20–40 GB",
        "source": "https://github.com/alexdobin/STAR/blob/master/docs/STARsolo.md",
        "command": "STAR --runThreadN 16 --genomeDir /path/to/star_index --readFilesIn R2.fq.gz R1.fq.gz --readFilesCommand zcat --soloType CB_UMI_Simple --soloCellFilter EmptyDrops_CR --soloFeatures Gene --outFileNamePrefix starsolo_",
    },
    "star": {
        "resource": "STAR 基因组索引（需 genomeGenerate）",
        "size": "约 20–40 GB（人/小鼠）",
        "source": "https://github.com/alexdobin/STAR",
        "command": "STAR --runThreadN 16 --genomeDir /path/to/star_index --readFilesIn R1.fq.gz R2.fq.gz --readFilesCommand zcat --outFileNamePrefix star_",
    },
    "hisat2": {
        "resource": "HISAT2 基因组索引",
        "size": "约 10–20 GB（人）",
        "source": "https://daehwankimlab.github.io/hisat2/download/",
        "command": "hisat2 -x /path/to/hisat2_index -1 R1.fq.gz -2 R2.fq.gz -p 8 -S aligned.sam",
    },
    "salmon": {
        "resource": "Salmon 转录组索引（需 salmon index 建索引）",
        "size": "约 1–5 GB",
        "source": "https://salmon.readthedocs.io/en/latest/salmon.html",
        "command": "salmon quant -i /path/to/salmon_index -l A -1 R1.fq.gz -2 R2.fq.gz -p 8 -o salmon_quant",
    },
    "bismark": {
        "resource": "Bisulfite 基因组索引（需 bismark_genome_preparation）",
        "size": "约 10–30 GB（人）",
        "source": "https://www.bioinformatics.babraham.ac.uk/projects/bismark/",
        "command": "bismark --genome /path/to/bisulfite_genome -1 R1.fq.gz -2 R2.fq.gz --parallel 4",
    },
    "vep": {
        "resource": "Ensembl VEP cache + FASTA",
        "size": "约 10–30 GB",
        "source": "https://www.ensembl.org/info/docs/tools/vep/index.html",
        "command": "vep -i variants.vcf --cache --dir_cache /path/to/vep_cache --fasta /path/to/genome.fa --assembly GRCh38 -o vep_annotated.vcf",
    },
    "snpeff": {
        "resource": "snpEff 基因组数据库",
        "size": "约 100 MB–数 GB",
        "source": "https://pcingola.github.io/SnpEff/",
        "command": "snpEff GRCh38.86 variants.vcf > snpeff_annotated.vcf",
    },
    "gatk": {
        "resource": "GATK 参考基因组 + 资源包（dbsnp、1000G、Mills indels）",
        "size": "数十 GB",
        "source": "https://gatk.broadinstitute.org/hc/en-us/articles/360035890811-Resource-bundle",
        "command": "gatk HaplotypeCaller -R /path/to/reference.fa -I sample.bam -O variants.g.vcf.gz -ERC GVCF",
    },
    "checkm2": {
        "resource": "CheckM2 模型数据库（首次运行自动下载）",
        "size": "约 100 MB",
        "source": "https://github.com/chklovski/CheckM2",
        "command": "checkm2 predict --input bins_dir --output-directory checkm2_out --threads 8",
    },
    "amrfinderplus": {
        "resource": "NCBI AMRFinderPlus 数据库（amrfinder_update 下载）",
        "size": "约 100–300 MB",
        "source": "https://github.com/ncbi/amr/wiki/Installation",
        "command": "amrfinder -p proteins.faa --database /path/to/amrfinder_db -o amrfinder.out",
    },
    "bwa": {
        "resource": "BWA 参考基因组索引（.bwt/.fai/.sa 等，需 bwa index 建立）",
        "size": "约 3–5 GB（人）/ 数 MB（细菌）",
        "source": "https://bio-bwa.sourceforge.net/bwa.shtml",
        "command": "bwa index reference.fa && bwa mem -t 8 reference.fa R1.fq.gz R2.fq.gz | samtools sort -@ 8 -o aligned.bam -",
    },
    "filtlong": {
        "resource": "Oxford Nanopore 长读 FASTQ（需质量值与读长分布）",
        "size": "依项目而定；建议先用 min_length 与 keep_percent 控制输出",
        "source": "https://github.com/rrwick/Filtlong",
        "command": "filtlong --min_length 1000 --keep_percent 90 --target_bases 500000000 reads.fastq.gz | gzip > filtered.fastq.gz",
    },
    "porechop": {
        "resource": "Oxford Nanopore 原始 reads（接头序列由工具内置）",
        "size": "依项目而定；无大型数据库",
        "source": "https://github.com/rrwick/Porechop",
        "command": "porechop -i reads.fastq.gz -o trimmed.fastq.gz -t 8",
    },
    "metabat2": {
        "resource": "宏基因组 assembly（多 contig FASTA）+ 同源 depth 文件",
        "size": "依数据而异；depth 需与 contig 名严格匹配",
        "source": "https://bitbucket.org/berkeleylab/metabat/src/master/",
        "command": "metabat2 -i assembly.fa -a depth.txt -o bins -m 1500 -t 8",
    },
    "macs3": {
        "resource": "无需大型数据库；需处理组/对照组 BAM 与有效基因组大小",
        "size": "—",
        "source": "https://macs3-project.github.io/MACS/",
        "command": "macs3 callpeak -t treatment.bam -c control.bam -f BAM -g hs -n macs3_out",
    },
    "iqtree2": {
        "resource": "多序列比对文件（FASTA/Phylip），需足够同源位点",
        "size": "依序列数与长度",
        "source": "https://iqtree.github.io/",
        "command": "iqtree2 -s alignment.fa -m MFP -B 1000 --prefix iqtree_out",
    },
    "checkv": {
        "resource": "CheckV 数据库（checkv download-database）与病毒/噬菌体 contigs FASTA",
        "size": "数据库约数 GB",
        "source": "https://bitbucket.org/berkeleylab/checkv/src/master/",
        "command": "checkv end_to_end contigs.fa checkv_out -d /path/to/checkv_db -t 8",
    },
    "fasttree": {
        "resource": "多序列比对文件（蛋白或核酸 FASTA/Phylip），至少多条同源序列",
        "size": "依序列数与长度",
        "source": "http://www.microbesonline.org/fasttree/",
        "command": "FastTree -nt alignment.fa > tree.nwk",
    },
    "vcftools": {
        "resource": "真实 VCF/BCF 文件（通常来自变异检测流程）",
        "size": "依样本与位点数量；可小至数百 KB",
        "source": "https://vcftools.github.io/documentation.html",
        "command": "vcftools --vcf variants.vcf --minQ 20 --minDP 10 --recode --recode-INFO-all --out filtered",
    },
    "trimal": {
        "resource": "多序列比对文件（FASTA/CLUSTAL），至少 2 条同源序列",
        "size": "依序列数与长度",
        "source": "https://github.com/inab/trimal",
        "command": "trimal -in alignment.fa -out trimmed.fa -automated1",
    },
    "flye": {
        "resource": "长读测序数据（PacBio HiFi / Oxford Nanopore），建议 ≥ 500 Mb .clean reads",
        "size": "数据依项目而异；组装需 10–100 GB 内存",
        "source": "https://github.com/mikolmor/flye",
        "command": "flye --nano-raw reads.fastq.gz --genome-size 4.6m --out-dir flye_out -t 8",
    },
    "hifiasm": {
        "resource": "PacBio HiFi reads（或 Nanopore + Hi-C）——需要长读专用数据",
        "size": "数据依项目而异；高保真组装需较多内存",
        "source": "https://github.com/chhylp123/hifiasm",
        "command": "hifiasm -o hifiasm_out -t 8 reads.fasta.gz",
    },
    "iqtree2": {
        "resource": "多序列比对文件（FASTA/Phylip），同源序列集",
        "size": "依序列数/长度；模型选择需足够位点",
        "source": "https://iqtree.github.io/",
        "command": "iqtree2 -s alignment.fa -m MFP -B 1000 --prefix iqtree_out",
    },
    "mafft": {
        "resource": "多条同源序列 FASTA（单序列比对无意义）",
        "size": "依序列数；高精度模式 L-INS-i 更耗时",
        "source": "https://mafft.cbrc.jp/alignment/software/",
        "command": "mafft --auto sequences.fa > aligned.fa",
    },
    "mageck": {
        "resource": "CRISPR screen sgRNA 计数矩阵（含 sgRNA ID 与样本列）",
        "size": "依文库规模；需真实筛选设计",
        "source": "https://sourceforge.net/projects/mageck/",
        "command": "mageck test -k counts.txt -t treated -c control -n mageck_out",
    },
    "methylkit": {
        "resource": "亚硫酸氢盐测序的甲基化位点报告（bismark/methylExtract 输出）",
        "size": "依位点数量；需全基因组或目标区域甲基化调用",
        "source": "https://bioconductor.org/packages/release/bioc/html/methylKit.html",
        "command": "Rscript -e 'library(methylKit); myobj=read.bismark(c(\"CpG_report_1.txt\",\"CpG_report_2.txt\"), sample.id=c(\"s1\",\"s2\"))'",
    },
    "orthofinder": {
        "resource": "多个物种的蛋白序列集（每物种一个 FASTA）",
        "size": "依物种数与蛋白数；运行较耗时",
        "source": "https://github.com/davidemms/OrthoFinder",
        "command": "orthofinder -f proteomes_dir -t 8",
    },
    "plink2": {
        "resource": "PLINK binary 基因型数据（.bed/.bim/.fam）",
        "size": "依样本与 SNP 数；1000 Genomes 等公开数据可获取",
        "source": "https://www.cog-genomics.org/plink/2.0/",
        "command": "plink2 --bfile cohort --freq --out plink_out",
    },
    "squidpy": {
        "resource": "空间转录组数据（Visium / MERFISH，h5ad 或 AnnData）",
        "size": "依样本与 spot 数；需配套图像与坐标",
        "source": "https://squidpy.readthedocs.io/",
        "command": "python -c \"import squidpy as sq; adata=sq.read.visium('visium_dir'); print(adata)\"",
    },
    "xcms": {
        "resource": "LC-MS 原始数据（mzML/mzXML 格式）",
        "size": "依样本数与扫描点数；通常需转换原始数据",
        "source": "https://xcmsonline.scripps.edu/",
        "command": "Rscript -e 'library(xcms); raw_data <- read.msworkspace(\"raw_data.mzML\")'",
    },
}

# Curated entries override generated ones; generated entries cover all remaining
# catalog-only tools so no tool page is empty.
DB_REQUIRED = {**EXTERNAL_TOOLS, **DB_REQUIRED}

DOCS = [
    ("spec", "封装规范", ROOT / "docs" / "SPEC.md"),
    ("data", "数据规范", ROOT / "docs" / "DATA.md"),
    ("deployment", "部署方式", ROOT / "docs" / "DEPLOYMENT.md"),
    ("survey", "DeepSeek 调研", ROOT / "docs" / "SURVEY.md"),
    ("testing", "真实数据测试", ROOT / "docs" / "TESTING.md"),
    ("contributing", "贡献指南", ROOT / "CONTRIBUTING.md"),
    ("security", "安全策略", ROOT / "SECURITY.md"),
    ("changelog", "更新日志", ROOT / "CHANGELOG.md"),
]


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def md(text: str) -> str:
    return markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )


STYLE = r"""/* biotools-hub · AIVC-Publish 风格：墨色侧栏 + 暖白内容 + 砖红强调 */
:root{ --bg:#faf9f6; --side:#23211c; --side2:#322e27; --side-text:#d6d1c6; --side-dim:#9b948a;
  --ink:#2b2823; --ink-soft:#5e584e; --muted:#8d867a; --line:#e8e3d8; --accent:#b5482f; --accent-d:#8f3522;
  --accent-soft:#f4e9e4; --card:#ffffff; --green:#4a7a52; }
*{box-sizing:border-box;}
html{scroll-behavior:smooth;}
body{margin:0;background:linear-gradient(180deg,#fcfbf8 0%,#f5f3ee 100%);color:var(--ink);
  font-family:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;line-height:1.75;}
.side{position:fixed;top:0;left:0;width:264px;height:100vh;overflow-y:auto;background:linear-gradient(168deg,#2a2722 0%,#211e19 60%,#1a1813 100%);border-right:1px solid rgba(181,72,47,.25);padding:22px 12px 40px;z-index:70;}
.brand{font:700 16px/1 "Courier New",monospace;letter-spacing:.18em;color:#e3b6aa;margin:4px 8px 18px;}
.sidenav{display:flex;flex-direction:column;gap:2px;font-size:14px;}
.sidenav>a{color:var(--side-text);text-decoration:none;padding:8px 12px;border-radius:6px;}
.sidenav>a:hover{background:var(--side2);color:#fff;}
.sidenav>a.cur{background:rgba(181,72,47,.20);color:#e3b6aa;font-weight:600;}
.navgrp{margin:4px 0;}
.navgrp>summary{list-style:none;cursor:pointer;padding:8px 12px;border-radius:6px;color:#cbd5e1;font-weight:600;font-size:14px;user-select:none;}
.navgrp>summary::-webkit-details-marker{display:none;}
.navgrp>summary::before{content:"\25b8";display:inline-block;margin-right:8px;font-size:10px;transition:transform .15s;color:var(--accent);}
.navgrp[open]>summary::before{transform:rotate(90deg);}
.navgrp>summary:hover{background:var(--side2);}
.navgrp>summary.cur{color:#e3b6aa;}
.sub{display:block;padding:7px 12px 7px 32px;font-size:13px;color:var(--side-dim);text-decoration:none;border-radius:6px;}
.sub:hover{background:var(--side2);color:#fff;}
.sub.cur{background:rgba(181,72,47,.20);color:#e3b6aa;font-weight:600;}
.cnt{color:#8d867a;font-weight:400;}
.navgrp>summary{display:flex;align-items:center;}
.navgrp>summary .dot{flex:none;width:9px;height:9px;border-radius:50%;margin-right:9px;}
.navgrp>summary .cnt{margin-left:auto;margin-right:4px;}
.navsub{margin:2px 0 3px 8px;border-left:2px solid var(--side2);}
.navsub>summary{list-style:none;cursor:pointer;display:flex;align-items:center;padding:6px 12px 6px 14px;font-size:13px;color:#cbd5e1;border-radius:6px;user-select:none;}
.navsub>summary::-webkit-details-marker{display:none;}
.navsub>summary::before{content:"\25b8";display:inline-block;margin-right:6px;font-size:9px;transition:transform .15s;color:var(--accent);}
.navsub[open]>summary::before{transform:rotate(90deg);}
.navsub>summary.cur{color:#e3b6aa;font-weight:600;}
.navsub>summary:hover{background:var(--side2);}
.navsub .sub{padding-left:20px;font-size:12.5px;}
.side-foot{margin:18px 10px 0;padding-top:12px;border-top:1px solid var(--side2);color:var(--side-dim);font-size:11px;line-height:1.6;}
.content{margin-left:264px;}
.wrap{max-width:920px;margin:0 auto;padding:38px 30px 90px;}
.menubtn{display:none;position:fixed;top:12px;left:12px;z-index:90;width:42px;height:42px;border:none;border-radius:8px;
  background:var(--accent);color:#fff;font-size:18px;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.2);}
.crumb{font-size:13px;color:var(--muted);margin:0 0 18px;}
.crumb a{color:var(--accent);text-decoration:none;}
.masthead{border-bottom:2px solid var(--accent);padding:0 0 22px;margin-bottom:10px;}
.kicker{font:600 12px/1 "Courier New",monospace;letter-spacing:.3em;color:var(--accent);text-transform:uppercase;}
h1{font-family:"Songti SC","SimSun",serif;font-size:33px;font-weight:700;margin:10px 0 6px;color:#23211c;line-height:1.25;}
h2{font-family:"Songti SC","SimSun",serif;font-size:25px;font-weight:700;margin:8px 0 4px;color:#23211c;scroll-margin-top:24px;}
h3{font-size:17px;margin:26px 0 8px;color:#23211c;scroll-margin-top:24px;}
.sub{color:var(--muted);font-size:15px;margin:0;}
.lead{margin:18px 0 0;font-size:16px;color:var(--ink-soft);}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0;}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;text-align:center;box-shadow:0 1px 2px rgba(0,0,0,.03);}
.stat .v{font:700 26px/1 "Courier New",monospace;color:var(--accent-d);}
.stat .l{color:var(--muted);font-size:12px;margin-top:6px;}
section{border-top:1px solid var(--line);margin-top:42px;padding-top:28px;scroll-margin-top:24px;}
.sec-kicker{font:600 12px/1 "Courier New",monospace;letter-spacing:.28em;color:var(--accent);text-transform:uppercase;}
.sec-one{color:var(--muted);font-size:15px;margin:0 0 18px;}
p{margin:10px 0;color:var(--ink-soft);}
ul{margin:8px 0;padding-left:22px;} li{margin:5px 0;color:var(--ink-soft);}
code{font-family:"Courier New",monospace;background:#f3f0e8;padding:1px 5px;border-radius:4px;font-size:13px;}
pre{background:#26231d;color:#e6e0d4;border-radius:8px;padding:14px 16px;overflow-x:auto;}
pre code{background:transparent;padding:0;color:inherit;font-size:13px;line-height:1.6;}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0;}
.card{border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--card);box-shadow:0 1px 2px rgba(0,0,0,.03);}
.card .t{font-weight:600;margin:6px 0 4px;color:#23211c;}
.card .d{color:var(--muted);font-size:13px;margin:0;}
.sklist{border:1px solid var(--line);background:var(--card);border-radius:12px;overflow:hidden;margin:18px 0;}
.sklist a,.sklist div{padding:12px 16px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;text-decoration:none;color:var(--ink);gap:12px;}
.sklist a:last-child,.sklist div:last-child{border-bottom:none;}
.sklist a:hover{background:var(--accent-soft);}
.tag{display:inline-block;font:600 11px/1 "Courier New",monospace;padding:3px 8px;border-radius:4px;letter-spacing:.05em;white-space:nowrap;}
.tag-run{background:var(--accent);color:#fff;}
.tag-cat{background:#e2e8f0;color:#64748b;}
.tag-practice{background:var(--green);color:#fff;}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;padding:13px 16px;font-size:14px;color:var(--ink-soft);}
.tbl-wrap{position:relative;margin:16px 0;overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card);}
.tbl-wrap table{width:100%;border-collapse:collapse;font-size:14px;margin:0;}
.tbl-wrap th,.tbl-wrap td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;color:var(--ink-soft);vertical-align:top;}
.tbl-wrap th{background:var(--accent-soft);color:var(--accent-d);font-weight:600;}
.tbl-wrap tr:last-child td{border-bottom:none;}
.codewrap{position:relative;margin:12px 0;}
.copy{position:absolute;top:8px;right:8px;z-index:3;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;background:rgba(35,33,28,.78);color:#fff;border:none;border-radius:7px;cursor:pointer;opacity:0;transition:opacity .15s ease;}
.codewrap:hover .copy{opacity:1;}
.copy.ok{background:var(--green);}
.tm-wrap{position:relative;margin:18px 0;}
.tm-tip{position:absolute;display:none;pointer-events:none;z-index:6;background:#23211c;color:#e6e0d4;font-size:12.5px;line-height:1.55;padding:8px 11px;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.28);max-width:220px;}
.tm-legend{display:flex;flex-wrap:wrap;gap:8px 16px;margin:14px 0 2px;}
.tm-lg{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--ink-soft);}
.tm-lg i{width:12px;height:12px;border-radius:3px;display:inline-block;}
footer{margin-top:60px;border-top:1px solid var(--line);padding-top:22px;color:var(--muted);font-size:13px;}
footer a{color:var(--accent);text-decoration:none;}
.totop{position:fixed;right:22px;bottom:22px;z-index:60;width:42px;height:42px;border-radius:50%;border:none;background:var(--accent);color:#fff;font-size:18px;cursor:pointer;display:none;box-shadow:0 2px 10px rgba(0,0,0,.18);}
@media(max-width:900px){
  .side{transform:translateX(-100%);transition:transform .22s ease;box-shadow:4px 0 24px rgba(0,0,0,.3);}
  .side.open{transform:none;}
  .content{margin-left:0;}
  .wrap{padding:64px 18px 80px;}
  .stats{grid-template-columns:repeat(2,1fr);}
  .cards{grid-template-columns:1fr;}
  .menubtn{display:block;}
}
"""

SCRIPT = r"""<script>
var COPY_ICON='COPY';var OK_ICON='OK';
function mkCopy(){var b=document.createElement('button');b.type='button';b.className='copy';b.setAttribute('aria-label','复制');b.textContent=COPY_ICON;return b;}
function bindCopy(btn,getText){btn.addEventListener('click',function(e){e.stopPropagation();navigator.clipboard.writeText(getText()).then(function(){btn.textContent=OK_ICON;btn.classList.add('ok');setTimeout(function(){btn.textContent=COPY_ICON;btn.classList.remove('ok');},1400);});});}
document.querySelectorAll('pre code').forEach(function(block){var wrap=document.createElement('div');wrap.className='codewrap';block.parentNode.insertBefore(wrap,block.parentNode.firstChild);wrap.appendChild(block.parentNode.removeChild(block));var btn=mkCopy();bindCopy(btn,function(){return block.textContent;});wrap.appendChild(btn);});
document.querySelectorAll('.tbl-wrap table').forEach(function(tbl){var btn=mkCopy();bindCopy(btn,function(){return [].slice.call(tbl.querySelectorAll('tr')).map(function(tr){return [].slice.call(tr.children).map(function(td){return td.innerText.replace(/\t/g,' ').replace(/\n/g,' ');}).join('\t');}).join('\n');});tbl.parentNode.appendChild(btn);});
var tb=document.getElementById('totop');window.addEventListener('scroll',function(){tb.style.display=window.scrollY>600?'block':'none';});tb.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
var mb=document.getElementById('menubtn'),sd=document.getElementById('side');if(mb){mb.addEventListener('click',function(){sd.classList.toggle('open');});}
document.querySelectorAll('.sidenav a').forEach(function(a){a.addEventListener('click',function(){sd.classList.remove('open');});});
(function(){var KEY='biotoolsNavState';function load(){try{return JSON.parse(localStorage.getItem(KEY)||'{}');}catch(e){return {};}}function save(st){try{localStorage.setItem(KEY,JSON.stringify(st));}catch(e){}}var st=load();var defs=document.querySelectorAll('.sidenav details[data-key]');defs.forEach(function(d){if(d.querySelector('.cur')){d.open=true;return;}var k=d.getAttribute('data-key');if(k in st){d.open=st[k];}});defs.forEach(function(d){d.addEventListener('toggle',function(){var k=d.getAttribute('data-key');st[k]=d.open;save(st);});});})();
</script>"""


def sidebar(root: str, current_tool: str | None, active: str) -> str:
    def href(path: str) -> str:
        return root + path

    parts = [
        '<aside class="side" id="side"><div class="brand">BIOTOOLS / HUB</div>',
        '<nav class="sidenav" aria-label="站点导航">',
        f'<a class="{"cur" if active == "home" else ""}" href="{href("index.html")}">工具首页</a>',
        f'<a class="{"cur" if active == "catalog" else ""}" href="{href("catalog/index.html")}">全景目录</a>',
        f'<a class="{"cur" if active == "runnable" else ""}" href="{href("runnable/index.html")}">可运行工具</a>',
        f'<a class="{"cur" if active == "datasets" else ""}" href="{href("datasets/index.html")}">练习数据</a>',
        f'<a class="{"cur" if active == "docs" else ""}" href="{href("docs/index.html")}">文档</a>',
    ]
    for index, group in enumerate(NAV["groups"]):
        color = GROUP_COLORS[index % len(GROUP_COLORS)]
        is_current = any(tool["id"] == current_tool for tool in group["tools"])
        parts.append(
            f'<details class="navgrp" data-key="G:{esc(group["label"])}"{" open" if is_current else ""}>'
            f'<summary><span class="dot" style="background:{color}"></span>{esc(group["label"])}'
            f'<span class="cnt">×{len(group["tools"])}</span></summary>'
        )
        parts.append(f'<details class="navsub" data-key="C:{esc(group["label"])}"{" open" if is_current else ""}>')
        parts.append(f'<summary class="{"cur" if is_current else ""}">{esc(group["label"])}工具</summary>')
        for tool in group["tools"]:
            cur = ' cur' if tool["id"] == current_tool else ""
            parts.append(
                f'<a class="sub{cur}" href="{href(f"tools/{tool["id"]}/index.html")}">{esc(tool["name"])}</a>'
            )
        parts.append("</details></details>")
    parts.append(
        f'<details class="navgrp" data-key="G:全部工具"><summary><span class="dot" style="background:#6b7280"></span>'
        f'全部工具<span class="cnt">×{len(NAV["all"])}</span></summary>'
        f'<div class="side-foot">共 {len(TOOLS)} 个目录条目 · {len(specs)} 个可运行封装<br>静态站点 · 不执行工具</div></details>'
    )
    parts.append("</nav></aside>")
    return "".join(parts)


def page(
    title: str,
    body: str,
    root: str = "",
    *,
    current_tool: str | None = None,
    active: str = "",
    extra_head: str = "",
    extra_script: str = "",
) -> str:
    stylesheet = root + "style.css"
    return (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(title)} · biotools-hub</title>\n"
        f'<link rel="stylesheet" href="{stylesheet}">\n{extra_head}\n</head>\n<body>\n'
        + sidebar(root, current_tool, active)
        + '<button class="menubtn" id="menubtn" aria-label="菜单">☰</button>'
        + '<div class="content"><div class="wrap">'
        + body
        + '<footer><p><a href="' + root + 'index.html">← 返回工具首页</a> · '
        + "biotools-hub · 静态目录，不执行分析 · MIT License</p></footer>"
        + "</div></div>"
        + '<button class="totop" id="totop">↑</button>'
        + SCRIPT
        + extra_script
        + "\n</body>\n</html>\n"
    )


def write(site: Path, path: str, content: str) -> None:
    target = site / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build_home(site: Path) -> None:
    stats = catalog.stats()
    runnable = stats["by_wrapper"].get("runnable", 0)
    body = [
        '<div class="masthead"><div class="kicker">TOOL CATALOG / UNIFIED RUNTIME</div>',
        "<h1>生信工具全景目录<br>与统一封装运行时</h1>",
        '<p class="sub">跨组学、跨分析阶段检索工具；用同一份 YAML 规范描述输入、命令、输出、指标与解读规则。</p>',
        '<p class="lead">这不是链接列表。每个可运行工具都有 <strong>ToolSpec</strong> 封装、'
        '<strong>真实公开数据练习</strong>、<strong>自动生成的解读报告</strong>，'
        "并支持本地、SSH、SLURM 与容器执行。中性、证据驱动、可复现。</p></div>",
        '<section id="overview"><div class="sec-kicker">OVERVIEW</div><h2>这个目录收录什么</h2>',
        '<div class="stats">',
        f'<div class="stat"><div class="v">{stats["total"]}</div><div class="l">个目录条目</div></div>',
        f'<div class="stat"><div class="v">{runnable}</div><div class="l">个可运行封装</div></div>',
        f'<div class="stat"><div class="v">{len(practices)}</div><div class="l">个真实练习包</div></div>',
        f'<div class="stat"><div class="v">{len(datasets)}</div><div class="l">个公开数据集</div></div>',
        "</div>",
        '<div class="note"><b>原则</b>：工具测试只用真实、公开、可追溯的小数据；记录 URL、sha256、'
        "license 与 provenance；原始数据不入库。规则阈值是领域经验值，不是临床结论。</div>",
        '<p style="margin-top:14px;">快速开始：<code>pip install biotools-hub</code> → '
        '<code>biotools practice coverage</code> → <code>biotools practice run fastp</code>。</p>',
        "</section>",
        '<section id="map"><div class="sec-kicker">OMICS MAP</div><h2>组学地图 · 工具分布</h2>',
        f'<p class="sec-one">覆盖 {len(taxonomy.omics)} 个组学维度、{len(taxonomy.stages)} 个分析阶段。'
        "<b>色块面积 = 工具数</b>，<b>颜色 = 组学</b>；悬停查看明细，点击进入组学下的工具。</p>",
        '<div class="tm-wrap"><div id="tm"></div><div class="tm-tip" id="tm-tip"></div></div>',
        '<div class="tm-legend" id="tm-legend"></div></section>',
        '<section id="entries"><div class="sec-kicker">ENTRY POINTS</div><h2>从哪开始</h2>',
        '<div class="cards">',
        '<div class="card"><div class="t">全景目录</div><p class="d">363 个条目、23 个组学、29 个阶段，支持检索。</p>'
        '<p><a href="catalog/index.html">进入目录 →</a></p></div>',
        '<div class="card"><div class="t">可运行工具</div><p class="d">51 个带 ToolSpec 的封装，按领域分组。</p>'
        '<p><a href="runnable/index.html">查看封装 →</a></p></div>',
        '<div class="card"><div class="t">真实数据练习</div><p class="d">13 个练习包，用公开真实数据跑通一次。</p>'
        '<p><a href="datasets/index.html">查看数据 →</a></p></div>',
        '<div class="card"><div class="t">文档与规范</div><p class="d">封装规范、数据策略、测试与部署。</p>'
        '<p><a href="docs/index.html">阅读文档 →</a></p></div>',
        "</div></section>",
    ]
    tree = {"name": "biotools", "children": []}
    for index, omics in enumerate(sorted(taxonomy.omics, key=lambda item: item.order)):
        count = sum(1 for tool in TOOLS if omics.id in tool.omics)
        if count:
            tree["children"].append(
                {
                    "name": omics.label,
                    "color": GROUP_COLORS[index % len(GROUP_COLORS)],
                    "children": [{"name": omics.id, "value": count, "done": True}],
                }
            )
    treemap = r"""<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
<script>(function(){
const TREE = __TREE__;
const tip=document.getElementById('tm-tip'),WRAP=document.querySelector('.tm-wrap');
const W=920,H=440,PADTOP=18,PIN=3;
const root=d3.hierarchy(TREE).sum(function(d){return d.value||0;}).sort(function(a,b){return b.value-a.value;});
d3.treemap().size([W,H]).paddingOuter(2).paddingTop(PADTOP).paddingInner(PIN)(root);
const svg=d3.select('#tm').append('svg').attr('viewBox','0 0 '+W+' '+H).attr('preserveAspectRatio','xMidYMid meet').style('width','100%').style('height','auto').style('display','block');
root.children.forEach(function(d){svg.append('text').attr('x',d.x0+6).attr('y',d.y0+13).attr('fill',d.data.color).attr('font-size',12).attr('font-weight',700).text(d.data.name+' · '+d.value);});
root.leaves().forEach(function(leaf){const c=leaf.data,d=leaf.parent.data,w=leaf.x1-leaf.x0,h=leaf.y1-leaf.y0;if(w<1||h<1)return;
const base=d3.color(d.color),sibs=leaf.parent.children,frac=sibs.length>1?sibs.indexOf(leaf)/(sibs.length-1):0;
const fill=base.brighter(0.2+frac*0.9).formatHex();
svg.append('rect').attr('x',leaf.x0).attr('y',leaf.y0).attr('width',w).attr('height',h).attr('fill',fill).attr('stroke','#fff').attr('stroke-width',2).attr('rx',2)
.on('mousemove',function(e){const wr=WRAP.getBoundingClientRect();tip.style.display='block';let mx=e.clientX-wr.left+14,my=e.clientY-wr.top+14;if(mx+230>wr.width)mx=wr.width-230;tip.style.left=mx+'px';tip.style.top=my+'px';tip.innerHTML='<b>'+d.name+'</b><br>组学：'+d.name+'<br>工具数：×'+c.value;})
.on('mouseleave',function(){tip.style.display='none';});
if(w>46&&h>24){svg.append('text').attr('x',leaf.x0+5).attr('y',leaf.y0+(h>34?16:h/2+4)).attr('fill','#23211c').attr('font-size',12).attr('font-weight',600).text(c.name);}
});
const legend=document.getElementById('tm-legend');root.children.forEach(function(d){const el=document.createElement('span');el.className='tm-lg';el.innerHTML='<i style="background:'+d.data.color+'"></i>'+d.data.name+' <b>'+d.value+'</b>';legend.appendChild(el);});
})();</script>""".replace("__TREE__", json.dumps(tree, ensure_ascii=False))
    write(site, "index.html", page("biotools-hub", "".join(body), active="home", extra_script=treemap))


def build_catalog(site: Path) -> None:
    omics_labels = {item.id: item.label for item in taxonomy.omics}
    stage_labels = {item.id: item.label for item in taxonomy.stages}
    rows = []
    for tool in TOOLS:
        spec = specs.get(tool.id)
        practice = " · 练习" if tool.id in practices else ""
        tag = "tag-run" if spec else "tag-cat"
        label = "可运行" if spec else tool.wrapper.status
        omics = "、".join(omics_labels.get(item, item) for item in tool.omics[:2]) or "-"
        stages = "、".join(stage_labels.get(item, item) for item in tool.stages[:2]) or "-"
        rows.append(
            f'<a href="../tools/{tool.id}/index.html"><span>{esc(tool.name)} '
            f'<span class="sub">{esc(tool.summary[:70])}</span></span>'
            f'<span class="tag {tag}">{label}{practice}</span></a>'
            f"<!-- {esc(omics)} {esc(stages)} -->"
        )
    body = (
        '<div class="crumb"><a href="index.html">工具首页</a> › 全景目录</div>'
        '<div class="masthead"><div class="kicker">CATALOG</div><h1>全景目录</h1>'
        f'<p class="sub">共 {len(TOOLS)} 个条目 · {len(specs)} 个可运行封装 · {len(taxonomy.omics)} 个组学</p></div>'
        '<div class="note">按名称、用途、组学与阶段浏览。点击条目查看封装、运行命令与报告。</div>'
        '<div class="sklist">' + "".join(rows) + "</div>"
    )
    write(site, "catalog/index.html", page("全景目录", body, root="../", active="catalog"))


def build_runnable(site: Path) -> None:
    rows = []
    for tool_id, spec in sorted(specs.items()):
        tool = catalog.tools[tool_id]
        practice = "练习" if tool_id in practices else "-"
        container = spec.execution.container or "-"
        rows.append(
            f'<a href="../tools/{tool_id}/index.html"><span>{esc(tool.name)} <span class="sub">v{esc(spec.version)} · 练习 {practice}</span></span>'
            f'<span class="tag tag-run">RUNNABLE</span></a>'
            f"<!-- {esc(container)} -->"
        )
    body = (
        '<div class="crumb"><a href="../index.html">工具首页</a> › 可运行工具</div>'
        '<div class="masthead"><div class="kicker">RUNNABLE</div><h1>可运行工具</h1>'
        f'<p class="sub">{len(specs)} 个 ToolSpec 封装 · 统一命令、指标与解读报告</p></div>'
        '<div class="sklist">' + "".join(rows) + "</div>"
    )
    write(site, "runnable/index.html", page("可运行工具", body, root="../", active="runnable"))


def build_datasets(site: Path) -> None:
    rows = []
    for dataset_id, dataset in sorted(datasets.items()):
        tool_ids = sorted(
            tool for tool, practice in practices.items()
            if practice.dataset == dataset_id
            or any((slot.dataset or practice.dataset) == dataset_id for slot in practice.inputs)
        )
        rows.append(
            f'<a href="{dataset_id}/index.html"><span>{esc(dataset.title)} '
            f'<span class="sub">{esc(dataset.format)} · {dataset.total_size:,} bytes · {len(tool_ids)} 个练习</span></span>'
            f'<span class="tag tag-practice">REAL DATA</span></a>'
        )
        detail = [
            '<div class="crumb"><a href="../../index.html">工具首页</a> › '
            f'<a href="../index.html">练习数据</a> › {esc(dataset.id)}</div>',
            '<div class="masthead"><div class="kicker">PUBLIC DATASET</div>'
            f'<h1>{esc(dataset.title)}</h1><p class="sub">{esc(dataset.description)}</p></div>',
            '<section><div class="sec-kicker">PROVENANCE</div><h2>来源与许可</h2>',
            f'<p>来源：{esc(dataset.source.provenance)}</p>',
            f'<p>License：{esc(dataset.source.license)}</p>',
            f'<p>主页：<a href="{esc(dataset.source.url or "#")}">{esc(dataset.source.url or "-")} ↗</a></p>',
            "</section>",
            '<section><div class="sec-kicker">FILES</div><h2>文件清单</h2><div class="tbl-wrap"><table>',
            "<thead><tr><th>文件</th><th>URL</th><th>sha256</th><th>大小</th></tr></thead><tbody>",
        ]
        for item in dataset.files:
            detail.append(
                f'<tr><td><code>{esc(item.name)}</code></td>'
                f'<td><a href="{esc(item.url)}">下载 ↗</a></td>'
                f'<td><code>{esc(item.sha256[:16])}…</code></td><td>{item.size_bytes:,}</td></tr>'
            )
        detail.append("</tbody></table></div>")
        detail.append(
            f'<div class="codewrap"><pre><code>biotools data fetch {esc(dataset.id)}</code></pre></div>'
        )
        if tool_ids:
            detail.append('<section><div class="sec-kicker">PRACTICE</div><h2>关联练习</h2><div class="sklist">')
            for tool_id in tool_ids:
                detail.append(
                    f'<a href="../../tools/{tool_id}/index.html"><span>{esc(catalog.tools[tool_id].name)}</span>'
                    '<span class="tag tag-run">PRACTICE</span></a>'
                )
            detail.append("</div></section>")
        write(
            site,
            f"datasets/{dataset_id}/index.html",
            page(dataset.title, "".join(detail), root="../../", active="datasets"),
        )
    body = (
        '<div class="crumb"><a href="../index.html">工具首页</a> › 练习数据</div>'
        '<div class="masthead"><div class="kicker">REAL DATA</div><h1>真实练习数据</h1>'
        f'<p class="sub">{len(datasets)} 个公开数据集 · {len(practices)} 个练习包</p></div>'
        '<div class="note">只用真实、公开、可追溯的小数据；记录 URL、sha256、size、license 与 provenance；'
        "原始数据不进 Git。</div>"
        '<div class="sklist">' + "".join(rows) + "</div>"
    )
    write(site, "datasets/index.html", page("练习数据", body, root="../", active="datasets"))


def build_docs(site: Path) -> None:
    rows = []
    for slug, title, path in DOCS:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        text = text.replace("](DATA.md)", "](../data/index.html)")
        text = text.replace("](SPEC.md)", "](../spec/index.html)")
        text = text.replace("](CONTRIBUTING.md)", "](../contributing/index.html)")
        text = text.replace("](DEPLOYMENT.md)", "](../deployment/index.html)")
        text = text.replace("](TESTING.md)", "](../testing/index.html)")
        text = text.replace("](SURVEY.md)", "](../survey/index.html)")
        text = text.replace("](CODE_OF_CONDUCT.md)", "https://github.com/petri-ops/biotools-hub/blob/main/CODE_OF_CONDUCT.md")
        body = (
            '<div class="crumb"><a href="../../index.html">工具首页</a> › '
            f'<a href="../index.html">文档</a> › {esc(title)}</div>'
            '<div class="masthead"><div class="kicker">DOCUMENTATION</div>'
            f"<h1>{esc(title)}</h1></div>"
            '<section>' + md(text) + "</section>"
        )
        write(site, f"docs/{slug}/index.html", page(title, body, root="../../", active="docs"))
        rows.append(f'<a href="{slug}/index.html"><span>{esc(title)}</span><span class="tag tag-cat">DOC</span></a>')
    body = (
        '<div class="crumb"><a href="../index.html">工具首页</a> › 文档</div>'
        '<div class="masthead"><div class="kicker">DOCUMENTATION</div><h1>文档与规范</h1>'
        f"<p class=\"sub\">{len(rows)} 篇文档</p></div>"
        '<div class="sklist">' + "".join(rows) + "</div>"
    )
    write(site, "docs/index.html", page("文档", body, root="../", active="docs"))


def build_tool(site: Path, tool_id: str) -> None:
    tool = catalog.tools[tool_id]
    spec = specs.get(tool_id)
    practice = practices.get(tool_id)
    example_report = reports.get(tool_id)
    parts = [
        '<div class="crumb"><a href="../../index.html">工具首页</a> › '
        f'<a href="../../catalog/index.html">目录</a> › {esc(tool.name)}</div>',
        '<div class="masthead"><div class="kicker">TOOL PROFILE</div>',
        f"<h1>{esc(tool.name)}</h1>",
        f'<p class="sub"><code>{esc(tool.id)}</code> · v{esc(spec.version) if spec else "-"} · {esc(tool.tool_type)}</p>',
        f'<p class="lead">{esc(tool.summary)}</p></div>',
    ]
    if spec:
        input_args = " ".join(
            f"-i {slot.name}=<{slot.format or 'path'}>"
            + (",..." if slot.type == "files" else "")
            for slot in spec.inputs[:4]
        )
        own_command = f"biotools run {tool_id} {input_args}".strip()
        quick = f"biotools practice run {tool_id}" if practice else own_command
        parts += [
            '<section><div class="sec-kicker">01 / RUN</div><h2>运行命令</h2>',
        ]
        if practice:
            parts += [
                '<p><strong>真实数据一键运行</strong>（推荐）</p>',
                f'<div class="codewrap"><pre><code>{esc(quick)}</code></pre></div>',
                '<p><strong>用自己的数据</strong></p>',
                f'<div class="codewrap"><pre><code>{esc(own_command)}</code></pre></div>',
            ]
            cloud = []
            targets = practice.cloud_targets or ["binder", "colab"]
            notebook_exists = (ROOT / "practice" / "notebooks" / f"{tool_id}.ipynb").is_file()
            if not notebook_exists:
                targets = []
            if "binder" in targets:
                cloud.append(
                    f'<a href="https://mybinder.org/v2/gh/petri-ops/biotools-hub/main?labpath=practice/notebooks/{tool_id}.ipynb" target="_blank" rel="noopener">Binder ↗</a>'
                )
            if "colab" in targets:
                cloud.append(
                    f'<a href="https://colab.research.google.com/github/petri-ops/biotools-hub/blob/main/practice/notebooks/{tool_id}.ipynb" target="_blank" rel="noopener">Colab ↗</a>'
                )
            if cloud:
                parts.append(
                    '<p><strong>云端学习</strong>：' + " · ".join(cloud)
                    + ' <span class="tag tag-practice">真实数据 notebook</span></p>'
                )
        else:
            parts += [f'<div class="codewrap"><pre><code>{esc(own_command)}</code></pre></div>']
        if practice:
            parts.append(
                f'<p>真实数据练习：<code>{esc(practice.dataset)}</code>，自动下载校验、运行并检查指标。'
                f"用自有数据时替换 <code>&lt;...&gt;</code> 占位符，先用 <code>--dry-run</code> 确认。</p>"
            )
        else:
            parts.append("<p>暂无真实数据练习包；可参考数据规范补充。</p>")
        parts += [
            f'<p>瘦核心镜像：<code>{GHCR_IMAGE}</code>。'
            + (
                f"本工具 spec 声明容器 <code>{esc(spec.execution.container)}</code>："
                f"在宿主机安装 CLI + Docker 后，直接执行上面的 <code>biotools run {tool_id} …</code> "
                "即可自动拉取并调用该工具容器，无需手写 docker run 命令。"
                if spec.execution.container else "本工具暂无精确匹配的 biocontainers 镜像，用本地/Conda 安装。"
            )
            + "</p></section>",
            '<section><div class="sec-kicker">02 / SPEC</div><h2>封装摘要</h2>',
            f'<p>输入 {len(spec.inputs)} · 参数 {len(spec.params)} · 输出 {len(spec.outputs)} · 指标 {len(spec.metrics)}</p>',
            f'<p><a href="report/index.html">查看完整报告与解读 →</a></p></section>',
        ]
    if tool_id in DB_REQUIRED and not practice:
        info = DB_REQUIRED[tool_id]
        parts += [
            '<section><div class="sec-kicker">EXTERNAL DATA REQUIRED</div><h2>外部数据/参考资源</h2>',
            '<div class="note">',
            f'<b>该工具需要专用外部数据、参考资源或数据库，不提供一键练习包。</b>'
            f' 资源：<b>{esc(info["resource"])}</b> · 体量：{esc(info["size"])}。',
            f'<br>获取方式：<a href="{esc(info["source"])}" target="_blank" rel="noopener">{esc(info["source"])} ↗</a>',
            '</div>',
            '<h3>可直接运行的命令</h3>',
            '<div class="codewrap"><pre><code>' + esc(info["command"]) + '</code></pre></div>',
            '<p class="sub">按实际路径替换 <code>/path/to/…</code> 与文件名；数据库需自行下载并用工具自带命令建索引。</p>',
            '</section>',
        ]

    if not spec:
        parts += [
            '<section><div class="sec-kicker">CATALOG ONLY</div><h2>目录条目</h2>',
            "<p>该条目目前只有目录元数据，尚未提供可运行 spec。</p>",
            f'<p>类型：{esc(tool.tool_type)} · 封装状态：{esc(tool.wrapper.status)}</p>',
            f'<p>组学：{esc("、".join(tool.omics) or "-")} · 阶段：{esc("、".join(tool.stages) or "-")}</p>',
            f'<p>主页：<a href="{esc(tool.homepage or "#")}">{esc(tool.homepage or "-")} ↗</a></p>',
            '<p>可参考 <a href="../../docs/spec/index.html">封装规范</a> 补齐 spec。</p></section>',
        ]
    if example_report:
        parts += [
            '<section><div class="sec-kicker">REAL RUN</div><h2>真实运行实例</h2>',
            f'<p>数据集 <code>{esc(example_report.get("dataset"))}</code> · 质控结论 {esc(example_report.get("grade"))}</p>',
            f'<p><a href="../../reports/{tool_id}/report.html">打开真实报告 HTML →</a></p></section>',
        ]
    write(site, f"tools/{tool_id}/index.html", page(tool.name, "".join(parts), root="../../", current_tool=tool_id))


def build_report(site: Path, tool_id: str) -> None:
    tool = catalog.tools[tool_id]
    spec = specs[tool_id]
    explanation = build_explanation(spec)
    principle = explanation["principle"]
    application = explanation["application"]
    parts = [
        '<div class="crumb"><a href="../../../index.html">工具首页</a> › '
        f'<a href="../index.html">{esc(tool.name)}</a> › 报告</div>',
        '<div class="masthead"><div class="kicker">REPORT</div>',
        f"<h1>{esc(tool.name)} · 报告</h1>",
        f'<p class="sub"><code>{esc(tool_id)}</code> · v{esc(spec.version)} · {esc(tool.summary)}</p></div>',
        '<section><div class="sec-kicker">01 / PRINCIPLE</div><h2>原理</h2>',
        f"<p>{esc(principle['positioning'])}</p><p>{esc(principle['problem'])}</p>",
        f"<p>{esc(principle['mechanism'])}</p><h3>处理流程</h3><ol>",
        "".join(f"<li>{esc(step)}</li>" for step in principle["workflow"]),
        "</ol></section>",
        '<section><div class="sec-kicker">02 / RESULT</div><h2>结果</h2>',
        '<h3>核心指标与含义</h3><div class="tbl-wrap"><table>',
        "<thead><tr><th>指标</th><th>参考</th><th>含义</th></tr></thead><tbody>",
    ]
    for metric in spec.metrics:
        parts.append(
            f'<tr><td><strong>{esc(metric.label)}</strong><br><code>{esc(metric.id)}</code></td>'
            f'<td>{esc(metric.reference or "-")}</td>'
            f'<td>{esc(explanation["metric_notes"].get(metric.id, "-"))}</td></tr>'
        )
    parts.append("</tbody></table></div>")
    if spec.interpretation.rules:
        parts.append("<h3>解读规则</h3>")
        for rule in spec.interpretation.rules:
            parts.append(
                f'<div class="note"><b>[{esc(rule.level)}] {esc(rule.title)}</b><br>{esc(rule.message)}'
                + (f"<br>{esc(rule.suggestion)}" if rule.suggestion else "")
                + "</div>"
            )
    parts.append("</section>")
    parts += [
        '<section><div class="sec-kicker">03 / APPLICATION</div><h2>应用</h2>',
        "<h3>适用场景</h3><ul>",
        "".join(f"<li>{esc(item)}</li>" for item in application["use_cases"]),
        "</ul><h3>使用边界</h3><ul>",
        "".join(f"<li>{esc(item)}</li>" for item in application["boundaries"]),
        "</ul>",
        f"<h3>上下游衔接</h3><p>{esc(application['upstream_downstream'])}</p></section>",
    ]
    source = ROOT / "biotools" / "data" / "reports" / tool_id
    if source.is_dir():
        for name in ("report.html", "report.md", "run.json", "manifest.json"):
            item = source / name
            if item.is_file():
                write(site, f"reports/{tool_id}/{name}", item.read_text(encoding="utf-8"))
        parts.append(
            f'<section><div class="sec-kicker">REAL RUN</div><h2>真实运行报告</h2>'
            f'<p><a href="../../../reports/{tool_id}/report.html">打开完整运行报告 →</a></p></section>'
        )
    write(
        site,
        f"tools/{tool_id}/report/index.html",
        page(f"{tool.name} 报告", "".join(parts), root="../../../", current_tool=tool_id),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="site-mkdocs")
    args = parser.parse_args()
    site = Path(args.out)
    if site.is_absolute():
        site = site.relative_to(Path.cwd()) if site.is_relative_to(Path.cwd()) else site
    site.mkdir(parents=True, exist_ok=True)
    write(site, "style.css", STYLE)
    build_home(site)
    build_catalog(site)
    build_runnable(site)
    build_datasets(site)
    build_docs(site)
    for tool in TOOLS:
        build_tool(site, tool.id)
    for tool_id in specs:
        build_report(site, tool_id)
    print(f"site written to {site.resolve()}")


if __name__ == "__main__":
    main()
