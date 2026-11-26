# 核酸数据档案

DNA/RNA 来源、基因与转录本注释、启动子及剪接视图，服务调控、剪接、结合与翻译调控理解。

## 对象与内容

来源序列、物理分片、条目身份与正文哈希分别计量；p3 的 DNA 坐标注释不等于 DNA 序列交付。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

## L1 来源记录

| 来源 | L1 记录数（沿用原单位） | 上线登记 |
|---|---|---|
| GenomicBenchmarks 人类非 TATA 启动子（genomicbenchmarks_human_nontata_promoters_v0） | 36,131；已转换 | 是 |
| Nucleotide Transformer 修订版剪接位点（nt_revised_splice） | 90,000（3 个任务各 30,000）；已转换 | 否；不表示来源不存在 |
| Ensembl 人类 GRCh38 release97 序列分片（ensembl_grch38_release97_sharded） | 54,640物理片段（593来源序列）；已转换 | 否；不表示来源不存在 |
| rna-ensembles | 37,887,040；内容模态未核 | 是 |
| nas4-supplemental | 54,197,589,542；FASTQ、稀疏 MTX、h5ad 混合，DNA/RNA 拆分未核 | 是（FASTQ 与 MTX 部分）；h5ad 原生保留 |

### RNA 来源与分母边界

RNAcentral/SILVA 的 T9-17 RNA 来源快照报告 `46,816,118` 条来源记录（`46,210,324 + 510,508 + 95,286`）；其中 RNA body 为 `38,755,121` 条，序列完整 `38,658,572` 条，另有 `96,549` 条仅保留前 `16,384 nt`、`2,173` 条 exact-hit held-out。该数字是来源记录口径，不等于已准入的独立 RNA 序列数；来源快照时点为 `2026-11-16T12:27:35Z`，L1 登记名仍待核，详见[RNA 首轮口径记录](../../scratch/desk/rna-benchmark-data.md#判定口径)与[T9-17 合并回执](../../archive/experiments/maps/T9-item-card/tickets/17-gene-rna-real-merging/ticket.md)。

`nas4-supplemental` 的 `54,197,589,542` 条是 DNA/RNA/其他混合 L1 记录，RNA 子集未核，不计为独立 RNA 分母；`rna-ensembles` 的 `37,887,040` 条内容模态未核，也不计入确认 RNA 分母。

DNA 原始来源还包括 Carbon Pretraining Corpus：dzh 2026-11-17 提交材料报告已下载固定 revision `8541ba4ace7e02ce6a034b0deadf8256d18e4425` 的14个原生 Parquet（真核六组13个、原核1个，不含 mRNA 两配置）。这些原生文件属于 L1；原生格式保留、统一底座转换与正式登记分别记录，当前材料未提供正式上线登记回执，不能写成数据不存在。原生记录总数未提供；由其导出的1,812,502片段／100亿碱基是有界 CPT 候选，不能充作 L1 记录分母。直接来源、上游 GENERator 与 OpenGenome2、原生字段及未闭合的物种/组装/坐标信息见[来源与用途组织说明](../../assignment/tasks/B-20261117-06/data-organization.md)；提交材料见[报告存档](../../assignment/tasks/B-20261117-06/report-archive.md)。

各来源 L1 单元的 `verification.json` 均为 PASS，但均无原件 SHA 与随机回读次数；抽样验证见[存储底座](../../archive/maps/T2-l1-all-v3/L1-storage-base.md)。基因/RNA B 的来源为 RNAcentral、SILVA、Ensembl 116 与 Rfam，这些来源的 L1 登记名未核。人类 DNA/RNA 的大体量原件（如 change-seq、expression-atlas）存于 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw`，没有同名 L1 单元；是否并入其他来源未核。

## L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；分项数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#nucleic-acid)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。COVERED 状态不证明全量完成。

## L3 训练条目

dzh的[DNA第一阶段四批视图](#dna-第一阶段-l3-资产stage1-20261116-v1)含启动子/剪接位点复用、GUE基因组理解、FineDNA分类指令和ChatNT原生问答。2026-11-16后续生产回执已完成2,061,943条 SFT 接收及规则侧表，并完成对应 L4 编码；生产内容库接入、冻结发布与训练消费分别验收。CPT导出2,086,432出现项仍单列用途，不与 SFT 或下表相加为新增独立序列；各批来源与构造方式见资产档案。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 基因/RNA B（合并后） | 38,845,693 | 未核 | 替换旧包；8058824合并成员无独立正文 |
| 人类非 TATA 启动子序列正文 | 27,097 | 27,097 | 沿用既有条目身份，与 L4 p3 的27,097行坐标注释是两种视图，不能相加；本组HOLD 0 |
| NT修订版剪接受体位点序列 | 30,000 | 30,000 | 来源行身份计数，不表示序列唯一数；本组HOLD 0 |
| Ensembl GRCh38 release97 原生DNA分片正文 | 54,640 | 54,640 | 既有L3范围保留51,105全N及3,535含非N分片；后续CPT编码仅选择含非N者，不改原L3准入。593来源序列不是593个基因组；benchmark窗口隔离未证明，启动子定位附件不算新正文。分项依据见[分片交付记录](../../archive/experiments/maps/T9-item-card/tickets/45-ensembl-reference-fragments/report.md) |

### RNA benchmark 训练条目与 L4 状态

下表只登记 RNA 自有 T45/T51 回执；`CANDIDATE` 是规则 SFT/L3 候选，不等于当前训练 READY。阶段按直接分类/回归、结构预测分别记录，不能从这些端点推断 reasoning 或生成能力。

| 任务与阶段 | 来源/构造 | L3 候选记录 | 已有 L4 证据 | 当前边界 |
|---|---|---:|---|---|
| R02 MRL；直接回归 | 原生 train 标签；规则模板 | 76,319 | T45 已发布 8 个 batch 合计 76,318 条、7,743,386 input tokens、2,904,548 supervised tokens；[批次回执](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/14-rna-streaming-l4-r02-b007/ticket.md) | 来源 L3 与已发布 L4 相差 1 条；既有回执已记录游标差异，本页不作新增对账 |
| R01 SSP；结构预测 | 原生 dot-bracket 标签；规则模板 | 81,854 | 当前档案未列独立 L4 完成回执 | 保留结构阶段，不归 reasoning |
| R03 VDP；直接回归 | 原生五通道数值目标；规则模板 | 1,920 | 当前档案未列独立 L4 完成回执 | 不把通道展开视图当独立 RNA 分母 |
| SSI、SPL、APA、ncRNA、Modif、PRS、CRI-On；直接分类/回归 | 官方 BEACON/RNABenchmark train-only 原生字段；规则模板 | 689,151 | T51 的 DATA 回执（`2026-11-17T13:18Z`）报告 ncRNA `5,670` 条已发布 L4：`675,099` input tokens、`97,560` supervised tokens；[T51 编码票](../../archive/experiments/maps/T51-sft-eval-l4-delivery-20261117/tickets/01-sft-encoding/ticket.md) | 其余 6 个端点的 `671,352` 条已进入队列，不能写成已完成 |
| CRI-Off；直接回归 | 官方 train-only `sgrna,target,label`；规则模板 | 14,223 | [T45-15 L3/L4 回执](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/15-cri-off-rule-sft-l3-l4/ticket.md)：14,223 条、1,267,691 tokens、569,181 supervised tokens，一对一映射 | 保留原生标签；不使用 test 替代 train |

上述 RNA benchmark L3 候选合计 `863,467` 条，分别来自 R02、R01、R03、7 个官方 train-only 端点和 CRI-Off；不能与 `nas4-supplemental` 的混合 p3 视图相加。


关联来源包与附着视图：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [NT修订版全剪接位点正文](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 30,000 | 30,000 | 来源行身份与序列/正文唯一性不同，不与旧剪接视图相加 |
| [NT修订版剪接供体位点正文](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 30,000 | 30,000 | 来源行身份与序列/正文唯一性不同，不与旧剪接视图相加 |

## L4 训练交付

p3 用于稳定性与基础设施测试；下列数量只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| dna_coordinate_annotation | genomicbenchmarks_human_nontata_promoters_v0 | 27097 | 2593097 |
| rna | nas4-supplemental | 6499801 | 2649278305 |

上表的 `rna / nas4-supplemental` 是既有 p3 混合库存视图，不是 T45/T51 RNA benchmark SFT 交付，也不能单独推出 RNA 分母；RNA benchmark 的当前 L4 以本页“RNA benchmark 训练条目与 L4 状态”及其批次回执为准。

DNA 后续交付另有以下两个已完成编码版本，数量依据2026-11-16保存的生产 manifest 与运行回执，不能与 p3 或彼此合成独立库存：

| DNA交付 | 实际内容与规模 | 编码器与消费边界 |
|---|---|---|
| [Ensembl97序列CPT](../../archive/experiments/maps/T37-dna-9b-training-delivery/tickets/01-build-delivery/ticket.md#answer) | 3,535篇含非N完整正文，1,757,402,674 tokens（含逐文EOS）；930分片 | Qwen3.5既有248070词表，EOS248044；u32 tokens/u64文档offset，不截断。ID可被264472词表模型使用，不等于重新扩词表编码；TRAIN已确认接收，实时训练状态归TRAIN |
| [四批DNA分类SFT](#l4编码与消费) | 2,061,943条；592,208,919 input tokens，35,797,608最终assistant监督tokens | 当前9B的264472 tokenizer、qwen3_5_nothink模板；u32输入/i32 labels/u64 offsets，最终assistant及im_end248046＋换行受监督。编码完成；loader接入与训练step另验 |

<a id="与目标的差距"></a>
<a id="未核项"></a>
## 限制与验收边界

调控元件、剪接、结合与翻译调控；p3 的 DNA 坐标注释不是 DNA 序列，DNA 序列的后续CPT/SFT交付见上节，不能用p3范围代替全部DNA状态。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

- 各来源之间的实体重叠、全模态独立总数未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。

### RNA

- RNA benchmark 当前各任务的 L3/L4 分母不同；上述 `863,467` 是候选条目合计，不是去重后的全 RNA 数，也不是能力覆盖率。
- T45/T51 交付仍按候选与消费边界登记；R01、R03 及其余官方端点的独立 L4 完成证据尚未在本页闭合。`nas4-supplemental` 与 `rna-ensembles` 继续排除在确认 RNA 分母之外。

逐次观察、集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#nucleic-acid)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## DNA 第一阶段 L3 资产：stage1-20261116-v1

本版本登记 dzh 构造的四批 DNA 理解与分类训练视图，分别保留 CPT 正文和 SFT messages 的用途。**包级元信息与审查材料已归档，后续四批SFT实际接收与L4编码已完成；生产内容库接入、冻结发布和训练消费仍分别验收。** 从下方接收manifest读取实际SFT，从L4 manifest读取编码产物；不把多视图算成独立来源新增。

### 资产与范围

| 批次 | 上游与范围 | SFT 导出行 | CPT 导出行/出现项 | 使用边界 |
|---|---|---:|---:|---|
| promoter-nt | GenomicBenchmarks non-TATA promoter train，以及 NT revised acceptors/all/donors train | 117,097 | 117,097 | 复用已有条目与标签；promoter27,097、NT各30,000；坐标/序列视图不算新增来源 |
| gue | GUE_v2 的28个原生训练端点 | 737,502 | 737,502 | 原生数值标签保留；端点间可能重叠，不当独立序列并集 |
| finedna | HuggingFaceBio/FineDNA，sft_sequence_classification train | 16,396 | 40,885 | SFT保留来源原解释但未独立科学核验；CPT含问题/选项中的DNA出现项，不全是已确认天然基因组片段，不赋单序列类别 |
| chatnt | InstaDeepAI/ChatNT_training_data，25个DNA分类train任务 | 1,190,948 | 1,190,948 | 原答案与标签数组保留，可能与NT/GUE重叠；保留CC-BY-NC-ND-4.0许可及内部非商业用途 |
| 导出合计 | 不同来源与训练视图可重叠 | 2,061,943 | 2,086,432 | 不是独立序列总数，CPT/SFT不能相加为新增来源 |

原始来源属于L1，raw、原生表与已转换来源均保留各自状态，不以是否上线登记判断来源存在。四批训练视图属于L3，不强制补L2；L4是下游独立编码版本。已有L1/L3直接引用，接收保留原ID与文件版本，不重复创建既有来源身份。

### 登记与归档位置

包级登记观察时间：2026-11-16 13:19 UTC；早期登记中的接收状态是当时快照，后续实际接收与编码见下节。项目数据盘登记根：

```text
/nas/nas3/users/wzc/datasets/training-items-v1/dzh-dna-stage1-20261116-v1/
  registration.json
  evidence/dzh-stage1-review.zip
```

[包级登记文件](/nas/nas3/users/wzc/datasets/training-items-v1/dzh-dna-stage1-20261116-v1/registration.json)为四批分别记录 asset_id、来源批次绝对路径、原 manifest SHA、每视图行数、字节数与预期文件 SHA、接收及入库状态。登记文件 SHA 为 `a1deef8fc7d68fda5dbd8ace8772b2afe2bfb6fe0f6ff966aa900cd3b02740e9`。

[审查材料包](/nas/nas3/users/wzc/datasets/training-items-v1/dzh-dna-stage1-20261116-v1/evidence/dzh-stage1-review.zip) SHA 为 `4b73b4e507d0cd4c75a2d1cc9f8cb152e849cd1bf8ffa7a3463d203fcd8f8f3a`；它包含代码、报告、manifest与少量样例，**不是完整训练数据备份**。原提交根仍为 `/nas/nas8/users/dzh/work/stage1-delivery/`，当时完整数据受个人目录权限限制，早期登记根不含完整JSONL；后续已通过授权主机读取并接收四批SFT到项目新目录，不再依赖直接进入该私有目录消费SFT。原目录与早期登记未改，CPT完整接收状态另列。

### 来源与版本

| 来源 | 固定版本/身份 |
|---|---|
| promoter/NT | `dna-full-20261116T083139Z`；promoter来源commit `605d8539830e16c85abe7826990958303ffc5e1c`，参考Ensembl GRCh38 release97；NT revision `851f9946252e90c665cdb3cc3eedb78f1f26197c` |
| GUE | `gue-train-20261116T093728Z`；项目commit `f25bed9ee20db966dff39e5c1571249d04e36404`，原压缩包SHA由来源manifest固定 |
| FineDNA | `finedna-classification-20261116-v1`；revision `e918c3649ffc614684d10e46e1eb5ba41170e7f9` |
| ChatNT | `chatnt-dna-classification-20261116-v1`；revision `0b44d80063c454fced739eadda26555a735c1d9d` |

数量和来源状态来自 dzh 固定的[提交manifest](../../scratch/desk/dzh-stage1-review-package/manifest.json)与逐批回执；来源数字不代表接收方已经全量扫描。独立[审查记录](../../scratch/desk/dzh-stage1-review.md)核对了包内哈希、分组数量、代码和160条导出样例；这次早期审查不覆盖完整原件与JSONL；后续SFT接收与编码状态依据下列生产回执。旧promoter/NT构建及准入不因本次视图登记再算一份库存。

### SFT实际接收与构造方式

后续接收于2026-11-16完成，保存的[生产manifest](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/runs/received-manifest.json)和[接收运行回执](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/runs/receive-status.json)记录四批共2,061,943条，COMPLETE/exit0。实际消费入口：

```text
/nas/nas6/users/wzc/datasets/sft-dna-four-batches-t45-03-20261116-r1/manifest.json
```

每批提供原始`sft.jsonl`与独立`rules.jsonl`侧表，保留原messages、logical_id、标签与来源引用，不重新构造答案：

| 来源与任务 | 构造方式 | 目标来源 |
|---|---|---|
| GenomicBenchmarks启动子／NT剪接分类 | rule_template；将原生序列和类别包装成指令 | native_source_label，原标签 |
| GUE基因组理解28个训练端点 | rule_template；保留原生数字类别 | native_source_label，不补推断生物语义 |
| FineDNA序列分类 | native_sft，保留原messages与解释 | native_source_answer，不新增科学核验结论 |
| ChatNT的25个DNA分类训练任务 | native_sft，保留原答案及标签数组 | native_source_answer，许可约束随来源保留 |

侧表记录recipe/version、construction_method、target_origin及rewrite_status=not_requested。58个来源任务端点不是官方benchmark任务总数；七类当前分类目标的输入/输出与缺项见[逐目标交付表](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/benchmark-delivery.csv)。CPT的2,086,432出现项仍是另一用途导出声明，此SFT接收回执不证明CPT全量已迁移或编码。

### L4编码与消费

2026-11-16完成的[最终manifest](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/l4/runs/final-manifest.json)记录2,061,943条、592,208,919 input tokens、35,797,608最终assistant监督tokens，4,033个不可变批次。[四个executor运行回执](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/l4/runs/final-status-summary.json)均为COMPLETE/exit0；细节见[编码记录](../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/l4/runs/l4-run-card.md)。消费入口：

```text
/nas/nas6/users/wzc/datasets/l4-dna-sft-t45-03-20261116-r1/manifest.json
```

编码器为TRAIN提供的当前9B tokenizer，词表264472，路径`/nas/nas8/users/wzc/models/scinetics-9b-vocab264472-tokenizer-20261116`，模板`qwen3_5_nothink`。每个原L3行映射一个L4记录：`input_ids.u32`、`labels.i32`、`offsets.u64`及保留logical_id和来源定位的`index.jsonl`。最终assistant及模板结束符`<|im_end|>`248046＋换行受监督，prompt/history为-100；不额外添加CPT EOS248044，不截断、不在数据侧packing。

以上是实际模型编码，区别于来源发布的原生标签、上游离散码和旧p3坐标注释。TRAIN的SFT loader适配、超长装载、实际训练step及能力效果属于消费侧后续状态，编码完成不等于已训练。

### 接收与发布边界

- 早期包级登记仍保留其原时点状态；后续SFT接收和编码由独立manifest承载，不用旧`data_received=false`代表当前全部产物。
- 四批SFT已接收；生产内容库与选择表的接入、冻结发布未见完成回执，不能自动标成全库READY。沿用原logical_id和来源引用，CPT/SFT按用途选择，追溯字段默认不拼入模型输入。
- 本页覆盖四批分类数据；新Carbon Pretraining Corpus的原生Parquet与100亿碱基候选是另一来源/版本，见[核酸档案](nucleic-acid.md#l1-来源记录)，不与这里合计。问答、多轮、计算、变异机制及续写不能仅凭分类条数视为完成。
- 本页依据已有manifest、报告和运行回执更新文字，没有迁移或覆盖旧L1/L2/冻结L3，也不改变运行任务。历史提交报告见[存档入口](../../assignment/tasks/B-20261117-06/report-archive.md)。
