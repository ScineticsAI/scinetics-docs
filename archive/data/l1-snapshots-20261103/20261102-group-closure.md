# 记录级 L1：逐来源整组闭合

> **已被替代的时点记录。** 当前 L1 状态见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)；本页结论只代表下文观察时间。

**后继全局对账：**[2026-11-03 完成情况盘点](20261103-l1-inventory.md)已覆盖原 55 个处理组，并逐项继承旧成果，确认 24 组完成。下文保留专项修复时点；11 份专项回执不代表全局完成数，旧队列与专项回执的 25 组并集也不等于全局完成数，其中 PubChem CID 仍待完整目录发布。

核对时间：2026-11-03 02:34 UTC。本轮以已登记的来源输入和逐成员回执为分母。新版 L1 的 PASS 证明来源记录、索引与保存的原始字节通过验证；不等于 L2 科学身份或 L3 训练准入。用户已删除的两组 AlphaFold 已退出范围。

2026-11-02 冻结旧队列按其自身 47 组登记范围，有 15 组全部输入通过；另有 11 份本轮新增的整组 PASS 回执，其中 Pfam 与旧队列通过项重合，PDBbind 属独立导入。两种范围不能直接相加作为全库完成数。AlphaFold 两组的残留目录索引已[撤下](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103/catalog-withdrawal.json)，四处工作目录中三处已清理，NAS5 最后一处仍在运行。

**计数对账：**按组名去重，旧队列 15 组与本轮整组 PASS 11 组的并集为 **25 组有某一冻结范围的通过证据**（15＋11－重合的 Pfam 1）。其中 11 组已取得本轮完整来源范围的整组 PASS，另外 14 组仅能确认旧队列登记输入全部通过；不能把 25 直接报告为同一验收口径的完成数。此前口头提到的“20 组”未保存逐组冻结名单，无法从现存回执精确复原当时的 20 组构成；今天只报 11 组而不提旧队列 15 组，会造成进度倒退的误解。[旧队列汇总](/nas/nas8/users/wzc/audits/l1-overnight-20261102/summary.json)保留了这 15 组的逐组计数。

| 来源组 | 本轮状态 | 已解除的阻塞 | 尚需处理 |
|---|---|---|---|
| PubMed | **整组 PASS**；2,596 个登记父输入覆盖，当前目录 3,232 个记录单元 | 404 个原先 HOLD 的直接输入通过；两个部分批次中 28 个异常成员以新 XML 适配器逐个验证并发布 | 记录级 L1 无剩余登记输入；科学事件去重另属 L2 |
| wwPDB mmCIF | **整组 PASS**；186 个登记父输入覆盖，当前目录 259,351 个记录单元 | 17 个直接输入与 13 个部分批次中的 14 个超大结构成员通过并发布 | 旧 L2 证据引用须重新桥接，不能沿用旧“缺 31 个候选”的结论 |
| Proteina 官方训练索引 | **整组 PASS**；5 个 ZIP 成员全部验证，67,401,532 条记录已发布 | 两个纯 ID 索引增加逐行适配；FASTA 空序列按零长度记录保留，父 ZIP 成员覆盖通过 | `d_FS` 相对主索引的语义仍属 L2 |
| Pfam 38.2 | **整组 PASS**；7 个登记来源全部验证，目录 7 个单元、129,443,437 条记录 | 新增 HMMER、Stockholm 家族块、版本元数据和无表头的注释表适配；5 个新来源逐文件核验并与旧版 2 个来源合并发布 | Pfam 家族与序列命中关系的科学归一属 L2 |
| STITCH | **未整组通过**；8 个登记输入中旧版 4 个通过，本轮化学别名的 2 个输入通过，2 个蛋白—化合物大表 HELD | 两张大表在 NAS5 输出空间跌破 200 GiB 保留线时停止，留下 66 GB 与 73 GB 未验收的 `.building` 目录 | 已在 NAS2 启动一份规范大表重建，并独立核对另一来源的解压内容哈希；两者通过后才能建立别名并整组验收 |
| PDBbind v2020 导入 | **整组 PASS**；77,798 个来源文件登记，77,796 个记录单元、595,652 条记录已发布 | 38,886 个 PDB、19,443 个 SDF（其中 5 个字面适配）、19,443 个 MOL2、24 个索引及文本逐个验证 | 2 个内容相同的 PDF 是辅助说明；19,443 个 MOL2 小单元已合并到约 77 MB 的 Parquet 产物，旧单元经终审清理；化学语义属 L2 |
| BindingDB | **整组 PASS**；2 个父输入均验证，规范目录 1 个单元、3,237,052 条记录 | ZIP 内 TSV 与解包 TSV 的来源哈希完全相同；规范目录只计一次，另一来源有别名映射 | 重复的物理验证产物尚保留，清理须另行核对引用 |
| BioGRID MITAB 5.0.262 | **整组 PASS**；1 个登记 ZIP 及其唯一 2.34 GB 表成员验证，2,950,299 条记录已发布 | 为 `.mitab.txt` 增加记录级表适配；原件 SHA256、记录索引、来源字节重组和目录读取均通过 | 相互作用实体与证据的科学归一属 L2 |
| PCQM4Mv2 | **整组 PASS**；2 个父输入由同一原始 SDF 内容闭合，规范目录 1 个单元、3,378,606 条记录 | tar 成员的新记录级 L1 通过；与已验证的旧解包来源哈希相同，旧路径建立别名映射 | 旧版 L1 产物保留，旧目录快照可回溯 |
| PES2O-v3 | **整组 PASS**；136 个训练分片和 60 个验证分片完整覆盖，目录 196 个单元、45,200,821 条记录 | 旧批次中的 61 个成员通过；此前被清理的 `train-0085-of-0136.zst` 从同版本字节归档恢复，并与批次成员交叉验证 | 下游科学语义与样本准入另属 L2/L3 |
| PubChem 描述文本 | **整组 PASS**；431 个页面、430,202 条注释记录已发布 | 两个冻结批次的页面从原字节归档恢复；注释级切分并逐页验证字节重组 | 描述的化学身份归一与训练任务构造另属 L2/L3 |
| bioRxiv Europe PMC | **整组 PASS**；350 个响应页和 350 个请求回执覆盖，目录 700 个单元 | 响应页切为 349,072 条结果记录；每个回执的响应哈希与条数均同对应页一致，全部来源字节可重组 | 论文身份去重与证据关联另属 L2 |
| W1 非蛋白科学数据 | **处理中**；146 个旧登记父输入，多种 ZIP、SDF、MSP 来源 | 3 个光谱、3 个 ChEBI SDF、15 个 MoleculeNet 文件、38 个 PubChem BioAssay 异常成员及 Rhea OWL 的 335,364 个 RDF 描述均已通过并增量发布，合计 60 个单元、4,375,396 条记录 | 还须核查旧部分 ZIP 批次成员、ChEMBL 数据库、SPICE HDF5 及其他适配，才可整组验收 |

[PubMed 整组回执](/nas/nas8/users/wzc/audits/l1-pubmed-closure-20261102/group-verification.json)、[wwPDB 整组回执](/nas/nas8/users/wzc/audits/l1-wwpdb-closure-20261102/group-verification.json)、[Proteina 整组回执](/nas/nas8/users/wzc/audits/l1-proteina-closure-20261102/group-verification.json)、[Pfam 整组回执](/nas/nas8/users/wzc/audits/l1-pfam-20261102/group-verification.json)、[PDBbind 整组回执](/nas/nas8/users/wzc/audits/l1-pdbbind-index-20261102/group-verification.json)、[BindingDB 整组回执](/nas/nas8/users/wzc/audits/l1-bindingdb-closure-20261102/group-verification.json)、[BioGRID 整组回执](/nas/nas8/users/wzc/audits/l1-biogrid-20261102/group-verification.json)、[PCQM4Mv2 整组回执](/nas/nas8/users/wzc/audits/l1-pcqm4mv2-closure-20261102/group-verification.json)、[PES2O-v3 整组回执](/nas/nas8/users/wzc/audits/l1-pes2o-closure-20261102/group-verification.json)、[PubChem 描述文本整组回执](/nas/nas8/users/wzc/audits/l1-pubchem-description-20261102/group-verification.json)、[bioRxiv Europe PMC 整组回执](/nas/nas8/users/wzc/audits/l1-biorxiv-epmc-20261102/group-verification.json)固定本次 PASS。[STITCH 自动终审状态](/nas/nas8/users/wzc/audits/l1-group-finalizer-20261102/status.json)会随后台任务变化；未来通过须以各组 `group-verification.json` 为准。未发布的恢复产物不能仅凭 `VERIFIED_RETAINED` 计作整组完成。

W1 剩余的四个冻结批次含 1,981 个 PubChem BioAssay ZIP（压缩输入约 1.73 GB），每个 ZIP 又含数百至一千个 CSV.gz。把每个内层 CSV 生成为独立 L1 目录会产生百万级小目录，不符合存储效率目标；下一步需在现有来源哈希和成员覆盖约束下做批量记录级 Parquet 适配与打包，并逐批签发来源覆盖回执。

W1 的 15 个 MoleculeNet 登记路径曾在旧清理流程中被删除，本轮从已验证的原始字节归档按内容 ID 找回同版本原件，逐文件完成 L1；[MoleculeNet 恢复回执](/nas/nas8/users/wzc/audits/l1-w1-moleculenet-20261102/targeted-publication.json)记录了 15 个来源和 1,335,666 条记录。旧的 16 个部分批次中，5 个 PubChem BioAssay ZIP 的 38 个异常 CSV 成员已用保留重复列位置的表适配器验证并发布；其他批次仍包含更多 PubChem ZIP、ChEMBL SQLite、其他 RDF/XML 等不同问题。[BioAssay 成员修复回执](/nas/nas8/users/wzc/audits/l1-w1-bioassay-20261102/targeted-publication.json)仅证明这 38 个成员。[W1 光谱与 ChEBI 修复回执](/nas/nas8/users/wzc/audits/l1-w1-chebi-20261102/targeted-publication.json)记录了另外 6 个单元；[Rhea OWL 回执](/nas/nas8/users/wzc/audits/l1-w1-rhea-20261102/targeted-publication.json)记录 335,364 个 RDF 描述及来源字节验收；这些回执均未签发整组 PASS。

其余未闭合来源按[逐来源阻塞清单](/nas/nas8/users/wzc/audits/l1-recovery-20261102/scope.json)和[具体输入及原因](/nas/nas8/users/wzc/audits/l1-recovery-20261102/blocked.json)推进。下一批继续核 W1 的 ZIP 成员与缺失来源，再处理 CrossDocked、SPICE、PubChemQC 的复杂成员；缺失文件先找同版本有效副本。不能以跳过异常或缩小登记范围增加完成数。

PDBbind 的 19,443 个 MOL2 来源约 123 MB，逐文件 L1 曾占约 1.4 GB；[MOL2 合并回执](/nas/nas8/users/wzc/audits/l1-pdbbind-mol2-pack-20261102/receipt.json)和[旧单元清理回执](/nas/nas8/users/wzc/audits/l1-pdbbind-mol2-pack-20261102/retirement.json)证明目录已指向约 77 MB 的合并产物，原始来源文件未删。

四节点的[恢复队列](/nas/nas8/users/wzc/audits/l1-recovery-scale-20261102/scope.json)已在 2026-11-02 23:46 UTC 左右停止：两片以 COMPLETE_WITH_HOLDS 结束，两片触发 OUTPUT_RESERVE；后者的摘要仍显示 RUNNING，是退出前未刷新而非任务仍存活。STITCH 的[自动终审状态](/nas/nas8/users/wzc/audits/l1-group-finalizer-20261102/status.json)已结束并保持 WAITING。所有本轮恢复任务均保留来源文件，新的整组 PASS 必须有单独回执。

STITCH 新恢复：[NAS2 规范大表任务](/nas/nas8/users/wzc/audits/l1-stitch-nas2-20261103/task.json)与[解包来源独立哈希任务](/nas/nas8/users/wzc/audits/l1-stitch-nas2-20261103/alias-task.json)已启动。两份蛋白关联来源仅前 4 MiB 相同；整源哈希与记录验证未完成前不合并，也不签发整组回执。
