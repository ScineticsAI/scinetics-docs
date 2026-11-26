# 通用能力保留数据：L1–L4 首版建设

状态：**L1/L2 列明范围完成，L3/L4 限域研究首版已发布**。2026-11-07 21:40 UTC，独立 agent 对实际 READY 回执和全部目标回读通过；用户人工验收尚未进行。任务起点为 17:30 UTC，已先完成约 10 分钟方案核对；验收截止为 2026-11-08 03:30 UTC。承接方案 B 调研，本轮未做 CPT、未启动训练。

用户已明确：今晚先交付通用能力保留 L4，科学数据保留独立接口；绑定冻结的官方 Qwen3.5-4B tokenizer/模板；用途为内部非商业研究，可纳入明确 NC 许可数据。授权范围为 node-3/7/12/16 的空余 CPU、内存和 GPU；可使用代理，但本次总网络传输不得超过 1 TB。本任务不授权抢占其他用户资源或改动现有科学生产数据。

## 当前交付与验收入口

本次交付的是**数据链路和监督格式的技术试点**，不是完整能力保留训练语料，也没有模型效果结论。正式入口是[研究首版发布回执](/nas/nas3/users/wzc/datasets/retention-v1/20261107/releases/retention-sft-pilot-v1-r3/release.json)；[固定验收包说明与读取命令](/nas/nas3/users/wzc/datasets/retention-v1/20261107/releases/retention-sft-pilot-v1-r3/README.md)包含各层位置、许可和复查边界。READY 仅覆盖该回执列明的 37 个 parent，底层不可变 manifest 保留其构建时的待审状态。

| 对象 | 已核验范围与结果 | 正本产物 |
|---|---|---|
| L1/L2 通用库存 | 13 个来源发布物、57 个文件单元、3,519,862 条来源记录；按各文件已安装范围保真与字段回放，不代表上游全库或独立任务数 | [独立库存目录](/nas/nas3/users/wzc/datasets/retention-v1/20261107/catalogs/retention-inventory-v2.json)；50 个 conversation-v3、3 个 conversation-v4、4 个 task-reference-v1 活动视图 |
| L3 筛选 | 37 ADMIT、281 REJECT、3,519,544 HOLD；完整库存对账，37 个 parent 都有逐条 agent 内容审阅 | [L3 v2 manifest](/nas/nas3/users/wzc/datasets/retention-v1/20261107/l3/retention-pilot-v2/manifest.json)、`parents.jsonl`、`inventory-decisions.parquet` |
| L4 训练划分 | train：34 个 parent、40 条序列、38,483 输入 token、11,553 监督 token | [L4 manifest](/nas/nas3/users/wzc/datasets/retention-v1/20261107/l4/retention-pilot-v1/manifest.json)及 `train/bucket-8192/part-00000.parquet` |
| L4 验证划分 | validation：3 个 parent、3 条序列、582 监督 token；默认读取不进入训练 | 同一 L4 的 `validation/`；默认 `iter_parent_groups()` 仅 train |

37 个 parent 包含 18 个通用对话、17 个数学/代码、2 个模拟工具对话；共 43 个 assistant 目标。最长完整前缀为 4,216 token，实际均在 8K 桶，无截断、无 packing。每个原 assistant 目标监督一次，同 parent 全部前缀同 split；输入中的重复历史只作为 masked context 计账，不当新任务。官方模板可能移除后续 user 之前的旧 reasoning，当前目标的原 reasoning 在自己的前缀中保留。

训练监督 token 的实际配比是**通用 56.07% / 推理与代码 17.93% / 工具对话 25.99%**。验证集未计入该分母；40/35/25 仍是设计目标，本次未用重复曝光凑比例。tokenizer/模板绑定官方 revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`；尚未绑定实际后训练权重，科学专用输入清单为空。

独立审计分别[回源重建全部 37 个 parent 并核对完整库存](/nas/nas8/users/wzc/audits/retention-build-20261107/audit/l3-pilot-v2-independent.json)、[逐条核对实际 token/labels/offsets](/nas/nas8/users/wzc/audits/retention-build-20261107/audit/l4-pilot-independent.json)，以及[用正式 READY 与固定 reader 回读全部 43 个目标](/nas/nas8/users/wzc/audits/retention-build-20261107/audit/ready-release-independent.json)。[最终限域发布审计](/nas/nas8/users/wzc/audits/retention-build-20261107/audit/final-release-attestation-r3.json)绑定数据、包和 reader 哈希；审阅主体为 AI agent，未冒称用户人工验收。

### 一个真实 GSM8K 记录在四层的样子

固定的官方训练划分中，原始序号 4198（从 0 起）的 `gsm8k:4198` 已进入 train。它演示数据形态，不额外计作新样本。

| 层 | 保存的具体对象 | 格式 |
|---|---|---|
| L1 | 原始 `question` 与 `answer` 所在 JSONL 行的完整字节，连同来源、revision、记录 ID、序号和索引 | Parquet 中的 `raw_record` 二进制字段；保留原换行 |
| L2 | `task_key=gsm8k:4198`、问题/参考答案哈希及类型；`evidence` 指向原字段 | `objects.parquet`、`evidence.parquet` |
| L3 | 原问题映射 user；唯一 `####` 前文映射 assistant reasoning，后文最终值 `480` 映射 content；保留字符/UTF-8 跨度、原值哈希、task_group 与 train 划分 | `parents.jsonl`；不是新生成的解题过程 |
| L4 | 110 个 input_ids，前 44 个位置 labels 为 -100，后 66 个监督 token 包含 reasoning、最终值及 EOS | `train/bucket-8192/part-00000.parquet`；带 labels、loss_mask、offsets 和 parent 血缘 |

L2 已拓展为通用语义与关系：消息、轮次、调用/结果、动作、任务和环境引用均可作为对象，并保留字段证据。运行计划、规则、许可、验证器和环境依赖留在 manifest 的引用与回执中；不再把 P3“依赖层”算成第五个数据层。原有 55 个科学生产数据组和其目录本轮未改动，新库存由独立 retention registry 管理。

### 规则修正与本轮边界

- MBPP 108 个保护评测 ID 被排除；进一步发现不同 ID 的同题别名 625/779，及共享测试的近题 756，均未入选。代码最终只保留经隔离原给测试与逐条 agent 语义复核的 746；783 的第三方代码权限未核，继续 HOLD。
- 重复 JSON 参数键不再被静默覆盖：SWE 三个失败分片按 v4 规则重建，4 个歧义调用保留原文并隔离。任务清单、失败轨迹及未经环境重放的终端/SWE 示范均不当 SFT 正例。
- L3 v1 曾把 tokenizer 返回字典的长度误计为 token 数，已作废；正确版本为独立重建的 L3 v2。正式数据的 43 个真实长度、EOS 与用户/tool/历史 assistant 的零监督均已回验；验证器逐 token 重算词表大小的性能问题也已修正，不改已编码数据。
- 基础筛查固定 138 个本地通用、agent、科学输入文件。TB4 原先在 node-7 无题文；在 node-3 找回 66 份 instruction 后，全部与官方计划逐文件 SHA 相符，已在共享审计位置冻结并[独立补查 37 个 parent，0 命中](/nas/nas8/users/wzc/audits/retention-build-20261107/audit/tb4-supplement-summary.json)。题文仅作 held-out 保护，不进入训练包；不宣称语义改写、序列同源、分子图或 patch 等价检测完备。

用户已允许处理后回收原件，但本轮**暂存原件未删除**：首次用户验收和后续逐文件消费者/保护条件核验仍可使用它们。原生 Parquet 只承诺表的类型、顺序、值及 metadata 保真，不承诺原容器字节重建；JSONL 则按原行字节恢复。新任务的网络台账累计测得正文 11,574,767,603 字节；保守预留 42,566,558,948 字节（含失败重试及远程研究工具不可观测流量的预留），低于 1 TB 上限。数据处理优先在靠近 NAS3 的 node-7 使用 CPU，未为本任务启动模型训练或占用 GPU。

## 交付与验收

交付保留池首版，不伪装成完整“科学 60%＋保留 40%”配方。池内通用/推理/工具 agent 的 40/35/25 是设计目标，实际份额以通过准入的监督 token 计算；不足的类别明确记录缺口，不用失败轨迹、重复或未授权数据填数。初版不承诺固定条数，以合格数据和可复现链路为验收对象。

1. **L1 来源记录**：已有内容样本全部登记；适量扩充固定 revision 的来源。原生 Parquet 保留 Arrow 字段、原生类型、嵌套和空值、行序、原 schema/metadata、来源哈希，独立复读比较。JSONL 保存原行字节及换行，可逐字节恢复。来源记录、任务、示范轨迹、环境附件分别分类。
2. **L2 语义与关系**：新增通用对话、问题与解答、工具调用、agent 任务与轨迹适配。保存轮次、角色、调用与响应关系、结果依据、source-family/task/episode 分组、许可范围、质量问题和 L1 字段证据。模拟观察、来源成功标签、独立执行验证分别登记。
3. **L3 任务与样本**：从 L2 选择许可用途相容、内容有依据、完整、去重并通过指定 benchmark 隔离的子集；所有候选必须对账为入选/待审/拒绝。原题分组再划分，不按行随机拆分；同题最多一个主解，额外互补解需独立理由。任务清单不作为 SFT 示范。
4. **L4 训练交付**：官方 Qwen3.5-4B tokenizer revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`；实际模板和 tokenizer 哈希绑定。保存 token、offsets、assistant 监督范围、样本血缘、类别统计、配方与读取验证。首版不 packing、不截断，8K/16K/32K 按完整渲染长度分桶，超过预算隔离；长度不作难度标签。科学输入清单为空并明确缺席。用户实际后训练权重未绑定，不宣称模型效果。

## 执行顺序

| 时间预算（起点后） | 工作 | 进入下一步的依据 |
|---|---|---|
| 0–10 分钟 | 阅读、用途澄清、存储与资源探测、独立方案审计 | 冻结协议、预算、来源与停止条件 |
| 10–90 分钟 | 工程骨架、现有样本 L1/L2 小范围试运行、独立恢复与回源检查；并行下载已冻结来源 | 小范围逐字段/字节保真和反例检查通过 |
| 1–4 小时 | 扩大 L1/L2，按来源修正规则、覆盖/失败对账；冻结污染参照与许可策略 | 来源级技术验收及缺口明确 |
| 3–7 小时 | L3 筛选、独立内容/验证审查、跨源与 benchmark 分组隔离 | 首版准入清单被冻结 |
| 6–9 小时 | L4 编码、监督边界与读取恢复核验，独立发布审计 | 技术验证、使用范围与不覆盖项均可回查 |
| 最后 1 小时 | 停止扩大范围，修复发布阻断或隔离失败来源，整理验收材料 | 明早可直接读取的不可变发布与审计报告 |

上述为预算，不代表已经完成。优先取得一个真实可用的首版；若提前闭环则先冻结发布，剩余时间只处理有价值的缺口，不重跑已通过工作填满资源。

## 来源、资源和流量

- 第一批来源：现有 810 行研究样本及任务/附件；原冻结调查包保持不变。增量优先 Tulu（约 1.41 GB）、Dolci（约 3.06 GB）、Nemotron（两个 JSONL 共约 5.79 GB）；推理、终端/仓库轨迹按实际门槛和剩余时间扩充，不整包无筛选放入训练。
- No Robots 的明确 NC 许可可按内部非商业研究路径审查；用途限制写入 L3/L4。Evol 种子 NC 与派生许可冲突、原题权利链不清、缺来源映射等仍隔离，不以用户正常使用授权替代发布方授权。
- 大数据优先放到 H100 存储域 NAS3 的独立目录。实际挂载指向 node-7；本轮按实时资源、存储位置和吞吐安排，不假设路径数字等于本地计算节点。CPU 数据处理先行；GPU 仅在确有独立验证/推理任务且完成隔离与模型身份检查后使用，不启动训练。
- 所有 HTTP/代理请求共用持久化加锁预算台账，预留请求上界，记录实际传输与失败重试。硬上限 `1,000,000,000,000` 字节，保守停止线 `900,000,000,000` 字节，预留协议开销和统计误差。禁用绕过预算台账的下载器自动重试。
- 下载原件、L1/L2、L3、L4 分离；来源版本和内容寻址用于恢复续跑。配置和日志不写凭据。磁盘低于预留、来源哈希变化、覆盖对账失败、未知代码无法隔离等情况停止对应分支，保留失败记录。

## 删除门槛

用户允许处理后删除原件。本轮只考虑删除**新下载的暂存原件**，且须同时满足：源文件实际 SHA 与冻结声明一致；独立程序全量复读原件与 L1；原 schema/metadata、行数、行序、空值和嵌套字段保真；L2 字段证据可从新 L1 回放；当前任务消费者不再依赖暂存路径；独立审计确认。先做小文件删除试点，再按来源清单删除并保留逐文件回执。

原生 Parquet 的验收是原生表逐值保真，**不声称可以重建原 Parquet 容器字节**；JSONL 则验原行字节重建。保留来源 README/LICENSE/NOTICE、schema、footer 元信息、哈希与删除回执。冻结 survey 包、保护清单中的对象、其他人的原件和现有科学生产数据均不删除。

## 独立审计与证据

审计 agent：`/root/overnight_audit`，已于 17:30 UTC 启动。每 600 秒检查方案、实际产物和门槛；风险通过协作消息反馈，能在授权内修复的协调修复，需进一步授权的隔离跳过。首轮已检查范围、许可、任务/轨迹区别、删除与容器字节边界。

- 运行与审计：[retention-build-20261107](/nas/nas8/users/wzc/audits/retention-build-20261107/)。
- 代码拟放：`/nas/nas8/users/wzc/code/scinetics-data/ops/retention_v1/`，独立新增，不覆盖旧管线。
- 初始资源探测：[resources-initial.json](/nas/nas8/users/wzc/audits/retention-build-20261107/resources-initial.json)。

## 当前未解决项

初版训练仅 11,553 监督 token，规模不足以替代完整保留语料；其余库存仍按理由 HOLD/REJECT。后续须扩充经过逐条内容复核或独立客观验证的数学、代码与工具/终端任务。[工作树默认污染收集器已纳入共享 TB4 66 题文](/nas/nas8/users/wzc/audits/retention-build-20261107/protection-collector-update-v1.json)，未来每批候选仍须重新筛查，不能继承本次 37 个 parent 的零命中结论。模拟工具观察不等于环境执行成功；代码验证仅覆盖原给测试，未打包完整宿主标准库镜像。本轮没有 RL-ready 环境交付、科学 SFT、实际权重绑定或模型保留效果测量。任何扩充都需新版本准入与发布审计，不能把已安装库存批量改成 READY。

## 执行记录

截至 **2026-11-07 18:06 UTC**：

- 首批 23 个固定版本文件（Tulu、Dolci、Nemotron）共 **10,261,301,579 来源字节**下载完成，逐文件实际 SHA-256 与冻结 LFS 声明一致。首轮 node-12 下载失败且正文传输为 0；原因是使用了不适合当前受控会话的直连/旧代理方式。失败回执保留于 `attempts/download-001/`，预算预留未退。第二轮在控制会话默认受控出口下载到 NAS3；未改系统路由或防火墙。
- 11 个既有 JSONL 样本文件、810 条原始行的 L1 全量字节恢复、身份与索引检查通过。独立审计 agent 另行全量复读并做 33 次点查通过，见 `audit/sample-l1-independent.json`。冻结 survey 包未修改。
- 原生 Parquet 先以真实来源前 2,048 行和一个 3 行边界夹具试运行；嵌套、Unicode/U+2028、最大 uint64、空值、二进制、NaN 与负零均通过。Arrow 默认相等判断对 NaN 不适用，独立验证器改为在相同空值掩码下比较浮点位模式。夹具与生产来源分开，不计入训练数据。
- 样本 L2 的 v1 先通过字段回放；审计发现工具关联与非文本处理缺口，保留 v1，新增 v2 规则及独立检查：legacy 调用仅安全 AST 解析、不执行；native 调用和响应建立显式或唯一紧邻推导关系；参数/身份/任务定义独立重算；非文本需要专用适配，不能静默丢弃后入选。v2 的 810 行字段证据回放通过，尚不表示内容或训练准入。
- L1 批处理位于 node-7，资源执行器 run `retention-l1-bulk-20261107T1759`，8 CPU 配额、4 个实际 worker、48 GiB 内存上限；18:01 已验证 22 文件、3,110,483 条来源记录，等待最后一份 Nemotron 完整文件。
- L2 v2 批处理于 18:06 在 node-7 启动，run `retention-l2-bulk-v2-20261107T1806`，16 CPU 配额、8 个实际 worker、96 GiB 上限。执行使用独立冻结的 `runtime-code/<bundle>/`，后续改规则不修改运行中的代码。L3/L4 尚未准入或发布，未删除暂存原件。
