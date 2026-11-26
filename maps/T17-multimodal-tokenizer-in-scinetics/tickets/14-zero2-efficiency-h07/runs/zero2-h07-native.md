---
run: t17-14-zero2-h07-20261118-r4
ticket: T17-14
status: failed
budget: original shared480GPUh; R4 <=12600s x8GPU=28GPUh, includes init/failure/save/cleanup
updated: 2026-11-18T10:00:27.473754+00:00
---
# h07 原生27B ZeRO2 容量与更新复现

服务[本票](../ticket.md)。在实际3步和保存milestone后补写；最终恢复回执序列化失败，尚非完整保存恢复验收通过。

## As launched

| 项 | 实际记录 |
|---|---|
| Data（verified） | H100T `.../runs/t17-14-zero2-h07-20261118-r4/packet/sample-encoded.json`；真实FineDNA L3原前64行，原生assistant-only；64行83991input/7293监督，screen前48行73883input/5683监督，最长15432，不截断 |
| Init（verified） | `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica`，原模型rows248320/原AutoTokenizer248077；从原起点fresh，不消费expanded IDs |
| Code（verified） | launch前提交40b1da2；实运行R4/packet/measure.py、node_run.py；导入scinetics helper位于T17-13运行目录source/src；非migration adapter |
| Config（verified） | [实际已选择配置](../r4-actual-best-config.json)：BF16、ZeRO2、CPUAdam offload/pin_memory=false、GC64层、micro1/GA2/global16、lr1e-5 constant、weight_decay0、clip1、seed42；每micro右pad至16倍数，masked padding不计有效吞吐 |
| Environment | verified interpreter `/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1/bin/python`、Torch2.8.0+cu128（CPU实际probe）；reported固定环境TF5.6/DS0.17.6/TorchAO0.13；CUDA_HOME12.8、PATH含env/Ninja/CUDA、MAX_JOBS2 |
| Hardware（verified） | h07，8×H100约79.18GiB；16逻辑CPU[0-7,64-71]/768GiB，24协作锁；R119 |
| Output（verified） | R=`/mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4`；R/status.json、每候选metrics；checkpoint在R/saved-best/checkpoint/step3 |
| Deadline（verified） | actual start09:03:43Z +12600s→12:33:43Z含清理；全局原18:07:04.797836Z/480GPUh不reset |

实际launch：`ssh -o BatchMode=yes h07 'python3 /mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4/packet/launch_detached.py'`。
现有intent不可重跑；detached supervisor213984/watch3084096均PPID1/SID同PID/无TTY。

## Milestones（verified）

- BF16 m1完整3step；[初筛](../baseline-screen.json) step2+3：191.762920 inputTPS/13.084315监督TPS，峰allocated76060274688B/reserved80859889664B。
- 同输入重复保存run完整3step；[暖缓存记录](../warm-reference.json) step2+3：377.111758 inputTPS/25.730986监督TPS。缓存/形状编译影响显著，不能归因为配置收益；无重复种子误差估计或质量结论。
- [原生save](../r4-saved-best-saved.json)：step3、8optimizer shards，386.9237s；native model state与optimizer均落盘，随后才启动fresh restored-best。
- 恢复在`phase(restored,client_state=state)`因Tensor无法JSON序列化失败，未更新至4；源码控制流显示已到load/step3断言之后，但没有完整恢复更新验收。见[错误栈](../r4-restore-stack.txt)。
- 最终[释放](../r4-release.json)：R4 nativeGPU6.297752792h/CPU18776.757444s，锁闭/apps空；[最终状态](../r4-terminal-status.json)含清理计6.298209848GPUh，合计B已知7.569354040GPUh（不含共享R103）。

## Lineage、比较与恢复

R106 CUDA11.5/torch12.8、R107 Ninja PATH、R111漏train造成GC失效均执行故障，排除方法结论；[释放账](../r1-release.json)、[R2](../r2-release.json)、[R3](../r3-release.json)均保留。
R4 m2同global16完成2步后长样本OOM；GPU Adam首步前OOM；FP8实际转换496层但Dynamo默认8种重编译上限触发0step，不等于硬件不支持。
比较必须同原模型/原tokenizer、前48固定行、assistant标签分母、global16及CPU/GPU配额；分冷初始化、shape-cache、训练窗口、保存恢复wall。
恢复命令已实际由supervisor发出：`/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1/bin/python -m torch.distributed.run --standalone --nnodes=1 --nproc_per_node=8 --master_port=29845 /mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4/packet/measure.py /mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4/packet/restored-best.json`；配置从saved-best checkpoint tag step3恢复。
重现需新run/intent、RESOURCEfresh、保持原硬截止；不要重跑现有launch。新allocator/compile候选由独立T17 driver派，本worker只完成R4边界。
