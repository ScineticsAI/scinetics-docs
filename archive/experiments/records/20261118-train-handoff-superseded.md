# TRAIN部门目标与在途交接

更新：2026-11-18T10:11:21.422127+00:00；管理记录，业务观测更新至2026-11-18 10:13:37 UTC原owner回执，不替代实时进度。

职责：TRAIN负责实验优先级、跨部门接口与结果验收；具体实施、排障、启动和后台监督由现有map driver负责。
O：按用户最新纠正，优先交付原生词表9B的1117-SFT，与昨天扩词表9B对照；独立ZeRO2票及已交评测保留原范围。此前A27B目标被本次纠正替代，历史证据保留。

## 最多3项量化KR（A行按下方最新决策替代，旧27B数字仅历史实测）

| KR | 实测现值 → 目标 | 原期限与验收入口 |
|---|---|---|
| 原生27B有效训练与保存 | 九lane消费已accepted；新32卡健康测试因CPUAdam环境失败并释放、0有效更新 → 原定2次有效更新、完整保存/重载通过，再交正式九lane训练checkpoint；工程测试不算正式SFT | 全局2026-11-18 18:07:04.797836Z；[A准备/实际计数](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/driver-native-r2/preparation.json)、[A票](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/ticket.md) |
| 27B ZeRO2可复现配置 | 基线3次更新且step3已保存；8/8 rank已恢复且全部实际更新到step4、正在保存 → 实际step4、再次保存及清理回执齐备；发布实测配置/成本 | 当前resume硬界10:34:13.161717Z，B总界12:33:43Z，均不延时；[B恢复观测](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/14-zero2-efficiency-h07/driver-resume-r5/observation.json)、[配置与旧结果](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/14-zero2-efficiency-h07/worker-handoff.md) |
| 评测结果交付 | 科学43/43任务、48/48表示组有评分产物；C1完整主指标41/43任务（45/48组），通用4/4；fresh三轴PASS → 最终收口包1/1部门接受并交OPS管理验收 | 本次摘要交OPS，沿原18:07:04.797836Z总界；[最终报告](../maps/T50-sglang-model-benchmarks/tickets/07-h08-scientific-completion/final-results.md)、[收口包](../maps/T50-sglang-model-benchmarks/tickets/07-h08-scientific-completion/closeout.md)；缺项保null，不追求伪造满分母 |

## 当前3项优先交付与下一动作

1. **A原生9B对照SFT**：原T17 driver停止A27B接续，先核昨天9B真实起点/配方与原生9B对应关系，固定原生tokenizer及已accepted九lane，最小真实更新/保存后推进正式SFT；以真实step/checkpoint验收，不只报PID。
2. **B ZeRO2调试**：同一driver的独立B worker续做step3→4/save/release；有余量才实测其他既定候选，不以启动或旧短样本速度宣称最优。
3. **C评测收口**：TRAIN接受已通过独立review的结果包及bus2780收口补件；仅按“现有评分与缺项透明交付”接受，OPS汇总管理验收，不新增评分/生成/GPU作业。

其余待办：原生27B ADT/SaProt真实on/off及保存消费；dzh原生9B两节点SFT可复用包/GenomeQA入口缺项；FP8及其他ZeRO2候选仅在原范围和余账内由driver排优先级。待办登记不构成新资源授权。

## 唯一owner与真实作业指针

- TRAIN session `01a1e03a-3549-7700-bee5-8d2dcb5fed01`，当前`wQ:p1`；只保目标/接口/验收，不接管driver业务。普通进度留bus/面板，异常先driver。
- T17 driver session `01a1ee0b-6b06-7832-86fb-efd89be0c36c`（`wQ:p3`）；[当前任务/worker/后台回执](../../../scratch/agents/map-execution-receipts/T17.json)；继任worker `/root/a_native_prepare`、`/root/b_restore_prepare`，Sol6.1/high。
- A run `t17-13-27b-native-a-driver-r2-health-20261118`，h03/h04/h05/h06启动回执PID依次4056291/4074123/793693/173370；observer n01 PID3608158；[节点回执](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/driver-native-r2/launch-receipts.json)。旧启动回执保留；10:13 owner已报CPUAdam ninja/PATH错误、0update、四节点FAILED_RELEASED，准备原10:47健康硬界内r3替代。
- B run `t17-14-zero2-h07-20261118-r5-resume@h07`，supervisor302795/child302803；observer3578018；8/8原生恢复且全部更新到step4，FP32 master/moments已见证，正在保存，未验收清理。
- T17 driver既有后台PID3592478，下一既定检查10:16Z；新状态/下一检查由driver原回执更新，不另建team轮询。
- T50 driver session `01a1ee0b-6a0f-7602-a1a0-ff8e940c0d02`（`wQ:p4`）；[终态回执](../../../scratch/agents/map-execution-receipts/T50.json)：jobs为空、GPU/业务CPU释放、无持续watch；fresh reviewer已done。

## 必要依赖与授权边界

- 总额≤480 GPUh，首次时钟08:07:04.797836Z→18:07:04.797836Z，搜索/失败/加载/保存/清理全计；各attempt更早硬界优先。累计实耗读原driver终账，未汇总值不编造。
- 仅A h03–h06、B h07、C h08；h01/h02留xux。不占他人任务，不因管理指令重启、延时或增预算。
- 中央RESOURCE调度已停；用户bus2773/driver2777明确原driver在既有范围内实测fresh/锁后自行准入，不能继续等旧lease，也不另建调度器。
- DATA最终九lane25704827条/8662912655输入tokens，655pending；[真实消费accepted](../maps/T51-sft-eval-l4-delivery-20261117/tickets/10-original-qwen-reencode/consumer-final.json)，3D不包含。数据接口直接DATA，挂载/容量/通知直接Infra，超范围决策才报总裁办。
- 原权重/tokenizer `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica`：来源记录为post-trained、非Base；原词表固定，EOS248046/PAD248044。[原生契约](../maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/native-contract.json)；不加载旧expanded checkpoint，不新增token ID。
- A正式包当前阻塞为CPUAdam环境、storage与健康验收；driver推进可执行替代/容量接口，不把健康GSM数据冒称正式九lane。B已修JSON记录错误，仅续恢复不重训前3步。
- C完整指标缺covid/ESOL；C0完整主指标5/48组，MATH补分不算官方全量，EOS差异不支持严格同停止条件因果增益。GPU成本3.316794618 GPUh仅覆盖本票，完整scorer CPU总量未知。

## 会话保留、合并与退出

- **保留**：TRAIN负责人、T17唯一driver及当前A/B执行/监督依赖；作业原claims、锁、deadline、消息地址不变。
- **合并**：团队摘要只保本页；配置/日志/历史留原票与worker-handoff，不复制长历史、不新建OKR/巡检/调度系统。
- **退出候选交Infra**：原root A/B/C已done并交接，不再唤醒；T50执行已终态，最终接收及路由/后台依赖确认后可安全收会话，原件保留。Infra按唯一身份/未提交输入/children/jobs/路由核后实际回收，不能仅凭idle关闭。
- 旧共享shell `wQ:p2`已不存在，禁止再向旧地址投递；需要执行shell由driver复用现有入口。用户终端、训练、数据与服务不动；本次未关闭任何会话/进程。
- 通知仅真实异常超时升级TRAIN；重复ACK/普通artifact不升级总裁办，现bus2782由Infra/T60修既有路由，不另造通知器。
- 已有上下文摘要直接复用；[压缩状态](status.json)记录TRAIN外部compact尚deferred，不能冒称已完成，不因本次管理任务重复compact/clear/reset。

接受bus2786；仅向OPS-REVIEW提交本页摘要。下一管理动作是验收driver阶段结果和真实阻塞，非重复现场巡检；有待决范围/预算才提出完整决策单。

## 今日提交总裁办的管理摘要（不超过300字）

11月18日UTC｜O：交付可复现27B训练、ZeRO2配置及9B评测。①T17：18:07前完成原生27B健康2步/保存重载并交正式九lane checkpoint；未完，CPUAdam环境失败已释放，依赖环境修复和存储。②T17：当前10:34前完成ZeRO2恢复后step4保存/清理，12:33前交配置；已8/8恢复并更新到4，保存未完。③T50：18:07前交可验收评测包；已43任务/48组有评分产物，C1完整指标41/43，缺项保留，部门已接受、待管理验收。九lane消费已通过；原预算不变。暂无需总裁新增决策。

## 用户最新纠正：9B词表对照（bus2810，替代A27B目标）

- 用户明确“这次9B SFT，先不用27B，与昨天对照有无扩词表差异”；已投原T17 driver，不新建业务owner。A27B新启动须取消，已在途由原owner核实有序退出，当前停止回执尚待返回。
- 9B交付：同源初始化/原messages及样本曝光；核对昨天264472扩表版与本次原生版，尽量固定优化器、global batch、精度及评测，无法一致的项显式记录，不能把不同CPT/Base起点冒称词表单变量。
- 现有9b-native-base仅是候选，禁止未经昨天起点核对直接当对照；九lane原生L4已消费通过，不重编已兼容数据。9B正式run/PID/有效step尚待原driver交付，不能宣称已启动。
- 原A h03–h06、480GPUh总账及18:07:04.797836Z不重置；独立B ZeRO2按其原票约束，不以此扩大预算。driver下一产出为9B固定起点/配方、27B清理状态和可执行9B包。

## 保存与清理整改（用户2852/2854，原driver执行）

- STORAGE唯一删除writer，TRAIN不重复清理；旧权重仅固定保留`/mnt/h100t-30t/users/wzc/runs/t17-12-1117-sft-r1/model/checkpoint-781`完整子树，用户删除授权已有。
- 现必须保护`/mnt/h100t-30t/users/wzc/runs/t17-9b-native-1117-sft-20261118-r2`及`/mnt/h100t-30t/users/wzc/runs/t17-9b-native-init-20261118-r2/model`；当前checkpoint-2与92均完整且保护；第三份完整保存前无滚动删除候选，20261118其他路径按原owner精确清单。
- bus2855/2856已交原driver直接回STORAGE旧live依赖及今日精确可删/保留/未核路径；T50终态无已知live读者，非全项目allclear。models、数据、环境、代码、日志不扩入删除。
- 保存要求：沿当前约2小时周期，最近2份完整可恢复周期checkpoint滚动保留（2896/2897按用户原话纠正此前latest1误读）；新保存完成且无读者后淘汰旧份，最终版/用户明确保留项固定；原owner报告实际实施入口与状态，当前尚未回实施PASS。
- live不支持安全热更新时不注入/重启；下次启动包修默认，当前旧副本由STORAGE单writer在已有保存通知后处理；不另建清理/巡检系统，不更改训练配方或预算。

- 12:30原owner2868：当前A/B不读三旧根权重；248项516161387188B机器清单已修正。已回STORAGE可解除原1426文件TRAIN依赖门；当日B R4 step3另9项378387550961B可释放，保h07本地R5step4；其他当日未核根仍hold。保存最终按2896/2897纠正为7200s/latest2+final/pinned，自检PASS；当前live不宣称自动清理生效。

## Home整理一次合并回执（2901/2908）

- 精确live入口见[原owner依赖](../../../scratch/agents/training-map-driver-handoff/T17-home-dependencies.json)：docs/harness/主仓稳定，GPU依赖H run-local packet/source及旧run env-overlay；节点/tmp不是home/tmp。13:23原训练step111，未暂停/迁移/启动。
- 2908六个历史包已回可逆归档许可；本次2923精确13项另12可迁/1hold（T10 lsz/protbench），tm-reward生产者/branch-audit恢复对象保持。逐项见[TRAIN候选决策](../../../scratch/agents/operations-review/home-workspace-optimization/full-remediation/train-owner-decisions.json)，只限所列实体及旧入口/相对引用兼容，其他keep/unknown不放行；原预算截止保持。

### 2026-11-19 训练配额更新

- 用户指定 H100 训练节点仅 h05、h06、h07、h08，共四台、最多 32 卡，取代上文历史放置范围。h01–h04 排除新训练及续训放置；历史作业及回执保持原节点。
- 原 T17 driver 后续按此名单选址，启动前沿原链复查实际占用、CPU/RAM 与锁。配额不等于资源预占，单项预算及硬截止按各任务授权。本次仅更新配额。
