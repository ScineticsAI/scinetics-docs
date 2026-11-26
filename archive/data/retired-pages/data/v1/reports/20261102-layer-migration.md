# 旧六阶段资产迁移到四层基建

观察日期：2026-11-02 UTC。**建议先统一资产登记、来源记录身份和读取接口，再逐来源转换与切换消费者，最后整理物理目录。** 本次只读扫描既有生产入口、元数据与限定样本，并记录方案；没有迁移生产数据、重写历史回执或改变正在运行的 L1 整理作业。当前职责以[四层契约](../../../../../../data_lake/design/layers.md)为准。

## 2026-11-02 并行执行批次

用户已授权与后台 L1 整理并行推进。本批先实现资产入口清单、wwPDB 旧来源记录到 L1 的内容等价桥接、128 条 Swiss-Prot SFT 候选的来源桥接和证据引用试点，并登记 ChEMBL 的表级 L1 绑定缺口。初始窗口与当前 L1 窗口对齐，最晚在 2026-11-02 12:13 UTC 停止处理；队列耗尽则提前结束。

这是上述迁移路线的第一批，尚不代表全来源迁移、L2 科学语义验收、L3 准入或生产消费者切换完成。全部新产物写入独立运行目录；不会改写旧回执、L1 载荷或现有消费者。

- [运行状态](/nas/nas8/users/wzc/audits/layer-migration-20261102/status.json)、[任务配置](/nas/nas8/users/wzc/audits/layer-migration-20261102/task.json)、[代码快照](/nas/nas8/users/wzc/audits/layer-migration-20261102/code/)。
- [真实记录预检](/nas/nas8/users/wzc/audits/layer-migration-20261102/preflight-pilot.json)：wwPDB 样本原记录哈希与索引身份验证通过；另有 3 项自动测试验证哈希不一致、记录身份错误及多候选不被静默合并。
- [目录快照](/nas/nas8/users/wzc/audits/layer-migration-20261102/catalog-snapshot.json)逐文件冻结并记录哈希，不声称是全局同一时刻的原子快照。后台合并造成物理地址失效时允许刷新 locator，记录仍需通过内容哈希验证。
- 桥接结果区分 `EXACT_RECORD_BYTES`、`MULTIPLE_BYTE_EQUIVALENT_RECORDS` 与 `UNRESOLVED`。Swiss-Prot 的证据侧表只保留旧声明与新来源引用，声明本身仍为未独立审阅；训练 READY 不变。

## 扫描范围与结论

本次覆盖旧六阶段文档、H100 可见的 NAS1/NAS5/NAS7/NAS8 指定生产入口、拓扑查询 SQL/目录、实际 Parquet footer、四类 SFT 候选样本和新版 L1 读取器。不是全盘递归清点，未在 Pro5000 存储域重复核验，也未全量重算语义正确性或所有历史文件哈希。

| 观察对象 | 本次核对结果 | 对迁移的影响 |
|---|---|---|
| 文档与生产分层 | 文档已定义四层，历史六阶段目录、脚本和产物仍保留 | 不能全局把字符串 L4 替换成 L2；历史编号、schema 版本和运行回执必须保留上下文 |
| 拓扑统一入口 | 当前 SQL 文本包含 239 个 CREATE VIEW 定义；目录登记 211 个组件 | 可以复用发现入口，但需重新登记依赖和验证查询。239 是文本定义数，不是本次成功执行数 |
| SQL 中的存储引用 | 排除 `/nas/nas` 这一字符串片段后，共 110 个不同路径表达式：85 个普通路径存在、21 个 glob 至少匹配一项、4 个来源路径不存在 | 存在不等于可读/完整；未做所有 glob 文件逐一复核 |
| 4 个不存在的路径 | STITCH 的 `chemical.aliases.v5.0.tsv`、`chemicals.inchikeys.v5.0.tsv`、`chemicals.v5.0.tsv`、`protein_chemical.links.v5.0.tsv`，均位于 NAS5 旧 unpacked 目录 | 它们在 SQL 中作为 `source_path` 字段常量写入，查询载荷来自其他 Parquet。查询可用不能证明旧来源路径仍能回读；本次不判定其缺失原因 |
| 旧拓扑实际表 | 抽查 `wwpdb-part-000146`：8 类表，非空表使用 ZSTD；空 evidence/issues/observations 表 footer 显示 SNAPPY | 已有关系型侧表可复用；不是每张表都要重算。空 evidence 表不代表没有证据，定位也可能在其他表的 JSON 字段中 |
| 旧字段表达 | `source_records/entities/representations/relations/members/observations/evidence/issues`；多种 payload、条件、证据保存为 JSON 字符串 | 新 L2 可保留表职责，逐类把常用语义字段改为类型化列；不能只给旧目录改名就宣布新 schema 合格 |
| 新 L1 样本回读 | wwPDB `6gu0.cif` 从新版 packed 单元读取到 702,613 字节，SHA-256 与旧拓扑登记一致 | 证明一个真实旧记录可以桥接到新 L1；不外推所有记录映射已完成 |
| 旧 SFT 构造 | 最终回执为 21,910,733 条候选、训练 READY 0；抽查 ChEMBL、Swiss-Prot、Rhea、MassBank JSONL | 候选可以迁入新 L3，但准入仍为候选状态；不能把格式转换算作答案验收 |
| SFT 来源定位 | ChEMBL 样本引用 SQLite 路径和表主键；其余抽查样本引用原文件路径、字节区间、记录哈希及原生 ID | 既有候选并不统一经过拓扑 ID；需要证据桥接或补建新 L2 的来源内证据，不能伪造一条已经存在的 L2 血缘 |
| 训练交付 | 现行文档未登记 D1-SFT 正式发布；历史 token 读取器和其他 Arrow 编码实现存在 | 历史 CPT/其他编码资产按原版本管理，不直接升级为新 L4 成品 |

主要事实入口：

- [旧拓扑目录](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/catalog.json)与[查询 SQL](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/query.sql)。
- [旧拓扑八表实现](/nas/nas8/users/wzc/code/scinetics-data/scidata/rule_topology.py)与[实际抽查分片](/nas/nas7/AI4AI/experiments/data/20261024_d1_rule_topology_v1/shards/wwpdb-part-000146/)。
- [拓扑交接契约](/nas/nas8/users/wzc/audits/d1-topology-handoff-20261025/contract.json)：技术交接通过，任务准入待验。
- [SFT 构造最终回执](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/final-receipt.json)与[ChEMBL 候选样本分片](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/parts/part-000001.jsonl)。
- [新 L1 目录](/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/)与[读取接口](/nas/nas8/users/wzc/code/scinetics-data/ops/l1_overnight/reader.py)。

## 旧资产怎样归入新四层

“旧 L2–L4 合并”是职责收敛，不表示旧三个阶段的所有载荷都复制进新 L2。

| 旧阶段/实际资产 | 新归属 | 整理动作 |
|---|---|---|
| 旧 01 原件、来源版本、下载与校验记录 | L1 来源记录及来源元数据 | 已通过新 L1 的对象继续使用；旧 G0/READY 仅保留原验收含义 |
| 旧 02 解包、同源副本、恢复映射、工作索引 | L1 的存储管理和可重建缓存 | 登记物理副本、保护和消费者；不建一个新的长期科学数据层 |
| 旧 03 原生记录、坐标、序列、原字段解析 | L1 | 判断旧 G1 是否满足新记录契约；已有完整载荷与验证可复用，否则补齐缺失字段、索引和验收 |
| 旧 03 的单位解释、实体规范化、派生科学属性 | L2 | 原值在 L1，规范值、转换规则、条件与证据在 L2；原值不得被覆盖 |
| 旧 04 对象、表示、关系、观测、证据和缺口 | L2 | 保留已审的来源内结果；通过 ID 桥接接入 L1；候选关系仍为 candidate |
| 旧 05 未编码 SFT 候选和问题账本 | L3 SFT 分支 | 保留 sample_id、问题码和原 READY 状态；补 L2 证据引用、父对象隔离和准入规则 |
| 新增 RL 任务定义、初始状态、验证条件 | L3 RL 分支 | 单独构建任务契约；不将 SFT 条数当作 RL 任务数 |
| 旧 06 当前版本的 token、监督与读取发布 | L4 SFT 分支 | 按模型、tokenizer、模板和样本版本冻结；旧历史发布留在原版本命名空间 |
| RL 环境、工具、奖励执行、轨迹与恢复 | L4 RL 分支 | 绑定 L3 任务和验证规则版本；环境与轨迹独立验收 |

## 优先补齐的工程结构

### 1. 资产目录与物理存储分离

先发布统一资产目录，指向现有不可变文件；不为了目录整齐复制数 TB 载荷。目录至少登记 `asset_id`、`source_id`、`source_version`、`layer`、`schema_version`、`release_id`、`storage_domain`、URI、文件/记录分母、哈希、父资产、规则版本、验证回执、使用边界和消费者。

`layer` 使用 `source_records/scientific_evidence/tasks_samples/training_delivery` 等明确语义；`legacy_stage` 单列。来源版本、schema 版本、处理运行编号、数据发布版本分别登记，避免把 `20261101`、`v1`、`D1` 都解释为同一种版本。

同一数据集的多个原包、恢复副本和内容重复记录分别保留身份映射。内容相同允许复用物理载荷，但不自动合并科学实体或重复来源观测。NAS 与 Pro5000 的地址必须带 storage_domain，不能只凭同名路径判为同一资产。

### 2. 旧来源定位到新 L1 的桥接

增加版本化 `legacy_record_map.parquet`，建议字段为：

```text
legacy_asset_id, legacy_record_id, legacy_locator
source_id, source_version, native_id, source_content_hash
l1_release_id, l1_record_id, field_path_or_span
mapping_method, mapping_status, mapping_receipt
```

旧定位可包含包成员、原生主键、原文件字节区间或行号。映射允许一对多、多对一和 unresolved，不强行按顺序一一对应；跨不同原生视图不能仅凭行数相等映射。使用来源版本、记录内容哈希、原生主键/成员位置组合验证，歧义保留。

已实测的例子：旧 wwPDB `record:7947df16b6aa5246903404e8e2a51edaeca3f7fa159c7d6ae2eb2534b2026319` 的来源内容 SHA 为 `b601e7794a0ba298553f0e88762d169971b302347a6c23d79312d8fcea9b8b12`；新 L1 记录 `5be57943da736fdc5ae53c41cef9877f18c04cbf3799751937d05bb7d0230c60:000000000000` 回读原记录字节后得到同一 SHA。样本内容可复用，不需要重新推导结构关系。

L2/L3 应引用稳定的 L1 release 与 record ID，分片位置由 resolver 解析。不能把当前 packed 路径写成长期科学身份；小分片合并已经会改变物理路径。旧 ID 不重写，桥接作为新的版本化产物附加。

### 3. L2 复用旧八表职责，补科学语义和证据契约

建议保留 `entities`、`representations`、`relations`、`participants`（映射旧 members）、`observations`、`evidence`、`issues`，把旧 `source_records` 拆成 L1 引用和必要来源元数据。完整序列、坐标等载荷优先引用 L1，避免多层重复保存。

常用语义用类型化列或 struct/list 保存：关系参与角色；观测的原值、比较符、原单位、实验条件；规范值及单位、转换规则；证据的来源记录、字段路径/文本跨度及内容哈希。无法安全统一的模态字段通过有版本的扩展 schema 保存，不能为了统一丢掉科学字段。

`candidate/asserted/reviewed/rejected`、来源声明/规则推导/预测/实验、来源内/跨源、回源验证/科学审阅分别登记。来源内拓扑技术 PASS 不等于 same_as 或可用答案。尤其旧 `members.stoichiometry=1` 可能只是出现次数，不能迁成已确认化学系数。

格式以 Parquet + Zstd 为主；DuckDB/SQLite 作为可重建查询视图。稠密矩阵或外部模态载荷若拟保留其他格式，应明确记录例外、类型、形状、单位、内容哈希和读取接口，不能把文件字节塞进 Parquet 就算完成科学语义整理。

### 4. L3 与 L4 保留独立准入

现有 21,910,733 条 SFT 候选可逐段转为 Parquet + Zstd，保留样本 ID、父对象、题目/答案、逐声明证据、问题码和候选状态。转换验收检查全字段语义、记录数及拒绝分母，不能用行数一致代替证据与答案一致。没有完成许可、科学审核、分组划分和评测隔离的仍不进入 READY。

旧样本直接引用 DAT/SQLite 等来源时，应先建立对应 L1 映射，再物化它实际使用的 L2 证据；不要求重做全部样本文本，也不要求等待全局实体图闭合。

L4 沿用[样本与 token 存储方案](../04-training-delivery/storage.md)：SFT 采用版本化 token 载荷、索引、监督范围、样本血缘和 packing/采样配方；是否采用 uint32/uint64 由具体 tokenizer 与边界检查确定。RL 单独登记环境、验证器/奖励、策略、工具预算、轨迹与恢复状态。此次不执行编码或 RL 构建。

## 建议的新目录逻辑

下列为拟定逻辑布局，不表示目录已创建，也不要求所有层放到同一块 NAS：

```text
_catalog/
  assets.parquet
  releases/<release-id>/manifest.json
  mappings/<mapping-version>/legacy_record_map.parquet
sources/<source-id>/
  l1/<release-id>/records/ + index + schema + manifest + verification
  l2/<release-id>/entities/ representations/ relations/ participants/
                  observations/ evidence/ issues/ + manifest + verification
cross-source/l2/<release-id>/links/ evidence/ issues/
tasks/<task-family>/l3/<release-id>/sft/ 或 rl/ + split + admission
training/<model-id>/l4/<release-id>/sft/ 或 rl/ + manifest + verification
```

现有 `<dataset>/l1/20261101/input-*/` 可以继续作为资产物理地址，由目录映射到上面的逻辑发布；无需在这轮运行中改名。L3/L4 按任务与模型组织，因为一个任务可能使用多个来源，不能机械地塞回单个 dataset 目录。

## 推荐实施顺序及验收

| 顺序 | 工作 | 完成标准 |
|---|---|---|
| 1 | 冻结旧目录/回执引用快照，登记实际资产和消费者 | 区分历史来源路径、当前读取地址、保护项与缺失项；逐资产分母明确 |
| 2 | 建立 L1 resolver 和旧 ID/定位桥接，优先 STITCH 旧定位与已被新 L1 替代的来源 | 映射结果逐项有依据；已迁范围可从旧 ID 与新 ID 读回相同来源字段/内容；unresolved 单列 |
| 3 | 以 wwPDB、Swiss-Prot、ChEMBL 各一条完整来源→证据→候选链作为试点 | wwPDB 复用已通过样本；Swiss-Prot 核 DAT 字节区间；ChEMBL 先核 SQLite 表级 L1 覆盖，不假定其已完成 |
| 4 | 分来源复用或转换 L2，补类型化字段和证据映射 | 主外键、关系参与者、证据定位、值/单位/比较符、候选状态与旧已审范围守恒 |
| 5 | 整理 L3 候选，保留状态并独立补准入 | 候选、准入、待复核、拒绝逐项闭合；父对象和 split 一致；原 sample_id 可追溯 |
| 6 | 切换查询、构造器、文档生成器和未来训练读取器 | 使用同一 release manifest；代表性查询结果多重集一致，证据可回源；可回滚到旧发布引用 |
| 7 | 整理目录并清理不再消费的旧副本 | 保护规则通过、依赖已切换、内容/映射全验且恢复路径明确；不能凭“旧层”标签删除 |

建议将删除门槛扩展为“没有未迁移的已登记消费者/证据依赖”，而不仅是删除时没有进程打开文件。旧路径即使当前无人读取，也可能是未来答案复核的唯一 locator。先通过新 L1 resolver 提供等价记录访问；如果下游必须精确恢复原包字节，而 L1 只保存成员内容，应明确不等价并保持阻断，不能声称可重建原压缩包。本次只提出此门槛，未修改运行中的删除逻辑。

已有 L1 转换继续按原授权和规则执行；本方案新增的 L2/L3/L4 转换、生产消费者切换及物理迁移尚未执行。

## 文档与状态汇总的迁移

文档入口已于 2026-11-03 改为 `01-source-records/`、`02-scientific-evidence/`、`03-tasks-samples/`、`04-training-delivery/`，旧阶段页面移入 `archive/data/`；已绑定哈希的旧 CSV/JSON、schema 与验收回执保持冻结。

`scripts/update_data_pipeline_md.py` 仍读取 20261022/20261023 的旧回执位置；L1 夜间发布器有独立生成链路。新状态页应统一读取资产/发布目录，分别显示来源覆盖、L1 验收、L2 语义与回源、L3 准入、L4 交付，不再用单一 READY 含混代表四层完成。页面需展示回执时点、状态陈旧提示和发布分母，避免将缓存的旧状态当成实时进展。

**优先交付应是“资产目录＋L1 身份桥接＋一个来源到样本的闭合试点”，然后才是批量重排目录。** 这样能够复用已有科学加工结果，同时把正在变化的物理存储从长期证据身份中分离。
