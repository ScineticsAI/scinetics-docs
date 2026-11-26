# 蛋白数据档案

本页说明当前蛋白相关数据资产的身份、用途、L1 登记范围、L3/L4 交付入口与使用边界。先从[来源档案](../datasets.md)查 L1，再按训练条目和交付 manifest 使用；本页同时列出已登记和待补录来源，已登记规模引用[机器登记表](../registry/l1.csv)。

## 四层本地路径速查

同事要读取蛋白数据，先按下表打开对应的 manifest 或任务目录，再按其中的分片路径读取。以下是 **2026-11-20 13:40 JST** 的入口观察；它们是不同来源、阶段和版本，不能把行数相加。

| 层 | 要查什么 | 本地入口与当前边界 |
|---|---|---|
| L1 | Swiss-Prot 原生序列与注释 | [来源 manifest](/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d/manifest.json)；BioMatrix 原生指令另见 [L1 来源目录](/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101)，蛋白仅为其中一部分。BioMatrix 蛋白 CPT A–E 的原位入口在下方来源表。 |
| L2 | Swiss-Prot 来源内实体、表示和证据 | [v1.1 manifest](/nas/nas6/users/wzc/datasets/uniprot-swiss-prot/l2/20261105-v1.1/swissprot/manifest.json)与[验证状态](/nas/nas6/users/wzc/datasets/uniprot-swiss-prot/l2/20261105-v1.1/swissprot/verification.json)（PASS）；wwPDB 另有 [L2 目录](/nas/nas6/users/wzc/datasets/wwpdb-mmcif/l2/20261105-v1.1/prot_wwpdb/manifest.json)，其验收边界以自身回执为准。 |
| L3 | 按任务选择蛋白 SFT | [BioMatrix SFT v3 task catalog](/nas/nas3/users/wzc/datasets/biomatrix-l3-task-candidate-v3/biomatrix-sft/catalog.json)列每个任务的独立 manifest；例如 [protein / OPI](/nas/nas3/users/wzc/datasets/biomatrix-l3-task-candidate-v3/biomatrix-sft/tasks/biomatrix-sft-base-0510ebac/protein-ec871480/opi-a8102813/manifest.json)。这是 `CANDIDATE`，不是训练准入。 |
| L3 | 按视图选择蛋白 CPT | [BioMatrix CPT v2 task catalog](/nas/nas3/users/wzc/datasets/biomatrix-l3-task-candidate-v2/biomatrix-cpt/catalog.json)列各视图任务；例如 [protein / E / sequence_only](/nas/nas3/users/wzc/datasets/biomatrix-l3-task-candidate-v2/biomatrix-cpt/tasks/cpt-659eee59/protein-ec871480/view-sequence-only-bundle-group-e-source-bioma-6178349e/manifest.json)。旧[阶段候选 manifest](/nas/nas3/users/wzc/datasets/biomatrix-l3-candidate-v1/biomatrix-cpt/manifest.json)保留。 |
| L4 | 1119 SFT 实际 token 交付 | H 池[九路 r14 冻结快照](/mnt/h100t-30t/users/wzc/datasets/scinetics/l4/sft/l4-1119-sft-v260376-20261119-r14/published-encoding-r14-h-native.json)；蛋白按 `biomatrix_protein_text` 与 `protein` lane 定位。TRAIN 已实读该文本版，当前训练不含 3D 注入。 |
| L4 | 1120 CPT 与蛋白 3D 附属特征 | [CPT r2 token 候选](/nas/nas6/users/wzc/datasets/l4-1120-cpt-biomatrix-v260376-20261119-r2/snapshot.json)及[E/A/B SaProt sidecar](/nas/nas6/users/wzc/datasets/l4-1120-cpt-protein-3d-sidecar-v260376-20261119/snapshot.json)分别登记；r2 `training_ready=false`，sidecar 不表示全部 CPT 文档已绑定特征。 |

[四层机器登记表](../registry/README.md)用于批量检索，但 L2/L3/L4 的 CSV 仍包含历史快照，近期发布应以本表所引固定 manifest 和其回执为准。查其他蛋白来源时使用下方 L1 来源总表。

## 对象与内容

L1 保存来源记录，L3 组织蛋白正文、附着注释和指令。BioMatrix protein_1d 已有文本 SFT L4 批次。蛋白结构规则指令、SaProt 特征和 LLM 改写各有独立的交付边界。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

<a id="l1-来源与版本谱系"></a>
<a id="跨模态来源与现成训练资产"></a>
<a id="l1-原生来源与现成训练资产"></a>
<a id="其他蛋白-l1-原始来源"></a>
## 蛋白 L1 来源总表

全部原始来源统一列在此表。raw 表示保留收到的原生格式，未转换或已转换描述加工状态；登记状态独立记录。上游发布的 CPT/SFT 也作为本框架的来源保存，其加工配方在 L3 说明。

| 来源完整名称 | 原始内容与 L3 用途 | 形态／转换状态 | 登记状态 | 位置与规模依据 |
|---|---|---|---|---|
| UniProt Swiss-Prot | 人工审校序列与功能注释；序列、注释复合视图 | 已转换 | 已登记 | [来源位置](../datasets.md#uniprot-swiss-prot)；505,071,636字节 |
| UniProt TrEMBL | 序列与自动注释；序列、注释复合视图 | 已转换 | 已登记 | [来源位置](../datasets.md#uniprot-trembl)；92,160,921,625字节 |
| UniRef50 | 聚类代表序列；纯序列视图 | 已转换 | 已登记 | [来源位置](../datasets.md#uniref50)；8,593,790,966字节 |
| wwPDB mmCIF | 实验结构与链序列；序列—结构视图 | 已转换 | 已登记 | [来源位置](../datasets.md#wwpdb-mmcif)；43,773,926,799字节；保护项P006 |
| BioLiP 3 | 蛋白配体结合注释；功能与结合任务 | 已转换 | 已登记 | [来源位置](../datasets.md#biolip3)；51,161,917字节 |
| Protein Epistasis | 蛋白突变与测量记录；突变效应任务 | 已转换 | 已登记 | [来源位置](../datasets.md#protein-epistasis)；1,014,256,762字节 |
| Proteina Training Index | 结构训练索引；定位关联结构 | 已转换 | 已登记 | [来源位置](../datasets.md#proteina-training-index)；1,741,704,327字节；保护项P013的一部分 |
| BioMatrix-SFT 原生来源 | 蛋白、分子与交互指令；复用原问题和答案 | raw | 已登记 | [来源位置](../datasets.md#source-2057c99a8d47)；整包4,019,188,704字节，蛋白份额未单列 |
| BioMatrix-SFT public-v1 | protein_1d、protein_3d、interaction_1d/3d；指令样本 | raw | 与上行登记范围的对应待补录 | [本地数据卡](/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/biomatrix-sft-public-v1/README.md)；四个子集分别3,009,742、1,272,911、67,369、18,013条 |
| BioMatrix 蛋白 CPT selected | 实体、视图实例与旧模型编码；复用多视图配方 | raw（上游加工发布物） | 已登记原位 raw（A–E） | [磁盘产物](/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1/selected)；下文列各视图实例数 |
| AlphaFold DB／FoldComp 结构及映射 | AFDB映射、Swiss-Prot CIF、FoldComp结构；结构输入与配对 | raw；Swiss-Prot 已完成8文件转换 pilot，全库未转换 | 三个AFDB原件来源已登记；其他保护项范围仍待补录 | [来源总表](../datasets.md)与[保护清单](../../reference/server/protected-data.md) |
| DeepFRI EC／GO | 酶分类与功能标签；分类和功能任务 | raw；转换状态待补录 | 待补录 | [来源构造记录](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) |
| DeepLoc 1 | 亚细胞定位标签；定位任务 | raw；转换状态待补录 | 待补录 | [来源构造记录](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) |
| DeepSol | 溶解性标签；溶解性任务 | 已有转换单元 | 待补录 | [来源构造记录](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md)；单元名 `deepsol_original` |
| InterPro | 结构域、家族层级与GO映射；功能注释 | raw；转换状态未知 | 见来源索引，转换登记待明确 | [来源位置](../datasets.md#source-1b5a15586ce7) |
| IntAct | 相互作用记录；蛋白交互任务 | raw；转换状态未知 | 见来源索引，转换登记待明确 | [来源位置](../datasets.md#source-1fd0ec1af2eb) |
| PDBbind、PPIRef、CrossDocked2020 | 复合物、界面与对接数据；结构条件交互任务 | 已转换 | 已登记 | [结构与复合物档案](other.md#结构与复合物数据档案)维护各来源位置和规模 |

字节沿用[登记表](../registry/l1.csv)，实例数沿用来源数据卡与回执；不同版本、跨模态整包与派生视图不直接相加。表中待补录的字段不表示来源不属于 L1。原件保护约束保持有效，登记或转换不构成删除许可。

## L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#protein)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

## L3 训练条目

### biomatrix 蛋白多视图构造

L3 将已有来源组织成训练正文、配对与指令样本。蛋白 CPT 采用以下 `biomatrix-A` 至 `biomatrix-E` 多视图作为构造参考；SFT 保留来源已有的问题与答案。这些名称指本地 BioMatrix CPT 加工分组，不是五个原始数据库。旧编码按当前模型转换后进入 L4。

| 完整名称 | 来源与内容 | 每个实体的构造方式 | 已有参考实例数 |
|---|---|---|---:|
| biomatrix-A：序列、结构与注释多视图 | 本地同时具备序列、结构与有效注释的蛋白；上游包含 UniProt、AFDB 等，具体归属由实体元数据给出 | 纯序列、纯结构、序列＋结构、注释复合，共4个实例 | 11,131,356 |
| biomatrix-B：序列与结构多视图 | 本地已有序列—结构配对蛋白；复用配对与结构编码 | 纯序列、纯结构、序列＋结构，共3个实例 | 11,965,572 |
| biomatrix-C：序列与功能注释 | 本地有有效注释的蛋白；复用 UniProt 等已有序列与注释 | 纯序列、序列＋注释，共2个实例 | 5,845,926 |
| biomatrix-D：UniRef 代表序列 | 增量 UniRef 代表序列 | 1个纯序列实例 | 7,412,769 |
| biomatrix-E：PDB 链多视图 | PDB 实验结构中的合格蛋白链 | 纯序列、纯结构、序列＋结构，共3个实例 | 51,126 |

数量引用2026-11-17 UTC读取的[各组 receipt.json](/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1/selected)，是已有参考产物实例数，不是本轮新建 L3 数。各组首分片的实体表、实例表和编码文件已定位。配方见[本地 CPT 加工说明](../../models/milestone/v0/cpt-preprocessing.md#蛋白完整-bundle)。结构可以作为理解任务输入，结构预测输出不在当前构造范围。

下文“蛋白 B 正文包”“C 附加段”是本框架的内容类型，与 `biomatrix-B`、`biomatrix-C` 不同。正文包可以作为多视图构造输入，不能仅改名就称为对应视图已构造。

### 已有蛋白内容与功能注释

这里列出可供 L3 多视图构造复用的内容资产。主体内容保存蛋白序列、描述或结构记录；补充注释保存 GO 功能、结构域、结合等信息，部分尚未关联到具体蛋白。它们不是额外一套 biomatrix 分组；数量单位分别为主体条目或注释段。

| 包/视图 | 已建条目或追加段 | 当前汇总准入 | 边界 |
|---|---:|---:|---|
| 蛋白序列与描述主体条目 | 150,006,383 | 未核（整包） | 替换既有ID；不是新增蛋白并集 |
| wwPDB 实验结构主体条目 | 257,681 | 未核（整包） | 文本正文/坐标，不代表已编码进p3 |
| BioLiP 蛋白配体结合注释条目 | 512,082 | 482,557 | 准入追加撤回后数，余29,525 |
| PDBbind 复合物原文注释 | 157,597 | 157,597 | 追加到既有结构主体条目，不能算新增结构 |
| Gene Ontology 功能注释（七批候选） | 1,313,255 | 1,313,255 | 790条taxon未附着；不是新增基础蛋白 |

关系/测量页与基础蛋白重叠未核；没有全模态可相加的唯一条目总数。


关联来源包与附着视图：

| 包/视图 | 条目或段数 | 训练准入 | 边界 | L1 来源 |
|---|---:|---:|---|---|
| [DeepFRI 酶分类标签（EC，2020-04）](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 15,551 | 12,689 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | L1 raw 来源；转换与登记状态待补录 |
| [DeepFRI 功能标签（GO，2019-06-18）](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 29,902 | 26,497 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | L1 raw 来源；转换与登记状态待补录 |
| [DeepLoc 1 蛋白亚细胞定位](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 11,231 | 10,502 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | L1 raw 来源；转换与登记状态待补录 |
| [DeepSol 蛋白溶解性](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 62,478 | 60,363 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | L1 单元已建，未登记（`deepsol_original`） |
| [酶分类标签范围修正条目](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 2 | 1 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | 未核 |
| [InterPro 结构域与 GO 映射（未关联注释）](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 29,991 | 29,991 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | [`source-1b5a15586ce7`](../datasets.md#source-1b5a15586ce7)（InterPro）；L3 读取路径未核 |
| [InterPro 家族与结构域层级（未关联注释）](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 9,677 | 9,677 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | [`source-1b5a15586ce7`](../datasets.md#source-1b5a15586ce7)（InterPro）；L3 读取路径未核 |
| [IntAct 阴性相互作用记录（未关联注释）](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 930 | 930 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | [`source-1fd0ec1af2eb`](../datasets.md#source-1fd0ec1af2eb)（IntAct）；L3 读取路径未核 |
| [Gene Ontology 功能注释补充条目](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 59 | 59 | 来源标签/注释或追加视图；与基础蛋白并集未核；注释尚未关联不等于新增蛋白 | 未核 |

### 结构理解规则指令

CPU 构造使用 Swiss-Prot 注释与可配对结构。r5 保存原始 AA 文本、基于真实注释的问答及关联坐标 sidecar。r4 和 r5 是不同配方的批次计数，结构处理项与视图均不得合计为独立蛋白库存。

| 批次与状态 | 规模与单位 | 来源时点（UTC） | L4 与训练消费 |
|---|---|---|---|
| r4 历史 31 批 | 142,610 个结构处理项、628,196 条视图 | 2026-11-18 12:31 [原 driver 回执](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/06-structure-understanding-r4/retirement-current-receipt.json) | 旧配方计数，原版 Qwen L4 和训练消费未核 |
| r5 首 8 批 | 115,821 个结构处理项、515,889 条视图 | 2026-11-18 12:31 [原 driver 回执](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/06-structure-understanding-r4/retirement-current-receipt.json) | 原始指令，`NOT_ENCODED`，训练消费未验收 |
| r5 第二波 8 批（lane 9–16） | 8/8 分区到端，共读取 135,288 条来源记录，产出 123,663 个成功结构处理项、558,916 条视图 | 2026-11-18 12:37–12:42，各分区 manifest 的文件时间。[启动回执及逐批路径](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/06-structure-understanding-r4/continuation-r5/wave2-start-receipt.json) · [最后更新的分区 manifest](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/06-structure-understanding-r4/output-r5-shard-11-b000/manifest.json) | 产出 manifest 为 `PARTITION_COMPLETE`、`NOT_ENCODED`，L4 0 token，训练消费未验收 |

第二波启动回执的 3,789 个结构处理项、17,532 条视图是首样，已由同一批次的分区产出计数替代。分区完成仅覆盖各自游标范围，来源总分母为 27 片、575,748 条 Swiss-Prot 记录。

### FoldComp 结构与 SaProt

| 产物 | 规模与单位 | 来源时点（UTC） | L4 与训练消费 |
|---|---|---|---|
| BioMatrix selected A/B 的 FoldComp 结构及 CPU AA+3Di | 两组各取 5,000 个实体行，合计转换 10,000 条结构，生成 10,000 条 AA+3Di；其中 390 条超过 1,022 残基，保留原记录 | 2026-11-17 [结构转换票](../../archive/experiments/maps/T52-protein-raw-source-intake/tickets/03-expand/ticket.md) · 2026-11-18 12:32 [SaProt 回执](../../archive/experiments/maps/T52-protein-raw-source-intake/tickets/04-gpu-encoding/retirement-current-receipt.json) | 结构和 CPU 表示，尚无特征及 LM 消费交付 |
| SaProt GPU 特征与新权重缓存 | 0 条已交付特征（`feature_rows`），0 字节新缓存 | 2026-11-18 12:32 [SaProt 回执](../../archive/experiments/maps/T52-protein-raw-source-intake/tickets/04-gpu-encoding/retirement-current-receipt.json) · 12:35 [后续回执](../../archive/experiments/maps/T52-protein-raw-source-intake/tickets/04-gpu-encoding/retirement-two-followups.json) | 两次 GPU 尝试达到时限。回执记录尚待新的 CPU 缓存资源分配，特征验收和 LM 消费未证实 |

模型输入采用对应 Qwen 官方原版 tokenizer，词表保持原样。3D 由独立 SaProt 编码器产生特征，经投影和残基位置映射接入 LM。历史扩表 ID 资产在消费前须由原 owner 转换为原版 tokenizer 可用的表示。[原版 Qwen 与蛋白 3D 接口](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/11-structural-sft-interface/t55-r5-native-interface.md)

### 保留答案的 LLM 问题改写

改写范围限于问题，保留原答案和坐标关联。

| 阶段 | 规模与单位 | 来源时点（UTC） | L4 与训练消费 |
|---|---|---|---|
| CPU 母集准备 | r5 固定前缀 10,000 条原始指令 | 2026-11-18 12:26 已完成，12:27 [改写执行回执](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/07-llm-answer-preserving-rewrite/progress-latest.json) | 母集供改写读取，尚无 L4 或训练消费 |
| Qwen3.5-9B 问题改写 | 0 条已生成改写，语义验收量未知 | 2026-11-18 12:27 [改写执行回执](../../archive/experiments/maps/T55-biomatrix-sft-raw-construction/tickets/07-llm-answer-preserving-rewrite/progress-latest.json)；12:24 Pro 池快照为 0/32 张空闲 GPU | 回执时 GPU 未启动，无改写 L4 或训练消费 |

## L4 训练交付

### BioMatrix protein_1d 文本 SFT 历史版本

1117 原版 Qwen 交付发布 **3,009,688 行**，输入 **3,755,547,084 tokens**，监督 **1,382,485,557 tokens**；原始母集 3,009,742 行中当时仍有 54 行 pending。2026-11-18 09:31 UTC 的 TRAIN 回执接收了该版九路文本接口；不能用这组数替代上方的 1119 r14。旧版读取入口与合同见[历史 L4 档案](../l4.md#原版-qwen-文本-sft)，下表的 tokenizer 版本也分别保留。

| 发布范围 | 规模与单位 | 来源时点（UTC） | L4 与训练消费 |
|---|---|---|---|
| BioMatrix protein_1d 纯文本，历史 264472 tokenizer 合同 | 15/15 片、3,009,742 条指令、1,436,595,484 输入 token、517,518,739 监督 token | 2026-11-17 16:59 [文本编码交付票](../../archive/experiments/maps/T48-protein-capability-coverage-20261117/tickets/02-l4-protein-1d/ticket.md) | 已发布独立 L4 批次，保留 assistant-only 监督。全量训练消费未证实，范围仅含 protein_1d |

### p3 冻结交付

p3 用于稳定性与基础设施测试；下列数量只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

p3 的 protein 视图含 EOS token 为 2,350,953,500，占该交付 2.348931%；逐来源范围如下。

| p3来源 | 文档行数 | 含EOS tokens |
|---|---:|---:|
| biolip3 | 482557 | 112853428 |
| uniprot-swiss-prot | 4524 | 1444243 |
| uniprot-trembl | 6495277 | 2236655829 |

<a id="与目标的差距"></a>
<a id="未核项"></a>
## 限制与验收边界

抗体复合物、生成和亲和力任务的供给缺口与下载建议见[抗体 benchmark 补料调查](antibody.md#抗体-benchmark-数据缺口与补料建议)。

- p3 仅提供列明的序列/注释文本，蛋白 3D 坐标与 p4 完整交付未闭合。
- 蛋白 3D 训练表示依赖编码器适配；候选坐标验证不能代替表示适配、条目准入或模型质量验收。
- 残基接触、暴露、二级结构、结合与界面任务的最终训练条目/token 数未核；来源下载与接口可执行不构成训练 READY。
- 关系/测量视图与基础蛋白的重叠、全模态唯一条目数、完整 SFT 能力覆盖与训练效果未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#protein)。资产数据合同、模型绑定、实际训练和能力收益分别验收。
