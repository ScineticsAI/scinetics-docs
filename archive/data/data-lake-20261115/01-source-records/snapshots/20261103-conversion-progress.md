> 2026-11-03/10-31 快照，现状见 [datasets.md](../../../../../data_lake/01-source-records/datasets.md)。

# L1 转换推进与当前验收

观察时间：**2026-11-04 12:03 UTC**。固定原登记 55 个处理组中，**53 组完成、0 组仍有缺口、2 组已退出**；保留范围完成率 **53/53（100.0%）**。该数字继承此前成果，未把局部转换或后台进程结束直接计作整组完成。

## 当前工作与范围

| 对象 | 已落实的处理 | 未完成边界 |
|---|---|---|
| PPIRef | 231 个旧合并单元及新增来源状态记录全量复核、发布，整组 PASS | 空 PDB/无相互作用标记保留质量限制，不作为有效坐标训练结构 |
| CrossDocked/PPIRef 混合组 | 32 个父输入、320,000 个来源成员全部覆盖，包括 217 个 EOF molfile | 已整组 PASS；缺 SDF 结束符的来源保留显式质量标签 |
| CrossDocked 主组二进制 | 本轮曾在 4 节点配置 96 转换进程；5,216/5,216 父项、48,771,725/48,771,725 成员通过；失败父项 0 | 这是指定批次的二进制子范围，不能替代完整 5,257 输入组验收 |
| CrossDocked SDF / types | 21,379 个 SDF 另行转换并合并存储；42 个 types 逻辑文件按行转换并核对归档别名 | 原主体 .tgz 的完整来源映射另验 |
| GO / InterPro | 继承旧大表并补 XML/OBO；损坏 gzip 使用同版本官方副本修复，校验发布方 MD5、完整 gzip、所有记录后发布 | 官方修复管线完成前不计整组 PASS |
| PubChem / ZINC / FineFineWeb | 旧 PASS 产物按真实版本继承；空来源、截断下载前缀、传输元数据分别保留质量与来源证据 | 以逐组回执为准，不把辅助事件计作有效分子结构 |
| LBDD | 5 个 HDF5、2 个纯数据 pickle、2 个 CSV 和 LFS 指针均已记录化；缺失 LFS 对象已按原 SHA 精确恢复 | HDF5/pickle 原容器保留；分子记录验收不声称可重建原容器文件字节 |
| STITCH | 大表转换 2026-11-03 12:24 UTC 达到 10 小时运行上限后停止，输出仍为 `.building`，无最终 manifest/verification | 续跑并完整核验后才计入完成 |

## 实际运行的后台任务

任务状态由监督器回执读取；配置 CPU 是资源配额，不是瞬时 CPU 利用率。按用户要求，异常输入先跳过并记录来源、错误和重试位置，继续无关输入；失败项仍在原登记分母中，不计作验收完成。运行超时保留失败回执。

| 任务 | 节点 | CPU 配额 | 状态 |
|---|---|---:|---|
| [l1-current-evidence-monitor-20261104-v4](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-current-evidence-monitor-20261104-v4/status.json) | node-3 | 1 | RUNNING |

## 固定 55 组逐项状态

[当前机器快照](/nas/nas8/users/wzc/audits/l1-continuation-20261103/snapshot.json)与 [55 组 CSV](20261103-conversion-progress.csv)保留当前依据。

| 数据组 | 登记输入 | 当前状态 | 验收依据 |
|---|---:|---|---|
| AlphaFold 47 蛋白组 | 769 | 已退出 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| AlphaFold 原始归档分片 | 142 | 已退出 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| BERN2 资源包 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-bern2-closure-20261103-night/group-verification.json) |
| BindingDB | 2 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-bindingdb-closure-20261102/group-verification.json) |
| BioLiP3 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biolip-root-coverage-20261103/group-verification.json) |
| bioRxiv 官方 API 摘要快照 | 308 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biorxiv-api-closure-20261103/group-verification.json) |
| bioRxiv / Europe PMC | 3 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biorxiv-epmc-20261102/group-verification.json) |
| Europe PMC bioRxiv API 基准探针 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biorxiv-probe-closure-20261103/group-verification.json) |
| CrossDocked2020 v1.3 | 5257 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-crossdocked-archive-coverage-20261103/group-verification.json) |
| CrossDocked + PPIRef 混合批次 | 32 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-mixed-crossdocked-closure-20261103/group-verification.json) |
| FineFineWeb | 5220 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/finefineweb/group-verification.json) |
| FineWeb-Edu sample-10BT | 14 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| jglaser/binding_affinity | 2 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| LBDD | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-lbdd-adapt-20261103/group-verification.json) |
| MolTextNet | 2 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| NAS4 核酸补充来源（聚合组） | 19415 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-nas4-supplemental-quality-acceptance-20261104/group-verification.json) |
| Open-AlphaSeq | 18 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PCQM4Mv2 | 2 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pcqm4mv2-closure-20261102/group-verification.json) |
| PDBbind v2020 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pdbbind-index-20261102/group-verification.json) |
| PES2O-v3 | 137 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pes2o-closure-20261102/group-verification.json) |
| PMC / Common Pile | 34 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PMC OA XML/TXT 部分采集 | 17 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pmc-closure-20261103-night/group-verification.json) |
| PPIRef | 231 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-ppiref-closure-v2-20261103/group-verification.json) |
| Protein Epistasis | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-protein-epistasis-closure-20261103/group-verification.json) |
| Proteina 官方训练索引 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-proteina-closure-20261102/group-verification.json) |
| PubChem 全量 2D SDF | 703 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/pubchem-2d-sdf/group-verification.json) |
| PubChem 3D 单构象 | 8987 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/pubchem-3d/group-verification.json) |
| PubChem CID 辅助表 | 12 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-cid-closure-20261103/group-verification.json) |
| PubChem 描述文本 | 2 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pubchem-description-20261102/group-verification.json) |
| PubChem 月度 SDF | 245 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PubChemQC JCIM2017 B3LYP | 76 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pubchemqc-closure-20261103-night/group-verification.json) |
| PubMed | 2596 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pubmed-closure-20261102/group-verification.json) |
| RNA Ensembles | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-rna-ensembles-closure-20261103/group-verification.json) |
| Pfam 38.2 | 7 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-pfam-20261102/group-verification.json) |
| BioGRID MITAB 5.0.262 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biogrid-20261102/group-verification.json) |
| InterPro | 2 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-interpro-closure-20261103/group-verification.json) |
| IntAct | 2 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-intact-closure-20261103/group-verification.json) |
| BioMatrix SFT 原生来源 | 47 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PLINDER | 2891 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| bioRxiv API + MoleculeNet 混合批次 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-biorxiv-moleculenet-closure-20261103/group-verification.json) |
| ProteinGym | 37 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-proteingym-closure-20261103-night/group-verification.json) |
| GO / GOA | 5 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-go-closure-20261103/group-verification.json) |
| BioMatrix / MegaScience 等 11 来源混合批次 | 1 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-mixed30-adapt-20261103/group-verification.json) |
| SPICE 补充目录 | 16 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-spice-closure-20261103/group-verification.json) |
| MegaScience | 1 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| Reactome | 3 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-reactome-adapt-20261103/group-verification.json) |
| STITCH | 8 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-stitch-sharded-20261103/group-verification.json) |
| UniProt Swiss-Prot | 2 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| UniProt TrEMBL | 22 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| UniRef50 | 2 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| USPTO RXN Interleaved | 5 | 完成·继承旧验收 | [回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| W1 非蛋白来源（聚合组） | 166 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-w1-closure-20261103-night/group-verification.json) |
| wwPDB mmCIF | 186 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-wwpdb-closure-20261102/group-verification.json) |
| ZINC20 2D | 749 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-zinc2d-closure-20261103/group-verification.json) |
| ZINC20 3D | 10252 | 已完成 | [回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/zinc20-3d/group-verification.json) |

本页是当前运行视图；时间与回执会更新。来源文件、损坏原件和未验收输入保留，本轮没有删除来源。
