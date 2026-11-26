---
format_version: 2
id: B-20261117-03
title: 小分子基准数据缺口的两阶段补齐
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: scratch/desk/molecule-benchmark-data.md
created: 2026-11-17
due: 待定
access: 内部非商业研究；现有 BioMatrix、benchmark、L1/L2/L3 与小分子档案只读；新结果写入 xux 个人任务目录；不写生产数据、不启动训练
---

# 1117-03｜小分子基准数据缺口的两阶段补齐

请 xux 在已有 BioMatrix 任务族线索和现有小分子资产基础上，完成一份可执行的缺口矩阵，并按两个阶段交付首批候选：第一阶段补直接理解、分类与回归任务；第二阶段补有证据约束的性质、用途或反应条件推理任务。目的是让 wzc 判断哪些端点可以进入后续 SFT，哪些仍只能作为 CPT 或继续阻塞。已有规则 SFT 的 20,000 条 L4 交付不重复加工。

负责人：xux；复核：wzc；首版时间：待确认。第一步从[小分子 benchmark—数据缺口诊断](../../scratch/desk/molecule-benchmark-data.md)的“结论先行”“Benchmark 到数据缺口”和“当前阻塞与下一批”开始，先回报输入可读性与覆盖矩阵草稿。

## 需要回答的问题

1. 对每个目标端点，现有证据属于精确训练覆盖、仅任务族覆盖、仅候选资产、评测注册，还是未知/阻塞？BioMatrix 的公开 SFT 线索不得直接写成当前 train/validation 覆盖。
2. 第一阶段各端点缺少哪些可执行字段、标签、单位、结构表示、版本或 split 身份？哪些已有非测试来源可以立即形成首批 SFT 候选，哪些只能形成 CPT 原生文本？
3. 第二阶段能否从非测试来源形成 20 条可回查的证据推理样例？每条样例的证据、结论、推理关系和标签来源是否能分开记录？
4. 对不能交付的端点，最小阻塞是什么；解除后应补哪一个输入或接口，而不是泛泛写“缺数据”？

## 输入与已知情况

先读取以下输入，并以既有文件的观察时点为准；不把本任务的编辑时间当成来源快照时间。

| 输入或端点 | 已知资产与口径 | 当前缺口 |
|---|---|---|
| ESOL、Lipo；性质回归 | 现有 L1 中各有 3 条研究候选；T20 记录的官方 test 分母分别为 112、420；候选不是官方 train/validation | train/validation 成员、版本、结构键和 split 凭证未闭合 |
| BBBP、ClinTox、HIV；性质分类 | 有 BioMatrix/SMolInstruct 任务族或评测线索；本地请求量不是训练量，T9-11 历史别名行也不是准入分母 | 非测试 train/validation 原件、标签语义、版本与 scorer 绑定未核 |
| Buchwald–Hartwig、Suzuki–Miyaura；反应产率 | 现有 T9 handoff 有连续产率候选：BH 2,702 条 admitted、Suzuki 3,956 条 admitted；这不是 benchmark 高产率分类训练集 | 高产率阈值、parser、固定成员身份未闭合；不得自行把连续值二值化 |
| MoleculeQA；结构/来源/性质/用途事实 | 现有评测注册约 11,572 条请求、5,786 个 paired case identities；ChEBI/Rhea/PubChem 可提供原生事实来源 | 非测试 QA 对、用途/应用映射、答案证据和版本未闭合 |
| M3D-SMP、rMD17、分子–蛋白亲和力 | 有 T9 构象、rMD17 及 PDBbind/LBA 相关资产；rMD17 已有 10,000 条 energy train 帧，但版本需单独固定 | 3D payload、标签/单位、实体映射、蛋白侧 artifact 或 benchmark scorer 未统一；先列缺口，不把相关资产冒称同 benchmark SFT |
| 推理任务 | 当前没有已核验的分子机制/证据问答训练批；DrugDiscoveryBench 的 evaluation-only 任务不能改写为训练 | 需要非测试来源、证据定位、答案与推理链、标签来源和人工/构造属性 |

已有规则 SFT 交付为 20,000 条纯文本规则消息（两批各 10,000 条；合计 2,133,623 tokens、509,738 supervised tokens，观察记录为 2026-11-16），本任务不重复构造或转码。当前判断和数量详见[小分子诊断正本](../../scratch/desk/molecule-benchmark-data.md)；T20 的 benchmark 契约和 T9 的化学 handoff 只作证据入口，不能用任务名替代成员身份。

## 交付与验收

第一阶段和第二阶段均须交实际可读文件；不能只交方案。

| 阶段 | 必交付 | 通过条件 |
|---|---|---|
| 第一阶段：直接理解/分类/回归 | `stage1-coverage-matrix.csv`、`stage1-pilot.jsonl`、`stage1-gaps.md` | 矩阵覆盖上述端点；每行写 benchmark/type/source/stage、现有资产与数量单位、CPT 缺口及补法、SFT 缺口及补法、首批范围与阻塞。ESOL 与 Lipo 各至少给 3 条可回查候选；BH/Suzuki 各至少 3 条仅在阈值与身份闭合时交为监督候选，否则交明确阻塞和连续产率候选。每条候选保留来源、版本、原始字段、单位、结构/反应键、非测试状态和答案来源。 |
| 第二阶段：证据约束推理 | `stage2-reasoning-pilot.jsonl`、`stage2-reasoning.md` | 交 20 条非测试来源样例，覆盖性质、用途或反应条件中的可闭合问题；每条分开保存问题、答案、证据来源/定位、推理关系、`target_origin`、`construction_method`、`recipe_id/version` 和 `rewrite_status`。证据不足的端点不得补猜答案，改写为阻塞记录。 |
| CPT 补缺说明 | `cpt-gap-plan.md` | 逐端点说明可复用的原生结构、测量、反应、条件或来源文本；保留原值、单位、来源定位和未知项，不把分类标签或测试答案包装成 CPT 真值。 |

验收以可回查和口径清楚为准：每个数量带单位、来源时点和分母；“BioMatrix 已覆盖”只有在 source revision、train/validation 成员和当前资产入口均有证据时才可写成精确覆盖；否则写“任务族线索/未知”。无法闭合的端点可交 `blocked`，但必须写出最小缺口。

## 范围与边界

允许读取现有 benchmark 表、BioMatrix 说明、小分子 L1/L2/L3 档案、T20/T9 的相关 Markdown 和小型回执；新文件写入 `/nas/nas8/users/wzc/share-tasks/xux/` 或其个人版本目录，并在任务书中回填实际路径。现有生产 L1/L2/L3、内容库和已发布 L4 只读。

本任务不重复处理 BioMatrix、不下载大文件、不启动训练或集群作业、不写生产数据、不改其他 desk 的 map 或运行任务。不得把 benchmark 测试题、答案、rubric 或测试来源改写成训练；不得凭标签、正确答案或化学常识合成未经来源支持的科学真值。生成任务（forward/retro、caption、名称转换、编辑/优化）与精确 3D 特征生成另列，不塞入第二阶段 reasoning。

不新增全库去重、split 创建或检查、来源内容校验、哈希扫描或独立对账；按已有 manifest 和记录口径处理。若必须下载或需要生产写入，先报告对象、大小、用途和影响，等待 wzc 单独决定。

## 协作与时间

接单后先向 wzc 回报：输入是否可读、八类目标端点的首版覆盖矩阵、第一阶段首批可交付范围和阻塞。首版时间待确认；不要自行补造截止日期。阶段性交付放在 xux 个人任务目录，并在回报中给出文件路径、记录数和证据时点。任何会改变任务范围、需要下载/生产写入或依赖其他 desk artifact 的事项，先停在阻塞并说明待 wzc 决定的选项。

## 变更记录

- 2026-11-17：新建两阶段小分子缺口补齐任务书，负责人沿用此前明确的 xux；第一阶段限定直接理解/分类/回归，第二阶段限定证据约束推理，生成任务另列。已有 20,000 条规则 L4 不重复加工，截止时间待确认。
