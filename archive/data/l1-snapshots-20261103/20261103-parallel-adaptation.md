# L1 并行适配与全局进度

> **已被替代的时点记录。** 当前 L1 状态见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)；本页结论只代表下文观察时间。

后继进度见[转换推进与当前验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)；下文保留 03:26 UTC 的并行适配盘点。

观察时间：**2026-11-03 03:26 UTC**。沿用固定 55 个处理组与原登记范围；2 组 AlphaFold 已退出。当前 **30/53 组完成（56.6%），23 组仍有缺口**。本页继承 [02:54 全局盘点](20261103-l1-inventory.md)的旧成果核验，并读取新增整组回执与当前统一目录，不重复转换已完成数据。

本轮新增完成 6 组：bioRxiv 官方 API 摘要快照、Europe PMC bioRxiv API 基准探针、PubChem CID 辅助表、IntAct、bioRxiv API + MoleculeNet 混合批次、ZINC20 2D。完成仅指本地登记 L1 范围；同源增量和科学质量分别验收。

## 已实际启动的并行处理

三个适配开发任务分别负责文献、相互作用/结构补充、BioAssay。生产任务分配至 node3、node7、node12、node16，以下为配置并发和启动后的实际状态；短任务完成后会释放 CPU，不代表所有子进程持续同时运行。

| 任务 | 节点 | 配置 CPU | 状态 |
|---|---|---:|---|
| [l1-bioassay-finalize-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-bioassay-finalize-20261103/status.json) | node-16 | 16 | FAILED |
| [l1-bioassay-finalize-20261103-v2](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-bioassay-finalize-20261103-v2/status.json) | node-16 | 16 | COMPLETE |
| [l1-bioassay-parallel-20261103-0](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-bioassay-parallel-20261103-0/status.json) | node-12 | 32 | COMPLETE |
| [l1-bioassay-parallel-20261103-1](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-bioassay-parallel-20261103-1/status.json) | node-16 | 32 | COMPLETE |
| [l1-bioassay-parallel-20261103-2](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-bioassay-parallel-20261103-2/status.json) | node-3 | 32 | COMPLETE |
| [l1-biorxiv-increment-parallel-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-biorxiv-increment-parallel-20261103/status.json) | node-12 | 16 | COMPLETE |
| [l1-intact-finalize-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-intact-finalize-20261103/status.json) | node-16 | 2 | COMPLETE |
| [l1-intact-parallel-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-intact-parallel-20261103/status.json) | node-12 | 4 | FAILED |
| [l1-intact-parallel-20261103-v2](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-intact-parallel-20261103-v2/status.json) | node-12 | 4 | COMPLETE |
| [l1-moleculenet-four-closure-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-moleculenet-four-closure-20261103/status.json) | node-12 | 4 | COMPLETE |
| [l1-pmc-packed-parallel-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-pmc-packed-parallel-20261103/status.json) | node-12 | 16 | COMPLETE |
| [l1-ppiref-batch-parallel-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-ppiref-batch-parallel-20261103/status.json) | node-7 | 8 | COMPLETE |
| [l1-ppiref-scope-publish-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-ppiref-scope-publish-20261103/status.json) | node-16 | 8 | RUNNING |
| [l1-ppiref-zip-parallel-20261103](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/l1-ppiref-zip-parallel-20261103/status.json) | node-7 | 1 | COMPLETE |

IntAct 首次任务因不同节点的文件设备编号不同而拒绝启动；已改用内容哈希与大小/时间验证，v2 保留完整 ZIP SHA 检查。失败回执保留。BioAssay 首次收尾因默认输出路径不符而拒绝执行，显式指定生产路径后 v2 全量复核及发布通过；旧失败行保留，不代表当前结果失败。

## 本轮范围结果与尚存缺口

| 专项 | 已验证进展 | 整组边界 |
|---|---|---|
| BioAssay | 1,981/1,981 ZIP、1,953,897 CSV.gz 成员、25,973,767 记录全量复核并发布；3 分片各 32 个子进程 | 属于 W1 子范围，W1 还有其他格式；原 ZIP/gzip 包装字节未声明可重建，保留来源 |
| PMC OA | 17 批次均完成运行，14 PASS、3 PARTIAL；157,503 个有效 XML/TXT/JSON 来源表示已发布 | 15 个残缺下载保留；不能计整组完成 |
| bioRxiv API | 原登记 308 页已恢复；另 15,787 增量页全量复验并发布，当前共 17 单元、480,700 记录 | 混合组全部 16,110 成员已覆盖：16,095 个 API 页经 canonical 来源映射，15 个 MoleculeNet 表直接发布；整组 PASS |
| Europe PMC 探针 | 23/23 成员、10,082 记录已发布 | 这是基准视图处理组，不新增独立公开来源 |
| PPIRef / CrossDocked 混合组 | 263 个父项的 609,617 个补充成员验证通过，包含 .noppi、空 PDB 来源标记和 gninatypes | 空 PDB 不作有效结构；混合组 217 个 SDF 仍待适配，需合并旧成果后整组验收 |
| IntAct | 两个 ZIP、四个 MITAB 成员、2,962,608 记录全量验收与发布 | 整组 PASS；原 ZIP SHA 已再次核对 |

## 固定 55 组逐项状态

完整机器清单见 [55 组 CSV](20261103-parallel-adaptation.csv)，[机器快照](/nas/nas8/users/wzc/audits/l1-parallel-20261103/snapshot.json)保留继承依据、整组回执与运行状态。未在本轮适配的组保留原阻塞，不把启动任务计作完成。

| 处理组 | 登记输入 | 状态 | 依据 |
|---|---:|---|---|
| AlphaFold 47 蛋白组 | 769 | 已退出 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| AlphaFold 原始归档分片 | 142 | 已退出 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| BERN2 资源包 | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| BindingDB | 2 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-bindingdb-closure-20261102/group-verification.json) |
| BioLiP3 | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| bioRxiv 官方 API 摘要快照 | 308 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-biorxiv-api-closure-20261103/group-verification.json) |
| bioRxiv / Europe PMC | 3 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-biorxiv-epmc-20261102/group-verification.json) |
| Europe PMC bioRxiv API 基准探针 | 1 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-biorxiv-probe-closure-20261103/group-verification.json) |
| CrossDocked2020 v1.3 | 5257 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| CrossDocked + PPIRef 混合批次 | 32 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| FineFineWeb | 5220 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| FineWeb-Edu sample-10BT | 14 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| jglaser/binding_affinity | 2 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| LBDD | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| MolTextNet | 2 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| NAS4 核酸补充来源（聚合组） | 19415 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| Open-AlphaSeq | 18 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PCQM4Mv2 | 2 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pcqm4mv2-closure-20261102/group-verification.json) |
| PDBbind v2020 | 1 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pdbbind-index-20261102/group-verification.json) |
| PES2O-v3 | 137 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pes2o-closure-20261102/group-verification.json) |
| PMC / Common Pile | 34 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PMC OA XML/TXT 部分采集 | 17 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| PPIRef | 231 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| Protein Epistasis | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| Proteina 官方训练索引 | 1 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-proteina-closure-20261102/group-verification.json) |
| PubChem 全量 2D SDF | 703 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| PubChem 3D 单构象 | 8987 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| PubChem CID 辅助表 | 12 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-cid-closure-20261103/group-verification.json) |
| PubChem 描述文本 | 2 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pubchem-description-20261102/group-verification.json) |
| PubChem 月度 SDF | 245 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PubChemQC JCIM2017 B3LYP | 76 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| PubMed | 2596 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pubmed-closure-20261102/group-verification.json) |
| RNA Ensembles | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| Pfam 38.2 | 7 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-pfam-20261102/group-verification.json) |
| BioGRID MITAB 5.0.262 | 1 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-biogrid-20261102/group-verification.json) |
| InterPro | 2 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| IntAct | 2 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-intact-closure-20261103/group-verification.json) |
| BioMatrix SFT 原生来源 | 47 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| PLINDER | 2891 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| bioRxiv API + MoleculeNet 混合批次 | 1 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-biorxiv-moleculenet-closure-20261103/group-verification.json) |
| ProteinGym | 37 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| GO / GOA | 5 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| BioMatrix / MegaScience 等 11 来源混合批次 | 1 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| SPICE 补充目录 | 16 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| MegaScience | 1 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| Reactome | 3 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| STITCH | 8 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| UniProt Swiss-Prot | 2 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| UniProt TrEMBL | 22 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| UniRef50 | 2 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| USPTO RXN Interleaved | 5 | 完成·继承旧验收 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json) |
| W1 非蛋白来源（聚合组） | 166 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |
| wwPDB mmCIF | 186 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-wwpdb-closure-20261102/group-verification.json) |
| ZINC20 2D | 749 | 已完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-zinc2d-closure-20261103/group-verification.json) |
| ZINC20 3D | 10252 | 未完成 | [验收/前次盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json) |

其余组的具体缺口沿用[前次逐组阻塞表](20261103-l1-inventory.md#仍有处理缺口的-27-组)；上表新增 PASS 项以本轮回执为准。大型数据库恢复、HDF5 分段重组、损坏源与未适配 SDF 需要各自适配，增加子进程不会自动解决这些问题。
