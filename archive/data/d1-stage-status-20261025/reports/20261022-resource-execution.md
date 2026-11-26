# D1 资源执行记录：2026-10-22

本轮使用 cluster-resource-executor；只处理原始数据，D0 回连不在范围内。Codex 编写和检查管线，原始数据处理由规则程序、RDKit 和本地 Qwen 执行。

## GPU 检查

按 NVIDIA 的 0 起始编号，pro5000-3 GPU5 多次检查均为 0 MiB、0% 利用率，没有可停止的计算任务。GPU6 显示 99–100% 利用率但 0 MiB、无可归属计算进程；原因未确定，读取内核日志的 sudo 不可用。GPU6 排除新分配，未执行 GPU reset，也未误停 GPU0–3 服务。

既有 Qwen3.5-27B TP4 服务位于 GPU0–3。PMC recovery 启动后一次采样利用率分别81%、77%、87%、66%；这不是长期平均或最优吞吐证明。监控服务 cluster-resource-watch.service 每60秒探测全部8节点，普通 Python 执行，不调用模型。监控并不自动给所有空闲卡分配任务。

## CPU：BindingDB

node-12 使用32核完成8,984,698,089字节原始TSV遍历及关系投影，3,237,052条物理记录，3,226,651规则通过、10,401隔离。完整运行47.46秒。保留多靶标链、实验终点、不等号、单位、原始字节和溯源；不同终点不合并。原始文件包括5个空白行和1个NUL损坏行，均隔离。跨来源身份与实验质量验收仍待完成。

产物目录：`/nas/nas7/AI4AI/experiments/data/20261022_bindingdb_relations`。`production/query.duckdb` 可查询 observations；方案、冻结代码、全源SHA、隔离统计和release-manifest均在该目录。32进程不是已证明的最优配置，短基准因不足30秒未通过优化器验收。

## GPU：PMC 待复核记录

既有豆包支路的引用证据拒绝率超过10%门槛，因此保持暂停，不降低质量门槛。另建独立本地恢复试验，选择原队列 failed/partial 记录，生成1,065个最长6,000字符视图，记录父任务、原始记录和全局偏移；旧结果不覆盖。视图边界可能损失上下文，不宣称完整召回。

使用现有严格 segment/occurrence 验证器和固定 Qwen revision。先32请求、8并发；每批失败率不高于20%才继续，后续128请求一批、32并发。该门槛衡量整请求证据有效性，不等于豆包逐mention门槛，也不等于科学准确率。有限队列、一条一次尝试、磁盘至少50GiB、STOP文件可停止。

方案和产物：`/nas/nas7/AI4AI/experiments/data/20261022_pmc_local_recovery`。服务名 `pmc-local-recovery-20261022.service`；实时状态以 `state.json`、`queue.sqlite` 和 `observations.jsonl` 为准。输入读取在H100存储域，通过既有服务隧道调用Pro推理，无路径跨池混用。

子 agent 负责后续有界CPU管线：Ensembl gene—transcript—sequence关联。资源加量以真实待执行队列、质量门槛和有效吞吐为依据；尚未宣称全部空闲CPU/GPU已吃满。本页仅位于内部docs，不同步到open_docs。

## 独立任务池监督进程

新增3个常驻systemd用户服务，均每60秒只读检查，不调用模型API：

| 服务 | 范围 |
| --- | --- |
| `d1-pool-supervisor@cpu` | 当前资源扩展批次、BindingDB、Ensembl状态与进度 |
| `d1-pool-supervisor@gpu` | PMC本地恢复队列、worker服务状态、集群资源快照时效 |
| `d1-pool-supervisor@api` | PMC豆包队列、暂停状态、请求数与已记账token |

原有`cluster-resource-watch`继续监控8节点。新监督服务崩溃时systemd会重启监督程序；不会重启数据任务、绕过质量暂停、自动扩大数据范围或调用Codex。这是任务池状态监督，不是自动修复调度器。新增任务须显式登记到监督脚本或经过验证的版本适配器。

2026-10-22 23:31 UTC，CPU实例通过独立版本适配器接入PubChem候选登记，新增`tasks.pubchem_candidate`，显示354/359、五来源余1,343,187条；旧`expansion`352/359及过期告警保留。每轮核验固定登记及引用回执摘要，失败不沿用成功计数；60秒频率、GPU/API入口和Codex外部窗口不变。原脚本与生产metadata冻结，本轮新增解析和模型调用0。测试、失败证据和部署核对见[监控接入](../../../experiments/records/20261022-pubchem-monitor.md)。

状态文件位于`/nas/nas8/users/wzc/.local/state/d1-pool-supervisors/{cpu,gpu,api}/latest.json`，历史为同目录`observations.jsonl`（16MiB轮转）。告警写入状态和systemd日志，没有向外部聊天或邮件发送通知。当前完成、暂停、失败分别呈现；运行中30分钟无可见进度、监控快照过期、磁盘低于50GiB会记告警。粗粒度进度告警仅供诊断，不证明进程卡死。

PMC本地试验已触发质量暂停：32个请求中13个通过、19个失败，剩余1,033个pending。本地Qwen服务仍可用，但本队列不会自动续跑；需定位失败原因、形成新版本方案后再验证。API支路同样保持质量暂停。

## 用户授权的8小时Codex定期监督

用户随后明确要求周期性启动Codex进行诊断和推进。已验证本机`codex-cli 0.155.0`通过现有ChatGPT登录可正常完成一次READY检查，并实际启动首轮监督会话。

- 窗口：2026-10-22 17:52:57 UTC 至 2026-10-23 01:52:57 UTC（北京时间10月23日01:52至09:52）。
- 每30分钟一轮，首轮立即开始；每轮最多20分钟，串行、最多16轮，不补跑错过的时段。账户额度或服务故障可能导致某轮失败，运行日志据实记录，不保证16轮都成功。
- 服务：`d1-codex-supervision.service`。常驻调度器为普通Python，等待时不调用模型；实际Codex轮次消耗Codex额度。
- 每轮读取CPU/GPU/API监督状态、资源快照、验收清单和上轮报告，只做有界监督、代码修复与试验推进。禁止Codex逐条清洗、打标；不新建无限agent链；不覆盖质量暂停、不提高API预算。生产数据处理仍由规则、RDKit、已部署模型或授权豆包执行。
- 调度器锁防重入，启动前记录时段，重启后不重复已登记轮次；到截止时间结束当前监督agent，不延长8小时窗口。普通数据worker按各自托管和STOP规则运行，不因监督窗口结束而统一停止。
- 状态、固定提示词与窗口：`/nas/nas8/users/wzc/.local/state/d1-codex-supervision/`。每轮`runs/NN/`保存`events.jsonl`、`stderr.log`、`summary.md`（成功输出时）、`result.json`，agent可另写`notes.md`交接。
- 停止后续轮次并结束当前轮：在该目录创建`STOP`文件；或运行`systemctl --user stop d1-codex-supervision.service`。不会停止其余只读监控服务。

此机制为本机systemd调度Codex CLI，不是聊天会话自动醒来，也不会自动向本聊天或其他人发送消息。时间窗口边界与错过时段跳过逻辑已做断言验证，首轮进程及thread.started已核实。
