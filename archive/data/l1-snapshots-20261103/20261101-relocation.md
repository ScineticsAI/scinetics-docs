# 数据集目录迁移

更新时间：2026-11-01 02:21:57 UTC。

范围：23,570 个已整理主份。已完成 17,755 个、1828.460 GiB；待处理 0 个；暂停核对 5,815 个。

只迁移已验收的整理产物，不移动原生保留数据、训练目录或受保护原件。NAS3/NAS5 原盘改目录，NAS1 产物迁到 NAS2。旧地址保留软链接兼容历史回执，不保留第二份数据。跨盘复制逐文件 SHA-256 核验后切换，再移除旧副本；暂停项可能保留临时副本，不能按总目标宣称空间已释放。

目标结构：`/nas/nasN/users/wzc/datasets/<数据集>/raw-files/{parquet,zstd}/`。Parquet 批次以短唯一编号区分；ZSTD 使用原文件名加短唯一编号，避免同名覆盖。混合来源批次使用 mixed 前缀，未重新拆包。

[逐项迁移表](20261101-relocation.csv)记录旧址、新址与状态；只有 COMPLETE 行已切换，新址待处理行只是计划。旧[存储目录](20261031-storage.md)在完成迁移前仍可通过兼容链接读取。

| 数据集 | 目标目录 | 完成／总项数 | 已迁移 GiB |
|---|---|---:|---:|
| alphafold-47-proteomes | `/nas/nas2/users/wzc/datasets/alphafold-47-proteomes/raw-files/parquet` | 0/721 | 0.000 |
| alphafold-47-proteomes | `/nas/nas5/users/wzc/datasets/alphafold-47-proteomes/raw-files/zstd` | 46/46 | 112.929 |
| alphafold-original-archives | `/nas/nas2/users/wzc/datasets/alphafold-original-archives/raw-files/parquet` | 0/3 | 0.000 |
| alphafold-original-archives | `/nas/nas2/users/wzc/datasets/alphafold-original-archives/raw-files/zstd` | 0/47 | 0.000 |
| alphafold-original-archives | `/nas/nas3/users/wzc/datasets/alphafold-original-archives/raw-files/zstd` | 81/81 | 41.131 |
| bindingdb | `/nas/nas5/users/wzc/datasets/bindingdb/raw-files/zstd` | 1/1 | 0.359 |
| biorxiv-europe-pmc | `/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/raw-files/parquet` | 0/3 | 0.000 |
| biorxiv-europepmc-benchmark-probe | `/nas/nas2/users/wzc/datasets/biorxiv-europepmc-benchmark-probe/raw-files/parquet` | 0/1 | 0.000 |
| crossdocked2020-v1-3 | `/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/raw-files/parquet` | 0/4155 | 0.000 |
| crossdocked2020-v1-3 | `/nas/nas5/users/wzc/datasets/crossdocked2020-v1-3/raw-files/parquet` | 1061/1061 | 15.332 |
| crossdocked2020-v1-3 | `/nas/nas5/users/wzc/datasets/crossdocked2020-v1-3/raw-files/zstd` | 41/41 | 57.521 |
| finefineweb | `/nas/nas2/users/wzc/datasets/finefineweb/raw-files/parquet` | 0/1 | 0.000 |
| finefineweb | `/nas/nas5/users/wzc/datasets/finefineweb/raw-files/zstd` | 5219/5219 | 782.707 |
| go | `/nas/nas2/users/wzc/datasets/go/raw-files/zstd` | 0/2 | 0.000 |
| mixed--biomatrix-megascience-bio-databases | `/nas/nas2/users/wzc/datasets/mixed--biomatrix-megascience-bio-databases/raw-files/parquet` | 0/1 | 0.000 |
| mixed--biorxiv-abstracts-api-partial--moleculenet | `/nas/nas2/users/wzc/datasets/mixed--biorxiv-abstracts-api-partial--moleculenet/raw-files/parquet` | 0/1 | 0.000 |
| mixed--crossdocked2020-v1-3--ppiref | `/nas/nas2/users/wzc/datasets/mixed--crossdocked2020-v1-3--ppiref/raw-files/parquet` | 0/32 | 0.000 |
| moltextnet | `/nas/nas2/users/wzc/datasets/moltextnet/raw-files/parquet` | 0/1 | 0.000 |
| moltextnet | `/nas/nas5/users/wzc/datasets/moltextnet/raw-files/zstd` | 1/1 | 0.920 |
| nas4-supplemental | `/nas/nas2/users/wzc/datasets/nas4-supplemental/raw-files/parquet` | 0/1 | 0.000 |
| nas4-supplemental | `/nas/nas3/users/wzc/datasets/nas4-supplemental/raw-files/zstd` | 2/2 | 0.035 |
| pcqm4mv2 | `/nas/nas5/users/wzc/datasets/pcqm4mv2/raw-files/zstd` | 1/1 | 1.486 |
| pes2o-v3 | `/nas/nas2/users/wzc/datasets/pes2o-v3/raw-files/parquet` | 0/2 | 0.000 |
| pmc-common-pile | `/nas/nas5/users/wzc/datasets/pmc-common-pile/raw-files/zstd` | 17/17 | 41.382 |
| pmc-oa-xml-txt-partial | `/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/raw-files/parquet` | 0/17 | 0.000 |
| ppiref | `/nas/nas2/users/wzc/datasets/ppiref/raw-files/parquet` | 0/228 | 0.000 |
| proteingym | `/nas/nas2/users/wzc/datasets/proteingym/raw-files/zstd` | 0/16 | 0.000 |
| pubchem-2d-sdf | `/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/raw-files/parquet` | 0/2 | 0.000 |
| pubchem-2d-sdf | `/nas/nas5/users/wzc/datasets/pubchem-2d-sdf/raw-files/zstd` | 358/358 | 90.422 |
| pubchem-3d | `/nas/nas2/users/wzc/datasets/pubchem-3d/raw-files/parquet` | 0/179 | 0.000 |
| pubchem-3d | `/nas/nas3/users/wzc/datasets/pubchem-3d/raw-files/zstd` | 5519/5519 | 151.812 |
| pubchem-cid | `/nas/nas5/users/wzc/datasets/pubchem-cid/raw-files/zstd` | 6/6 | 6.922 |
| pubchem-description-text | `/nas/nas2/users/wzc/datasets/pubchem-description-text/raw-files/parquet` | 0/2 | 0.000 |
| pubchem-monthly-sdf | `/nas/nas2/users/wzc/datasets/pubchem-monthly-sdf/raw-files/parquet` | 0/1 | 0.000 |
| pubchem-monthly-sdf | `/nas/nas5/users/wzc/datasets/pubchem-monthly-sdf/raw-files/zstd` | 2/2 | 0.133 |
| pubchemqc-jcim2017-b3lyp | `/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/raw-files/parquet` | 0/3 | 0.000 |
| pubchemqc-jcim2017-b3lyp | `/nas/nas5/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/raw-files/zstd` | 72/72 | 29.342 |
| pubmed | `/nas/nas2/users/wzc/datasets/pubmed/raw-files/parquet` | 0/27 | 0.000 |
| pubmed | `/nas/nas5/users/wzc/datasets/pubmed/raw-files/zstd` | 1610/1610 | 58.512 |
| reactome | `/nas/nas2/users/wzc/datasets/reactome/raw-files/zstd` | 0/2 | 0.000 |
| spice | `/nas/nas2/users/wzc/datasets/spice/raw-files/zstd` | 0/16 | 0.000 |
| stitch | `/nas/nas5/users/wzc/datasets/stitch/raw-files/zstd` | 4/4 | 29.473 |
| uniprot-swiss-prot | `/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/raw-files/zstd` | 1/1 | 0.457 |
| uniprot-trembl | `/nas/nas2/users/wzc/datasets/uniprot-trembl/raw-files/parquet` | 0/2 | 0.000 |
| uniprot-trembl | `/nas/nas5/users/wzc/datasets/uniprot-trembl/raw-files/zstd` | 10/10 | 95.517 |
| uniref50 | `/nas/nas5/users/wzc/datasets/uniref50/raw-files/zstd` | 1/1 | 7.589 |
| uspto-rxn-interleaved | `/nas/nas2/users/wzc/datasets/uspto-rxn-interleaved/raw-files/parquet` | 0/1 | 0.000 |
| w1-nonprotein | `/nas/nas2/users/wzc/datasets/w1-nonprotein/raw-files/parquet` | 0/8 | 0.000 |
| w1-nonprotein | `/nas/nas2/users/wzc/datasets/w1-nonprotein/raw-files/zstd` | 0/7 | 0.000 |
| wwpdb-mmcif | `/nas/nas2/users/wzc/datasets/wwpdb-mmcif/raw-files/parquet` | 0/169 | 0.000 |
| zinc20-2d | `/nas/nas2/users/wzc/datasets/zinc20-2d/raw-files/parquet` | 0/29 | 0.000 |
| zinc20-2d | `/nas/nas5/users/wzc/datasets/zinc20-2d/raw-files/zstd` | 720/720 | 99.048 |
| zinc20-3d | `/nas/nas2/users/wzc/datasets/zinc20-3d/raw-files/parquet` | 0/135 | 0.000 |
| zinc20-3d | `/nas/nas3/users/wzc/datasets/zinc20-3d/raw-files/zstd` | 2982/2982 | 205.432 |

执行回执：`/nas/nas8/users/wzc/audits/dataset-layout-20261101/status.json`；逐项核验与异常：`/nas/nas8/users/wzc/audits/dataset-layout-20261101/items/`。
