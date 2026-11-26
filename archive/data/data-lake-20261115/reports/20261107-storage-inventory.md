# 55 个处理组的四层存储盘点

观察窗口：**2026-11-07T17:18:57.187556+00:00 至 2026-11-07T17:20:25.607442+00:00**（UTC）。这是元数据与文件定位盘点，不是新一轮全量载荷验收。

**层级简化不要求重写或搬迁全部数据，但也不能据此断言现有产物完全不需要修改。** 当前主要需要统一目录登记、版本绑定和状态口径。盘点发现 5 条 L2 查询副本没有绑定当前正本的 manifest；这 5 条的记录计数与单元数一致，尚不能由此证明内容等价或断言数据损坏。L3/L4 的正式交付缺口也不会因改名而消失。本轮只读取现有数据，新建盘点文件；没有修改数据、消费者、前端或层级契约。

## 范围与结论

固定分母沿用 55 个处理组，不等于 55 个互不重叠的独立数据集；其中有聚合组、混合批次和两组退出的 AlphaFold。新增能力保留调研样本不在这 55 组中，也尚未接入正式四层。历史 D0/CPT、其他团队的训练缓存不自动算作本版 D1 交付。

| 层级 | 当前已定位存储 | 尚不能据此认定的状态 |
|---|---|---|
| L1 来源记录 | 53 个保留组有记录级目录登记；其中 14 组还在 v3 模态目录中；两个版本/视图有重叠 | 本次没有重做 53 组的全量恢复、逐字节校验或消费者切换验收 |
| L2 语义与关系 | 53 组、82 条 v1.1 规则；78 条有实体/配对查询副本；另外有共享的依赖与近邻产物 | 规则覆盖不等于科学内容完整；有目录不等于每个相似维度都已计算 |
| L3 数据集构建 | Swiss-Prot 与 W1 来源共 21,910,733 条历史 SFT 候选；PDBbind/BindingDB 有 8 份回归任务指针清单 | SFT 候选训练准入仍为 0；8 份清单互有重叠，属于回归试点，不是新增 SFT 数量 |
| L4 训练交付与使用 | P5 回归试点有特征缓存、NPY 训练包和实验结果；未定位正式 D1-SFT 发布；统一暴露登记未建 | 不能写成“所有 L4 都为空”，也不能把试点当作正式 D1-SFT 发布或模型实际暴露台账 |

按本轮讨论后的简化职责展示：原 P2 查询副本、P3 的对象关系/近邻索引归 L2；针对某份数据集生成的隔离与切分证书归 L3；特征缓存、训练包、实际使用登记归 L4。这里只改变盘点归属，原目录和历史 P 编号保持原样。

## 每层实际存什么

| 层级 | 实际格式与文件 | 内容 |
|---|---|---|
| L1 记录视图 | `records/*.parquet`、`index.parquet`、`schema.arrow`、`manifest.json`、`verification.json`；部分有 `keys.parquet` | 来源原生字段、原始记录或可恢复载荷、来源身份和索引；`schema.arrow` 是 schema 文件，不代表已编码训练数据 |
| L1 v3 模态视图 | `records/`、`atoms/`、`bonds/`、`features/`、`lines/`、`text/` 等 Parquet 分表（按模态存在）；索引、编解码器与 layout 回执 | 原生结构/分子/序列的可恢复表示；不是 L2 科学主张，也不是 token |
| L2 正本 v1.1 | `units.parquet`、`index.parquet`、`segments/*.parquet`、manifest、proof、verification、final 回执 | `entities/representations/xrefs/relations/observations/timeline/issues/coverage` 等；部分有残余 `evidence` 表，证据也可并入主张行 |
| L2 查询副本 | `CURRENT.json`、`*.pack`、`*.idx.parquet`、`*.sparse.npy`；大规则有 `delta/<layer>/` | 按实体或关系两端排序的读取副本；pack 内拼接自包含 Parquet 块，不能直接把整个 pack 当作普通单一 Parquet 文件 |
| L2 共享依赖关系 | Parquet 输入快照、membership、近邻 pairs、保护集与命中索引；mmseqs/Foldseek 工具数据库；JSON 版本信息 | 蛋白/配体/结构/结构域等关系与相似度；不等同于 Python 包依赖，也不自动作训练准入决定 |
| L3 SFT 候选 | `part-*.jsonl`；另有 `.issues.jsonl` 和批次 JSON 回执 | instruction/input/output、source_record、父对象、答案证据、问题码、训练准入标记 |
| L3 指针与隔离证书 | `pointers.parquet`、split Parquet、ID 文本清单、JSON manifest/证书摘要 | 指向 L1/L2 的记录和标签、划分、近邻判定与配方范围 |
| L4 现有试点 | `.npy` 特征/标签/坐标/offset 数组，`cache.json`、`bundle.json`，实验结果 | P5 回归试点读取与训练使用的物化包；可由逻辑样本重建 |
| L4 D1-SFT | uint32 token＋uint64 offsets＋监督范围仅为既有设计方案；另有历史 Arrow 编码实现 | 本次未定位该版本的正式发布，不能将方案文件计作数据 |

## 55 组逐项总表

“未定位”仅限本次检查的目录/发布登记，不是全盘不存在证明。L1 的旧目录条目可能是已删除的别名，实际读取需按去重重定向或 v3 映射；不可把旧 `output` 字符串当作当前物理正本。L2 的“有主张”指至少一张对象/表示/关系/观测表非空，不表示语义验收完成。

| # | 处理组 | L1 | L2 | L3 | L4 |
|---:|---|---|---|---|---|
| 1 | AlphaFold 47 蛋白组 | 已退出 | 未登记当前产物 | 本次登记范围未定位 | 无本版发布 |
| 2 | AlphaFold 原始归档分片 | 已退出 | 未登记当前产物 | 本次登记范围未定位 | 无本版发布 |
| 3 | BERN2 资源包 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 4 | BindingDB | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 指针清单 4 份（试点） | 回归实验 NPY 包；无 D1-SFT 发布 |
| 5 | BioLiP3 | 记录 Parquet；模态 v3：table/structure | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 6 | bioRxiv 官方 API 摘要快照 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 7 | bioRxiv / Europe PMC | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 8 | Europe PMC bioRxiv API 基准探针 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 9 | CrossDocked2020 v1.3 | 记录 Parquet；模态 v3：structure/molecule | 正本 3 规则；有主张 3；副本 3；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 10 | CrossDocked + PPIRef 混合批次 | 记录 Parquet；模态 v3：structure | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 11 | FineFineWeb | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 0；副本 0 | 本次登记范围未定位 | 未定位本版正式发布 |
| 12 | FineWeb-Edu sample-10BT | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 13 | jglaser/binding_affinity | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 14 | LBDD | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 15 | MolTextNet | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 16 | NAS4 核酸补充来源（聚合组） | 记录 Parquet；模态 v3：未登记 | 正本 3 规则；有主张 2；副本 2 | 本次登记范围未定位 | 未定位本版正式发布 |
| 17 | Open-AlphaSeq | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 18 | PCQM4Mv2 | 记录 Parquet；模态 v3：molecule | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 19 | PDBbind v2020 | 记录 Parquet；模态 v3：molecule/structure | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 指针清单 4 份（试点） | 回归实验 NPY 包；无 D1-SFT 发布 |
| 20 | PES2O-v3 | 记录 Parquet；模态 v3：未登记 | 正本 2 规则；有主张 2；副本 2 | 本次登记范围未定位 | 未定位本版正式发布 |
| 21 | PMC / Common Pile | 记录 Parquet；模态 v3：未登记 | 正本 2 规则；有主张 2；副本 2 | 本次登记范围未定位 | 未定位本版正式发布 |
| 22 | PMC OA XML/TXT 部分采集 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 23 | PPIRef | 记录 Parquet；模态 v3：structure | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 24 | Protein Epistasis | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 25 | Proteina 官方训练索引 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 26 | PubChem 全量 2D SDF | 记录 Parquet；模态 v3：molecule | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 27 | PubChem 3D 单构象 | 记录 Parquet；模态 v3：molecule | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 28 | PubChem CID 辅助表 | 记录 Parquet；模态 v3：未登记 | 正本 2 规则；有主张 2；副本 2 | 本次登记范围未定位 | 未定位本版正式发布 |
| 29 | PubChem 描述文本 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 30 | PubChem 月度 SDF | 记录 Parquet；模态 v3：molecule | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 31 | PubChemQC JCIM2017 B3LYP | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 32 | PubMed | 记录 Parquet；模态 v3：未登记 | 正本 2 规则；有主张 2；副本 2 | 本次登记范围未定位 | 未定位本版正式发布 |
| 33 | RNA Ensembles | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 34 | Pfam 38.2 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 35 | BioGRID MITAB 5.0.262 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 36 | InterPro | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 37 | IntAct | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 38 | BioMatrix SFT 原生来源 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 39 | PLINDER | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 40 | bioRxiv API + MoleculeNet 混合批次 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 41 | ProteinGym | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 42 | GO / GOA | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 43 | BioMatrix / MegaScience 等 11 来源混合批次 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 44 | SPICE 补充目录 | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 45 | MegaScience | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |
| 46 | Reactome | 记录 Parquet；模态 v3：未登记 | 正本 3 规则；有主张 3；副本 3 | 本次登记范围未定位 | 未定位本版正式发布 |
| 47 | STITCH | 记录 Parquet；模态 v3：未登记 | 正本 5 规则；有主张 5；副本 5；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 48 | UniProt Swiss-Prot | 记录 Parquet；模态 v3：sequence | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | SFT 候选 690,898 | 未定位本版正式发布 |
| 49 | UniProt TrEMBL | 记录 Parquet；模态 v3：sequence | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 50 | UniRef50 | 记录 Parquet；模态 v3：sequence | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 51 | USPTO RXN Interleaved | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 52 | W1 非蛋白来源（聚合组） | 记录 Parquet；模态 v3：未登记 | 正本 15 规则；有主张 13；副本 13；近邻输入已定位 | SFT 候选 21,219,835 | 未定位本版正式发布 |
| 53 | wwPDB mmCIF | 记录 Parquet；模态 v3：structure | 正本 2 规则；有主张 2；副本 2；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 54 | ZINC20 2D | 记录 Parquet；模态 v3：未登记 | 正本 1 规则；有主张 1；副本 1；近邻输入已定位 | 本次登记范围未定位 | 未定位本版正式发布 |
| 55 | ZINC20 3D | 记录 Parquet；模态 v3：molecule | 正本 1 规则；有主张 1；副本 1 | 本次登记范围未定位 | 未定位本版正式发布 |

## 共享存储及其归属

- L1 记录目录：[/nas/nas8/users/wzc/datasets/_catalog/l1-20261101](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101)；v3 目录：[/nas/nas3/users/wzc/datasets/_catalog-v3-draft](/nas/nas3/users/wzc/datasets/_catalog-v3-draft)。名称含 draft 不构成正式发布证明，v3 目录也不代表 53 组都改为 v3。
- L1 全局键索引：[/nas/nas3/users/wzc/datasets/_catalog-keys-v1](/nas/nas3/users/wzc/datasets/_catalog-keys-v1)，本次只定位入口，未重新验证全部键。
- L2 正本目录模板：`/nas/nas6/users/wzc/datasets/<dataset_id>/l2/20261105-v1.1/<rule或rule@rN>/`；82 个精确路径在逐组明细和 CSV。
- L2 实体登记、桥和查询副本：[/nas/nas3/users/wzc/datasets/_l2_proj/prod](/nas/nas3/users/wzc/datasets/_l2_proj/prod)；当前登记版本 **v0006**。不同副本可能绑定不同历史登记/桥版本，应按各自 CURRENT 与 manifest 读取。
- L2 共享依赖快照：[/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2)；依赖版本 **10fdf3adaf426f0b**。对象清单在 `items/20261106-s2/`，成员关系在 `membership/20261106-s2/`，相似对在 `pairs/`，保护集与命中索引在 `protected/` 和 `protected_index/`。新旧快照并存，不能把所有目录拼成一个版本。
- `uniprot_seq.parquet` 是 Swiss-Prot/TrEMBL 的共享抽取表；`pfam_regions.parquet`、`interpro_regions.parquet` 是区域依据。逐组列出的依赖输入只是已定位的来源参与证据，不表示该组全量记录都进入了全部相似维度。文献 `paper_ids.parquet`、`paper_xref.parquet` 属共享身份映射，本次没有逐来源拆分其覆盖比例。
- L3 PPI 旧实验审计清单：[/nas/nas3/users/wzc/p5/loopB/lists](/nas/nas3/users/wzc/p5/loopB/lists)，已定位 8 个文件；这是旧实验的回溯审计视图，不是新 D1 训练发布，也没有完成模型暴露登记。
- L4 P5 缓存：[/nas/nas3/users/wzc/l3/cache](/nas/nas3/users/wzc/l3/cache)（旧物理目录叫 l3，按当前简化职责归训练交付缓存）；实验训练包：[/nas/nas3/users/wzc/p5/loopA/bundles](/nas/nas3/users/wzc/p5/loopA/bundles)，本次定位 168 个文件，其中 144 个 NPY、24 个 JSON。实验结果位于 `p5/loopA/results/lightgbm/` 和 `p5/loopA/results/schnet_gnn/`。
- L4 暴露登记：P5 状态明确说明未获授权建设，当前未建；本次不启动补登。已有 PPI/CPT 等实验记录不自动成为绑定这 55 个来源快照的统一暴露清单。

## L3 已落盘的样本与指针

SFT 以下数量来自冻结构造回执，当前检查了目录、文件大小和每通道一条非空样本的结构，没有重新全量计数 JSONL。问题账本独立计数，不混入样本分片。全部候选仍需许可、答案、去重划分和准入。

| 来源组／通道 | 候选条数 | 样本 JSONL 分片 | 问题账本分片 | 精确目录 |
|---|---:|---:|---:|---|
| W1 / molecule | 3,476,962 | 585 | 585 | [/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/parts](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/parts) |
| Swiss-Prot / protein | 690,898 | 288 | 288 | [/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/swissprot/parts](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/swissprot/parts) |
| W1 / reaction | 36,552 | 8 | 8 | [/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/rhea/parts](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/rhea/parts) |
| W1 / spectrum | 139,006 | 28 | 28 | [/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/massbank/parts](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/massbank/parts) |
| W1 / observation | 3,367,818 | 915 | 915 | [/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/activities/parts](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/activities/parts) |
| W1 / observation_continuation | 6,377,042 | 3,991 | 3,991 | [/nas/nas1/shared/wzc-d1-sft-activities-20261029/parts](/nas/nas1/shared/wzc-d1-sft-activities-20261029/parts) |
| W1 / observation_raw | 7,822,455 | 4,906 | 4,906 | [/nas/nas1/shared/wzc-d1-sft-raw-activities-20261029/parts](/nas/nas1/shared/wzc-d1-sft-raw-activities-20261029/parts) |

W1 的样本分别来自 ChEMBL、Rhea、MassBank；21,910,733 是候选样本条数，包含同父对象多视图，不是独立科学对象数。

| 指针清单 | 行数 | 已登记 split 数 | 精确目录 |
|---|---:|---:|---|
| pdbbind-pl-ic50 | 6,962 | 11 | [/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ic50/159b5466e64d8221](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ic50/159b5466e64d8221) |
| pdbbind-pl-kd | 7,059 | 11 | [/nas/nas3/users/wzc/l3/plists/pdbbind-pl-kd/5d1cb0cc253c0196](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-kd/5d1cb0cc253c0196) |
| pdbbind-pl-ki | 4,918 | 11 | [/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ki/5ddebb29b4166be5](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ki/5ddebb29b4166be5) |
| pdbbind-pl-mix | 18,939 | 11 | [/nas/nas3/users/wzc/l3/plists/pdbbind-pl-mix/10aa073709ee90d2](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-mix/10aa073709ee90d2) |
| posebusters-ext-ic50 | 43 | 0 | [/nas/nas3/users/wzc/l3/plists/posebusters-ext-ic50/99599f0a2a7f0ce7](/nas/nas3/users/wzc/l3/plists/posebusters-ext-ic50/99599f0a2a7f0ce7) |
| posebusters-ext-kd | 18 | 0 | [/nas/nas3/users/wzc/l3/plists/posebusters-ext-kd/0de8a3caacfa5b3d](/nas/nas3/users/wzc/l3/plists/posebusters-ext-kd/0de8a3caacfa5b3d) |
| posebusters-ext-ki | 9 | 0 | [/nas/nas3/users/wzc/l3/plists/posebusters-ext-ki/749a79f8528e64a6](/nas/nas3/users/wzc/l3/plists/posebusters-ext-ki/749a79f8528e64a6) |
| posebusters-ext-mix | 56 | 0 | [/nas/nas3/users/wzc/l3/plists/posebusters-ext-mix/7e64682b818ac83f](/nas/nas3/users/wzc/l3/plists/posebusters-ext-mix/7e64682b818ac83f) |

四个 PDBbind 清单各有 11 种 split；四个 BindingDB/PoseBusters 外部清单未登记独立 split。mix 与单端点清单有重叠，不相加为独立样本数。PDBbind manifest 仍带许可待审、条件未知、部分缺失 L1 角色等标记，不能由试点可运行推定正式训练准入。

## 需要修正什么

1. **优先修索引与版本关系，暂不重写载荷。** L1 旧目录保留别名和兼容定位，有些 output 已不在物理磁盘；应统一读接口与展示当前正本、别名、读取副本的关系。本次抽查的非 v3 组缺失旧路径均能找到已存在的目录重定向目标；14 个 v3 组抽到的 v3 单元均存在。这不替代全量回读。
2. **5 条 L2 副本的来源绑定待闭合。** 下表的单元数与 counts 相同，只能说明统计未变化；应比较规范化内容或使用已有等价证明，再决定只更新绑定还是重建副本。本次不改 CURRENT。

| 规则 | 当前正本 | CURRENT 绑定版本目录 |
|---|---|---|
| gap_crossdocked_sdf | [/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_sdf@r2](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_sdf@r2) | [/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_sdf/p-70bca8503b16](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_sdf/p-70bca8503b16) |
| gap_crossdocked_types | [/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_types@r2](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_types@r2) | [/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_types/p-87629459500a](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_types/p-87629459500a) |
| gap2_stitch_links | [/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/gap2_stitch_links@r2](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/gap2_stitch_links@r2) | [/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_stitch_links/p-ece4b150939c](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_stitch_links/p-ece4b150939c) |
| ixn_stitch_links_hc | [/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_links_hc@r2](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_links_hc@r2) | [/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_links_hc/p-c2705510e4bd](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_links_hc/p-c2705510e4bd) |
| chem_bioassay | [/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_bioassay](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_bioassay) | [/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_bioassay/p-44ee2596ad8a](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_bioassay/p-44ee2596ad8a) |

3. **验收状态需要分开。** 82 条规则在 P1 台账均为 final，78 条定位到独立全量 audit PASS 回执；其余 4 条本次未定位对应回执：`gap2_nas4_bulk`、`chem_pubchem_2d`、`prot_wwpdb`、`gap2_zinc20_3d`。这与 78 条有查询副本是两个不同集合，不能混用。
4. **4 条规则没有可投影主张。** `gap2_nas4_bulk`、`lit_finefineweb`、`chem_w1_aliases` 只有 coverage；`chem_chebi_sdf` 只有 issues/coverage。登记覆盖不等于已产生可供问答使用的语义。
5. **L3/L4 继续按交付验收。** 候选样本不能直接升级 READY；P3 索引存在不等于某份样本已通过污染检查；计划入选不等于模型实际消费。新增通用数据需要适配 schema 和任务验收，不要求重写既有科学载荷。

## 逐组存储路径

L1 优先列 v3 实际存储根；没有 v3 时列记录目录登记的根。旧根可能含别名，实际目标以去重重定向为准。完整目录条目、代表单元文件、schema、统计与回执在机器台账中；L2 每条规则都列出正本与查询副本。L4 的“未定位”限定本版交付链。

### 1. AlphaFold 47 蛋白组

来源组 ID：`alphafold-47-proteomes`。

已退出；本版 L1–L4 不登记当前训练产物。历史派生产物不能自动恢复训练资格。

### 2. AlphaFold 原始归档分片

来源组 ID：`alphafold-original-archives`。

已退出；本版 L1–L4 不登记当前训练产物。历史派生产物不能自动恢复训练资格。

### 3. BERN2 资源包

来源组 ID：`bern2`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/bern2.parquet)；目录条目 907（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/bern2/l1/20261103-resource-bytes](/nas/nas2/users/wzc/datasets/bern2/l1/20261103-resource-bytes)
  - [/nas/nas2/users/wzc/datasets/bern2/l1/20261103-resource-text](/nas/nas2/users/wzc/datasets/bern2/l1/20261103-resource-text)
  - [/nas/nas2/users/wzc/datasets/bern2/l1/20261103-sqlite-logical](/nas/nas2/users/wzc/datasets/bern2/l1/20261103-sqlite-logical)
  - [/nas/nas5/users/wzc/datasets/bern2/l1/20261101](/nas/nas5/users/wzc/datasets/bern2/l1/20261101)
- **L2**：1 条规则。
  - `lit_bern2`：[正本](/nas/nas6/users/wzc/datasets/bern2/l2/20261105-v1.1/lit_bern2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_bern2/p-d723fc5e2b79)。非空表行数：coverage=1,208,985、entities=2,147,653、representations=5,987,442、issues=10,669、coverage_ids=1,332、relations=584,878、xrefs=546,212、timeline=257,606。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 4. BindingDB

来源组 ID：`bindingdb`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/bindingdb.parquet)；目录条目 1（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1](/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1)
- **L2**：1 条规则。
  - `bindingdb`：[正本](/nas/nas6/users/wzc/datasets/bindingdb/l2/20261105-v1.1/bindingdb)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/bindingdb/p-cae6ea5fc4b3)。非空表行数：entities=6,474,092、representations=13,225,448、xrefs=17,724,472、relations=3,237,046、observations=3,241,916、issues=90,086、coverage=131、timeline=6,474,092。
  - 已定位的依赖输入：[assay_keys_bindingdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/assay_keys_bindingdb.parquet)、[bdb_ligand_repr.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/bdb_ligand_repr.parquet)、[bdb_ligand_xrefs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/bdb_ligand_xrefs.parquet)、[bdb_pairs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/bdb_pairs.parquet)、[bdb_target_chain.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/bdb_target_chain.parquet)、[bdb_target_uniprot.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/bdb_target_uniprot.parquet)、[item_refs_bindingdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/item_refs_bindingdb.parquet)、[lm_bindingdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_bindingdb.parquet)、[pm_bindingdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_bindingdb.parquet)。
- **L3**：[posebusters-ext-ic50](/nas/nas3/users/wzc/l3/plists/posebusters-ext-ic50/99599f0a2a7f0ce7)；[posebusters-ext-kd](/nas/nas3/users/wzc/l3/plists/posebusters-ext-kd/0de8a3caacfa5b3d)；[posebusters-ext-ki](/nas/nas3/users/wzc/l3/plists/posebusters-ext-ki/749a79f8528e64a6)；[posebusters-ext-mix](/nas/nas3/users/wzc/l3/plists/posebusters-ext-mix/7e64682b818ac83f)。均按上述候选或试点边界解释。
- **L4**：[posebusters-ext-ic50 特征缓存](/nas/nas3/users/wzc/l3/cache/99599f0a2a7f0ce7)；[posebusters-ext-kd 特征缓存](/nas/nas3/users/wzc/l3/cache/0de8a3caacfa5b3d)；[posebusters-ext-ki 特征缓存](/nas/nas3/users/wzc/l3/cache/749a79f8528e64a6)；[posebusters-ext-mix 特征缓存](/nas/nas3/users/wzc/l3/cache/7e64682b818ac83f)；NPY 训练包位于共享 P5 bundles。无正式 D1-SFT 发布或统一暴露登记。

### 5. BioLiP3

来源组 ID：`biolip3`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/biolip3.parquet)；目录条目 1,981（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/biolip3/l1/20261103-metadata-v3](/nas/nas2/users/wzc/datasets/biolip3/l1/20261103-metadata-v3)
  - [/nas/nas2/users/wzc/datasets/biolip3/l1/20261103-structures-v3](/nas/nas2/users/wzc/datasets/biolip3/l1/20261103-structures-v3)
- **L2**：1 条规则。
  - `prot_biolip3`：[正本](/nas/nas6/users/wzc/datasets/biolip3/l2/20261105-v1.1/prot_biolip3)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_biolip3/p-ba91fd2b8677)。非空表行数：entities=1,770,191、representations=4,803,510、xrefs=6,159,622、relations=2,967,174、observations=203,006、issues=104,691、coverage=1。
  - 已定位的依赖输入：[biolip_chain.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/biolip_chain.parquet)、[item_refs_biolip.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/item_refs_biolip.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 6. bioRxiv 官方 API 摘要快照

来源组 ID：`biorxiv-abstracts-api-partial`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/biorxiv-abstracts-api-partial.parquet)；目录条目 17（含别名，非物理单元数）。存储根：
  - []()
  - [/nas/nas2/users/wzc/datasets/biorxiv-abstracts-api-partial/l1/20261103-private-increment](/nas/nas2/users/wzc/datasets/biorxiv-abstracts-api-partial/l1/20261103-private-increment)
- **L2**：1 条规则。
  - `lit_biorxiv_api`：[正本](/nas/nas6/users/wzc/datasets/biorxiv-abstracts-api-partial/l2/20261105-v1.1/lit_biorxiv_api)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_biorxiv_api/p-8b879ae04bfd)。非空表行数：entities=1,199,508、representations=3,844,326、xrefs=480,700、relations=1,224,364、observations=480,700、coverage=17、timeline=480,700、issues=9。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 7. bioRxiv / Europe PMC

来源组 ID：`biorxiv-europe-pmc`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/biorxiv-europe-pmc.parquet)；目录条目 700（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/l1/20261102-targeted](/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/l1/20261102-targeted)
- **L2**：1 条规则。
  - `lit_biorxiv_epmc`：[正本](/nas/nas6/users/wzc/datasets/biorxiv-europe-pmc/l2/20261105-v1.1/lit_biorxiv_epmc)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_biorxiv_epmc/p-024eb87a02b6)。非空表行数：coverage=700、entities=349,072、representations=1,046,942、xrefs=349,071、observations=698,144、timeline=349,072、issues=228。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 8. Europe PMC bioRxiv API 基准探针

来源组 ID：`biorxiv-europepmc-benchmark-probe`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/biorxiv-europepmc-benchmark-probe.parquet)；目录条目 23（含别名，非物理单元数）。存储根：
  - []()
- **L2**：1 条规则。
  - `lit_biorxiv_epmc_probe`：[正本](/nas/nas6/users/wzc/datasets/biorxiv-europepmc-benchmark-probe/l2/20261105-v1.1/lit_biorxiv_epmc_probe)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_biorxiv_epmc_probe/p-4d06f4f735a2)。非空表行数：entities=10,040、representations=30,120、xrefs=10,040、observations=20,080、coverage=23、timeline=10,040。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 9. CrossDocked2020 v1.3

来源组 ID：`crossdocked2020-v1-3`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/crossdocked2020-v1-3.parquet)；目录条目 3,215,321（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3](/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3)
  - [/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1/20261103-sdf-packed-v3](/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1/20261103-sdf-packed-v3)
  - [/nas/nas3/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3](/nas/nas3/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3)
  - [/nas/nas5/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3](/nas/nas5/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3)
- **L2**：3 条规则。
  - `gap_crossdocked_gnina`：[正本](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_gnina)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_gnina/p-e6914ffebb4c)。非空表行数：entities=48,771,725、representations=48,771,725、coverage=37,614。
  - `gap_crossdocked_sdf`：[正本](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_sdf@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_sdf/p-70bca8503b16)（来源 manifest 待对齐）。非空表行数：entities=49,414,585、representations=48,813,202、xrefs=689,787、relations=97,492,080、observations=185,612,882、coverage_ids=48,812,887、coverage=315。
  - `gap_crossdocked_types`：[正本](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3/l2/20261105-v1.1/gap_crossdocked_types@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_types/p-87629459500a)（来源 manifest 待对齐）。非空表行数：coverage=998、entities=22,618,221、xrefs=51,772、relations=45,160,803、observations=90,265,796。
  - 已定位的依赖输入：[crossdocked_xrefs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/crossdocked_xrefs.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 10. CrossDocked + PPIRef 混合批次

来源组 ID：`crossdocked2020-v1-3--ppiref`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/crossdocked2020-v1-3--ppiref.parquet)；目录条目 166,725（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1/20261101-v3](/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1/20261101-v3)
- **L2**：1 条规则。
  - `gap_crossdocked_ppiref`：[正本](/nas/nas6/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l2/20261105-v1.1/gap_crossdocked_ppiref@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_crossdocked_ppiref/p-87e6b8e84780)。非空表行数：entities=694,699、relations=447,197、evidence=331,638、issues=24,651、coverage_ids=293,510、representations=272,225、xrefs=2,936、observations=516,095、coverage=643。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 11. FineFineWeb

来源组 ID：`finefineweb`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/finefineweb.parquet)；目录条目 5,220（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/finefineweb/l1/20261101](/nas/nas2/users/wzc/datasets/finefineweb/l1/20261101)
  - [/nas/nas5/users/wzc/datasets/finefineweb/l1/v1](/nas/nas5/users/wzc/datasets/finefineweb/l1/v1)
- **L2**：1 条规则。
  - `lit_finefineweb`：[正本](/nas/nas6/users/wzc/datasets/finefineweb/l2/20261105-v1.1/lit_finefineweb)；无查询副本（无可投影主张）。非空表行数：coverage=10,374。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 12. FineWeb-Edu sample-10BT

来源组 ID：`fineweb-edu-sample-10bt`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/fineweb-edu-sample-10bt.parquet)；目录条目 14（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/fineweb-edu-sample-10bt/l1/20261101](/nas/nas5/users/wzc/datasets/fineweb-edu-sample-10bt/l1/20261101)
- **L2**：1 条规则。
  - `lit_fineweb_edu`：[正本](/nas/nas6/users/wzc/datasets/fineweb-edu-sample-10bt/l2/20261105-v1.1/lit_fineweb_edu)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_fineweb_edu/p-a3f412507ca7)。非空表行数：entities=9,672,101、representations=29,016,303、observations=29,016,303、coverage=176。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 13. jglaser/binding_affinity

来源组 ID：`jglaser-binding-affinity`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/jglaser-binding-affinity.parquet)；目录条目 2（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/jglaser-binding-affinity/l1/20261101](/nas/nas2/users/wzc/datasets/jglaser-binding-affinity/l1/20261101)
  - [/nas/nas5/users/wzc/datasets/jglaser-binding-affinity/l1/20261101](/nas/nas5/users/wzc/datasets/jglaser-binding-affinity/l1/20261101)
- **L2**：1 条规则。
  - `ixn_jglaser`：[正本](/nas/nas6/users/wzc/datasets/jglaser-binding-affinity/l2/20261105-v1.1/ixn_jglaser)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_jglaser/p-d653dbc44c77)。非空表行数：entities=1,098,508、representations=2,160,215、relations=1,836,729、observations=5,510,187、evidence=1,836,729、coverage=8。
  - 已定位的依赖输入：[lm_ixn_jglaser.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_ixn_jglaser.parquet)、[pm_jglaser.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_jglaser.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 14. LBDD

来源组 ID：`lbdd`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/lbdd.parquet)；目录条目 11（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges](/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges)
  - [/nas/nas5/users/wzc/datasets/lbdd/l1/20261102-schema-v2](/nas/nas5/users/wzc/datasets/lbdd/l1/20261102-schema-v2)
- **L2**：1 条规则。
  - `ixn_lbdd`：[正本](/nas/nas6/users/wzc/datasets/lbdd/l2/20261105-v1.1/ixn_lbdd)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_lbdd/p-e258123cfef7)。非空表行数：entities=3,522,713、representations=6,694,215、observations=1,585,751、coverage=85、issues=1。
  - 已定位的依赖输入：[lm_ixn_lbdd.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_ixn_lbdd.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 15. MolTextNet

来源组 ID：`moltextnet`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/moltextnet.parquet)；目录条目 1（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/moltextnet/l1/v1](/nas/nas5/users/wzc/datasets/moltextnet/l1/v1)
- **L2**：1 条规则。
  - `chem_moltextnet`：[正本](/nas/nas6/users/wzc/datasets/moltextnet/l2/20261105-v1.1/chem_moltextnet)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_moltextnet/p-7902f897d1be)。非空表行数：entities=2,474,584、representations=4,949,168、coverage=21。
  - 已定位的依赖输入：[lm_chem_moltextnet.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_moltextnet.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 16. NAS4 核酸补充来源（聚合组）

来源组 ID：`nas4-supplemental`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet)；目录条目 19,414（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/nas4-supplemental/l1/20261101](/nas/nas2/users/wzc/datasets/nas4-supplemental/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/nas4-supplemental/l1/20261103-supported](/nas/nas2/users/wzc/datasets/nas4-supplemental/l1/20261103-supported)
  - [/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101](/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101)
  - [/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2](/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2)
  - [/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2-scale](/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2-scale)
  - [/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/v1](/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/v1)
  - [/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night](/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night)
- **L2**：3 条规则。
  - `gap2_nas4_bulk`：[正本](/nas/nas6/users/wzc/datasets/nas4-supplemental/l2/20261105-v1.1/gap2_nas4_bulk)；无查询副本（无可投影主张）。非空表行数：coverage=54,480。
  - `gap2_nas4_heavy`：[正本](/nas/nas6/users/wzc/datasets/nas4-supplemental/l2/20261105-v1.1/gap2_nas4_heavy)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_nas4_heavy/p-4b2c999ed86f)。非空表行数：coverage=21,645、entities=3,994,686、xrefs=1,117、observations=2,557、relations=3,994,450。
  - `gap2_nas4_meta`：[正本](/nas/nas6/users/wzc/datasets/nas4-supplemental/l2/20261105-v1.1/gap2_nas4_meta)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_nas4_meta/p-6a8e0ad28c7c)。非空表行数：entities=107,499,594、xrefs=43,940,363、relations=54,423,332、observations=146,568,441、coverage=1,355,447、timeline=1,823、evidence=1,651、issues=151、representations=47,999,315、coverage_ids=81,756。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 17. Open-AlphaSeq

来源组 ID：`open-alphaseq`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/open-alphaseq.parquet)；目录条目 18（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/open-alphaseq/l1/20261101](/nas/nas2/users/wzc/datasets/open-alphaseq/l1/20261101)
  - [/nas/nas5/users/wzc/datasets/open-alphaseq/l1/20261101](/nas/nas5/users/wzc/datasets/open-alphaseq/l1/20261101)
- **L2**：1 条规则。
  - `gap_alphaseq`：[正本](/nas/nas6/users/wzc/datasets/open-alphaseq/l2/20261105-v1.1/gap_alphaseq)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_alphaseq/p-f46d0463fc8b)。非空表行数：entities=262,136、representations=262,082、relations=1,705,908、observations=9,251,097、evidence=6,576,941、issues=327,847、coverage=9。
  - 已定位的依赖输入：[pm_alphaseq.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_alphaseq.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 18. PCQM4Mv2

来源组 ID：`pcqm4mv2`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pcqm4mv2.parquet)；目录条目 1（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/pcqm4mv2/l1/20261102-schema-v2-scale-v3](/nas/nas5/users/wzc/datasets/pcqm4mv2/l1/20261102-schema-v2-scale-v3)
- **L2**：1 条规则。
  - `chem_pcqm4mv2`：[正本](/nas/nas6/users/wzc/datasets/pcqm4mv2/l2/20261105-v1.1/chem_pcqm4mv2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pcqm4mv2/p-a2c774b8597f)。非空表行数：entities=3,378,606、representations=10,135,810、coverage=56。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 19. PDBbind v2020

来源组 ID：`pdbbind`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pdbbind.parquet)；目录条目 77,796（含别名，非物理单元数）。存储根：
  - [/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-mol2-packed-v3](/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-mol2-packed-v3)
  - [/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-sdf-literal-v3](/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-sdf-literal-v3)
  - [/nas/nas5/users/wzc/datasets/pdbbind/l1/20261102-schema-v2-scale-v3](/nas/nas5/users/wzc/datasets/pdbbind/l1/20261102-schema-v2-scale-v3)
  - [/nas/nas5/users/wzc/datasets/pdbbind/l1/20261102-schema-v2-v3](/nas/nas5/users/wzc/datasets/pdbbind/l1/20261102-schema-v2-v3)
- **L2**：1 条规则。
  - `prot_pdbbind`：[正本](/nas/nas6/users/wzc/datasets/pdbbind/l2/20261105-v1.1/prot_pdbbind)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_pdbbind/p-97ef7cfb2862)。非空表行数：coverage=58,351、entities=134,129、representations=19,438、evidence=87,136、coverage_ids=19,443、issues=3,222、xrefs=107,692、relations=28,812、observations=141,007、timeline=42,939。
  - 已定位的依赖输入：[pdbbind_index.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pdbbind_index.parquet)、[pdbbind_lig.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pdbbind_lig.parquet)。
- **L3**：[pdbbind-pl-ic50](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ic50/159b5466e64d8221)；[pdbbind-pl-kd](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-kd/5d1cb0cc253c0196)；[pdbbind-pl-ki](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-ki/5ddebb29b4166be5)；[pdbbind-pl-mix](/nas/nas3/users/wzc/l3/plists/pdbbind-pl-mix/10aa073709ee90d2)。均按上述候选或试点边界解释。
- **L4**：[pdbbind-pl-ic50 特征缓存](/nas/nas3/users/wzc/l3/cache/159b5466e64d8221)；[pdbbind-pl-kd 特征缓存](/nas/nas3/users/wzc/l3/cache/5d1cb0cc253c0196)；[pdbbind-pl-ki 特征缓存](/nas/nas3/users/wzc/l3/cache/5ddebb29b4166be5)；[pdbbind-pl-mix 特征缓存](/nas/nas3/users/wzc/l3/cache/10aa073709ee90d2)；NPY 训练包位于共享 P5 bundles。无正式 D1-SFT 发布或统一暴露登记。

### 20. PES2O-v3

来源组 ID：`pes2o-v3`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pes2o-v3.parquet)；目录条目 196（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale](/nas/nas2/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale)
  - [/nas/nas3/users/wzc/datasets/pes2o-v3/l1/20261102-recovered](/nas/nas3/users/wzc/datasets/pes2o-v3/l1/20261102-recovered)
  - [/nas/nas3/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale](/nas/nas3/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale)
- **L2**：2 条规则。
  - `lit_pes2o`：[正本](/nas/nas6/users/wzc/datasets/pes2o-v3/l2/20261105-v1.1/lit_pes2o)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pes2o/p-76ef0f841404)。非空表行数：entities=45,278,805、representations=124,539,182、xrefs=55,238,151、relations=113,464,724、coverage=3,252。
  - `lit_pes2o_dates`：[正本](/nas/nas6/users/wzc/datasets/pes2o-v3/l2/20261105-v1.1/lit_pes2o_dates)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pes2o_dates/p-253fb7a73c21)。非空表行数：entities=45,200,821、observations=45,200,821、coverage=3,252、timeline=45,200,651、issues=170。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 21. PMC / Common Pile

来源组 ID：`pmc-common-pile`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pmc-common-pile.parquet)；目录条目 34（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/pmc-common-pile/l1/20261101](/nas/nas5/users/wzc/datasets/pmc-common-pile/l1/20261101)
  - [/nas/nas5/users/wzc/datasets/pmc-common-pile/l1/v1](/nas/nas5/users/wzc/datasets/pmc-common-pile/l1/v1)
- **L2**：2 条规则。
  - `lit_pmc_commonpile`：[正本](/nas/nas6/users/wzc/datasets/pmc-common-pile/l2/20261105-v1.1/lit_pmc_commonpile)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pmc_commonpile/p-b2d2a06187a8)。非空表行数：entities=4,068,867、representations=16,275,468、coverage=1,168。
  - `lit_pmc_commonpile_dates`：[正本](/nas/nas6/users/wzc/datasets/pmc-common-pile/l2/20261105-v1.1/lit_pmc_commonpile_dates)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pmc_commonpile_dates/p-59464e910834)。非空表行数：entities=4,068,867、observations=4,068,867、coverage=1,168、timeline=4,068,783、issues=66。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 22. PMC OA XML/TXT 部分采集

来源组 ID：`pmc-oa-xml-txt-partial`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pmc-oa-xml-txt-partial.parquet)；目录条目 21（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1/20261103-pmc-sources](/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1/20261103-pmc-sources)
  - [/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1/20261104-pmc-reacquired](/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1/20261104-pmc-reacquired)
- **L2**：1 条规则。
  - `lit_pmc_oa`：[正本](/nas/nas6/users/wzc/datasets/pmc-oa-xml-txt-partial/l2/20261105-v1.1/lit_pmc_oa)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pmc_oa/p-4b685a290197)。非空表行数：entities=4,316,391、representations=213,238、xrefs=414,878、relations=4,340,310、observations=275,940、evidence=4,162,725、issues=18,433、coverage=135,451、timeline=51,039。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 23. PPIRef

来源组 ID：`ppiref`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/ppiref.parquet)；目录条目 4,087,786（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/ppiref/l1/20261101-v3](/nas/nas2/users/wzc/datasets/ppiref/l1/20261101-v3)
  - [/nas/nas2/users/wzc/datasets/ppiref/l1/20261103-interaction-supplements-v3](/nas/nas2/users/wzc/datasets/ppiref/l1/20261103-interaction-supplements-v3)
  - [/nas/nas5/users/wzc/datasets/ppiref/l1/20261101-v3](/nas/nas5/users/wzc/datasets/ppiref/l1/20261101-v3)
- **L2**：1 条规则。
  - `prot_ppiref`：[正本](/nas/nas6/users/wzc/datasets/ppiref/l2/20261105-v1.1/prot_ppiref@r3)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_ppiref/p-c3317df50949)。非空表行数：entities=11,990,965、relations=4,543,863、evidence=8,631,418、issues=551,692、coverage_ids=4,087,554、coverage=236。
  - 已定位的依赖输入：[ppiref_interface.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/ppiref_interface.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 24. Protein Epistasis

来源组 ID：`protein-epistasis`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/protein-epistasis.parquet)；目录条目 4,490（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/protein-epistasis/l1/20261103-import-closure](/nas/nas2/users/wzc/datasets/protein-epistasis/l1/20261103-import-closure)
  - [/nas/nas5/users/wzc/datasets/protein-epistasis/l1/20261102-schema-v2](/nas/nas5/users/wzc/datasets/protein-epistasis/l1/20261102-schema-v2)
  - [/nas/nas5/users/wzc/datasets/protein-epistasis/l1/20261102-schema-v2-scale](/nas/nas5/users/wzc/datasets/protein-epistasis/l1/20261102-schema-v2-scale)
- **L2**：1 条规则。
  - `prot_epistasis`：[正本](/nas/nas6/users/wzc/datasets/protein-epistasis/l2/20261105-v1.1/prot_epistasis)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_epistasis/p-0356ee2ebfba)。非空表行数：coverage=4,509、issues=269,292、entities=2,618,257、representations=2,617,583、observations=9,232,349、evidence=2,617,583、relations=776,298。
  - 已定位的依赖输入：[pm_epistasis.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_epistasis.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 25. Proteina 官方训练索引

来源组 ID：`proteina-training-index`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/proteina-training-index.parquet)；目录条目 5（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale](/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale)
- **L2**：1 条规则。
  - `prot_proteina`：[正本](/nas/nas6/users/wzc/datasets/proteina-training-index/l2/20261105-v1.1/prot_proteina)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_proteina/p-e102b85c5524)。非空表行数：entities=46,527,089、xrefs=21,462,803、relations=42,337,287、evidence=42,337,287、coverage=4,189,860、issues=2,094,881、representations=22,969,365。
  - 已定位的依赖输入：[pm_proteina.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_proteina.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 26. PubChem 全量 2D SDF

来源组 ID：`pubchem-2d-sdf`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-2d-sdf.parquet)；目录条目 722（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261101-v3](/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261101-v3)
  - [/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261103-literal-v2-v3](/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261103-literal-v2-v3)
  - [/nas/nas5/users/wzc/datasets/pubchem-2d-sdf/l1/v1-v3](/nas/nas5/users/wzc/datasets/pubchem-2d-sdf/l1/v1-v3)
- **L2**：1 条规则。
  - `chem_pubchem_2d`：[正本](/nas/nas6/users/wzc/datasets/pubchem-2d-sdf/l2/20261105-v1.1/chem_pubchem_2d)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_2d/p-614dcf9d4630)。非空表行数：entities=123,755,967、representations=371,267,898、coverage=3,753、issues=78。
  - 已定位的依赖输入：[ik_pubchem_2d.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/ik_pubchem_2d.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 27. PubChem 3D 单构象

来源组 ID：`pubchem-3d`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-3d.parquet)；目录条目 14,911（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261101-v3](/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261101-v3)
  - [/nas/nas3/users/wzc/datasets/pubchem-3d/l1/20261101-v3](/nas/nas3/users/wzc/datasets/pubchem-3d/l1/20261101-v3)
  - [/nas/nas3/users/wzc/datasets/pubchem-3d/l1/v1-v3](/nas/nas3/users/wzc/datasets/pubchem-3d/l1/v1-v3)
  - [/nas/nas5/users/wzc/datasets/pubchem-3d/l1/20261101-v3](/nas/nas5/users/wzc/datasets/pubchem-3d/l1/20261101-v3)
- **L2**：1 条规则。
  - `chem_pubchem_3d`：[正本](/nas/nas6/users/wzc/datasets/pubchem-3d/l2/20261105-v1.1/chem_pubchem_3d)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_3d/p-587a14a9a1f7)。非空表行数：entities=101,868,439、representations=203,736,878、coverage=5,527、coverage_ids=3,411,836。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 28. PubChem CID 辅助表

来源组 ID：`pubchem-cid`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-cid.parquet)；目录条目 12（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261101-slim-v1](/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261101-slim-v1)
  - [/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1](/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1)
- **L2**：2 条规则。
  - `chem_pubchem_cid`：[正本](/nas/nas6/users/wzc/datasets/pubchem-cid/l2/20261105-v1.1/chem_pubchem_cid)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_cid/p-f2829a4e0461)。非空表行数：entities=124,664,206、representations=249,328,412、coverage=522、xrefs=51,878,601。
  - `chem_pubchem_cid_names`：[正本](/nas/nas6/users/wzc/datasets/pubchem-cid/l2/20261105-v1.1/chem_pubchem_cid_names)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_cid_names/p-e9de03a2389e)。非空表行数：representations=366,342,369、coverage=583、timeline=124,664,206。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 29. PubChem 描述文本

来源组 ID：`pubchem-description-text`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-description-text.parquet)；目录条目 431（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubchem-description-text/l1/20261102-targeted](/nas/nas2/users/wzc/datasets/pubchem-description-text/l1/20261102-targeted)
- **L2**：1 条规则。
  - `chem_pubchem_desc`：[正本](/nas/nas6/users/wzc/datasets/pubchem-description-text/l2/20261105-v1.1/chem_pubchem_desc)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_desc/p-3d72ff3bd42d)。非空表行数：entities=835,698、representations=860,792、xrefs=860,374、relations=405,496、coverage=431、issues=33,174。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 30. PubChem 月度 SDF

来源组 ID：`pubchem-monthly-sdf`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-monthly-sdf.parquet)；目录条目 484（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3](/nas/nas2/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3)
  - [/nas/nas3/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3](/nas/nas3/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3)
  - [/nas/nas5/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3](/nas/nas5/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3)
- **L2**：1 条规则。
  - `chem_pubchem_monthly`：[正本](/nas/nas6/users/wzc/datasets/pubchem-monthly-sdf/l2/20261105-v1.1/chem_pubchem_monthly)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_pubchem_monthly/p-9be54f6da084)。非空表行数：entities=159,264、representations=477,792、coverage=249。
  - 已定位的依赖输入：[ik_pubchem_monthly.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/ik_pubchem_monthly.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 31. PubChemQC JCIM2017 B3LYP

来源组 ID：`pubchemqc-jcim2017-b3lyp`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchemqc-jcim2017-b3lyp.parquet)；目录条目 49（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-source-evidence](/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-source-evidence)
  - [/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical](/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical)
- **L2**：1 条规则。
  - `gap_pubchemqc`：[正本](/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l2/20261105-v1.1/gap_pubchemqc)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_pubchemqc/p-547b743a451e)。非空表行数：entities=3,982,414、representations=23,894,484、observations=35,300,000、issues=3,354、coverage=268。
  - 已定位的依赖输入：[lm_gap_pubchemqc.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_gap_pubchemqc.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 32. PubMed

来源组 ID：`pubmed`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubmed.parquet)；目录条目 3,232（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/pubmed/l1/20261101](/nas/nas2/users/wzc/datasets/pubmed/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/pubmed/l1/20261102-targeted](/nas/nas2/users/wzc/datasets/pubmed/l1/20261102-targeted)
  - [/nas/nas5/users/wzc/datasets/pubmed/l1/20261101](/nas/nas5/users/wzc/datasets/pubmed/l1/20261101)
  - [/nas/nas5/users/wzc/datasets/pubmed/l1/20261102-schema-v2-scale](/nas/nas5/users/wzc/datasets/pubmed/l1/20261102-schema-v2-scale)
- **L2**：2 条规则。
  - `lit_pubmed`：[正本](/nas/nas6/users/wzc/datasets/pubmed/l2/20261105-v1.1/lit_pubmed)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pubmed/p-c689df88b25d)。非空表行数：entities=45,391,844、representations=124,028,077、issues=12,115,523、coverage=2,825、observations=10,644、coverage_ids=11,922。
  - `lit_pubmed_meta`：[正本](/nas/nas6/users/wzc/datasets/pubmed/l2/20261105-v1.1/lit_pubmed_meta)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_pubmed_meta/p-670c4e40758a)。非空表行数：entities=158,345,442、xrefs=214,624,557、relations=730,110,749、observations=66,514,334、evidence=788,934,807、issues=188,295、coverage=3,041、timeline=63,908,579、coverage_ids=11,922。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 33. RNA Ensembles

来源组 ID：`rna-ensembles`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/rna-ensembles.parquet)；目录条目 364（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/rna-ensembles/l1/20261103-import-closure](/nas/nas2/users/wzc/datasets/rna-ensembles/l1/20261103-import-closure)
  - [/nas/nas5/users/wzc/datasets/rna-ensembles/l1/20261102-schema-v2-scale](/nas/nas5/users/wzc/datasets/rna-ensembles/l1/20261102-schema-v2-scale)
- **L2**：1 条规则。
  - `prot_rna`：[正本](/nas/nas6/users/wzc/datasets/rna-ensembles/l2/20261105-v1.1/prot_rna)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_rna/p-1c254977a7e1)。非空表行数：coverage=1,391、entities=40,559、relations=48,784、observations=48,949、evidence=3,059、representations=2、issues=2。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 34. Pfam 38.2

来源组 ID：`source-0975d15c28a0`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-0975d15c28a0.parquet)；目录条目 7（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261101-slim-v1](/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261101-slim-v1)
  - [/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261102-pfam](/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261102-pfam)
  - [/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261102-pfam-slim-v1](/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1/20261102-pfam-slim-v1)
- **L2**：1 条规则。
  - `prot_pfam`：[正本](/nas/nas6/users/wzc/datasets/source-0975d15c28a0/l2/20261105-v1.1/prot_pfam)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_pfam/p-1604ea897672)。非空表行数：coverage=254、entities=105,508,045、representations=150,670、evidence=150,669、relations=129,306,696、observations=258,615,662、issues=1。
  - 已定位的依赖输入：[pfam_regions.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pfam_regions.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 35. BioGRID MITAB 5.0.262

来源组 ID：`source-10e11a844d41`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-10e11a844d41.parquet)；目录条目 1（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-10e11a844d41/l1/20261102-mitab-slim-v1](/nas/nas2/users/wzc/datasets/source-10e11a844d41/l1/20261102-mitab-slim-v1)
- **L2**：1 条规则。
  - `ixn_biogrid`：[正本](/nas/nas6/users/wzc/datasets/source-10e11a844d41/l2/20261105-v1.1/ixn_biogrid)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_biogrid/p-72bd517d84ae)。非空表行数：entities=454,530、representations=1,191,095、xrefs=17,251,106、relations=3,404,228、observations=1,313,739、coverage=21。
  - 已定位的依赖输入：[item_refs_ixn_biogrid.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/item_refs_ixn_biogrid.parquet)、[pm_biogrid.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_biogrid.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 36. InterPro

来源组 ID：`source-1b5a15586ce7`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-1b5a15586ce7.parquet)；目录条目 244（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1/20261103-official-repair-slim-v1](/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1/20261103-official-repair-slim-v1)
  - [/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1/20261103-xml-go-v2](/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1/20261103-xml-go-v2)
- **L2**：1 条规则。
  - `prot_interpro`：[正本](/nas/nas6/users/wzc/datasets/source-1b5a15586ce7/l2/20261105-v1.1/prot_interpro)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_interpro/p-06ba76841aba)。非空表行数：entities=203,464,898、relations=950,364,302、observations=1,809,817,698、coverage=1,812、representations=109,723、xrefs=2,894,496、issues=2。
  - 已定位的依赖输入：[interpro_regions.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/interpro_regions.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 37. IntAct

来源组 ID：`source-1fd0ec1af2eb`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-1fd0ec1af2eb.parquet)；目录条目 4（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1](/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1)
- **L2**：1 条规则。
  - `ixn_intact`：[正本](/nas/nas6/users/wzc/datasets/source-1fd0ec1af2eb/l2/20261105-v1.1/ixn_intact)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_intact/p-3dff639a9db1)。非空表行数：entities=1,020,532、representations=7,348,101、xrefs=102,210,110、relations=3,974,138、observations=3,725,610、issues=530、coverage=135、evidence=3,826。
  - 已定位的依赖输入：[item_refs_ixn_intact.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/item_refs_ixn_intact.parquet)、[pm_intact.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_intact.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 38. BioMatrix SFT 原生来源

来源组 ID：`source-2057c99a8d47`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-2057c99a8d47.parquet)；目录条目 47（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101](/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101)
- **L2**：1 条规则。
  - `ixn_biomatrix_sft`：[正本](/nas/nas6/users/wzc/datasets/source-2057c99a8d47/l2/20261105-v1.1/ixn_biomatrix_sft)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_biomatrix_sft/p-4fffcc4bee9a)。非空表行数：entities=23,592,042、representations=23,592,042、coverage=119。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 39. PLINDER

来源组 ID：`source-3361f6950cf1`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-3361f6950cf1.parquet)；目录条目 2,891（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101](/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101)
- **L2**：1 条规则。
  - `chem_plinder`：[正本](/nas/nas6/users/wzc/datasets/source-3361f6950cf1/l2/20261105-v1.1/chem_plinder)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_plinder/p-2e4815bdd70a)。非空表行数：entities=3,438,668、representations=6,651,374、xrefs=5,943,351、relations=1,716,932、observations=1,926,246、evidence=650,033、issues=6,473、coverage=6,697。
  - 已定位的依赖输入：[item_refs_plinder_bdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/item_refs_plinder_bdb.parquet)、[lm_chem_plinder.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_plinder.parquet)、[plinder_bdb_ligand_ccd.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_bdb_ligand_ccd.parquet)、[plinder_bdb_pairs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_bdb_pairs.parquet)、[plinder_bdb_target.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_bdb_target.parquet)、[plinder_smiles_replay.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_smiles_replay.parquet)、[plinder_system.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_system.parquet)、[plinder_system_repr.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/plinder_system_repr.parquet)、[pm_plinder_bdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_plinder_bdb.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 40. bioRxiv API + MoleculeNet 混合批次

来源组 ID：`source-42887feb0c12`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-42887feb0c12.parquet)；目录条目 15（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1/20261101](/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1/20261103-moleculenet](/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1/20261103-moleculenet)
- **L2**：1 条规则。
  - `lit_moleculenet`：[正本](/nas/nas6/users/wzc/datasets/source-42887feb0c12/l2/20261105-v1.1/lit_moleculenet)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/lit_moleculenet/p-01cf6d112e11)。非空表行数：entities=764,626、representations=767,340、observations=38,920,702、coverage=17、xrefs=680,896、issues=22,623。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 41. ProteinGym

来源组 ID：`source-541cbb704438`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-541cbb704438.parquet)；目录条目 12,070（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261101](/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261103-native](/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261103-native)
  - [/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261103-night](/nas/nas2/users/wzc/datasets/source-541cbb704438/l1/20261103-night)
- **L2**：1 条规则。
  - `gap_proteingym`：[正本](/nas/nas6/users/wzc/datasets/source-541cbb704438/l2/20261105-v1.1/gap_proteingym)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap_proteingym/p-89cab554442e)。非空表行数：issues=4,708、coverage_ids=8,928,032、entities=2,823,180、representations=2,822,183、xrefs=14,677、relations=2,818,583、observations=5,580,313、coverage=9,588。
  - 已定位的依赖输入：[pm_proteingym.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_proteingym.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。
- **使用边界**：ProteinGym 为评测保留来源，不因已完成 L1/L2 转为训练数据。

### 42. GO / GOA

来源组 ID：`source-545bc49813eb`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-545bc49813eb.parquet)；目录条目 402（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261102-schema-v2-scale-slim-v1](/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261102-schema-v2-scale-slim-v1)
  - [/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-official-repair-slim-v1](/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-official-repair-slim-v1)
  - [/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-xml-go](/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-xml-go)
- **L2**：1 条规则。
  - `prot_go`：[正本](/nas/nas6/users/wzc/datasets/source-545bc49813eb/l2/20261105-v1.1/prot_go@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_go/p-f5647c1e1f6a)。非空表行数：issues=560,581,304、coverage=3,621、entities=237,631,497、relations=698,937,455、observations=560,383,823、evidence=1,259,265,832、timeline=560,383,823、xrefs=1,253,652、representations=138,576,678。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 43. BioMatrix / MegaScience 等 11 来源混合批次

来源组 ID：`source-88504af8f2ce`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-88504af8f2ce.parquet)；目录条目 16（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261101](/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261103-mixed-native](/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261103-mixed-native)
  - [/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261103-spice-native](/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1/20261103-spice-native)
- **L2**：1 条规则。
  - `ixn_mixed`：[正本](/nas/nas6/users/wzc/datasets/source-88504af8f2ce/l2/20261105-v1.1/ixn_mixed)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_mixed/p-82c7210953d6)。非空表行数：entities=249,972、representations=393,085、xrefs=75,301、relations=112,379、observations=6,899、coverage=19、evidence=1,860。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 44. SPICE 补充目录

来源组 ID：`source-995e05b92c35`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-995e05b92c35.parquet)；目录条目 16（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native](/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native)
- **L2**：1 条规则。
  - `chem_spice`：[正本](/nas/nas6/users/wzc/datasets/source-995e05b92c35/l2/20261105-v1.1/chem_spice)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_spice/p-ae87f1a22b7b)。非空表行数：entities=113,986、representations=1,481,334、observations=4,016,252、evidence=4,016,252、coverage_ids=113,986、issues=1。
  - 已定位的依赖输入：[lm_chem_spice.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_spice.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 45. MegaScience

来源组 ID：`source-ccf889fe6089`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-ccf889fe6089.parquet)；目录条目 1（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101](/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101)
- **L2**：1 条规则。
  - `ixn_megascience`：[正本](/nas/nas6/users/wzc/datasets/source-ccf889fe6089/l2/20261105-v1.1/ixn_megascience)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_megascience/p-f9b2aa1b0ed4)。非空表行数：entities=1,253,230、representations=1,904,355、coverage=15。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 46. Reactome

来源组 ID：`source-d5915ab673d7`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-d5915ab673d7.parquet)；目录条目 66（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/source-d5915ab673d7/l1/20261103-native](/nas/nas2/users/wzc/datasets/source-d5915ab673d7/l1/20261103-native)
- **L2**：3 条规则。
  - `ixn_reactome_biopax`：[正本](/nas/nas6/users/wzc/datasets/source-d5915ab673d7/l2/20261105-v1.1/ixn_reactome_biopax)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_reactome_biopax/p-fae61e9cc66a)。非空表行数：entities=7,515,833、representations=2,278,216、xrefs=1,608,272、relations=6,626,768、observations=289,860、issues=616、coverage=53、timeline=303,496。
  - `ixn_reactome_graph`：[正本](/nas/nas6/users/wzc/datasets/source-d5915ab673d7/l2/20261105-v1.1/ixn_reactome_graph)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_reactome_graph/p-a06d44eab7e0)。非空表行数：entities=6,249,116、relations=7,904,629、evidence=15,809,258、coverage=5,508,937、observations=706,797、representations=5,427,550、xrefs=5,318,720、timeline=43,433。
  - `ixn_reactome_sbml`：[正本](/nas/nas6/users/wzc/datasets/source-d5915ab673d7/l2/20261105-v1.1/ixn_reactome_sbml)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_reactome_sbml/p-6859115d2366)。非空表行数：entities=1,139,109、xrefs=9,555,946、relations=2,972,117、observations=1,549,125、coverage=32、timeline=613,643。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 47. STITCH

来源组 ID：`stitch`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/stitch.parquet)；目录条目 129（含别名，非物理单元数）。存储根：
  - [/nas/nas3/users/wzc/datasets/stitch/l1/20261103-links-sharded-slim-v1](/nas/nas3/users/wzc/datasets/stitch/l1/20261103-links-sharded-slim-v1)
  - [/nas/nas5/users/wzc/datasets/stitch/l1/20261101-slim-v1](/nas/nas5/users/wzc/datasets/stitch/l1/20261101-slim-v1)
  - [/nas/nas5/users/wzc/datasets/stitch/l1/20261102-schema-v2-scale-slim-v1](/nas/nas5/users/wzc/datasets/stitch/l1/20261102-schema-v2-scale-slim-v1)
- **L2**：5 条规则。
  - `gap2_stitch_links`：[正本](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/gap2_stitch_links@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_stitch_links/p-ece4b150939c)（来源 manifest 待对齐）。非空表行数：entities=44,203,426、relations=185,180,346、observations=185,180,346、coverage=234,596,725。
  - `ixn_stitch_aliases`：[正本](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_aliases)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_aliases/p-864a4896b9ff)。非空表行数：entities=61,967,986、representations=174,324,326、xrefs=123,935,972、coverage=279。
  - `ixn_stitch_chemicals`：[正本](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_chemicals)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_chemicals/p-f4749a011f97)。非空表行数：entities=116,224,359、representations=232,448,718、xrefs=116,224,359、observations=116,224,359、coverage=209。
  - `ixn_stitch_inchikeys`：[正本](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_inchikeys)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_inchikeys/p-c31fb0e04bd0)。非空表行数：entities=66,671,751、representations=68,373,241、xrefs=203,418,233、coverage=110。
  - `ixn_stitch_links_hc`：[正本](/nas/nas6/users/wzc/datasets/stitch/l2/20261105-v1.1/ixn_stitch_links_hc@r2)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/ixn_stitch_links_hc/p-c2705510e4bd)（来源 manifest 待对齐）。非空表行数：entities=44,203,426、xrefs=44,203,426、relations=185,180,346、observations=185,180,346、coverage=234,596,725。
  - 已定位的依赖输入：[ik_stitch.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/ik_stitch.parquet)、[lm_stitch_hc.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_stitch_hc.parquet)、[pm_stitch.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_stitch.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 48. UniProt Swiss-Prot

来源组 ID：`uniprot-swiss-prot`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/uniprot-swiss-prot.parquet)；目录条目 2（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3](/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3)
- **L2**：1 条规则。
  - `swissprot`：[正本](/nas/nas6/users/wzc/datasets/uniprot-swiss-prot/l2/20261105-v1.1/swissprot)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/swissprot/p-b9c6163fac73)。非空表行数：entities=1,151,496、representations=1,727,244、xrefs=21,912,969、relations=575,748、coverage=34、timeline=1,727,244。
  - 已定位的依赖输入：[uniprot_seq.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/uniprot_seq.parquet)。
- **L3**：[protein](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/swissprot/parts)。均按上述候选或试点边界解释。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 49. UniProt TrEMBL

来源组 ID：`uniprot-trembl`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/uniprot-trembl.parquet)；目录条目 22（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/uniprot-trembl/l1/20261101-v3](/nas/nas2/users/wzc/datasets/uniprot-trembl/l1/20261101-v3)
  - [/nas/nas5/users/wzc/datasets/uniprot-trembl/l1/20261101-v3](/nas/nas5/users/wzc/datasets/uniprot-trembl/l1/20261101-v3)
- **L2**：1 条规则。
  - `prot_trembl_lean`：[正本](/nas/nas6/users/wzc/datasets/uniprot-trembl/l2/20261105-v1.1/prot_trembl_lean)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_trembl_lean/p-678c5985a64a)。非空表行数：entities=150,125,749、representations=298,861,270、xrefs=1,062,514,970、relations=149,430,635、coverage=4,958、timeline=448,291,905。
  - 已定位的依赖输入：[uniprot_seq.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/uniprot_seq.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 50. UniRef50

来源组 ID：`uniref50`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/uniref50.parquet)；目录条目 2（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/uniref50/l1/20261101-v3](/nas/nas5/users/wzc/datasets/uniref50/l1/20261101-v3)
- **L2**：1 条规则。
  - `prot_uniref50`：[正本](/nas/nas6/users/wzc/datasets/uniref50/l2/20261105-v1.1/prot_uniref50)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_uniref50/p-7d556a836942)。非空表行数：entities=82,291,143、representations=38,840,027、relations=77,680,054、observations=38,840,027、coverage=176。
  - 已定位的依赖输入：[uniref50_reps.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/uniref50_reps.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 51. USPTO RXN Interleaved

来源组 ID：`uspto-rxn-interleaved`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/uspto-rxn-interleaved.parquet)；目录条目 4（含别名，非物理单元数）。存储根：
  - [/nas/nas5/users/wzc/datasets/uspto-rxn-interleaved/l1/20261101](/nas/nas5/users/wzc/datasets/uspto-rxn-interleaved/l1/20261101)
- **L2**：1 条规则。
  - `chem_uspto`：[正本](/nas/nas6/users/wzc/datasets/uspto-rxn-interleaved/l2/20261105-v1.1/chem_uspto)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_uspto/p-99be5b67eca2)。非空表行数：entities=13,027,827、representations=13,027,827、xrefs=1,588,709、relations=11,439,118、coverage=8。
  - 已定位的依赖输入：[lm_chem_uspto.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_uspto.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 52. W1 非蛋白来源（聚合组）

来源组 ID：`w1-nonprotein`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/w1-nonprotein.parquet)；目录条目 30,003（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native](/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261101](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261101)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-bioassay-targeted](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-bioassay-targeted)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-chebi-targeted](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-chebi-targeted)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-moleculenet-recovered](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-moleculenet-recovered)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-rhea-owl](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-rhea-owl)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-spectrum-targeted](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261102-spectrum-targeted)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261103-bioassay-packed](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261103-bioassay-packed)
  - [/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261103-night](/nas/nas2/users/wzc/datasets/w1-nonprotein/l1/20261103-night)
- **L2**：15 条规则。
  - `chem_aqsoldb`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_aqsoldb)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_aqsoldb/p-622ee3126e42)。非空表行数：entities=9,982、representations=59,892、observations=29,946、coverage=1。
  - `chem_bioassay`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_bioassay)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_bioassay/p-44ee2596ad8a)（来源 manifest 待对齐）。非空表行数：entities=233,555,582、relations=258,633,793、observations=513,204,545、evidence=528,698,159、issues=2,362,028、coverage_ids=68,468,856、coverage=4,045,211。
  - `chem_chebi`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chebi)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_chebi/p-185c01140967)。非空表行数：entities=223,414、representations=204,585、issues=18,805、coverage=114,316。
  - `chem_chebi_pg`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chebi_pg)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_chebi_pg/p-d1fcc2878f1b)。非空表行数：entities=1,253,454、representations=3,440,101、xrefs=14,868,384、relations=514,981、coverage=128,319、timeline=224,190。
  - `chem_chebi_sdf`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chebi_sdf)；无查询副本（无可投影主张）。非空表行数：issues=14、coverage=14。
  - `chem_chembl`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chembl)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_chembl/p-7fb7e56707da)。非空表行数：entities=6,326,637、relations=15,754,246、observations=39,194,839、evidence=76,637,425、issues=437,050、coverage_ids=2,384,205、coverage=8,906,234、xrefs=1,513,036。
  - `chem_chembl37`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chembl37)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_chembl37/p-58cf03385c0e)。非空表行数：coverage=133,106、entities=62,189,786、representations=27,897,856、xrefs=33,598,019、relations=26,827,670、observations=64,189,893、evidence=159,363,947、issues=730,914、timeline=100,911。
  - `chem_coconut`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_coconut)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_coconut/p-6fc8d83a5276)。非空表行数：entities=2,005,870、representations=4,721,561、xrefs=2,008,573、relations=1,267,076、coverage=7。
  - `chem_gnps`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_gnps)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_gnps/p-e4620c447f95)。非空表行数：entities=4,213,054、representations=19,401,694、relations=2,106,454、observations=4,212,959、issues=357,788、coverage=39。
  - `chem_massbank`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_massbank)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_massbank/p-faa3a76e47c5)。非空表行数：entities=556,024、representations=3,522,286、xrefs=344,480、relations=278,012、observations=504,712、issues=55,266、coverage=4。
  - `chem_moleculenet`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_moleculenet)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_moleculenet/p-5ea63d249196)。非空表行数：entities=763,520、representations=1,443,635、observations=38,919,189、coverage=1,144,301、issues=572,983、xrefs=4,200。
  - `chem_ord`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_ord)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_ord/p-028a4fe8dc06)。非空表行数：entities=17,049,373、representations=37,897,973、xrefs=4,267,550、relations=14,621,082、observations=3,305,968、evidence=623,857、coverage=103、timeline=7,551,282、issues=2,532。
  - `chem_rhea`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_rhea)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_rhea/p-7c197ca3faa0)。非空表行数：entities=213,947、representations=213,947、relations=177,396、issues=1、coverage=1。
  - `chem_rhea_rdf`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_rhea_rdf)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/chem_rhea_rdf/p-0e93e4888816)。非空表行数：entities=1,028,032、representations=550,050、xrefs=751,887、coverage=68、relations=627,576、observations=90,303、issues=196。
  - `chem_w1_aliases`：[正本](/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_w1_aliases)；无查询副本（无可投影主张）。非空表行数：coverage=351。
  - 已定位的依赖输入：[assay_keys_chembl.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/assay_keys_chembl.parquet)、[chembl_assay_target.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_assay_target.parquet)、[chembl_component_seq.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_component_seq.parquet)、[chembl_component_uniprot.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_component_uniprot.parquet)、[chembl_doc_refs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_doc_refs.parquet)、[chembl_doc_year.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_doc_year.parquet)、[chembl_mol_repr.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_mol_repr.parquet)、[chembl_mol_smiles_replay.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_mol_smiles_replay.parquet)、[chembl_mol_target.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_mol_target.parquet)、[chembl_target.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_target.parquet)、[chembl_target_component.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chembl_target_component.parquet)、[lm_chem_aqsoldb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_aqsoldb.parquet)、[lm_chem_bioassay.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_bioassay.parquet)、[lm_chem_chebi_pg.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_chebi_pg.parquet)、[lm_chem_chembl37.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_chembl37.parquet)、[lm_chem_coconut.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_coconut.parquet)、[lm_chem_gnps.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_gnps.parquet)、[lm_chem_massbank.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_massbank.parquet)、[lm_chem_moleculenet.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_moleculenet.parquet)、[lm_chem_ord.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_ord.parquet)、[lm_chem_rhea.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/lm_chem_rhea.parquet)、[pm_chembl.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_chembl.parquet)。
- **L3**：[molecule](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/parts)；[reaction](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/rhea/parts)；[spectrum](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/massbank/parts)；[observation](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/activities/parts)；[observation_continuation](/nas/nas1/shared/wzc-d1-sft-activities-20261029/parts)；[observation_raw](/nas/nas1/shared/wzc-d1-sft-raw-activities-20261029/parts)。均按上述候选或试点边界解释。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 53. wwPDB mmCIF

来源组 ID：`wwpdb-mmcif`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/wwpdb-mmcif.parquet)；目录条目 259,351（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/wwpdb-mmcif/l1/20261101-v3](/nas/nas2/users/wzc/datasets/wwpdb-mmcif/l1/20261101-v3)
  - [/nas/nas3/users/wzc/datasets/wwpdb-mmcif/l1/20261102-targeted-v3](/nas/nas3/users/wzc/datasets/wwpdb-mmcif/l1/20261102-targeted-v3)
  - [/nas/nas5/users/wzc/datasets/wwpdb-mmcif/l1/20261102-schema-v2-scale-v3](/nas/nas5/users/wzc/datasets/wwpdb-mmcif/l1/20261102-schema-v2-scale-v3)
- **L2**：2 条规则。
  - `prot_wwpdb`：[正本](/nas/nas6/users/wzc/datasets/wwpdb-mmcif/l2/20261105-v1.1/prot_wwpdb)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/prot_wwpdb/p-825846440fea)。非空表行数：entities=1,781,899、representations=1,169,335、relations=1,740,016、issues=651,105、coverage_ids=259,318、coverage=82。
  - `wwpdb_meta`：[正本](/nas/nas6/users/wzc/datasets/wwpdb-mmcif/l2/20261105-v1.1/wwpdb_meta)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/wwpdb_meta/p-662faf6d9c52)。非空表行数：entities=2,026,322、representations=605,425、xrefs=507,071、relations=1,766,971、observations=763,313、coverage_ids=259,318、timeline=1,229,676、issues=140、coverage=143。
  - 已定位的依赖输入：[chain_entity.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/chain_entity.parquet)、[pdb_dates.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pdb_dates.parquet)、[pm_wwpdb.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/pm_wwpdb.parquet)、[wwpdb_chain.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/wwpdb_chain.parquet)、[wwpdb_entity.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/wwpdb_entity.parquet)、[wwpdb_entity_uniprot.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/wwpdb_entity_uniprot.parquet)、[wwpdb_entry_obs.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/wwpdb_entry_obs.parquet)、[wwpdb_l1_chains.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/wwpdb_l1_chains.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 54. ZINC20 2D

来源组 ID：`zinc20-2d`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet)；目录条目 8,550（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1](/nas/nas2/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1)
  - [/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261101-slim-v1](/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261101-slim-v1)
  - [/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1](/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1)
  - [/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-slim-v1](/nas/nas5/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-slim-v1)
- **L2**：1 条规则。
  - `gap3_zinc20_2d`：[正本](/nas/nas6/users/wzc/datasets/zinc20-2d/l2/20261105-v1.1/gap3_zinc20_2d)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap3_zinc20_2d/p-4949bce12c91)。非空表行数：entities=1,930,310,026、representations=1,930,309,959、coverage=7,785、issues=67。
  - 已定位的依赖输入：[ik_zinc20_2d.parquet](/nas/nas3/users/wzc/dep-layer/snapshot/20261106-s2/ik_zinc20_2d.parquet)。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

### 55. ZINC20 3D

来源组 ID：`zinc20-3d`。

- **L1**：[记录目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-3d.parquet)；目录条目 52,780（含别名，非物理单元数）。存储根：
  - [/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261101-v3](/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261101-v3)
  - [/nas/nas5/users/wzc/datasets/zinc20-3d/l1/20261101-v3](/nas/nas5/users/wzc/datasets/zinc20-3d/l1/20261101-v3)
- **L2**：1 条规则。
  - `gap2_zinc20_3d`：[正本](/nas/nas6/users/wzc/datasets/zinc20-3d/l2/20261105-v1.1/gap2_zinc20_3d)；[查询副本](/nas/nas3/users/wzc/datasets/_l2_proj/prod/proj/gap2_zinc20_3d/p-a55b7426ad00)。非空表行数：entities=774,777,185、coverage_ids=100,869,893、coverage=47,600,348。
  - 本次未单独定位来源专属的依赖输入；共享索引不能据此宣称缺失或全量覆盖。
- **L3**：本次登记范围未定位独立构造样本/任务清单。上游原本就是 SFT 格式，也只表示 L1 来源内容，不能自动升级 L3。
- **L4**：本次未定位该来源绑定本版快照的正式训练发布。历史独立实验另行追溯，不视为本层已验收。

## 核验方法与文件

读取 55 组基线、53 个记录目录、当前 v3 单元表、82 个 L2 正本 manifest 与全部已登记分片文件的 stat、78 个 CURRENT 查询副本、依赖快照 footer，以及指定 L3/L4 产物。L2 登记分片缺失或大小不符 **0**；未重算这些分片的内容哈希。已冻结 640 次小型 JSON 来源回执读取的 SHA-256，补充复查没有变化。

- [55 行 CSV](/nas/nas8/users/wzc/audits/four-layer-inventory-20261107/inventory.csv)：每组的四层说明、路径、规则和待对齐标记。
- [详细机器台账](/nas/nas8/users/wzc/audits/four-layer-inventory-20261107/inventory.json)：目录、schema、分片 stat、manifest 绑定、回执与限制。
- [共享依赖与实验包补充](/nas/nas8/users/wzc/audits/four-layer-inventory-20261107/supplement.json)。
- [盘点结构与来源检查](/nas/nas8/users/wzc/audits/four-layer-inventory-20261107/validation.json)。

既有状态页有滞后和不同口径，本报告以本次读取的文件为时点证据。对于未登记的全盘缓存、Pro5000 独立存储域和来源 payload，本次不作穷举或完整性承诺。
