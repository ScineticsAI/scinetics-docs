# PubChem 候选登记的只读监控接入

状态：**2026-10-23 09:32 UTC，CPU 自动监控已切换到固定 v10 回执**，显示359/359来源、124,664,206条候选记录、42,525条需复核；旧生产352/359单独保留。v9 接入及其历史结果见下文。新增解析与模型调用均为0；全部仍是 candidate，未验收化学身份或 D1 准入。

## 问题与判断标准

2026-10-22 23:23 UTC，CPU 监控仍呈现旧生产352/359、7个BUILDING；v9登记已经是354/359。任务是让自动监控明确区分旧生产快照、有效候选登记、查询覆盖和待续范围，不能把BUILDING直接解释成活跃worker，不能把candidate升级为身份确认。

成功要求：固定v9登记、登记回执、独立消费审计及闭合审计的摘要全部匹配；359来源去重、逐来源计数及总分母闭合；两恢复来源查询覆盖与回执一致；错误、缺失或摘要不符时拒绝候选计数并告警。旧生产与已暂停PMC计数不改写。

## 协议 v1

- 只读输入位于`h100-nas`：`20261022_pubchem_eof_v9/registration/`、其审计及登记中引用的来源回执。不会读取SDF原文、模型输出正文或凭证。
- 保存当前监督脚本、服务参数、CPU/GPU/API快照及资源摘要，核实原文件被哪些worker使用。原脚本冻结，新代码放独立版本目录，先测试后接入CPU实例。
- 固定输入测试与反例测试覆盖摘要损坏、缺失文件、重复来源、存储域错误、candidate标记丢失、分母不闭合、查询覆盖不一致和旧生产/候选口径分离。验证新监控不能触发重试或模型请求。
- 只替换CPU只读监控入口，继承原每60秒观察、日志轮转、磁盘门槛与告警。GPU/API入口、外部Codex调度的窗口/频率/授权、生产代码/metadata、数据任务均不改。未通过测试不接入；接入后检查最新JSON与服务状态。
- 本机轻量元数据核验；不申请GPU、不启动数据worker、不新增持久在线服务。观察记录按UTC记录，执行上限为本轮20分钟。
- 本轮新增解析、模型/API请求均应为0。接受条件只涉及监控元数据完整性；旧352完成来源继承历史回执，不重审原始记录或生物身份。

实验产物目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/`。操作性变更沿用同一记录，失败attempt保留；不同登记版本必须显式更新摘要绑定，不能自动追随任意目录。

## 结果与决定

| 口径 | 本轮核验结果 | 边界 |
|---|---|---|
| 旧生产 | 352/359，123,190,624条，41,676条needs_review，7个历史BUILDING | 原快照与告警保留，BUILDING不能证明worker正在运行 |
| v9候选登记 | 354/359，123,321,019条，41,734条needs_review | 旧352来源继承历史回执，本轮不重审原始记录或生物身份 |
| 待续 | 5来源，1,343,187条；冻结原源总分母124,664,206条 | 登记中的剩余量，不是活跃请求数 |
| 查询覆盖 | 两恢复来源，980,395条，99个分片的元数据边界闭合 | 本轮核验清单及既有审计摘要，不重读Parquet或SDF |

登记时间为23:00:04 UTC；新监控观察时间单列，心跳不刷新`last_progress_at`。独立只读核验通过359来源去重、6份绑定文件与359份引用回执摘要。系统Python的隔离`--once`验证及原监控行为兼容检查通过；10项测试包含25个结构反例，另有摘要/路径/缺失文件、无效登记不能沿用旧成功计数、其他任务池不加载登记等检查。证据：[测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/attempt02/tests.log)、[独立元数据核验](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/attempt02/independent-audit.json)。

首次验证因首个恢复来源的`evidence_path`仍引用全源扫描回执而触发`KeyError: records`；未接入运行服务。失败代码和[失败回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/attempt01/failure.json)保留。v1.1按证据类型分别读取，并用绑定的查询清单交叉核验恢复后的分母、身份字段和分片连续性；没有修改上游回执或放宽质量门槛。

23:29:49 UTC，CPU实例切换到新的版本目录，PID为938813；原脚本冻结副本保留60秒循环、日志轮转及50 GiB磁盘门槛。新增`tasks.pubchem_candidate`，原`tasks.expansion`及`expansion: stale_monitor`告警保持。359份引用回执每轮重验；初次服务实测约0.060秒，单次影子验证约0.105秒，不代表长期吞吐。入口只允许CPU参数，GPU/API服务PID不变。

服务核对曾因`daemon-reload`清除了systemd缓存的`ExecStart.start_time/pid`序列化值而报差异；失败检查记录保留。后续核对实际MainPID、进程启动时间、argv、Restart策略及文件摘要：外部调度器仍为262469，17:52:56启动，原代码和服务文件未变。没有改变其窗口、频率或授权。证据：[部署回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/deployment-receipt.json)、[首个新CPU快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_monitor_v1/attempt02/cpu-after-first.json)。

运行版本位于`scinetics-data/ops/versions/pubchem_monitor_v1_1/`，仅CPU实例增加入口drop-in。绑定文件固定v9摘要，不会自动追随其他目录；登记升级需先核验新版本再显式绑定。回退方式是移除本次`20-candidate-registry.conf`，重新加载并仅重启CPU实例；原入口和数据均保留。

本轮已完成CPU监控接入。管线页面的自动表格仍使用旧`live-status.json`，维护正文已注明旧口径边界，尚未把生成器改为消费新字段。PMC两支路继续暂停，API仍640请求、5,774,633已记账token；GPU5不分配、GPU6不分配或reset。下一轮可先让页面消费经验证的新CPU字段，并保持无效/过期状态显式显示；数据接续仍需另冻范围，不能重跑两份已完成来源。全部结果为candidate，未确认生物身份。

## 协议 v2 与 attempt 02：固定 v10 只读登记

v10 五源后缀完成后，原 v1.1 仍固定读取 v9，显示354/359。2026-10-23 09:29 UTC 先冻结[本轮协议](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/11/protocol.md)：新建独立 `pubchem_monitor_v1_2` 目录，绑定 h100-nas 的 v10 登记、回执、消费审计、五源独立审计和 v9 前序登记/回执；逐轮验证 SHA256、359来源分母、五源增量、7源查询清单及候选标记。旧 v1.1 代码和原始/生产产物未修改，监督频率仍为60秒。

attempt 02 正向核验通过：359/359来源、124,664,206条候选记录、42,525条需复核、七源查询3,133,582条；相对 v9 恰好五源新增1,343,187条。359份来源证据引用摘要逐轮检查。七个反例，包括摘要损坏、来源重复、候选标志丢失、记录分母偏差、查询清单缺失、回执链偏差和消费总数偏差，均被拒绝；[测试回执](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/11/test-result.json)保留。校验范围是既有元数据与回执，不重读124,664,206条原始SDF，不确认盐、立体或跨表分子身份。

09:32 UTC CPU实例切换到[版本入口](/nas/nas8/users/wzc/code/scinetics-data/ops/versions/pubchem_monitor_v1_2/pool_supervisor.py)并报告 `active`、`validated=true`、`ALL_REGISTERED_CANDIDATE`；旧 `expansion: stale_monitor` 告警仍在，旧生产352/359仍单列。GPU/API监督实例与外部Codex调度器未改。回退只需移除 `30-candidate-v10.conf`，daemon-reload 后仅重启 CPU 监督实例；原 v1.1 入口保留。管线页面生成器尚未消费此新字段，读旧生产快照时仍须标明口径。
