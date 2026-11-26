# ADT-fold 结构 token 采样的 SGLang 适配

状态：10小时窗口已完成（2026-11-01 02:22:21–12:22:22 UTC），本试验GPU进程及监督已结束，Pro5000-2 GPU5预约已释放。正式300条×16候选×三臂确认完成，另完成748条×16候选压力测试，生产入口48候选pilot及缺块恢复通过。适配可用于静态ADT-fold候选采样；保留原HF greedy与reference replay。报告下方保留开发负结果、资源冲突、版本和未完成项目；“进行中”的历史段落按其时间阅读。主v15、生产入口和READY未因后续分析改变。

## 正式确认：相同300条序列，每条16候选

GT只用于评估，全部生成候选计入质量。吞吐仅使用同物理GPU、未观测到外部竞争的196条三臂配对计时，排除每块首条预热/进程启动，包含旧HF greedy、Atlas、重放、Euler200、TM和NPZ写盘，不包含完整生产队列开销。

| 路径 | 平均参考TM | 原严格重放通过序列 | 原始候选/秒 | 合格候选/秒 |
|---|---:|---:|---:|---:|
| 原HF/原配置 | 0.782042 | 296/300 | 0.924 | 0.915 |
| 新HF环境＋decoder批量/评分线程优化 | 0.782008 | 300/300 | 1.086 | 1.086 |
| SGLang v15＋相同原生优化 | 0.782879 | 297/300 | 1.190 | 1.178 |

SG相对原HF平均TM差+0.000836，序列配对95%CI为[−0.001289,+0.002948]，通过预设整体−0.005非劣门槛；这不证明TM提升。L≤128的75条分层CI为[−0.007190,+0.002756]，尚不能确认该分层非劣。所有坐标有限，token多样性与结构合理性整体门槛均通过。

新HF/SG同卡且无外部并发的213条配对计时：AR约1.639倍，完整链路1.097倍（序列bootstrap 95%CI [1.093,1.100]）。相对旧配置三臂配对196条的完整链路1.288倍，含环境及原生优化收益。跨卡块及32条被观测到的外部并发时间不进入配对速度比，质量数据完整保留。共享节点顺序对照的bootstrap不涵盖独立重启、系统负载或GPU间差异。旧环境自身也有尾部重放失败，不能全部归因SG。

## 问题与协议 v1

判断相同 u076000 权重、Atlas 投影前缀、8192 结构 token 和每残基一个输出 token 的条件下，SGLang 能否提升合格候选吞吐。vLLM-Omni 做官方支持性审查；仅当第一路径阻塞或证据支持时切换，不把框架安装成功当作模型适配成功。

生产基线为 FP32 backbone、FP32 residual、FP32 restricted head、T=1，HF transformers 5.6.0 / torch 2.8.0。当前 Pro 只读 SGLang 环境为 0.5.22、transformers 5.19.0 / torch 2.14.1；版本差异必须报告。若框架只支持 BF16，单列 HF BF16 对照，不能将精度变更收益归于框架。

计划先固定 10 条训练来源工程样本：PDB/AFDB 各在 64、128、256、512、768 长度附近选一条，保留实际长度和特征身份。工程调参数据不称为独立泛化测试。比较 B=1/4/8/16，同批量、同长度、冷启动和预热分开。报告 tokens/s、候选/s、端到端阶段耗时、峰值显存、失败率与稳定性；不靠无效计算填满 GPU。

数值验收含首步分布、同 token 路径 log-prob、greedy 一致性、随机候选有效性/多样性及参考 TM（GT 仅评估，不用于候选选择）。先保留生产 rollout/replay 门槛 max 0.15、mean 0.025；精度改变须额外评估，不能自动放宽生产标准。

## 适配边界

源码核对确认 backbone 是 Qwen3.5 hybrid：24 层，18 层 linear attention、6 层 full attention，hidden 1024。Atlas 特征替换蛋白序列位置 embedding；前后各 3 个控制 token。结构 head 与输入 embedding 绑权。

实验导出只保留相同 backbone，并将输入/output embedding 按原 `<s_0>…<s_8191>` 顺序裁为 8192 行；提示 embedding 在外部按原权重与冻结特征构建。输出 local id 因而与生产结构 token 完全同义。原 HF 已使用同样的8192类 restricted head，因此裁剪不是相对原实现的 softmax 提速来源。裁剪不涉及 backbone、Atlas、坐标解码权重。

SGLang 的 `GenerateReqInput` 支持 `input_embeds`，但当前 `Engine.generate` 公开参数未传入；需直接调用 tokenizer manager 的同一请求通路或 HTTP generate，不能把前缀当作普通 token。text-only 配置 `language_model_only=True` 跳过未使用视觉部分。

## 资源与产物

已发现 Pro5000-2 GPU6 空闲；每次启动前仍重新 probe / plan / launch。0–5 为其他训练，7 为评测，不接触。CPU 4–8、主存64GiB，单卡独占资源计划预留32GiB显存；实际用量另由5秒采样的GPU观察记录报告。

- 独立代码：`/nas/nas8/users/wzc/code/adt-inference-acceleration-20261101`
- 原始产物：Pro NAS `/nas/nas8/users/wzc/experiments/adt-inference-acceleration-20261101`
- H100 相同路径存放控制器与资源回执，不能将其当成 Pro 原始产物。

## 官方实现线索

- [SGLang Qwen3.5 实现](https://github.com/sgl-project/sglang/blob/main/python/sglang/srt/models/qwen3_5.py)
- [SGLang Qwen3.5 部署说明](https://github.com/sgl-project/sglang/blob/main/docs_new/cookbook/autoregressive/Qwen/Qwen3.5.mdx)
- [vLLM-Omni 支持模型](https://docs.vllm.ai/projects/vllm-omni/en/latest/models/supported_models/)
- [vLLM Qwen3.5 实现](https://docs.vllm.ai/en/latest/api/vllm/models/qwen3_5/)

vLLM-Omni 的多阶段编排能力不代表原生支持 ADT-fold；当前需求主要是自回归 token 阶段，Atlas 与连续坐标解码仍需独立适配。

## 2026-11-01 02:30 UTC：初始尝试与环境对照

后台服务 `adt-inference-acceleration-20261101.service` 已运行，截止时间 12:22:21 UTC；每30秒检查单卡试验状态，每次新试验重新 probe/plan/launch。生产控制器单独保留 GPU6，截止释放；此服务仅停止自身 run。每个 attempt 使用独立脚本，避免开发更新导致 launch 的输入绑定变化。

首轮 `adt-accel-baseline-20261101` 完成。HF 原环境 FP32、batch4，预热后 L64/L128 分别为 199.3/199.1 tokens/s。HF 原环境 BF16 反而为177.7/178.2，不能预设低精度会更快。HF 新环境（torch2.14.1、transformers5.19.0）FP32 为264.4/267.2，约1.33–1.34倍；两个 greedy 样本 token 均完全相同，最大逐位置 logp 差为0.0078。这只是两个短样本的环境对照，不是 SGLang 提速或生产质量验收。

SGLang 已加载真实裁剪权重，但生成尚未通过，负结果依次为：

1. `min_new_tokens` 与 skip_tokenizer_init 不兼容；固定 max_new_tokens+ignore_eos 并断言输出长度即可，无需该参数。
2. 一次 retry 被输入 stat 变化正确拒绝，未运行 GPU；后续固定每次脚本。
3. 多余 CLI `language_model_only` 参数对 Qwen3.5 不在白名单；导出 config 中相同字段已有模型支持，移除 CLI 参数。
4. Qwen3.5 顶层复用 VL forward 未暴露 `input_embeds`，虽然 text backbone 已支持。独立 `adt_sgl_adapter` 插件只桥接已有 text backbone 的 embedding 参数与原 logits_processor，不修改公共安装或权重。

默认 KV 池按显存比例分配22GiB，已将 max_total_tokens 限定32768；这是资源配置修正，不能当作速度提升。框架结果仍待实际生成与误差检查。

## 2026-11-01 03:06 UTC：框架生成与精度门槛

SGLang BF16 eager已实际生成，两个短样本约365–370 tokens/s，但相对原FP32重放的max/mean logp差为0.188/0.031及0.415/0.049，均未通过生产门槛；结构有限与TM看似合理不能替代概率一致性。BF16不能直接接回生产。

FP32路径需要独立插件处理上游不支持的部分：输入embedding dtype恢复；Gemma RMSNorm原生FP32回退；GDN prefill原生FP32回退；RTX Pro5000上attention tile由默认过大配置降为16×32；Triton FP32 dot使用IEEE。`torch_native` attention在Blackwell hybrid GDN白名单之外，尝试失败已保留。

FP32 eager b4两个短样本265–286 tokens/s，greedy与生产完全一致。启用decode CUDA graph后，10条实际长度64–512残基的工程集合全部生成，512残基总AR吞吐约724 tokens/s（同环境HF约267）。但长序列部分greedy出现分歧；随机组重放9/10通过，1条512残基max差0.1575超过0.15，故**尚未达到生产接入标准**。b16的512残基AR吞吐约1531 tokens/s，仍需同batch的合格吞吐比较。

上述10条最初按64/128/256/512/768目标长度选最近序列；源训练池上限512，实际PDB长度为64/128/256/510/507，AFDB为64/128/256/512/512，不能称已验证768长度。已另准备768/1024/1424附近的长序列健壮性检查；工程数值测试不用于选DPO模型。

后续正在分离：新版HF prefill算术与旧生产prefill的差异；融合GDN decode与原生产recurrent算术的差异。原production recurrent存在CPU zeros→GPU拷贝，CUDA graph捕获拒绝；独立控制版本将零张量直接在目标device/dtype创建，保持算术不变。各版本插件保留，不修改公共transformers或SGLang。

端到端对照已经实现并排队，路径为原Atlas+投影→AR→原FP32重放→Euler200解码→参考TM→压缩写盘，并按原门槛报告accepted候选/秒。另冻结1200条未用于前述调参的不同训练序列（569 PDB、631 AFDB），用于压力与质量对照；这些仍是工程验证集，不能称独立生物学泛化测试。

## 2026-11-01 03:36 UTC：完整生产计时口径修正

初轮 e2e 数据测量的是**候选阶段端到端**（Atlas→16候选AR→重放→200步解码→TM→压缩写盘），未包含生产 worker 对每条新序列额外计算的单个 greedy 基线。因此其吞吐不能直接代表扩展新序列时的完整生产速度。后续 cold 对照统一保留原环境 HF greedy 基线和解码/评分，避免框架 greedy 数值分歧改变困难样本标签；另报告基线已缓存时的增量生产成本。队列认领等控制器开销仍在此计算边界外。

初轮 L512、batch16：原 HF 候选阶段约22秒，其中AR10.5秒、解码8.3秒、重放0.8秒、TM2.3秒；SGLang FP32 原始约16.6秒，但部分候选超出原重放误差门槛。整组重采样或只重采样失败的4候选块仍会增加近一整段AR耗时，不能将原始吞吐当作合格吞吐。新环境 HF AR 配合原 Atlas/decoder 约19.4–19.5秒，需从框架提速中扣除环境更新收益。解码批量与同长度prefill分组优化正在单独测试。

## 2026-11-01 03:55 UTC：第二轮迭代与冻结确认协议

同长度prefill分组的v9适配器将512残基、B16随机AR降到约5.05秒（约1622 tokens/s）；10个随机组均有16个不同候选，原chunk4重放门槛7/10通过。官方 `rl_on_policy_target=fsdp` 配置反而约18秒，且默认请求seed路径导致每组16个输出完全重复；这一轮不能作为有效多样采样的改进证据。另排了逐请求独立seed修正的诊断试验。生产旧门槛未调整。

原FP32 Euler200的decoder批量从2048提升至8192 residues，512残基16候选解码约8.3→6.68秒，4条调参样本最大坐标差小于0.001Å。整段Euler CUDA graph已跑通，当前128/256残基坐标逐元素相同，但预热后的收益有限，且每个形状需要约6–9秒捕获成本；尚不作为新序列生产默认方案。此类原生解码优化单独归因，不计为SGLang内核收益。

确认协议已在实验目录 `confirmation-protocol.json` 冻结：前300条新工程序列（152 PDB、148 AFDB；300个不同既有group ID），每序列16候选，原HF、新HF+统一原生优化、SGLang+相同原生优化三臂。全部1200条参考文件SHA核验通过，manifest SHA256为 `732720aa0fe6a6caaf2bfe2fad3335838f32723a1741b02a3b368c706d2944ab`。预先设定mean-TM配对bootstrap非劣界−0.005，并报告结构合理性和多样性；严格旧重放门槛单列。这里的group ID与训练来源不能替代独立生物学测试集。

779/1029/1424残基的长序列数值健壮性输入已准备，使用旧benchmark的缓存前缀，不据此选择DPO checkpoint。该长序列manifest没有参考结构路径，故这部分只报告数值、长度、有限坐标和耗时，不伪称有TM质量结果。


## 2026-11-01 04:35 UTC：请求seed与卷积缓存精度审计

两个版本相关的隐式行为已由源码和实测定位。第一，普通模式的SamplingBatchInfo不会填充请求sampling_seed，API接受字段并不代表生效；全局deterministic模式才启用它，且默认seed42使相同前缀的多候选重复。独立v11桥接只补充每请求seed，不开启全局deterministic或RL-target路径。同seed重复生成在64/B4及512/B16逐token相同，改seed全部候选改变，组内均不重复；512/B16约5.12秒。官方fsdp目标还会把sampling logits显式转为BF16，不能用它代表原FP32概率路径。

第二，`mamba_utils.mamba2_state_dtype`的卷积缓存默认来自`SGLANG_MAMBA_CONV_DTYPE=bfloat16`，不随Engine float32自动变成FP32；SSM默认FP32。早期FP32权重/激活试验因而仍有BF16卷积状态。它与“首步分布很接近、decode后误差扩大”的现象一致；需通过显式FP32缓存对照验证因果，不能提前认定全部误差已解决。新v13路径显式设置conv/SSM FP32，并关闭进程内TF32，正在排队验证。

尚未生成任何SGLang确认样本，故未将错误精度或无效seed配置纳入主比较。原HF第一块50序列已完成800候选，50/50重放通过。确认数据、质量指标和候选预算保持不变，SG实现待上述必要正确性检查后冻结放行。

新序列计时中的cold指“该序列尚无greedy基线缓存”，不代表清空操作系统文件缓存。单独记录进程启动成本；本实验没有清空共享节点的OS缓存。严格合格吞吐为失败组记零、保留耗时的诊断指标；生产worker在整组重放失败时会中止并quarantine当前序列任务，外层继续其他任务；OOM/OSError才终止进程。实验为获得完整质量数据仍解码失败组，因此该诊断吞吐不等同生产quarantine的实际耗时。计算链路包含NPZ写盘，但不包含生产队列认领、四分块receipt等控制开销。

## 2026-11-01 05:00 UTC：精度修复仍需逐内核核验

显式 FP32 conv/SSM 缓存的 v13 已跑完 tuning10：严格重放 7/10 通过，16/16 候选唯一，热候选链路约1.905候选/秒。两例 seed 重复/改变测试通过。但 L512 的最大 logprob 差仍0.222，换成原 HF recurrent 算术也约0.222且更慢，因此不能声称缓存精度修复解决了概率一致性。cache-only 与额外关闭TF32两种配置在两例三次请求中 tokens/logprob 完全相同；旧 BF16 conv 缓存会改变部分随机轨迹。

源码又发现融合 QK RMSNorm/RoPE 内核将所有非 FP16 输入先舍入到 BF16，包含 FP32 输入。新 v15 只对 FP32 走原生 QK norm/RoPE，保留框架调度、缓存、CUDA graph 及其他内核，正在验证。只修 Engine dtype、缓存 dtype 或模块 RMSNorm，均不足以证明整条路径为 FP32。

原HF与新HF+原生优化的首批50条各800候选已完成，均严格重放通过。新方案mean-TM差−0.000159，配对95%CI为[−0.00177,+0.00143]，含新序列greedy基线的链路约1.185倍；这仍是300条确认中的中间结果。

## 2026-11-01 05:05 UTC：修复QK中间舍入后冻结v15确认

v15在L512/B16两样本诊断中将max logprob差0.222→0.0450，mean差0.00948→0.00310，AR约5.24秒；同seed复现、换seed改变以及组内16个唯一候选均通过。随后10条tuning全通过原严格门槛，最坏max差0.0699；热候选链路1.864候选/秒。已冻结v15并准入300条SG确认，与原HF/新HF同序列、同16候选预算、原greedy基线不变。实现选择依据数值正确性和速度，未按确认集TM选择。

保留一个benchmark入口失败：greedy请求同时显式给seed，会触发我们仅允许无限制categorical的seed桥接断言。修正后的benchmark只对随机采样给seed；生产候选测试一直使用temperature1，没有该问题。未修改已冻结v15模型适配器或放松seed限制。

## 2026-11-01 05:18 UTC：同环境greedy对照

B16、相同10条前缀的完整greedy轨迹，v15 SGLang与同环境HF逐token全部一致。两者相对旧HF均为6/10完整序列相同，4条长序列在相同位置分叉，分叉后的新HF与SG轨迹仍完全一致。因此不能要求把升级环境后的所有greedy变化归因于SG，也不能声称与旧环境完全bitwise一致。已追加同环境HF对冻结SG随机轨迹的重放，正式质量确认仍以旧生产HF为对照。

候选阶段phase计时截止NPZ写盘；后续CPU结构诊断与JSONL记录另用同run相邻完成时间差计算observed-loop吞吐，避免把省略的诊断成本算成提速。进程初始化和生产队列/receipt仍分别说明。

## 2026-11-01 05:30 UTC：确认集严格门槛的尾部失败

首批SG确认前47条有1条越过旧环境严格门槛：AFDB序列Aea41ac164857e0b50138，L252，max差0.15129（门限0.15）、mean差0.00452，坐标有限。该组按原规则记零合格候选，保留耗时；不改门槛或重采样来掩盖失败。主实现继续冻结。另安排全300条结束后的新环境HF重放作为后验诊断；先用原环境重建Atlas前缀并核对已保存旧reference logp，确保环境诊断没有换条件。该诊断不替代原对照结论。

## 2026-11-01 06:03 UTC：旧环境对照也存在尾部重放失败

原HF前100条有1条严格失败：PDB序列N20a5e0fee805cfe5d44f、L295，max差0.28121、mean差0.00493，坐标仍有限。各臂均保留失败组并按同一门槛计数，不能将全部失败归因SGLang。HF5.6的GDN chunk实现通过显式递推构造三角逆，HF5.19改用solve_triangular；正在对已用tuning10做仅替换旧prefill的二级根因诊断，主v15与300条确认保持冻结。

已纠正生产异常语义：parity失败使该序列任务quarantine，worker外层继续；不是整个worker必停。OOM/OSError才重新抛出结束进程。实验仍对失败组做解码、评分以避免质量比较出现条件筛选，因此合格吞吐是保留失败工作成本的保守诊断。

## 2026-11-01 06:23 UTC：三臂各100条中间结果

每臂100条、每条16候选。SG相对原HF的mean-TM差+0.000998，序列配对bootstrap 95%CI为[-0.002485,+0.004566]；当前满足预设-0.005非劣界限，但未完成300条，不能作为最终确认。原HF、新HF、SG严格重放分别99/100、100/100、98/100；三个臂所有坐标有限，唯一候选比例相同。SG的AFDB分层48条CI下界为-0.00685，分层证据仍不足，应继续观察而不修改主实现。

排除每块首条预热后，相同新环境、相同decoder/评分线程配置下，SG的AR提速1.643倍，完整链路1.093倍（序列配对95%CI [1.0877,1.0982]）。相对旧环境完整链路1.282倍；含后续结构诊断/JSONL的observed-loop提速1.282倍。不能将环境、decoder批处理与评分线程的全部收益归为SG。原始阶段耗时与失败组均保留，证据见H100产物analysis/confirmation.json。

独立静态checkpoint采样API已实现，仍待GPU验收，尚未接入生产。它绑定权重/适配器/运行时版本与关键源码hash，限定已测试的前缀形状和精度、T=1、每序列最多16候选、每批最多4序列。在线训练权重同步、LoRA热更新和GRPO部署不在已验证范围。

## 2026-11-01 06:35 UTC：定位重放算术差异与接口验收

只在独立进程把旧HF的18层GDN chunk函数替换为HF5.19三角求解实现，其他torch2.8/HF5.6/权重/前缀不变，重放冻结v15 tuning10随机轨迹：最坏逐token logp误差0.000135，最坏单候选累计logp差0.000733；原旧重放最坏0.0699。这支持旧chunk算术是主要差异来源，而不是必须整体升级环境。相反，只把SG prefill换回旧chunk的v16最坏仍0.06987，没有改善，故不替换主v15。原全局函数patch尝试因实际生效层数为0被断言拒绝并记FAILED；后续明确替换18层实例函数并验证后才采信。300条同条件回溯诊断已排队，生产与主比较门槛保持原状。

静态API实测160个tuning候选与冻结v15逐token完全相同，logp最大差0.0000828；64个L512请求三次重复/倒序路由一致。该64候选原旧环境重放和坐标检查全部通过，最坏max logp差0.0578。原多序列服务64请求容量探针也通过，预热后AR为2371–2383 tokens/s。API仍未接生产，正式质量确认继续。

正式首100条的结构多样性补充：SG/旧HF平均候选间对齐CA-RMSD比1.0048（配对95%CI [0.9766,1.0365]），接触图Jaccard距离比1.0048（[0.9878,1.0229]），没有观察到结构分布塌缩。这些是候选间多样性指标，不替代参考TM准确率。

## 2026-11-01 06:50 UTC：追加独立调度/解码诊断

主确认仍固定v15、FP32 Euler200、原门槛，不按中间质量结果调整。排队追加两项tuning10诊断：固定每条序列seed和期望tokens，对比原顺序与长度分桶；以及固定tokens/decoder权重/200步，仅切换decoder矩阵乘TF32。后者明确属于降低乘法尾数精度，不能计入FP32等精度框架提速。预先检查同token逐坐标最大绝对差≤0.01Å，并报告所有候选参考TM变化、有限性；即使通过tuning，也不能替代扩大质量确认或自动部署。两个诊断均在独立进程运行，公共环境和生产代码不修改。

另加一项等精度原生decoder诊断：将4条不同长度序列按长度分桶、padding后通过原atom mask屏蔽补位，合并64个候选执行同一FP32 Euler200，固定tokens不改模型。以逐序列decode8192为基线，预设最大坐标差≤0.001Å，记录全部有限性、耗时和显存；首轮只是tuning10，未接主确认或生产。该优化若有效属于坐标解码批处理，不归为SG内核收益。

## 2026-11-01 07:18 UTC：分桶及TF32探针结果

tuning10固定160个候选，长度分桶与原顺序逐token全部一致。排除两次初始调用后，原顺序两次总耗时21.49/21.22秒，分桶18.81/18.97秒，约1.13倍AR调用提速。这不是完整流水线提速。

仅decoder开启TF32，交错对照的热decode约1.485倍；然而10/10未通过0.01Å逐坐标门槛，最大分量差0.401Å，不能作为等精度替代。160个同token候选的最大参考TM变化仅0.00009、坐标均有限。因此新增的是独立的“降低乘法精度后的质量取舍”确认，不修改或宣称通过原坐标门槛：冻结全部300条主SG候选，重新解码一次，检查逐序列TM差的95%CI下界≥-0.0005、单候选TM绝对变化≤0.005、碰撞/肽键outlier平均增量≤0.001、全部有限，并报告原TM间隔≥0.005的偏好对翻转及CA位移。协议已在运行前写入产物decoder-tf32-confirmation-protocol.json。原三臂FP32质量/速度比较继续保持独立。

## 2026-11-01 07:25 UTC：全词表概率及大decoder batch负结果

tuning10首个结构token的全部8192类概率，与同环境HF对照：SG v15最大KL(HF→SG)为7.24e-12、最大总变差1.51e-6、最大logp差1.53e-5，10/10 argmax一致；相对旧HF最大KL为6.69e-6、总变差0.00144、logp差0.0161。该检查覆盖完整首步分布，不能替代全轨迹确认，但进一步支持框架与环境数值差异需要分开归因。

不同长度decoder合批的所有tuning候选通过0.001Å门槛，却不一定更快：64/64/128/128短组仅约1.02倍，两个L512序列约1.05倍，256/256/507/510混组反而约0.81倍（padding多做计算）。不将此实现接入压力生成，也不以填满显存作为优化目标。代码和负结果仍保留供复核。

辅助Atlas/ADT decoder权重及源码已在CPU资源任务中记录当前SHA256、大小和mtime；mtime均早于实验。该中途快照不能倒称为首轮启动前的hash绑定。AR checkpoint及工作负载从主试验启动时已独立绑定，源代码快照按run保存。


## 2026-11-01 07:40 UTC起：外部GPU占用与补跑计划

旧HF150块正常完成；新HF150块在执行前资源复查发现外部lsz进程，保护性失败 `gpu_occupied_or_unknown_replan`，未运行模型或生成候选。先出现多次约1GiB短进程，随后GPU6被约25.5GiB持续任务占用。其他Pro卡也均有进程，不能把利用率暂时为0的卡视为空闲。未停止任何他人或生产进程。

失败attempt `adtacc-confirm-new-150-v2`保留；补跑`adtacc-confirm-new-150-v3`的入口SHA、数据、参数、seed完全相同，已排在待执行队列前。原控制器每30秒重新规划GPU6，另有每2分钟全Pro只读发现服务；空资源计划现在明确记为等待而不是触发IndexError。GPU观察已增加PID及owner，后续速度分析将标注可观察到的外部干扰。原截止时间不延长，最终分别报告监督窗口、真实任务执行时间和资源等待时间。

## 资源等待期间的CPU分析与待测优化

相同150条序列中，SG完整链路平均13.42秒/序列：原greedy基线6.75秒（50.3%）、AR2.42秒（18.1%）、Euler200解码3.51秒（26.1%）。因此只继续优化AR、保持其他阶段不变，即使AR耗时降为零，理论额外收益也仅约1.22倍；这解释了AR约1.65倍而完整链路仅约1.10倍。

已实现但尚未运行的下一项原生优化，是在原HF中对8条不同、**完全相同长度**的序列批量计算greedy基线，避免padding，保留原权重/精度/解码。CPU预处理验证了24条独立训练来源序列（L128/256/512各8条，此小队列全部AFDB），未使用TM选样，与此前3200条及tuning10排除ID/序列/既有group重复。计划检查与逐条B1的tokens、logp、坐标及TM，并单列吞吐；它排在主300条确认及重放诊断之后。这里只形成了代码与数据，不声称已有加速结果，也不改主对照或生产基线。

## 2026-11-01 08:53 UTC：资源恢复与物理GPU匹配

持续只读探测发现Pro5000-2 GPU0释放。重复确认无进程后，单卡迁移由GPU6到GPU0，存储域、模型/数据/实现、候选预算、12:22截止保持不变；新run `adtacc-confirm-new-150-v3` 已通过重新probe/plan/launch并RUNNING。GPU6外部进程未触碰，生产保留和到期释放均已更新到GPU0。约74分钟资源等待不计GPU实验计算。质量分析仍包含所有序列；配对吞吐仅比较同一物理GPU UUID，跨卡第4块原HF/新路径不混作速度比。

## 2026-11-01 09:11 UTC：生产入口隔离验收准备

用户授权benchmark结束后切换SG。新增独立 `worker_sglang.py`，保持原worker不变：复用claim/receipt、row/key、已有四候选块、旧HF greedy和严格参考重放，静态API生成候选，原FP32 Euler200解码。原uint32种子显式映射至API范围并逐候选记录；已有块不覆盖，后端故障退出供监督重启。孤立pilot覆盖batch4/8/16及缺块恢复，禁止写生产done或PILOT_COMPLETE。只有真实pilot通过后才发布PRODUCTION_READY.json；目前尚无READY。

新HF第4块已完成，当前总覆盖old200/new200/SG150。GPU0在该块后半段被外部yjx生成进程占用，32条计时被外部owner观测标记，仍保留质量结果；匹配150条主速度结论不受该块影响。所有Pro卡再次无空闲，pilot及后续确认在队列等待。

## 2026-11-01 09:17 UTC：生产入口真实pilot通过

`adtacc-production-pilot01` COMPLETE：L64/256/512、rollout batch4/8/16，各16候选，共48，全部严格重放/有限坐标/OST交叉评分通过且各组16候选唯一。最大逐位置logp差为0.04432/0.04955/0.04748。隔离根目录内删除最后块再恢复，既有文件字节不变、重建块所有数组与原块完全一致；生产done/PILOT_COMPLETE没有写入。5秒采样观察到该pilot GPU显存最大21083.0MiB（非allocator精确峰值）。

CPU任务 `adtacc-production-ready-cpu01` 对26项入口/API/插件/manifest/模型/旧评分解码依赖逐一复核，已发布两存储域一致的 `PRODUCTION_READY.json`，SHA256 `a6680c351741f17679f95a873b564de6b7462d099e840573be33bc8651c896b1`。父任务负责等待第三epoch benchmark完成后调度切换，本子任务不改生产controller/launch。READY仅代表入口canary验收；300序列确认仍在继续，旧HF参考误差门槛、失败quarantine、静态checkpoint限制保持。

生产适用范围仍是冻结基座的离线候选生成。当前重放门槛按逐位置max/mean log-prob设置，不保证长序列累积log-prob或整序列重要性比值足够接近；因此不能把离线DPO数据入口验收外推为GRPO在线on-policy正确性。若未来接GRPO，应统一actor/replay环境与chunk算术，再单独验证累积ratio、权重同步和策略版本边界。

## 2026-11-01 09:43 UTC：200条结构多样性复核

独立CPU任务 `adtacc-diversity200-cpu01` 在已保存候选上计算结构差异，不依赖GT选择。SG/旧HF的平均候选对齐CA-RMSD比为0.9987（序列bootstrap95%CI 0.9785–1.0200）；接触图Jaccard距离比0.9972（0.9838–1.0108）。因此这200条上未观察到token不同但结构多样性明显下降。它不证明新增生物学family的泛化，且这些指标为辅助诊断。

## 2026-11-01 10:05 UTC：避让benchmark，迁移到GPU5

GPU0被同账号benchmark任务占用，SG第5块在启动预检被拒绝，未执行、未生成候选。复查GPU5释放后，仅迁移本实验预约0→5，保留benchmark运行，启动字节/种子相同的 `adtacc-confirm-sg-200-v6`。主协议不变；后续诊断只修正该块产物路径。跨物理GPU的质量保留、配对速度排除。GPUwatch进一步识别同账号不同RESOURCE_RUN_DIR的并发任务，不能只凭owner=wzc认为无外部干扰。

按用户最新生产切换优先级，主300确认/重放诊断之后优先做冻结v15的900条新增序列稳定性，未部署TF32和超512长序列变体排后；截止时间仍12:22 UTC，未执行项将明确列出。

## 2026-11-01 11:02 UTC：300条结构多样性与匹配环境重放

正式300条×16候选的SGLang对新版HF重放全部通过，最坏逐token绝对logp误差0.00092745，最坏整候选累计logp差0.00145495。这是静态相同checkpoint的事后数值核对，不修改原HF生产重放门槛，也不等同在线GRPO权重同步验收。

CPU资源任务`adtacc-diversity300-cpu01`完成：SG/old候选间对齐CA RMSD比0.99921（95%CI [0.98146,1.01780]），contact Jaccard距离比0.99552（[0.98512,1.00583]），未观察到这300条工程样本的结构多样性塌缩。原始/新版HF/SGLang各4800候选均参与，非按GT筛选的子集。结果在`analysis/confirmation-diversity-summary.json`。

同批300条，仅在独立旧HF重放诊断中将18层prefill显式三角求逆改为新版`solve_triangular`路径后，最坏逐token logp差降至0.00066948、最坏候选累计差0.00157463，全部通过原门槛。这支持旧prefill数值路径是主要差异来源，但该改动未进入生产或DPO训练teacher；将来升级teacher仍需版本化重算/对齐，不应静默混用历史logp。

## 2026-11-01 11:08 UTC：greedy B1能提速，但不是历史标签无损替换

独立`adtacc-greedy-baseline-diagnostic01`完成22条：原10条调参样本，加按旧300条分来源/长度20%阈值预先选定的12条边界附近样本。全部用实际B1、相同原FP32 Euler200分别解码；SG与旧HF各测一次，排除首条预热。旧HF现场结果与已有缓存TM最大差0。

SG greedy AR约4.559倍，包含解码和评分的baseline约2.540倍，但仅11/22条token完全相同，平均TM差−0.001320，最坏绝对差0.04786。边界12条中2条跨固定旧阈值：PDB L141的0.68995→0.66446，PDB L416的0.86166→0.86194。没有跨TM<0.5的病例，但样本很小且有意选择边界，不能推断总体标签稳定率。B1和先前B16的greedy一致数不同，也说明不能把批量形状影响忽略。

建议当前生产仍保留原HF greedy与原teacher replay，仅将新候选AR切SG；若后续要求greedy也切SG，需定义新的baseline版本并重新评估分层阈值，而非覆盖旧标签。本诊断没有更改StaticADTSampler、worker或READY任何依赖。见`analysis/greedy-baseline-summary.json`、`greedy-baseline-diagnostic/selection.json`和独立NPZ。

## 2026-11-01 12:21 UTC：压力试验按预算结束

`adtacc-stress-sg-multi4-v15-01`在12:19:34被资源执行器按4293秒上限终止，状态`RUNTIME_LIMIT`、exit−15；这是预定预算截断，不是OOM或模型崩溃。完整日志组覆盖748/900条（PDB352、AFDB396）、11,968候选，11,872合格，742/748条通过原teacher门槛；全部已记录坐标有限，每条16候选均唯一。未完整记录的最后一组不计入结果。排除首组预热后候选管线2.797合格候选/秒，包含Atlas、SG候选、原重放、Euler200、评分、NPZ与结构诊断，但不包含greedy baseline；不能直接与上表完整生产前处理链路比较。也没有同批旧HF压力对照，因此不据此断言额外748条质量非劣。

GPU5上的本试验父/SG子进程已清理，未停止其他进程。控制器原终态集合遗漏资源执行器实际的`RUNTIME_LIMIT`名称（只列了`TIMEOUT`），已补齐并重启H100控制器以归档终态；没有重启GPU或延长预算。冻结READY/生产入口未改。

截至收尾，主GPU队列94个COMPLETE、16个FAILED、1个按预算RUNTIME_LIMIT；失败包含适配负结果和未执行的资源抢占拒绝，保留各回执，不等同16次训练不稳定。试验进程累计25,784秒（约7.16小时，包括加载、CPU评分、GPU等待，绝非纯GPU计算时长）。明确记录的两段占卡等待合计4,957秒（约1.38小时）；10小时墙钟其余包括开发、探测、分析与收尾。没有抢占别人来填满预算。

未执行项目：剩余152条首批压力序列、额外2000条压力输入、>512长序列哨兵、300条TF32解码确认、后排原生baseline批处理/compile试验。它们不计为验证成功；API当前仍限制L60–512。vLLM-Omni仅官方支持性审查，无GPU实测。结论只适用于静态u076000工程采样，不证明DPO训练收益、独立家族泛化或在线GRPO权重同步正确。

12:22:22 UTC收尾核验：`controller-state.json`记录`reason=deadline`、active=null；GPU监督、资源观察、可用性观察三个服务均inactive。`reservation-released.json`确认只移除了本任务Pro5000-2 GPU5预约，未触碰其他任务。原生GPU工作于12:19:34已结束；12:23之后只做CPU证据整理与报告复核。

## 最终复核与复现入口

12:23证据整理14个步骤全部成功，18个正式确认run的60份源码快照审计通过，全部run日志和正式候选NPZ收集成功。只缺少三个对应未执行队列项目的可选文件（baseline-batch、TF32大样本、compile），不是已完成结果丢失。人工复核回执：实验根目录`FINAL_REVIEW.json`。压力阶段781次约5秒采样的显存最大27,203MiB、平均GPU利用率84.55%；这是观察值，不是分配器峰值，也不意味着其余阶段持续占满。

复现应在新的空闲资源和独立输出目录执行，不直接覆盖已冻结产物：

- 完整环境、API契约和安装方式：代码目录`README.md`，分发wheel `dist/adt_static_sglang_sampler-0.1.0-py3-none-any.whl`；实际生产依赖由`PRODUCTION_READY.json.inputs`逐文件SHA绑定。
- 原执行命令、资源与输入SHA：实验根目录各`*-task.json`及`*-launch.json`、`queue.json`；目标节点原始`request.json/status.json/task.log`已收集到`evidence/run-logs/`。
- 单个SG确认块的实际参数：`adtacc-confirm-sg-000-v5.py --backend sg --with-baseline --decoder-batch-residues 8192 --score-workers 4 --batch 16 --limit 50 --offset 0 --workload workload-stress.json`，使用原Python环境；其他块offset按50递增。经资源执行器probe→plan→launch运行，代码内部启动固定新版SG环境。
- 离线分析可直接运行代码目录`analyze_confirmation.py`、`analyze_stress.py`、`analyze_greedy_baseline.py`，只读取H100收集证据。完整重建入口`finalize_evidence.py`；运行记录在`deadline-evidence-receipt.json`。
- 主要数字：`analysis/confirmation-300-frozen.json`、`confirmation-diversity-summary.json`、`stress.json`、`greedy-baseline-summary.json`、`resources.json`。可分享图：`analysis/ar-throughput.png`、`confirmation-TM.png`、`confirmation-phases.png`（均有PDF）。

生产建议：采用已验收的静态SGLang候选入口，保留旧HF greedy、原teacher重放与失败隔离。优先降低baseline重复计算和改进原生Euler阶段；不要把TF32解码或SG greedy静默当作原结果等价替换。若后续将旧teacher的prefill数值路径升级或切换全部baseline，应独立版本化数据/标签，再验证训练语义。
