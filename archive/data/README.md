# 历史数据记录

这里集中存放旧数据版本的快照、来源索引和生产记录。v0 为 D0，当前已发布的 CPT 数据及证据课程索引为 D1；本目录中旧 `D2` 文案与 `d2` 路径是当时的内部名称，原始文件与哈希保持不变。它帮助追溯当时如何得到数字，不提供 D1 的实时进度。

本目录保存旧版数据说明引用的来源导入记录与冻结核验快照，不作为训练数据或 v1 实时状态。
公共说明见 [数据总览](training-history/README.md)。

| 快照 | 内容 |
|---|---|
| [四层契约历史原文](v1-contract-superseded/README.md) | 被现行data_lake契约替代的设计；原时点内容与修复后的导航边界 |
| [2026-10-24～25 D1 第 01 层来源分类与状态](d1-source-archive-20261025/README.md) | 已合入当前第 01 层 README 的三个历史页面及原文件哈希 |
| [2026-10-24～25 D1 第 02、05 层状态与范围](d1-stage-status-20261025/README.md) | 已合入当前阶段 README 的副本状态、SFT-only 范围及被取消的双路线建议 |
| [2026-10-31～11-03 L1 建设期时点快照](l1-snapshots-20261103/README.md) | 已被当前 L1 进度替代的进度、盘点、文件级归档、存储与迁移快照 |
| [2026-10-14 拓扑核验](v0/topology-20261014/README.md) | 归并自原 data-topology 的来源、阶段说明与冻结 CSV/JSON |
| [2026-10-17 D1 历史策略与拓扑](d2-20261017/d1-d2-topology.md) | 旧生产版本的对象层级、图示与策略原文；状态以当前 D1 发布回执为准 |
| [2026-10-17 D1 CPT 配方与执行](d2-20261017/cpt-preprocessing.md) | 旧版归层、四阶段课程和读取验收的完整记录 |
| [D1 数据发布实现](d2-20261017/data-version-implementation.md) | manifest、READY 和读取器的历史核对 |
| [2026-10-16 DATA 原文](v0/source-20261016/DATA.source.txt) | 当时读取的原始文本，保留来源内容 |
| [来源记录与 SHA-256](v0/source-20261016/sources.json) | 外部来源路径、阅读时间、文件哈希及缺失附录记录 |
| [L3 任务用途旧说明](retired-pages/data_lake/03-tasks-samples/tasks.md) | 仍适用的规则由训练条目与准入契约维护 |
| [1118 两阶段 SFT 配方](retired-pages/data_lake/04-training-delivery/1118-sft-recipe.md) | Qwen3.5-9B 260376 词表版的阶段计划、数据范围及 JSON 配方 |

来源快照保持原样。新来源版本使用新目录，不覆盖旧证据。

## 2026-10-19 同事数据索引整合

来源：[xux/data-wrangle/data](/nas/nas8/users/xux/code/data-wrangle/data/README.md) 及其上级 DATA-MAP。阅读版本保存在单个 [导入记录 JSON](xux-data-index-20261019.json)：包含六份来源文本与 SHA-256、每个逻辑路径的归属/排除原因、收窄后的实际目标和本机 stat 结果。只读取元数据及少量目录项，没有复制数据或修改同事的软链树。

原 manifest 的 73 个 link 条目中，35 个归 raw、11 个归 CPT、9 个归 SFT，18 个不进入三类数据索引。其余 dir/marker 行是逻辑容器或状态说明，不当作数据路径计数。55 个纳入条目中，52 个目标 stat 成功、3 个 PermissionError；不以存在性代替全量验收。来源台账 55 项数据记录与这些路径条目不是同一计数单位。

| 来源中的问题/边界 | 本次处理 |
|---|---|
| #12 SFT 公开源行被台账标为 raw | 按用途归 SFT，不进入 raw |
| raw/tool 下的 BERN2 模型、词典及部署根 | 排除出语料索引，入口登记在开发环境文档 |
| #15 SFT 路径实为模型/checkpoint 存储，以及 released 权重 | 排除出数据索引，登记到模型文档；不据此认可新模型版本 |
| #4 核酸控制根、旧 SFT 实验/采样根、10 个 experiments 根 | 不复制为数据入口；只收已有明确 catalog/成品，其他保留来源路径与排除原因 |
| 蛋白/文本编码、PDB 编码、GUE/BEACON 编码 | 分别限定 selected、production-v1/shards、shards；保留父级读取契约说明 |
| AFDB 原包/恢复根、47 蛋白组与 Swiss-Prot | 限 objects 和 UP*，区分部分恢复、预测来源与重叠范围 |
| bioRxiv 工作根含代码、控制文件和整理后记录 | raw 只收上游 pages 响应，不把索引当全文 |
| #52 AFDB50 原始作者映射与本地编码复用索引混称 | 本地 per-record 索引归 CPT 派生元数据；未定位原始映射路径不予补造 |
| PCQM4Mv2 新旧数量冲突、AFDB 行数口径冲突 | 标为待对账，保留旧数字的历史身份，不以位置台账覆盖科学统计 |

来源 registry 的 #8、#30、#51 没有进入软链树，分别为规划指针、worker 残留和未精确定位的小源；不补造数据入口。MolTextNet 的物理路径仍未定位。来源中的副本回收、STOP、授权等判断均为其时点记录，不构成本次清理或训练操作。

此前 raw.md 的数量登记保留为科学范围说明，本轮移除其中的已编码库存和工具资源，并纠正已知迁移旧位置。旧文本可由 docs Git `dd47801:scinetics/data_lake/raw/raw.md` 恢复；2026-10-15 调查报告及其基线哈希保持历史原值。

2026-10-19 将 raw 的来源规模与路径索引合并为 [raw/raw.md](raw-20261115/raw.md)，删除独立 paths.md，35 个路径条目和原有来源登记完整保留。导入 JSON 保持冻结，后续 raw 正文统一在合并后的总表维护。

## 2026-10-14 至 16 来源阅读与缺口

以下是当时资料整理的证据边界，2026-10-20 从数据总入口归并至此；迁移不代表重新核验来源。

本次新增材料来自用户粘贴的 2026-10-14 数据说明。
其中多处飞书嵌入表格显示为 `This content is only supported in a Feishu Docs`。
三张图片也未提供实际内容。
2026-10-16 已阅读来源 DATA.md，补齐预处理说明与来源表的证据入口。
公共流程见 [数据总览](../../data_lake/README.md)，CPT/SFT 细节分别维护在各自目录。图片仍未取得，不按想象重建。
已有可追溯细目引用 [全局数据拓扑](v0/topology-20261014/README.md)。

原文引用 `handoff-v2/EXAMPLES.md`，但当前 docs 中未找到该附录。
CPT 样例注明为用户提供的节选，不冒充本轮独立解码验证。
原文两处排版疑点在 [CPT 模板](../../models/v0/cpt-preprocessing.md#正文模板与样例)中单列。

预处理依据为 2026-10-16 读取的 [DATA.md](/nas/nas8/users/yjx/scinetics-docs/DATA.md)，阅读版本由 [来源快照与哈希](v0/source-20261016/sources.json)固定。此次文档整理未重跑下载、清洗、编码、相似度审计或训练。

### 阅读后修订

- 蛋白基础视图按 bundle 生成；50/25/25 仅用于 A 组额外注释实例。
- SFT 历史底座 2048 编码与后续 4096 packing 分开说明。
- 原粘贴中缺失的来源细表现已从 DATA.md 找到，不再统一写成“未提供”。
- 真实样例附录在来源引用位置仍缺失。样例不冒充本轮独立解码。
- DATA.md 将 8,068,853,756 登记为首次 9B SFT 用量；既有 wzc 拓扑只确认到参考配方，v5 消费回执曾读取超时。两种证据层级保留，不因新增说明而宣称独立完成回执核验。
