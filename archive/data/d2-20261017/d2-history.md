# D2 策略历史摘要

这份记录解释旧 D2 策略的来源和修订过程。需要当前方案请从[模型 v1 CPT 处理](../../models/v1/cpt-preprocessing.md)进入。

归档日期：2026-10-19；2026-10-20 合并精确去重候选记录。当前 CPT 设计见[模型 v1](../../models/v1/cpt-preprocessing.md)。

| 历史阶段 | 保留的决策 |
|---|---|
| 2026-10-16 初稿与 13:00 版本 | 从 69.1495B 有效 train 建立身份、来源、曝光和压缩账本；先验证再生成训练选择 |
| 2026-10-16 19:24 / 19:28 修订 | 将执行流程明确为 0–6 七阶段：登记与硬约束、精确去重、实体、组合、质量、压缩选择、课程 |
| 2026-10-17 08:20 修订 | 固定 d2-six-layer-v1 六层对象框架，并绑定 D2 v1 的数据构造身份 |
| 2026-10-17 09:52 后续修订 | 形成现行正本，加入证据分层、全量归层、准入与四阶段课程；详细结果只维护在正本 |

六份旧 Markdown（包含本轮发现的根目录早期草案）已合并为一个 [历史原文归档包](archive/strategy-v2-history-20261019.zip)，不保留原路径或兼容链接。包内 MANIFEST.json 记录原路径、字节数与 SHA-256，六份原文逐字节保留；日常无需解压阅读。

根目录草案归档为 `root-strategy-v2-20261016.md`；它与原未加时间戳基线有职责描述差异，因此单独保留原文，根目录旧文件已删除。

**冻结来源的特殊说明：** D2 v1 发布 manifest 曾绑定 `20261017T082047Z_strategy-v2.md`，SHA-256 为 `d1f6e7dbc88a9ac05d713f35fdcc36e5e6b3dd3ff797dac66fc91c099323c48d`。该原文位于归档包同名成员，校验一致。原发布 manifest 和运行证据不改写。历史重建若依赖旧绝对路径，需先从归档恢复并校验该成员，或建立显式迁移配置；旧构造脚本不再能直接依赖已删除的 docs 路径。

当前四阶段课程引用冻结数据与来源快照，不由这次文档整理重新生成。数据计数、训练 token、过滤结果和课程配置均未变更。精确去重的独立结果已并入下节，原始产物与验收路径保持不变。

## 精确去重候选 v1（2026-10-16）

生成时间：2026-10-16 19:41 UTC。输入为 v3 全量索引的 1,165 个 train 分区。此版本是**逻辑清洗视图**：沿用原 token 文件，按 `document_id` 排除完整 token 内容重复的非代表文档；不是重写的一份 69B 数据，也不是最终 D2 训练清单。

| 指标 | 数量 |
|---|---:|
| 输入文档 / tokens | 190,770,112 / 69,149,518,983 |
| 完整内容重复组 | 55,478 |
| 排除的非代表文档 / tokens | 63,258 / 70,489,686（0.1019% tokens） |
| 逻辑视图文档 / tokens | 190,706,854 / 69,079,029,297 |
| 结构异常隔离候选 | 1 篇 / 326 tokens；尚未从逻辑视图排除 |

精确重复主要来自 `cross/ppiref`：61,766 篇 / 66,390,536 tokens。其余来自 `cross/pes2o_abstract`（731 篇）、`cross/pubmed`（748 篇）和 `molecule/all`（13 篇）。每条被排除的文档都有确定的代表 ID，原分区、行号、来源行与 metadata 状态保存在 provenance 表中。核验没有缺失代表，且这些排除项未承载 v3 已建立的 293,669 条 DNA–RNA 来源注释关系。唯一隔离候选的索引错误为 `invalid_smiles`，需复核是否为来源错误或解析器覆盖问题。

产物位于 [`20261016T194000Z_cpt_cleaned_candidate_v1`](/nas/nas7/AI4AI/experiments/cpt_data/20261016T194000Z_cpt_cleaned_candidate_v1)：`exact/logical-cleaned-view.json` 描述清洗规则，`exact/exact-exclusions.parquet` 是排除 delta，`exact/duplicate-members.parquet` 保留所有组成员与来源映射，`exact/quarantine-candidates.parquet` 仅供审查；[`exact/report.md`](/nas/nas7/AI4AI/experiments/cpt_data/20261016T194000Z_cpt_cleaned_candidate_v1/exact/report.md) 和 [`exact/audit.md`](/nas/nas7/AI4AI/experiments/cpt_data/20261016T194000Z_cpt_cleaned_candidate_v1/exact/audit.md) 给出统计与审计。

**2026-10-16 21:40 UTC 更新：** 四节点修正版规范化与全局实体合并均已完成，后台任务状态为 `complete`，产出 [`combined-report.json`](/nas/nas7/AI4AI/experiments/cpt_data/20261016T194000Z_cpt_cleaned_candidate_v1/combined-report.json)。全局得到 154,285,216 个规范化实体 ID 和 157,395,078 行身份映射；293,669 条 DNA–RNA 来源关系均完成重映射。详见 [规范化完成报告](/nas/nas7/AI4AI/experiments/cpt_data/20261016T125804Z_cpt_entity_normalization_v4/completion-report.md)。组合、质量评分、细粒度跨视图压缩和课程顺序仍未完成，因此本版 `training_ready=false`。
