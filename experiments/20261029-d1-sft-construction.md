# D1 SFT 来源内资料卡：12 小时连续构造与监控

**状态：六段标准字段来源已构造完，新增原始报告值来源段持续构造；2026-10-29 12:58 UTC 观察。** 首条任务于 12:28:57 UTC 启动，监控与最终审计计划至 2026-10-30 00:28:57 UTC 以后。目标是让已验来源内字段持续转成可读的 SFT 候选，并把缺口逐条标在样本上；训练 READY 另行验收。执行代码位于 `/nas/nas8/users/wzc/code/d1-sft-data-survey/construction/`，运行证据位于 `/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/`。

[六类来源内候选的可读样例](/nas/nas8/users/wzc/code/d1-sft-data-survey/construction/preview.md)包括 CHEMBL25 小分子卡、Swiss-Prot 蛋白卡、Rhea 反应卡、MassBank 谱图卡以及 ChEMBL 标准字段和原始报告值观测卡；它们展示格式和问题码，不代表训练准入。

## 问题与方案

问题：放宽候选生成门槛后，能否从冻结的 ChEMBL 37 本地 SQLite 连续构造大量来源内小分子资料卡，并在不把候选跨库关系写成事实的条件下记录质量和吞吐？本轮只覆盖小分子来源内字段，不把它的数量充作蛋白质、核酸或工具轨迹覆盖。

- **输入与单位：** ChEMBL 37 `molecule_dictionary`、`compound_properties`、`compound_structures`，每个 `molregno` 为一个候选父对象。按 `molregno` 单调扫描，每批最多 5,000 条输入。数据库路径、大小和修改时间在 `run.json` 冻结。
- **生成：** 对具有 ChEMBL ID、Canonical SMILES 和分子式的行生成一张中文详细资料卡；每第 5 个 `molregno` 再生成一张简短卡。原字段及本地 SQLite 行键逐项写入 `claim_evidence_map`；没有的字段不补写。没有必需字段的行记录 `REQUIRED_SOURCE_FIELD_MISSING`，继续扫描。
- **状态：** 每条样本标 `CONSTRUCTED_WITH_FLAGS`，并明列许可、split/污染和独立复核尚未完成。它们是未编码候选，`training_ready=false`。ChEMBL 来源内字段不证明药理活性或临床用途；不与 PubChem CID 候选桥自动合并。
- **停机条件：** 计划运行约 12 小时；来源扫完即停止生成，但监控继续到截止。输出累计达到 20 GiB 或 NAS8 空闲低于 150 GiB 时停止生成并记录容量原因。生产进程异常最多重启 3 次；连续两次 10 分钟检查无新批次时重启。系统性错误记录问题回执，不把未审批次升为 READY。
- **监控：** 每 600 秒写一条心跳：累计输入、独立父对象、生成样本、缺字段行、输出字节、进程状态、剩余空间、最新分片 SHA/JSON 行数和一条原库键回查。每批 manifest 绑定文件 SHA 与守恒；重启从最后完整 manifest 续接，不重复计数。

主指标为每小时新增候选样本和独立父对象、完整分片数及失败/缺字段率；质量指标为最新分片结构校验、原库键复核及问题码分布。小样本试运行已处理 55,000 个原表行，生成 65,560 条候选、54,707 个父对象，跳过缺字段 293 行；最新批次结构与键回查 `PASS_SCOPED`。这是入口试跑，不代表 12 小时结果或训练准入。

## 并行蛋白来源任务（12:32 UTC 协议追加）

为覆盖第二种科学表示，增加独立的 Swiss-Prot 来源内蛋白卡构造，不合并 ChEMBL 与蛋白身份。输入是已验的 4,209,346,516 B 原始 DAT，按原文件字节顺序和 `//` 记录边界扫描；每批最多 2,000 条原记录。解析 accession、条目名、来源名称、基因、物种、Taxonomy ID、序列长度和原序列；序列长度不符或记录缺失时写 issue 行并继续。每个合格 accession 生成一张详细卡，每 5 个合格父对象增加一张简短卡；长于 1,024 aa 的序列只展示并标明前 100 残基。每条样本绑定原 DAT 字节区间及原记录 SHA256，不转写未经核实的功能或预测结构。与分子任务相同，样本状态为 `CONSTRUCTED_WITH_FLAGS`，按 10 分钟心跳核最新分片与一条原 DAT 记录重放，训练准入另验。代码为 `swissprot_cards.py`，独立运行证据位于上述审计目录的 `swissprot/` 子目录。

## 谱图、反应与实验观测追加（12:35 UTC 协议修订）

前两条来源内任务在数分钟内扫完。为补模态，追加 MassBank 2026.03 的 **NIST MSP 单一视图**及 Rhea 142 原始反应 SMILES TSV；两者各按原文件字节区间和 SHA 绑定记录，异常行写 issue 账本，生成任务不因单条失败停下。MassBank 保留前体、极性、仪器和峰表；输出列出强度最高的最多 5 个峰，不据谱图自动确认跨库分子身份。Rhea 仅描述原始左右侧 SMILES，不推断系数或配平。代码为 `extra_modalities.py`，运行证据位于 `massbank/` 和 `rhea/`。

另追加 ChEMBL 来源内**实验观测卡**：按 `activity_id` 扫原表，保留 `standard_type`、比较符、原值、单位、assay ID、来源目标与最多 500 字的原测定说明。仅当标准化标志为 1、记录未标潜在重复且测定核心字段齐全时生成；其余原行写问题账本。`data_validity_comment` 存在时仍生成候选，但加专门问题码。每条按化合物 `molregno` 绑定父对象，不能把单条实验值推广为普遍药效。输出上限 12 GiB、NAS8 空闲底线 150 GiB；每 10 分钟监控分片及原库键，持续到共同截止。代码为 `chembl37_activity_cards.py`，证据位于 `activities/`。

## Attempt 与修复

12:42 UTC，联合监控首次发现 MassBank 谱图样本的原记录字节范围包括分隔空行，而样本记录 SHA 只覆盖非空记录行；原件重放因此失败。已将首版输出保存在 `massbank-attempt1-hold/`，不纳入当前候选计数。修订解析器使样本 `byte_range` 严格对应参与 SHA 的原记录内容，重新生成 `massbank/`；其余来源不受这一边界错误影响。新分片须在独立回放及完整分片审计通过后计入最终结果。

12:43:40 UTC，NAS8 的 ChEMBL 实验观测任务在预设的 12 GiB 输出上限停止，已扫 4,575,000 条原表行，生成 3,367,818 条候选、跳过 1,207,182 行；最后 `activity_id=5101653`，原分片和进度保持冻结。此为**容量停止**，不是来源扫完。[NAS1 续建回执](/nas/nas1/shared/wzc-d1-sft-activities-20261029/continuation.json)绑定原进度 SHA 与上述最后 ID；12:44:47 UTC 在同机 NAS1 从 `activity_id>5101653` 继续扫描，输出上限 100 GiB、NAS1 空闲底线 2 TiB，共用 00:28:57 UTC 截止。续建输出独立位于 `/nas/nas1/shared/wzc-d1-sft-activities-20261029/`，原/续两段按 ID 不重叠，动态量见[续建进度](/nas/nas1/shared/wzc-d1-sft-activities-20261029/progress.json)。

12:45:10 UTC，[联合健康检查](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/campaign-heartbeat-latest.json)对分子、蛋白、Rhea、修订后的 MassBank 和两段实验观测的最新分片、来源状态及原件样本回放均为 `PASS_SCOPED`。`d1-sft-campaign-monitor-20261029.service` 将每 10 分钟写入同一路径及 `campaign-heartbeats.jsonl`，直至共同截止。此范围不替代全分片独立审计或训练准入。

12:47:44 UTC，[首段独立完整分片审计](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/independent-audit-initial.json)为 `PASS_SCOPED`：分子 3,476,962、蛋白 690,898、Rhea 36,552、修订后 MassBank 139,006、NAS8 实验观测 3,367,818，合计 **7,711,236 条未编码候选**。审计逐分片复读 JSONL 与 SHA、核输入/生成/跳过守恒、逐样本检查可见字段的证据映射，并按分片抽一条原件重放；这仍不是全量逐事实独立科学评审。NAS1 实验观测续段当时还在增长，不在此首段分母；完成后另做含续段的最终审计。

12:52 UTC，NAS1 续段已扫到 ChEMBL 原表最大 `activity_id=29331268`，累计处理 19,952,044 行、生成 6,377,042 条候选、跳过 13,575,002 行。原/续两段合计覆盖 **24,527,044 条** `activities` 原表行，生成 **9,744,860 条**观测候选、跳过 14,782,184 行，按行守恒。加上分子、蛋白、反应和谱图，当前六段总计 **14,088,278 条未编码候选**；该数不表示 14,088,278 个独立科学事实或训练样本。六段最新分片均通过[联合检查](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/campaign-heartbeat-latest.json)范围；六段[全分片独立审计](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/independent-audit-preliminary.json)于 12:59 UTC 通过 `PASS_SCOPED`，覆盖 14,088,278 条候选、全部分片 SHA/JSONL/守恒和每分片一条原件字段回放。新增原始报告值段将在截止后纳入七段最终审计。

12:57 UTC，检查被标准字段筛选跳过的实验记录发现，许多行仍保留 ChEMBL 原始 `type/value/units`。新增独立的 **原始报告值观测** 数据流，按 `activity_id` 扫原表；仅选择未进入标准字段候选且有来源化合物 ID、assay ID、原始类型/数值/单位的行，避免与原/续段重复。逐条记录 `STANDARD_OBSERVATION_GATE_FAILED` 及实际原因，例如标准标志、缺比较符、缺标准值或潜在重复。原始报告值不能被当作已准入的标准化值。[实时进度](/nas/nas1/shared/wzc-d1-sft-raw-activities-20261029/progress.json)位于 NAS1，同样每 10 分钟检查、同一截止。首次试跑的标记语义不够精确，已保存在 `wzc-d1-sft-raw-activities-20261029-attempt1-hold/`，不纳入当前候选；12:58 UTC 用 `v2` 规则重建。来源扫描结束后，将自动执行[原始报告值全分片审计](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/independent-audit-raw-preliminary.json)。

已启动 `d1-sft-finalize-20261029.service`：共同截止后等待生产监控落盘，再对七段全部分片及每分片一条原件字段重放执行[最终独立审计](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/independent-audit.json)，写[最终回执](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/final-receipt.json)。最终回执还会核对联合心跳的数量、最长间隔不超过 15 分钟，以及截止时的最终心跳。若任务未形成终态或任一检查失败，回执写 `HOLD_FINAL_AUDIT`，不宣称通过。许可、独立科学评审、跨任务父对象去重与训练/评测划分即使运行通过也仍是单独准入项。

## 验收边界

运行结束后核对 `run.json`、`progress.json`、每批 manifest/问题行、`heartbeats.jsonl` 和 `final-monitor.json`，按输入行、父对象和样本分别报分母。若没有完成许可、原件级独立答案复核、旧 SFT/评测污染及按父对象划分，全部继续是候选；不要把运行成功或 `PASS_SCOPED` 写成第 05 层 READY。下一次生产准入可从固定分层抽样和逐来源许可审查开始。
