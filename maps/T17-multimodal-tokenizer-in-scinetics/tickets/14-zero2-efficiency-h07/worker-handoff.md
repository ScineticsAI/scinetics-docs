# TRAIN B：R4边界完成，交独立T17 driver
更新：2026-11-18T10:00:27.473754+00:00；上下文摘要已保存，尚未执行compact。
## 归属与约束
- 唯一owner `/root/zero2_h07`，仅写本票；本票边界内执行不变；普通状态/产物→T17-DRIVER，资源/环境→RESOURCE(Infra)，数据→DATA。
- T17既有map/claim不变；仅h07八卡，禁止ZeRO3；不占h01/h02或A/C节点，不push。
- 原模型 `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica`，官方tokenizer实len248077、原model rows248320；不扩词表。
- 本票固定64条真实FineDNA原L3消息；原生assistant-only labels，不截断、不重解释旧expanded ID；只是文本工程样本，不是完整正式数据/3D验证。
- `sample-encoded.json`在下述R4/packet：64行83991input/7293监督；比较前48行/3update、global16、seed42、micro1GA2或micro2GA1。
## 当前终态（无在途业务）
- R119已释放；run `t17-14-zero2-h07-20261118-r4@h07`；unique intent `t17-14-h07-zero2-screen-r4`。
- R=`/mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4`；原始状态R/status.json。
- 原supervisor213984/restore torchrun295405均已退出，GPU apps空/24锁闭；无pane依赖，p24/p25已关闭。
- 历史只读watch3084096及迁移后3466271均已退出；最后状态保存在watch-state.json/notification；没有残留业务。
- watch源码primary现为T17 driver session01a1ee0b-6b06-7832-86fb-efd89be0c36c；response120/handling600超时仅TRAIN，不自动PROJECT；不自动launch/retry/stop。
- 最后实读：R4 FAILED/restored-best；保存step3/8optimizer shards成功386.9237s。load后receipt序列化Tensor报错，无step4；r4-terminal-status.json/r4-restore-stack.txt。
- 终态aggregate steps=8是各候选累计，不是一个模型连续8步。实际模式8rank均training=true、64层GC active。
## 已有有效证据
- BF16+ZeRO2 CPUAdam offload m1/GA2已完整3update，73883input/5683监督；`baseline-screen.json`与`r4-bf16-offload-m1-metrics.jsonl`。
- 初筛step2+3共299.213216s：191.762920inputTPS/13.084315监督TPS；峰allocated76060274688B/reserved80859889664B。
- 冷暖边界必须保留：saved-best同首组重复仅66.3988s vs初筛192.6621s；step2重复56.8523s vs初筛149.6701s。
- 因编译/缓存影响，不能将m2初筛同step2 61.121s vs149.670s直接归因纯micro的2.45倍收益；最终分初筛和暖缓存保存run。
- m2/GA1完成2update后长样本OOM，失败不可丢：`r4-bf16-offload-m2-*`；R0 request362MiB/free350MiB，R6 request2.37GiB/free1.80GiB。
- GPU Adam m1首步前OOM（需6.40GiB仅free768MiB），`r4-bf16-gpuadam-m1-failure.json`；单8卡此配置不可行。
- FP8实际转换496个Float8Linear/496编译区；`r4-fp8-conversion-rank0.json`；0update因Dynamo默认recompile_limit8，第9种width触发。
- FP8没有完成kernel/profile、更新或保存恢复；此为编译配置故障，不能声称硬件不支持。
## 预算与期限
- 原10h统一截止2026-11-18T18:07:04.797836Z/累计480GPUh，含原R103约9.1705GPUh，绝不reset。
- B前R106/R107/R111失败累计1.27114419195GPUh，见r1/r2/r3-release.json；CPU实耗也在原件。
- R119实际启动09:03:43Z、12600s硬限→12:33:43Z，含保存清理；16CPU[0-7,64-71]/768GiB/8GPU/24协作锁。
- R4已结束：native release6.297752792GPUh/18776.757444CPU秒；含最后清理保守计6.298209848GPUh；B已知总7.569354040GPUh，不含共享R103。
- R3 eval漏train导致GC未生效的OOM已排除容量结论；已CPU实际HF eval负控/train正控PASS，源码40b1da2在R4启动前commit。
## 下一动作与恢复
- 本worker当前边界done，未完整验收：新driver派fresh worker仅将restore receipt的client_state限自有标量，再从已有checkpoint恢复1step到4；不要重训前3步或重复R4。
- 已提交best-observed-config.json/best-zero2.json、terminal-summary.json和runs/zero2-h07-native.md；训练/保存已证，恢复更新未证，不以finite/PID/COMPLETE验收。
- `allocator-screen-prereg.json`已前置登记下一候选（未launch）：m2唯一改expandable_segments=True，同输入/global16，3step≤1200s。
- 下一FP8重试需先前置记录Dynamo recompile_limit128/accum512；当前live R4不热改，仍须真实kernel、更新与保存恢复。
- allocator/compile后继只由新T17 driver派；本worker不在旧root追加运行。保持更早B12:34:44与原全局预算，不因重组/compact重启。
- 历史代码R/packet/node_run.py与measure.py，launch_detached.py受唯一intent/24锁；恢复失败在measure.py:89 phase(restored,client_state=state)，后继仅scalar receipt修复。
- 环境t17-fp8-20261116-r1；CUDA_HOME=/usr/local/cuda-12.8，PATH含FP8env/bin+adt-rl/bin(Ninja)+CUDA/bin；MAX_JOBS2。
- h07本地CPUAdam已编译cache `/tmp/scinetics-2100/t17-14-r3/extensions`；CPU_PASS原件cpu-optimizer-probe.json；不可当跨节点共享/完整GPU证明。
- 安全compact时点：当前边界已完成/清理，无未提交交互或活业务；交driver后可compact。尚未实际compact，禁止clear/reset/重复恢复。
