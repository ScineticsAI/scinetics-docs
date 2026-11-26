---
id: B-20261116-01
title: DNA L1–L3 数据构造：第一阶段理解分类，第二阶段推理
assignee: dzh
reviewer: wzc
requester: wzc
status: assigned
source: scratch/desk/20261116-carbonx-coverage.md
created: 2026-11-16
due: 待定
access: 内部非商业研究；现有来源只读；新增产物写个人版本目录，正式登记由所属 desk 验收
---

# DNA L1–L3 数据构造：第一阶段理解分类，第二阶段推理

## 目标

- **场景**：dzh 参考 Carbon-X 和现有 DNA benchmark 分两阶段构造 L1–L3 训练数据。第一阶段只做简单序列理解与分类，第二阶段再做变异效应与机制 reasoning。L1 是可定位的来源记录，L2 仅在科学语义确需解释时使用，L3 是实际训练条目；已有资产直接复用。
- **指标**：第一阶段先交 promoter train 27,097 行和 NT acceptors/all/donors 各 30,000 行，再按可用来源扩展 GUE 简单分类与 GenomeQA 特征识别；逐来源说明复用、新建、排除和失败数，对账差额为 0，来源和原标签保真。第二阶段按独立的来源范围报告变异推理/解释问答量，不预设未核的样本配额；测试集不直接用于训练。
- **完成标志**：第一阶段单独交付并验收：wzc 能读取理解/分类数据、回查来源、复跑构建，数量与缺口清楚；不以第二阶段的来源、解释或验证器缺口阻塞。第二阶段另交 reasoning 数据批次和结果说明，单独记录验收。
- 为什么做：先补可直接训练的 DNA 理解和分类数据，再扩展推理；不让推理数据准备、全库盘点、全局 L2 或生产登记阻塞第一阶段。

## 背景与依据

### 已知结论

| 结论 | 数字与适用范围 | 出处（文件名） |
|---|---|---|
| 已有任务数据可立即作为起点 | promoter L3 27,097 条；NT acceptors/all/donors 各 30,000 条，既有包均记准入；这是来源行/视图数量，不是全库去重序列数 | T9 L3-asset-summary.md；下表 |
| 本地 DNA 能力范围 | D-PROMOTER、D-SPLICE、GUE-PD/CPD/SS/TF_H/TF_M/EMP/CV 共 9 行；GUE 28 源端点、81,156 prepared 请求是评测输入，不是训练数据 | core-benchmark-v1.md；scientific/inputs.csv |
| Carbon-X 用于补来源与训练形式 | 既有调查列 OpenGenome2、RefSeq、FineWeb-Edu、DCLM、FinePDFs-Edu、PubMed、bioRxiv、Biostars；约 10B embedding 与 302B 全参训练 token 是作者报告曝光，非本任务配额 | 20261116-carbonx-coverage.md |
| Carbon-X 的参考端点 | BioReason Coding 1,018 variants、Non-SNV 873 variants、GenomeQA 2,600 questions、NextBase 600 sequences、FrontierVEP 500 benign+500 pathogenic；本地对应版本与训练来源未核 | T14 benchmarks.csv |
| L1 新收录标准 | 记录数与冻结来源分母相等，整文件 SHA 与 manifest 一致即可供 L2/L3 读取；catalog、专用 reader、随机回读均非前置。随机回读用于删除原件前，本任务不删原件 | data_lake/01-source-records/l1.md |
| L3 新组织与分母 | 内容库、选择表、发布三个对象；条目/名片是内部组成或视图，覆盖核对随发布，分母取对应 L1 单元 manifest 记录数，不等全局 catalog | training-item.md；content-store.md |
| 数据规则已简化 | 原生 train 可用；不直接使用 benchmark 测试题、答案、rubric 及其改写；不新增同源/近重复/家族隔离或逐行泄漏账 | docs/decisions.md 2026-11-14 |

Carbon-X 的精确输入版本、SFT/GRPO 样本与验证器未核，不等待这些资料才做已有数据。缺来源时写具体缺口，不猜标签、补造证据或声称精确复现 Carbon-X。

### 两阶段范围

当前推进第一阶段；第一阶段完成后再推进第二阶段。同一任务书分别记录两阶段数据与验收，不另设流程或追踪系统。

| 阶段 | 目标 benchmark / 能力 | 要构造的训练数据 | 阶段边界 |
|---|---|---|---|
| 第一阶段：简单理解与分类 | D-PROMOTER；D-SPLICE（现有 acceptors/all/donors train 可复用）；GUE-PD/CPD/SS/TF_H/TF_M/EMP/CV | 序列＋简短指令→原生类别；已有正文/纯序列 CPT 按需复用 | 首批 promoter/NT，随后可用的 GUE 对应独立 train；不要求解释、CoT、奖励验证器或模型生成 |
| 第一阶段：特征问答扩展 | GenomeQA 对应的启动子/增强子、剪接、物种、组蛋白标记、TF 结合、motif 特征识别 | 独立 train 来源的序列＋问题→类别/选项；按能取得的来源构造 | 仅简单特征识别；不能把 GenomeQA test 改写作训练。缺来源写缺口，不阻塞已有分类数据交付 |
| 第二阶段：reasoning | BioReason Coding、BioReason Non-SNV、FrontierVEP 对应的变异效应判断与解释 | 参考/变异序列＋必要注释或上下文＋问题→答案；有依据的解释一并保留 | 虽然最终答案可为二分类，按变异解释能力归第二阶段；不强制每条生成长 CoT |
| 第二阶段：按需扩展 | 通路/机制多步推理；复杂的序列证据问答 | 有来源的关系/机制证据、问题和答案/解释 | 具体 benchmark 与来源先选定，不把 BioReason 的 KEGG 推理任务误记为 Carbon-X 五项之一；不新增首阶段义务 |

NextBase 是序列续写，不是 reasoning，也不属于第一阶段分类必交范围；仅保留为后续可选生成方向。GenomeQA 按实际题型处理：简单特征识别放第一阶段，需要机制推断的问答放第二阶段。不要仅凭任务名字或输出为分类，就判定是否需要 reasoning。

第一阶段无需补造理由；第二阶段可先保留原生答案与现成解释。若后续合成解释，标明 teacher/版本与合成属性，答案正确不能当作解释正确；本任务不因此启动模型训练或 GRPO。

### 现有 DNA 数据盘点与开工状态


起点为 2026-11-16 的 T33 文件盘点与 07:08 UTC Carbon-X 对照；L3 数量沿用 T9 各包回执，不是此刻重新扫描生产数据的结果。原件、L1、L3 各自有不同分母；先核 manifest、复用现成数据，再处理字段映射与缺口，不把本任务当作从零重建。

以下路径的 `D` 表示 `/nas/nas6/users/wzc/datasets`，`I` 表示 `D/training-items-v1`。这些缩写用于表格，实际读取时替换为完整绝对路径。

| 已有来源 / 版本 | 原件与已建 L1 | L1 状态 / 分母 | 已建 L3 / 准入与入口 | dzh 从哪里接着做 |
|---|---|---|---|---|
| Human non-TATA promoter v0 | 原件 `D/_incoming-t14/genomicbenchmarks_human_nontata_promoters_v0`，目录 465,984 B；L1 `D/genomicbenchmarks_human_nontata_promoters_v0/l1/20261112-t14` | 36,131 来源窗口（train 27,097、test 9,034），4 单元 PASS；后续底座表 live=Y | 序列正文 27,097 / 27,097；`I/t9-43-new-source-items-20261113-r1/PASS.json`，DNA 分支 `intake/` | 直接复用原生 train 序列视图与 logical ID，验证来源/标签/参考绑定，补 CPT/SFT 所需配方及清单；旧坐标视图不重复计量 |
| NT revised acceptors | 原件 `D/_incoming-t14/nt_revised_splice/splice_sites_acceptors/train.parquet`；L1 与另两任务共用 `D/nt_revised_splice/l1/20261113-t14-10` | 本组 train 30,000；三组 L1 总数 90,000，3 单元 PASS、live=N | 30,000 / 30,000；同上 T43 DNA 分支；T44 有 L1 定位 overlay，不复制旧正文 | 复用既有条目；保留 0/1 原标签（14,969 / 15,031 行），核科学语义。29,862 原生名称、29,858 不同序列/正文 hash，不称 30,000 独立序列 |
| NT revised all / donors | 同一原件根下 `splice_sites_all/train.parquet`、`splice_sites_donors/train.parquet`；L1 路径同上；三组原件目录共 29,800,171 B | 各 train 30,000；底座已验，未 live 不能写成未转换 | 两组各 30,000 / 30,000；`I/t9-44-verified-eight-source-items-20261113-r1/PASS.json` 绑定各分支 | 沿 PASS 与分支 manifest 找实际条目/选择表，复用并核标签/配方；三组间重复未证明消除，不相加为独立序列数 |
| Ensembl GRCh38 release97 DNA | 原压缩 FASTA 路径见输入表，1,084,698,847 B（沿用底座回执）；L1 `D/ensembl_grch38_release97_sharded/l1/20261113-t14-10` | 593 来源序列、54,640 物理片段，593 单元 PASS、live=N | 54,640 / 54,640；`I/t9-45-ensembl-fragments-20261113-r1/PASS.json`，分支选择表 `intake/selection.parquet` | promoter 提取优先用正确参考；已有片段可作 CPT 候选，但须说明 51,105 全 N、3,910 不同正文 hash 与重复现象；不当多物种基因组，不无说明改旧准入 |

四组 L3 入口先读 `PASS.json` 的分支 manifest，再按条目身份和正文 hash 关联选择表，并筛已记录的 `training_admitted=true`。上表准入是既有包的记录，不代表新 SFT messages 或新证据已经构造。原始序列直连条目部分 `l1_record_id/l1_unit_id` 为空、`l1_replay_complete=false`；已有 L1 与现有条目的绑定仍须逐包核实，不能由两边都存在推定已闭合。出处：T33 盘点 §1–4、T43 report-intake.md、T44 report-intake.md、T45 report.md、T9 L3-asset-summary.md。

**当前收录口径。** 上表 live=Y/N、旧 PASS 与抽样数量保留其盘点时点；`live=N` 只表示未登记，不是禁止读取。已有或新增 L1 单元只核两项收录条件：记录数等于冻结来源分母，整文件 SHA 与 manifest 一致；不得由旧 PASS 或路径存在直接推定两项已满足。catalog/专用 reader/随机回读缺失不阻止满足条件的单元进入 L3。需要时直接按单元 index/分片读取，既有原生 Parquet 也可复用。

**L2 起点与质量边界。** 当前 DNA L2 的来源内证据数、跨源映射和覆盖率未核；不能记作零，也不能用旧 COVERED 代替当前验收。L1 的 verification.json 原件 SHA 字段缺失、point_reads 为 0 不等于没有来源核验：promoter/NT/Ensembl 的 source-provenance.json 另有源文件 SHA，底座表另列完整扫描与抽样结果。按需查 provenance 与原 manifest 解释现有证据，不追加随机回读或逐条底座验收作为 L1 收录条件，也不为了填齐 L2 补造关系。

**已有原件、登记/条目仍有缺口的 DNA 来源。** 下列均在 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/` 下，大小为 T33 于 2026-11-16 记录的目录 `du -sb`，不是内容完整性验收或来源记录数。本次不重新下载；先核原件清单、用途与是否已按别名登记，再判断哪些能支持当前 benchmark。

| 相对原件目录 | 已记录字节 | 已知状态与起步动作 |
|---|---:|---|
| `human-dna/change-seq-prjna625995` | 742,889,212,380 | L1 表无同名行，别名覆盖未核；记录单位、监督和可支持任务未核，先看 manifest，不全量扫描 |
| `human-dna/deepstarr-ena-human-hct116` | 6,651,017,080 | L1 同名登记、实验标签与版本未核，先核来源及是否与所需调控能力相关 |
| `human-dna/ensembl-116-homo-sapiens-grch38-dna` | 1,023,150,002 | L1 登记名未核；release116 与 promoter 要求的 release97 分开，不互换 |
| `human-dna/encode-screen-registry-v4-grch38` | 129,088,063 | 既有 T9-17 记录 `no_anchor`；先补可回源序列/坐标锚点的方案，不能称已建 L3 |
| `human-dna/epdnew-human-rel-006` | 18,363,079 | 既有 T9-17 记 `not_built`；核标签和 split 后评估启动子配方 |
| `human-dna/fantom5-2019-12-20-human-hg19` | 924,249,360 | 既有 T9-17 记 `no_anchor`；hg19 不能直接连接 GRCh38，不自行猜坐标映射 |
| `deepstarr-zenodo-5502060` | 2,565,816 | 训练来源、与另一 DeepSTARR 目录的关系及 L1 登记未核；避免重复登记 |
| `jaspar-2026-core` | 4,096 | T33 检查为空目录，不是已有 JASPAR 数据交付；若 TF 配方需要此来源，记缺口并走下载审批 |

以上目录可能与 raw 顶层或其他副本重叠，不能求和为独立 DNA 库存，也不能凭目录名确认物种、科学标注或完整性。

**相关混合库存不纳入 DNA 基线。** `D/nas4-supplemental/l1/20261103-night-v3` 有 54,197,589,542 混合记录，FASTQ/MTX 已登记、h5ad 原生保留，DNA/RNA 拆分未核；`D/l1-v3/f3/rna-ensembles` 有 37,887,040 记录，模态未核；基因/RNA B 合并包 38,845,693 条目、准入未核。这些数量不能计入本任务 DNA 已有量或目标量，本任务不展开 RNA。

**交付状态参照。** 既有 L4 p3 的 DNA 行是 promoter 坐标注释 27,097 行、2,593,097 含 EOS token，不是上述序列正文视图；p3 未列 NT/Ensembl97 行。这里只提醒“L3 已建”不等于“已编码/已训练”，本任务不负责补 L4。

开工直接使用上表已有路径和数量，在每批结果说明中记录实际复用/新增及未核项。没有变化的已有资产不重建；只补本批任务需要的定位、标签语义、配方或来源。完整盘点作为共享附件提供，不要求先重新做全库盘点。

### 代码版本

- 现有代码 `/nas/nas8/users/wzc/code/scinetics-data`，制书时 HEAD `5454205e96fd991c89fef150a21fdbe5405559da`；工作树有其他改动。读取器 `ops/l1_v3/reader.py`，开工记实际使用代码和依赖版本，不改共享工作树。
- promoter 来源 commit `605d8539830e16c85abe7826990958303ffc5e1c`；NT 数据 revision `851f9946252e90c665cdb3cc3eedb78f1f26197c`；promoter 参考使用 GRCh38 Ensembl97，不默换 release116。

### 开工参考

- [操作步骤](../B-20261116-01/procedure.md)：已有数据怎么读、怎么复用、交付什么。
- [核心 benchmark](../../../benchmark/scientific/core-benchmark-v1.md)：完成首批后据此扩任务；旧隔离要求按上文最新决定处理。
- [L1 收录标准](../../../data_lake/01-source-records/l1.md)：两项准入与删除前回读分开。
- [L3 条目与发布](../../../data_lake/03-tasks-samples/training-item.md)：覆盖分母按 L1 单元 manifest，旧包配方不作为新增门槛。

## 输入

以本任务书库存表中的现成路径和 PASS/manifest 为起点。共享文档根为 `/nas/nas8/users/wzc/share-tasks/dzh/`；其中附完整 T33 盘点、Carbon-X 对照及 T9 包级报告，按需查阅，不必先通读所有设计页。

现有数据只读。可直接读取符合两项收录条件的 L1 单元，无需先补 catalog 或统一 reader。已有 L1 线上入口 `/nas/nas3/users/wzc/datasets/_catalog/l1-v3`；未上线 NT 的私有入口 `/nas/nas6/users/wzc/datasets/nt_revised_splice/l1/20261113-t14-10/catalog`。GUE prepared 目录 `/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/GUE/` 是评测输入，不能直接改写作训练。

## 交付物

只要求三样；直接沿用已有格式和脚本，下面的文件可引用既有产物，不要求另造同义文件。

| 交付 | 内容 |
|---|---|
| 可读的数据批次 | JSONL/Parquet 或已有包的固定文件引用；至少有条目 ID、来源定位、任务、split、正文或 messages、原标签/答案。新旧数量分开。需要新增 L1 时交该来源记录级单元、index、manifest 与 verification；收录核记录数守恒及整文件 SHA。不复制已有 L1，不强造 L2 |
| 一个构建/检查入口 | 个人目录中的脚本及必要配置；说明实际命令、使用的来源版本和依赖。直接调用已有可靠脚本即可，不强制新建 build/validate/manifest/selection 等一整套文件 |
| 每阶段一页结果说明 | 每来源的读取、复用、新建、排除、失败、可用数量；数据与脚本路径；固定来源/产物版本或 SHA；剩余缺口。来源使用核对随本批结果/发布说明提供，分母取 L1 单元 manifest 的记录数，不另建独立覆盖账；逐条引用或排除可复用现有定位/处置结果，不把仅引用计作正文或准入。按第一/第二阶段分别说明能力覆盖与剩余缺口，不先填完全部端点才开工 |

## 验收标准

1. 首批实际可读，promoter 27,097 与 NT 三组各 30,000 源行均有去向，失败/排除有原因；现成可用数据直接引用也算复用交付，不算新增。
2. L1 收录核记录数与冻结分母相等、整文件 SHA 与 manifest 一致；不要求全量逐字段对比、随机回读、专用 reader 或 catalog 登记。L3 构建时保留每条来源定位、原标签与必要字段，汇总数量并在不匹配时失败；已有包的校验可复用，不重新证明无变化的全部资产。
3. 每个新 L3 配方抽 20 条回源并复跑（不足则全给），目标与原标签/证据一致。这是新配方的正确性检查，不是 L1 收录或删除验收；记录实际样本数，不冒称全量保真。
4. 不直接使用 benchmark 测试内容，不无说明改标签/序列/参考版本；许可和使用限制保留。L2 只在需要解释或连接科学含义时补证据。
5. 第一阶段只验理解/分类，不要求 reasoning 数据或解释；两阶段分别交付和验收。第二阶段样本保留来源答案、证据及解释属性，不把分类答案得分称作推理过程验证。
6. 新输出不覆盖旧文件。L1 达到两项收录条件即可直接用于 L3，不等待 T2 登记；正式接入共享 catalog 或 L3 发布时再由 T2/T9 处理，数据可用与正式上线分别报告。生产发布组织为内容库、选择表、发布，覆盖核对随发布提供。

通过例：复用已有 promoter 序列条目，补齐实际需要的指令格式，保留原生标签和来源，交付可读批次及复跑命令。

反例：复制一份旧数据声称新增覆盖；把 NT 的 0/1 猜成生物类别；拿 GUE 测试题改写成训练问答；只交设计表而没有数据。

## 不做与约束

- 本任务做 DNA 数据，不开展模型训练、GRPO、L4 编码、RNA 或蛋白 T31；不先造全局知识图谱、通用框架或统一校验平台。第一阶段不构造变异/机制推理数据，不要求生成 CoT；第二阶段目标不成为第一阶段前置。
- 现有来源/L1/L2/冻结 L3 只读，个人新目录写入；不删除、覆盖旧数据、切 live catalog、修改他人权限、commit 或 push。
- 大下载、额外账号权限、GPU/API 花费仍由 wzc 批准；重加工按项目 executor 规则执行。缺权限就报告具体路径，先推进其他可读来源。

## 资源与权限

账号 `/nas/nas8/users/dzh/`；代码和小产物可放本人 `dna-training-data/B-20261116-01/`，大产物放本人获准数据盘。共享任务书已提供，但生产数据/源码的账号权限仍需实测，不承诺额外授权。H100/Pro5000 存储独立；数据限内部非商业研究。

## 汇报

每完成一批，给 DNA desk 一行：所属阶段、数据路径、可用条数、本次新增/复用、下一缺口；遇到权限或来源阻塞及时报告。结果说明与数据放一起，不重复维护多份进度账。最终由 wzc 接受交付。

## 时间点

| 时间 | 交付 |
|---|---|
| 开工 | 确认输入可读，先取现成 promoter/NT 做一个可读小批次 |
| 第一阶段首批 | promoter/NT 分类数据可读、数量对齐、复跑和样例核对通过 |
| 第一阶段后续与验收 | 扩 GUE 简单分类和 GenomeQA 对应特征识别的可用 train，交付后独立验收；有批次就交，不等全端点齐备 |
| 第二阶段 | 第一阶段完成后，确定变异效应/机制推理来源与数据范围，构造并单独验收 reasoning 数据 |
| 截止 | 待定；首日报告实际计划，不预设未同意的日期 |

## 问题与决定记录

- 2026-11-16（human）：要求参考 Carbon-X 和目前 DNA benchmark 构造 L1–L3 训练数据，owner 为 dzh；随后要求补已有库存与操作流程。
- 2026-11-16（human）：反馈“数据框架太臃肿”“策略太保守”“不利于快速迭代”。本任务据此精简为可用数据批次、构建/检查入口、一页结果说明；保留既有库存，先复用和产出，再按需扩展。本次调整针对执行负担，不表示获批覆盖生产资产或支出预算。

- 2026-11-16（desk）：核对用户刚调整的 L1/L3 正本后修订：L1 以记录数守恒和整文件 SHA 一致收录，catalog/专用 reader/随机回读非前置；L3 覆盖分母取单元 manifest、核对并入发布。旧库存的登记状态保留，不再充当使用门槛；未代为运行数据检查或删除原件。

- 2026-11-16（human）：用户要求按放松后的 L1/L3 录入标准修改任务书，并将 reasoning benchmark 单独作为第二阶段，第一阶段只做简单理解和分类。已据此拆分目标、交付、验收及时间点；owner 仍为 dzh，状态保持 assigned，截止待定。
