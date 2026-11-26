# PMC 的固定视图位置分类能否通过真实 Qwen 验证？

状态截至 **2026-10-23 06:18 UTC：v4 技术试验未通过准入门槛，生产队列继续暂停；node-7 的 8 卡 Qwen 服务已部署并通过文本 smoke**。v4 在固定的8个困难视图上得到4个完整候选、2个部分结果、2个失败；不完整比例为50%，高于最多1/8的门槛。22次本地模型请求共记账101,934 tokens，其中首轮8次检索响应被复用。结果未写回旧 PMC 队列，所有标签仍是未确认候选。

## 问题与协议

要验证的不是模型对全部文献的准确率，而是离线设计的“模型找名字、规则枚举精确位置、模型按固定位置分类”能否在真实 Qwen 调用中保住原文位置、记录完整性和预算边界。8个视图由先前失败诊断挑选，属于困难开发集，不能外推全库效果。

输入为冻结的 [`next-inputs.jsonl`](/nas/nas7/AI4AI/experiments/data/20261022_pmc_failure_diagnostic_v1/next-inputs.jsonl)，摘要 `d3b7baf1eff1835e85b46ea69902454e8649d2ece91b432533cbdf00e70b033a`。每视图最多96个精确出现位置，每次分类32个，候选位置和ID由规则重算。服务为 Qwen3.5-27B、revision `a6513f1833d295ab9f0202d311e30d8c44d0f5c3`，复用 pro5000-3 GPU0–3 的现有服务，不调用豆包或其他外部API。

聚合上限为32次请求和1,200,000记账tokens；每次请求先在SQLite事务中预留，调用后结算。没有 usage 的调用保留预留额度。禁止重试，STOP停止后续请求。运行上限90分钟。通过条件是8视图都有终态，且最多1视图不完整或失败；这只证明工程证据门槛，不证明语义准确率或召回，也不授权恢复1,033条旧 pending。

## 执行与结果

**v3 attempt，04:07 UTC：** 8次检索都获得完整Qwen响应，合计13,995 tokens；随后客户端错误调用冻结模块中不存在的 `decode` 函数，把8个视图记为失败。核对表明这是驱动缺陷，不是模型响应失败。原始响应、请求和用量保留在[`v3 budget.sqlite`](/nas/nas7/AI4AI/experiments/data/20261023_pmc_selector_live_v3/budget.sqlite)。这8次调用在v4聚合预算中继续计费，未重新检索。

**v4 attempt，04:09 UTC：** 校验v3中的每条检索请求与冻结提示词、视图全文、任务ID、模型版本和完整响应对应后，复用8份响应；发出14次分类请求。最终计数：4 `candidate_complete`、2 `partial_needs_review`、2 `failed`。失败原因为1个 `invalid_kind` 和1个 `occurrence_overflow`；两个部分结果分别有1和2个被规则拒绝的表面词。剩余视图完整获得分类候选。请求合计22次、已知token 101,934、未知用量0；预算上限没有触及。详见[`v4 receipt`](/nas/nas7/AI4AI/experiments/data/20261023_pmc_selector_live_v4/receipt.json)、[`state`](/nas/nas7/AI4AI/experiments/data/20261023_pmc_selector_live_v4/state.json)、[`calls ledger`](/nas/nas7/AI4AI/experiments/data/20261023_pmc_selector_live_v4/budget.sqlite)及逐视图结果目录。Resource run `pmc-selector-live-v4-eight-view-20261023` 在node-3以8 CPU运行，COMPLETE/exit 0。

v4不通过质量准入门槛，因此队列不扩量。分类或检索输出不完整的视图保留隔离；完整的4个视图仍是开发候选，未经语义抽检。旧队列保持13 done / 19 failed / 1,033 pending，Doubao队列保持335 done / 249 partial / 56 failed。豆包旧支路维持暂停。

### 触发暂停的具体例子

- `PMC479042` 有33个规则枚举位置，但整视图返回 `ValueError: invalid_kind`，结果没有任何决定项。回执保留了模型提到但未通过精确整词定位的 `fli1-GFP`；**这个词不是 `invalid_kind` 的已证实成因**，当前逐视图回执没有保留出错的原始分类文本，因此不能猜测具体非法类别值。
- `PMC509406` 规则枚举出115个出现位置，超过协议每视图最多96个的上限，直接记为 `occurrence_overflow`，没有截断后继续处理。回执另有 `Ser^196^`、`Ala^196^` 两个名称未找到精确、未屏蔽的整词位置。
- `PMC340941` 和 `PMC406387` 分别是 `partial_needs_review`：前者 `MZoep` 未通过精确位置核对；后者 `Barth's`、`Steinberg's` 两个表面形式未通过同一规则。它们没有被模糊匹配成候选。
- 即使完整候选也没有确认实体身份。例如 `PMC490027` 中 `Mcd1p`、`Smc3p`、`cohesin`、`CHRIII` 都只是位置对齐成功的分类候选，回执的 `identity_status` 仍为 `unresolved`。因此“candidate_complete”不是已确认的分子/基因映射。

这些例子说明当前问题分别涉及标签枚举兼容性、单视图容量上限、精确跨度恢复和后续实体解析，不能用扩大并发或重跑队列解决。具体结果位于[`v4 jobs`](/nas/nas7/AI4AI/experiments/data/20261023_pmc_selector_live_v4/jobs/)；完整性门槛仍按8个困难视图最多1个不完整计算，实际4/8不完整（50%），高于允许的12.5%。

## 资源监督与模型副本

已重新启动全局资源watch、CPU/GPU/API任务池只读监督，以及8小时Codex监督窗口；Codex每30分钟最多工作20分钟，窗口于2026-10-23 11:57 UTC结束。它用于诊断和管线维护，不逐条标注数据。GPU监督现在读取远端pro5000-3服务健康及node-7 GPU占用，也读取v4账本。监督状态在`/nas/nas8/users/wzc/.local/state/d1-pool-supervisors/`；窗口记录在`/nas/nas8/users/wzc/.local/state/d1-codex-supervision/`。

v4分类请求期间，pro5000-3 GPU0–3观测利用率为50%–98%；这是短时单点采样，不是稳定吞吐。node-7重新探测后8张H100均空闲，CPU负载变化较大。node-7 的SGLang环境可用，但H100存储中的同名Qwen目录只有部分权重；完整55,586,169,527字节模型和已核验manifest在Pro存储池。为准备H100本地服务，已通过资源skill在node-7分配8 CPU执行跨池副本传输，写入独立暂存目录，不覆盖不完整目录；截至04:11传输约14.5GB/55.6GB，约26%，逐文件SHA核验尚未完成，所以没有在node-7启动推理。原pro服务继续可用。

曾尝试在pro5000-3 GPU4–7启动第二个Qwen实例，首次因Pro工作目录不在该存储池失败；修正工作目录后，又发现运行环境PATH未含 `ninja`，服务退出。两次失败均保留，未影响原GPU0–3服务。

**node-7 部署更新，06:18 UTC：** 55,586,169,527 字节、25 个模型文件完成跨池复制，逐文件校验结果写入 [`weights-verified-node7.json`](/nas/nas7/AI4AI/experiments/data/20261023_node7_qwen_inference/weights-verified-node7.json)，登记的模型 revision 为 `a6513f1833d295ab9f0202d311e30d8c44d0f5c3`。服务以 TP4×DP2 在 node-7 GPU0–7 启动，resource run `qwen35-node7-h100-tp4-dp2-20261023`；旧式 `--enable-dp-attention` 曾使首个尝试只启用4卡，已正常停止并改为显式 TP4×DP2。修正服务启动时首次编译 FlashInfer H100 通信内核，并捕获 prefill/decode CUDA graph；模型服务之后在 `127.0.0.1:30127` 返回 `/v1/models`。直接向本机 SGLang API 发出一次文本 smoke，HTTP 200、37 prompt tokens、39 completion tokens，返回 JSON 中有 Aspirin、cyclooxygenase 和 inhibits，结果保存在 [`text-smoke-result.json`](/nas/nas7/AI4AI/experiments/data/20261023_node7_qwen_inference/text-smoke-result.json)。当时 8 卡各占约 73–76 GiB 显存；预热阶段采样到最高约 88% GPU 利用率。服务 ready 与模型抽取 smoke 不等于生产标注准入。

当前 PMC 旧队列仍为13 done / 19 failed / 1,033 pending，PMC v4 仍为 `QUALITY_PAUSED`，FineWeb 已耗尽且保留失败，均未恢复。PubChem 剩余来源的冻结 v1 试验尚无已核验 worker manifest 与新 attempt 回执；本轮未执行该试验。新服务目前提供已验证的推理能力，但生产队列缺少通过质量门槛的可执行批次，因此 GPU 利用率会在启动 smoke 结束后回落；不以无效请求维持利用率。

**用户要求释放 GPU0–3，2026-10-23 06:58 UTC 状态：** 原 TP4×DP2 服务是跨 GPU0–7 的单一进程，已整体停止，resource run 状态 `USER_STOP`、exit `-9`；随后确认八卡均为0 MiB且30127端口关闭。新的计划仅允许node-7 GPU4–7以TP4启动，明确排除0–3。执行器连续预检返回 `NO_PLACEMENT: insufficient_idle_cpu`：node-7 load average 约184.5–270.6 / 192 logical CPUs，CPU idle约57–60%。因此GPU0–7当前都空闲，GPU0–3保持让出；GPU4–7服务尚未重启。下次须以新鲜probe得到READY placement后再启动，不绕过CPU余量或占用GPU0–3。

## 决定与下一步

PMC定位/分类协议本轮不准入生产；不要重试旧视图或提高预算。下一步先用规则归纳两个失败与两个部分结果的响应结构，写新协议并冻结新输入，再做新的独立小样本。只有新样本满足既定失败率、证据位置和来源核验条件，才准备单独的扩量方案。任何候选都不能据此确认生物身份。

资源状态与运行脚本见[`node7 Qwen准备目录`](/nas/nas7/AI4AI/experiments/data/20261023_node7_qwen_inference/PLAN.md)；继续由8小时监督器观察服务与任务池，并在出现有质量准入证据的新批次后单独冻结和执行 pilot。内部D1实验文档不分发到`open_docs`。
