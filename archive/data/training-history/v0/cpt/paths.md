# CPT 路径索引

这里查历史 CPT 数据的实际目录及用途。路径条目不是独立数据集数；要理解 token 和阶段口径，返回[CPT 库存](README.md)。

整理日期：2026-10-19。来源为同事 data-wrangle 的位置台账；经用途筛选后纳入。实际数据保持原位。

本表登记历史 CPT 编码/选择产物、catalog 和派生复用索引。**当前 D1 读取仍以 [strategy-v2](../../../../models/v1/cpt-preprocessing.md) 第 18 节绑定的冻结 manifest/READY 为准。** 此次补充路径不增加 D1 数据量，也不改变四阶段课程。

历史 catalog 的 training_launch_ready=false / train_authorized=false 保留原意。catalog、分片与上游已选语料是引用关系，不能相加为独立数据量；索引文件存在不等于训练准入。

本表共 **11 个路径条目**，不是独立数据集数量。来源编号对应原台账；完整阅读版本、哈希和排除原因见 [导入记录](../../../README.md#2026-10-19-同事数据索引整合)。

状态中“来源可读”来自原台账，本次仅核对目标存在性并有限查看目录；未重新验收全量、权限覆盖、校验和或可训练性。PARTIAL/BLOCKED 保留，不计为全量可用。

## catalog 与冻结成品

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #1 · 五模态 CPT catalog | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/five-modality-catalog-v1/catalog.json`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。历史五模态有效 train 69,149,518,983 tokens；training_launch_ready=false。不是本次 D1 四阶段发布入口。 |
| #2 · catalog-final | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/catalog-final-v1/catalog.json`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。历史核酸 catalog，含 mandatory_row_filter；train_authorized=false。必须按过滤契约读取。 |
| #3 · cpt-selected-v1 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/cpt-selected-v1`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。旧四类冻结成品；只按 manifest 选取分片，忽略 .interrupted 等残留。 |

## 蛋白质

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #5 · protein-tokenize v1 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1/selected`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。仅 selected/；排除同级 cache、scratch、recovery-history 和 selection.duckdb。 |

## 文本与文献

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #6 · text-tokenize v1 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-text-tokenize-v1/selected`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。仅 selected/；排除同级 cache、scratch、候选及历史工作目录。 |

## 分子

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #31 · molecule-cpt-15b selected | `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-cpt-15b-v1/selected`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。181G 最终导出 |

## 跨实体

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #7 · cross-entity-9b | `/nas/nas3/jiaxianyan/RSI-BioMatrix-cross-entity-9b-v1/catalog-v1.json`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。只从 catalog-v1.json 解析分片；来源记 packing_training_ready=false，部分 three-d 子目录受限。 |

## 结构及元数据

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #18 · AFDB piece-1 encoded tokens | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/stream-v1/encoded`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | BLOCKED；本次 PermissionError。来源标记 BLOCKED；3,707,302 与 37,866,790 两种行数口径未对账，不选一数当事实。 |
| #52 · afdb-cluster-reuse local | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/local`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。本地 per-record 编码复用索引，属派生元数据；不是 AFDB50 作者原始三张映射表。 |
| #24 · T7-02 GCP tokens | `/nas/nas7/lsz/scratch/protbench/T7-02/out`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | BLOCKED；本次 PermissionError。来源标记 BLOCKED；结构 token 产物，不是 FoldComp 原始坐标。 |
| #38 · pdb-encode-v1 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-pdb-encode-v1/production-v1/shards`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。仅 production-v1/shards/，排除 pilot-v1；结构编码存在不等于已纳入 D1。 |
