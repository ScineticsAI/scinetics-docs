---
id: B-20261116-01
title: 参考 Carbon-X 与现有 DNA benchmark 构造 L1–L3 训练数据
assignee: dzh
reviewer: wzc
requester: wzc
status: assigned
source: scratch/desk/20261116-carbonx-coverage.md
created: 2026-11-16
due: 待定
access: 内部非商业研究；现有来源只读；新增产物写个人版本目录，正式登记由所属 desk 验收
---

# 参考 Carbon-X 与现有 DNA benchmark 构造 L1–L3 训练数据

## 目标

- **场景**：为 Scinetics 的 DNA 序列预训练与指令训练构造可回源的 L1–L3 数据。以当前本地 9 个 DNA 能力行（启动子、剪接及 GUE 的 7 个显示组）倒推配方，参考 Carbon-X 的序列与文本结合方式及其 5 个评测端点扩展来源。先复用已存在的启动子和剪接数据，再补齐其余可获得的训练来源；生产路径为 H100 存储池，CPU 加工为主，不开展模型训练。
- **指标**：9/9 本地能力行及 5/5 Carbon-X 参考端点有来源、版本、CPT/SFT 配方、输入分母与缺口处置；首批覆盖 promoter 原生 train 27,097 行及 NT acceptors/all/donors 各 30,000 行，逐来源核对“读取 = 成功 + 失败/排除”，差额为 0。相对冻结输入，原始字段和标签的无说明改变为 0，来源引用无法解析、正文重放 hash 不一致及直接使用 benchmark test 的条目为 0；不以模型分数或 Carbon-X token 曝光量作为本任务验收指标。
- **完成标志**：交付实际可读取的 L1 来源候选、适用的 L2 证据、L3 条目与选择表、构建脚本和机器校验结果；首批两类任务完成逐行对账，其余能力逐项给出已建量或有证据的阻塞；wzc 核对后接受交付，正式上线状态有对应 desk 回执。
- 为什么做：已有 DNA 数据分散在来源、坐标、序列和标签视图中。需要把“参考哪些能力”落实为可复用训练数据，不能只交调研或扩充数据集名称清单。

## 背景与依据

### 已知结论

以下是既有记录，不是本任务已经完成的结果；开工时固定实际输入 manifest。来源数字不同于独立序列数、条目数或训练准入数。

| 结论 | 数字与适用范围 | 出处（文件名） |
|---|---|---|
| Carbon-X 可参考阶段与来源，尚不能精确复现数据集合 | 既有调查报告约 10B token embedding 训练、302B token 全参中训，之后 SFT 与两轮 GRPO；DNA/英文/生物文本/指令为 55/20/15/10%。均为作者报告曝光，不是独立库存或本任务配额 | T14 DNA/RNA models.csv；20261116-carbonx-coverage.md |
| Carbon-X 来源版本仍有缺口 | 所列来源为 OpenGenome2、RefSeq、FineWeb-Edu、DCLM、FinePDFs-Edu、PubMed、bioRxiv、Biostars；其中 OpenGenome2、RefSeq、DCLM、FinePDFs-Edu、Biostars 未找到同名 L1 登记，不能据此断言磁盘无数据 | 20261116-carbonx-coverage.md |
| promoter 可复用已有序列视图 | 原生 train 27,097、test 9,034；L1 共 36,131，底座表记 live=Y；L3 已有 27,097 序列正文并准入，与同 logical ID 的坐标视图不能重复计数 | T19 benchmark-contract.csv；T2 L1-storage-base.md；T9 L3-asset-summary.md |
| NT 剪接可复用三份原生 train | acceptors/all/donors 各 30,000；L1 共 90,000，底座 PASS、live=N；L3 三组各 30,000 并准入。acceptors test 上游记 3,000；0/1 的科学语义及 scorer 精确版本需复核，不猜标签含义 | T33 盘点；T19 benchmark-contract.csv；T9 L3-asset-summary.md |
| Ensembl97 是单一参考的物理分片 | 593 来源序列形成 54,640 片段，L1 底座 PASS、live=N；L3 54,640，其中 51,105 全 N、3,910 不同正文 hash。片段量不能代表独立基因组数；不得默换 Ensembl116 | T33 盘点；T9 Ensembl reference fragments report.md |
| 本地 DNA benchmark 范围不止两项 | D-PROMOTER、D-SPLICE，加 GUE-PD/CPD/SS/TF_H/TF_M/EMP/CV 共 9 能力行。GUE 有 28 个源端点、81,156 个本地 prepared 请求，7 个显示组不可平均分配数量，也不是训练分母 | core-benchmark-v1.md；scientific/inputs.csv |
| Carbon-X 五项只作参考端点 | BioReason Coding 1,018 variants；Non-SNV 873 variants；GenomeQA 2,600 questions；NextBase 600 sequences；FrontierVEP 500 benign + 500 pathogenic。精确 split、数据 release、scorer 和本地映射未闭合 | T14 DNA/RNA benchmarks.csv |
| L2 与准入不能从名称推断 | 当前全量 L2 及其 DNA 拆分未核；原生序列足够时 L1 可直达 L3。旧 usable、L3 构建量、准入量及实际训练分别计量 | layers.md；tiering-contract.md；20261116-carbonx-coverage.md |
| 最新泄漏决定与旧表存在差异 | 2026-11-14 决定：不直接使用 benchmark 测试题、答案、rubric 及其改写；不再要求同源/近重复/家族隔离、holdout 传播或逐行泄漏登记。核心表仍含旧隔离清单，本任务依较新决定执行，不重写既有冻结数据 | docs/decisions.md 2026-11-14；demand-driven-flow.md；core-benchmark-v1.md |

已知缺口：Carbon-X 模型 revision、来源 manifest 与过滤规则、SFT/GRPO 具体样本与验证器缺失；GUE 训练来源与子端点对应、任务标签语义及 scorer 需核；账号实际读写权限和依赖环境未验。不能把缺失填写为 0 或已完成。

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

**L2 起点与质量边界。** 当前 DNA L2 的来源内证据数、跨源映射和覆盖率未核；不能记作零，也不能用旧 COVERED 代替当前验收。L1 的 verification.json 原件 SHA 字段缺失、point_reads 为 0 不等于没有来源核验：promoter/NT/Ensembl 的 source-provenance.json 另有源文件 SHA，底座表另列完整扫描与抽样结果。开工读取二者和原 manifest，记录实际证据及边界，不为了填齐 L2 补造关系。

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

开工第一项交付是在 `coverage.csv` 中逐行继承上表的已有量、单位、路径、证据时点和未核项，再填本次核对结果及新建/复用增量。没有变化的已有资产不重建；只在原清单、绑定、标签语义、任务配方或缺失来源处补齐。完整盘点和相关状态报告作为共享附件提供，不要求先重新做全库盘点。

### 代码版本

- 仓库 `/nas/nas8/users/wzc/code/scinetics-data`；制书时 HEAD 为 `5454205e96fd991c89fef150a21fdbe5405559da`，工作树有其他改动，不视为干净发布。现有读取入口 `ops/l1_v3/reader.py`，契约 `ops/l1_v3/contract.py`；开工记录实际使用文件 hash、Python/pyarrow 版本及 requirements.lock/uv.lock 的 hash，不覆盖他人工作树。
- promoter 提取来源 commit `605d8539830e16c85abe7826990958303ffc5e1c`；NT revised 数据 revision `851f9946252e90c665cdb3cc3eedb78f1f26197c`；参考为 Ensembl GRCh38 release97。新增来源和 scorer 必须另记实际 revision 与依赖，不把以上提交当作 scorer 版本。

### 必须打开的参考

- [L1–L3 操作规程](B-20261116-01/procedure.md)：按顺序执行开工自检、来源读取、已有条目复用、新来源构建、校验和交接；字段与首日报告清单在此固定。Carbon-X 详细对照已列入共享附件，关键结论见本任务书正文。
- [核心 benchmark 契约](../../benchmark/scientific/core-benchmark-v1.md)：DNA 能力行与指标。
- [四层契约](../../data_lake/design/layers.md)：L1/L2/L3 职责。
- [L3 训练条目契约](../../data_lake/03-tasks-samples/training-item.md)：条目、引用和准入字段。

## 输入

| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `/nas/nas3/users/wzc/datasets/_catalog/l1-v3` | 活动 L1 来源目录，开工记录解析目标及 manifest SHA；用 reader 按需读取 | 只读 | 开工冻结 |
| `/nas/nas6/users/wzc/datasets/_incoming-t14/genomicbenchmarks_human_nontata_promoters_v0` | promoter 原生 train/test 坐标及标签；训练仅取 train | 只读 | v0 与上述 commit |
| `/nas/nas6/users/wzc/datasets/_incoming-t14/nt_revised_splice` | 三组 train.parquet 与已有清单；已有 L1 位于同 datasets 根 `nt_revised_splice/l1/20261113-t14-10` | 只读 | 上述 NT revision |
| `/nas/nas6/users/wzc/datasets/training-items-v1/t9-36-ensembl-release97-reference-20261113-r6/Homo_sapiens.GRCh38.dna.toplevel.fa.gz` | promoter 窗口参考序列；原压缩文件记录 SHA `1f9805839b2dffcf0ac57056ff2b79b285d094ffa699c57338ef241e9728ef7c`，需核对回执 | 只读 | Ensembl97 GRCh38 |
| `/nas/nas6/users/wzc/datasets/training-items-v1/` | 已有 promoter、NT、Ensembl L3 包，按包 manifest 选择，优先复用并记录新增/替代关系 | 只读 | 开工逐包固定 |
| `/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/GUE/`；`benchmark/scientific/inputs.csv`、`benchmark/tasks.csv` | GUE 本地评测子端点与任务映射；prepared 为评测用途，不能直接当训练来源 | 只读 | 开工固定 |
| `maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv`；`docs/decisions.md` | promoter/acceptor 坐标、标签缺口与有效决策 | 只读 | 开工固定；旧隔离规则按上文处理 |

执行顺序：依附件 procedure.md 的固定步骤，①运行开工自检，固定任务与输入，列能力→benchmark→CPT/SFT 配方→所需来源；②从真实 record_id 回读 payload，复用首批数据跑通逐层交付；③核对 GUE 全部子端点及 Carbon-X 扩展来源，对可用 train 完成构造；④汇总覆盖、失败及交接。不要因 Carbon-X 精确来源缺失而停下已有两类数据的构造。旧混合来源构建脚本带生产输出路径，不直接运行或 import；在个人目录编写任务入口，不修改共享生产脚本。

L1 保留来源原生记录、字段、split、稳定 ID、载荷、索引及验证；L2 保存适用的科学对象/表示、坐标、标签语义和字段证据，不为序列补造推断；L3 分别给 CPT 序列/文本正文和 SFT 指令—答案配方，已有原生标签可以直接构造答案，解释必须有证据。promoter 坐标按 0-based 半开区间，负链反向互补；缺参考或标签语义不明的条目保留原值并明确适用边界。

## 交付物

数据放在获准的个人版本目录，以下文件路径相对交付根；文档附件与每日进展放在 `assignment/tasks/B-20261116-01/`。所有实际产物列入 manifest，不只交本表或空 schema。

| 文件 | 格式与列 | 说明 |
|---|---|---|
| `source-manifest.csv` | `source_id, release, revision, uri, local_path, bytes, sha256, record_unit, records, split, license, verification, l1_state` | 逐文件来源身份；复用已有来源与新增来源分开，未知项明示 |
| `benchmark-recipes.csv` | `capability, benchmark, benchmark_version, subtask, metric, scorer_version, train_source, source_version, cpt_recipe, sft_recipe, denominator, built, admitted, gap, remedy` | 本地 9 能力行及其子端点、Carbon-X 5 参考端点全部登记；一条数据支持多能力时不能重复当独立库存 |
| `l1/`、`l2/` | L1 含 catalog/索引/verification 或已有不可变单元引用；L2 含 `evidence.parquet`（`source_record_id, field_locator, object_id, assertion, original_value, transformation, evidence_status`）及 manifest | 可用的版本化候选；不适用 L2 的配方明确记 `not_required` 和原因，不伪造证据或复制原件充数 |
| `l3/items.parquet`、`l3/selection.parquet`、`l3/content/`、`l3/recipes/` | 字段遵循 L3 正本，至少含 logical_id、正文 hash、锚点、来源引用、配方版本；选择表含 capability/task、split、准入及原因；SFT 增加 messages、target 与 target_evidence | CPT 与 SFT 分开统计；原文可引用，派生正文可重放，生成/改写正文保存；既有条目能复用则引用其 manifest |
| `coverage.csv`、`validation.json`、`examples.jsonl` | 覆盖表逐来源列分母、单位、表示/仅引用/排除/失败/未处理、条目、准入及新建/复用量；校验结果带完整分母与失败样例；每个实际交付配方给最多 20 条真实例子 | 样例数量不足 20 则全给；例子来自 train，不编造示例或科学结论；不把样例检查当全量正确性 |
| `build.py`、`config.yaml`、`validate.py`、`manifest.json`、`report.md` | 可复跑入口、输入/代码/环境 hash、文件 SHA、固定清单及逐项通过/失败、层间对账、阻塞与接收回执 | 报告分别写候选可用、正式登记、L3 准入；接收方以 artifact 名称/版本/SHA 交接，不跨 desk 改票 |

## 验收标准

1. `python validate.py --manifest manifest.json` 按固定 config 对交付全量运行并输出 `validation.json`。manifest 文件 SHA 全匹配；L1 字段保真、记录守恒、索引回读，L2 引用可定位，L3 正文重放及 hash 校验均无未说明错误。错误、排除、未处理不消失于分母。
2. 首批 promoter 的 27,097 train 行与 NT 三组各 30,000 train 行逐行对应已有资产或新条目；每行必须有成功、失败或排除结果及原因，不能只做抽样。首批有失败未修复时标部分交付，不能称全通过；标签语义未验只可交原生标签候选，不可称科学语义已验证。
3. 本地 9 能力行和 Carbon-X 5 参考端点均有处置；GUE 7 组逐一映射到实际子端点，标清训练来源与 prepared 评测输入的区别。其余可取得且获准处理的 train 按冻结范围完成构造；缺版本、监督或权限的端点明确 blocked、所需 artifact 和补法，由 wzc 决定是否接受缺口，不能静默删行。
4. 测试题、答案、rubric 及其改写不进入训练；每份配方说明训练来源、原生 split 选择和数据用途。无需另建同源聚类、近重复排除或逐行泄漏账。许可、来源使用限制和科学证据保真仍须说明；可接受准入以所属 desk 当前合同为准。
5. 首批每个配方复跑固定 20 条（不足则全量），正文 hash 与原交付一致；reviewer 抽 20 条回查源字段与答案依据。模型生成解释、预测和人工/实验标签分列；缺乏依据的解释不得当真值。
6. 无实际数据和验收结果的方案不能记 delivered；候选目录完成不等于正式 L1/L2/L3 上线。提交 T2 的来源/登记候选及 T9 的 L3 包须带版本/SHA，接收结果记入 report；未接收列明状态，不自报 live。

通过例：同一 promoter train 坐标从 release97 提取定向序列，原标签与源字段一致，保留稳定来源引用和变换规则；已有条目复用其 logical_id，CPT 与 SFT 为明确配方视图，逐行对账无差额。

反例：把 prepared/GUE 测试题改写成训练问答；把 NT 的 0/1 猜成“有/无剪接”；把 54,640 参考片段称作独立基因组；用空 L2 表声称证据完成；重复复制既有 27,097 条并宣称新增覆盖。

## 不做与约束

- 本任务只做 DNA。RNA 家族/MRL、蛋白 T31、模型训练、GRPO 运行、L4 编码交付和 benchmark 跑分不在范围内；Carbon-X 的配比与 token 曝光不直接作为生产目标。
- 当前制书阶段不下载、不启动作业、不写生产 L1/L2/L3。执行时现有 L1/L2/冻结 L3 只读，新增版本在个人 staging 构建；不覆盖、删除、改权限或切换活动 catalog。非蛋白来源正式登记由 T2 接收，L3 由 T9 接收，dzh 负责完整构造与核验，不能以等待登记代替交付候选。
- 大体量新来源先报下载对象、版本、大小、许可、已有资产重复范围与存储预算，wzc 批准后再下载；大扫描/数据加工按 executor 执行。没有权限时报告具体路径和操作，不自行 chmod，不承诺他人账号权限。
- 不假设 Carbon-X SFT/奖励数据已公开，不用 benchmark test 补造标签；需要模型生成解释或外部 API 时，先向 wzc 提交用途、teacher/版本、预算与验证方法。Carbon-X 官方资料可做只读核查，取得的版本事实写入来源表。
- 不改变现有设计、benchmark 定义、准入决策或其他 desk 的 map；不提交或推送，除非 wzc 另行要求。

## 资源与权限

- owner：`dzh`，账号目录 `/nas/nas8/users/dzh/` 已确认存在。上述 wzc 数据路径只读；建议代码、报告和少量候选先放个人目录 `dna-training-data/B-20261116-01/`，大数据放个人获准 datasets staging，开工报告实际绝对路径与剩余空间。目录存在不表示跨账号读写已验证。
- 任务书及所列必读材料的集群共享副本在 `/nas/nas8/users/wzc/share-tasks/dzh/`，任务书相对路径为 `assignment/tasks/B-20261116-01-dna-training-data.md`；盘点附件包括 `scratch/desk/t33-dna-rna-inventory.md`、`scratch/desk/20261116-carbonx-coverage.md` 和 T9 包级报告，副本版本由该目录 `manifest.json` 固定。共享文档按文件/目录模式允许读取，未切换 dzh 账号实测；生产数据权限另验。
- 首次检查读取 3 个来源记录和相应 receipt，记录实际 Python/依赖及不可读路径。n01 只做轻量检查；大规模 CPU 加工使用 cluster-resource-executor，先固定输入量、并发、内存和磁盘预算。本任务没有获批 GPU、API 费用或大下载额度；需要时由 wzc 审批。
- H100 与 Pro5000 是独立存储池；路径相同不代表数据相同。全部数据限内部非商业研究。发布到 wzc 生产目录由所属 desk 验收并完成，不要求 dzh 写入他人受控目录。

## 汇报

每个工作日更新 `assignment/tasks/B-20261116-01/progress.md`：日期、来源/能力、固定分母、已读取/构建/准入/失败、新增或复用、产物路径与 SHA、阻塞及所需 artifact。读不到任务附件时先在个人目录记录并向 DNA desk 报路径，不自行修改权限。

阶段交付给 DNA desk，最终由 wzc 复核；只提交真实状态及路径，不自动发邮件或消息给其他人。阻塞一条来源时继续可独立推进的来源。

## 时间点

| 时间 | 里程碑 |
|---|---|
| 2026-11-16 | 任务分配给 dzh；未代为开工 |
| 开工首日报告 | 完成账号读取自检、冻结输入、9+5 能力/来源映射和资源预算，报告首批计划完成日期 |
| 首批交付 | promoter 与 NT 三组端到端候选、全量对账、真实样例及接收请求 |
| 扩展交付 | GUE 可用训练来源及 Carbon-X 参考来源的实际构造、完整缺口处置与复跑结果 |
| 最终验收，日期待定 | wzc 复核数据包、残余缺口与正式接收状态；不虚设截止日期 |

## 问题与决定记录

- 2026-11-16（human）：用户要求“参考 carbonx 和我们目前的 dna 的 benchmark 构造 L1-L3的训练数据”，owner 为 dzh。按此建立 assigned 任务书；reviewer/requester 为 wzc，due 待定。
- 2026-11-16（desk）：本任务要求实际训练数据交付；已有资产优先复用，第一批固定为 promoter train 和 NT 三组 train；其他来源不得因未公开或未获授权而虚报完成。验收接受与否由 wzc 决定。
- 2026-11-16（human）：用户要求“加入目前已经有的 dna 数据盘点和状态,作为起点”。已在背景正文补充已有来源/L1/L3 入口与数量、L2 未核边界、NAS4 原件缺口、混合库存排除及首步继承基线要求；同步 dzh 共享副本，任务保持 assigned。
- 2026-11-16（human/desk）：按用户提出的 L1/L3 操作流程固定需求，增加 procedure.md；固定 catalog/payload 读取、来源保真、已有包复用、字段投影、构建/校验入口、接收状态和首日报告。规程沿用当前契约，不改全项目准入或 catalog；账号可读性和构建结果待 dzh 实测。
