# BioLiP3

BioLiP3 提供蛋白质—配体实验结构。原始归档、989,058 条注释/member 键关联和 1,223,117 个候选坐标成员的原生 G1 均已完成独立审计。蛋白—小分子候选和随机读取缓存也已生成；其中冻结选择的 694,609 个缓存成员已与 1,964 个原始 tar 逐字节对账。注释链语义关系和正式训练准入仍未完成。下文区分原始数据、候选配对和读取缓存，避免把它们算作三份数据。

[返回原始来源总表](../raw.md) · 来源观察时间：2026-10-21/22。

## 用途

蛋白质—配体实验结构来源。

## 来源与范围

本页是 [raw.md](../raw.md) 中 BioLiP3 来源的专页：原始下载是 raw 库存；类别候选与随机读取缓存是由该来源派生的视图，不重复计入原始字节或独立来源数。

## 位置与格式示例

已登记的原始文件位于 `raw-20261021/files/`；原始压缩包、注释文件与派生配对索引分别计量。

状态日期：2026-10-21。数据保存在独立 Pro5000 服务器的 `/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/`；这个绝对路径不等于当前 H100 集群的同名 `/nas/nas5` 挂载。以下规模和验收状态依据 Scinetics 数据记录 (`/nas/nas8/users/yjx/scinetics-docs/DATA.md`，第 2635 行)；本次未从当前机器重新读取 Pro5000 文件内容。

| 阶段 | 路径（相对于上述根目录） | 内容及用途 | 当前状态 |
|---|---|---|---|
| 原始下载 | `raw-20261021/files/` | 1976 份实验受体/配体压缩包及 4 份注释、序列和说明文件，共 1980 文件、19,179,762,193 bytes | 本轮复核1,976个tar全部读至EOF且complete，枚举1,225,093成员（1,223,117 PDB候选）；989,058条注释均唯一命中受体及配体member键。成员/注释独立审计通过；坐标G1进度见 [实验正本](../../../experiments/records/20261023-biolip3-structure-audit.md)。原始库包含各种配体类别。 |
| 蛋白—小分子类别候选 | `protein-small-molecule-v1/category-v1/` | 筛选账本及 495,015 对候选，涉及 271,068 个受体文件、423,541 个配体实例文件 | 已做类别筛选；DNA、RNA、肽及少于 2 个重原子的配体不进入候选。另有 4,115 条化学信息缺失或无法解析，留待核对。495,015 是候选对数，不是去重后的复合物数。 |
| 随机读取缓存 | `protein-small-molecule-v1/reader-cache-v1/pairs.sqlite`、`shards/` | SQLite 保存 495,015 对候选的配对索引；分片缓存 694,609 个原始 PDB 成员，分片共 18,192,306,176 bytes（不含索引等小文件） | [缓存全量映射终审](/nas/nas8/users/wzc/audits/d1-l2-biolip-cache-20261025/finalization.json)核对 1,964/1,964 个所选原始 tar、1,964/1,964 个缓存分片和 694,609/694,609 个成员字节，0 错误、0 缓存独有键。原 G1 的 1,223,117 个候选中还有 528,508 个不在这个选择性缓存范围，继续由原 tar 回源；缓存不是新增科学数据或第二份独立样本集。 |

来源链为 `raw → category-v1 → pairs.sqlite + shards → 按需解析的统一 StructureSample`。蛋白按残基 atom14 表示，小分子只保留重原子；同一复合物的蛋白和配体共用坐标系与整体刚体变换。现有工程检查覆盖了少量真实样本的读取及模型前后向，**没有**逐条解析全库坐标。BioLiP3 当前 `split=unassigned`；结构质检、科学去重、跨来源隔离和正式训练配方尚未完成，因此不能将缓存完成记为科学训练准入。

## 状态与依据

证据入口：原始下载目录的 `download-receipt.json` 与 `attempt-v2/dataset-download-audit.json`，候选目录的 `protocol.json`、`receipt.json` 和筛选账本，缓存目录的 `protocol.json`、`receipt.json`、`shards/*.receipt.json`；统一读取器及接入检查见 Scinetics 数据记录 (`/nas/nas8/users/yjx/scinetics-docs/DATA.md`，第 2654 行)和 模型与训练记录 (`/nas/nas8/users/yjx/scinetics-docs/MODELS_AND_TRAINING.md`，第 2187 行)。这些路径是 Pro5000 原件或内部维护文档，分发此页不复制数据和回执。

## 使用边界

候选配对和读取缓存并非可直接训练的样本；member 键及全量 1,223,117 个坐标候选的原生 G1 已闭合。第 02 层 `READY_VIEW` 只覆盖选择性缓存的 694,609 个成员；余下 528,508 个仍从原始 tar 回源。当前第 04 层读取另行审计的注释/member 侧表，并不消费此缓存。注释字段的链名重编码和科学身份关系仍未验收。

## 原始注释关联（2026-10-22）

wzc 已从 Pro5000-3 只读复制注释、FASTA 和说明文件至独立实验目录，四个文件的 SHA 与生产者清单一致；未复制或重新解析全部结构归档。全量 989,058 条注释已建立来源记录和双参与方关系，其中 989,004 条通过当前原生定位／序列对应检查，54 条因 19 个原始 FASTA 序列含小写字符而待复核，原文均保留。FASTA 的 512,101 个键与注释中 511,644 个受体键按完整集合核对，差集为 457 个仅在 FASTA 中出现的键。

配体字段的小写 `dna`、`rna`、`peptide` 分别表示来源类别，不能当作 CCD 或具体序列身份；大写 `DNA`／`RNA` 保留原始 CCD 引用语义。v2 修订只改变这层字段分类，所有原文字节、定位、状态和亲和力字段均经全量前后对照。结构成员名仍是待核实的预期名称，以上不证明坐标、原子对应或规范分子身份。

## 原始结构归档固定试样（2026-10-23）

Pro5000-3上对receptor和ligand tar.bz2各固定抽64包；128包均成功打开，列出80,104个归档成员和79,976个PDB候选名。每包仅解析最多8个PDB成员，共994个坐标样本，格式错误0。后续独立固定64条注释/member join pilot读取Pro端已有的 `BioLiP.txt.gz`（78,570,940 B，SHA256 `c92229bbc8c55c3bd84a9813c3e278ba62f4cfa44e6315cc98d9bf63ed64b6ec`），并与H100 NAS7副本哈希逐字节核对一致，无需搬运注释文件。64/64行的原注释关键字段与candidate pair吻合，受体与配体member各64/64命中、非空坐标样本128/128且坏XYZ=0；6/64条注释链在PDB坐标中采用单字符重编码，保留复核。该pilot证明当前Pro存储域路径可读和固定样本的成员定位；不代表全量成员或注释关系已验收。后续全量范围、分母和剩余缺口见[BioLiP3结构pilot实验记录](../../../experiments/records/20261023-biolip3-structure-audit.md)。

方案与独立验收见[原始数据实体关系正本](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261022-raw-data-entity-foundation.md)；当前数据与反查入口由 [CURRENT.json](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/biolip-native-v1/CURRENT.json)绑定。反查会返回同一来源记录的全部参与方和原始观测字段，不因查询一方而丢掉另一方；该查询范围仅为这个 BioLiP 原始版本，未覆盖全部数据来源。


## 全量 member-key 覆盖（2026-10-23）

Pro5000-4规则解析全量扫描了1,976个tar（19,069,283,691 B），1,976包全部complete、错误0；共枚举1,225,093成员，PDB候选1,223,117。原始注释989,058行全部可解析，受体/配体各自均唯一命中预期member名称，pair状态989,058条均为`both_unique`。独立审计通过。坐标G1也已完成：1,223,117/1,223,117候选成员均解析，归档SHA和成员集合差异0，坐标语法全通过；独立审计核对全量输出覆盖并从32包重算122成员事实，差异0。worker摘要SHA和审计收据见[实验正本](../../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)。这仍不证明BioLiP链注释语义、序列身份或结构科学质量；固定join样本中的6/64链重编码实例待复核。


## 坐标与链原生解析（2026-10-23）

使用Python标准库规则解析PDB/ENT及内嵌gzip，不调用LLM/VLM。固定pilot为32个tar（receptor/ligand各16）、19,827成员，独立重算32包SHA及全部成员事实无差异。全量G1 `biolip3-coordinate-g1-full-v1` 已闭合：1,976包、1,223,117候选成员全部输出，坐标语法全通过；独立finalizer核对全量候选键与16个输出分片，并从32包重解析122成员，结果完全一致。详细回执见[BioLiP3坐标G1计划与运行记录](../../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)及[总体实验记录](../../../experiments/records/20261023-biolip3-structure-audit.md)。坐标语法成功不代表原注释链字段语义匹配或全局生物实体同一。
