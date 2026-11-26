# B1独立测量接法

`b1_entry.py`运行原样migration入口，仅在原adapter安装后包装Trainer增加measurement callback。原A文件未修改。复用实际27B源`scinetics.train.callbacks.window_metrics`纯计算；其原health计数未shift labels且计时以logging窗口为界，因此只加最小step callback。9B a2是不同自建训练循环，不能直接套用。reader、packing、loss、optimizer不变。

GPU未来命令（本次未执行，需A释放、RESOURCE互斥分配及同24GPUh余账）：

```bash
MIGRATION_STOP_STEP=<起点step加12> MIGRATION_SAVE_BY_MONOTONIC=<本次allocation保存触发时间> \
<原27B-H-python> <B-packet>/b1_entry.py \
 --migration-entry <原packet>/migration_entry.py \
 --config <B独立config.json> --recipe <B独立recipe.json>
```

将本目录`measure.py/b1_entry.py`一起复制到B独立packet，原migration packet保留。B配方只改独立zero3的overlap_comm=true、独立run_root/output和同48分区起点checkpoint；入口原config/recipe参数、fastpath断言、迁移恢复与保存逻辑继续生效。

每个optimizer step的on_step_begin先CUDA synchronize/reset peaks，计时到on_step_end同步完成，覆盖训练步、反向与optimizer；**不包括该步首次CPU dataloader取数/拼批、初始化、checkpoint保存与测量collective/log开销**。H2D若在Trainer.training_step里执行则包含。各rank从实际attention_mask.sum取未padding输入token、labels[...,1:] != -100取shifted监督token；all_reduce SUM token、MAX elapsed/peak allocated/reserved。输出rank0 `run_root/b1-metrics.jsonl`，各step仍有原训练loss/norm记录。CUDA/device-side计数的item同步开销包含在当前计时，属于测量开销。

每次进程运行前2个完成optimizer更新为warmup，保留原记录但measured=false；随后10更新用于比较。汇总仅取同起点同数据的10条measured记录：`Σ实际input / Σmaxrank_seconds`、`Σshifted_supervised / Σmaxrank_seconds`；不可平均各步tok/s。peak取这些步max，warmup峰值另列；GPU预算仍计全部初始化/warmup/save/cleanup。

CPU检查已运行：`python3 check_cpu.py`，两rank token100/60、监督25/15、耗时2/4秒，聚合应为160/4=40 input tok/s、40/4=10 supervised tok/s；峰值allocated1500/reserved2000。此均为mock数字，`cpu-mock-result.json`不是GPU吞吐证据。没有执行CUDA、Trainer callback或collective，未来GPU首跑仍需核对allrank receipt及同步路径。

**仅48rank/micro4/GA1**。measurement和现有migration adapter均明确拒绝其他shape；micro1/GA4、micro2/GA2虽算术保持global192，首批映射、microstep计数、cursor与监督loss归一化尚未适配。不要删除assert伪称支持。此helper仅补B1准备，不增加GPU预算，也不改变A。

成对吞吐比较必须另设B0（overlap_comm=false）与B1（true），两臂从同一checkpoint、同一数据/cursor起点开始，使用同一measurement，各跑2次warmup＋10次测量更新。A只有4步的保存/恢复门禁，不可作为B1吞吐baseline。两臂的初始化、warmup、测量、保存与清理成本都占同一24GPUh剩余额度；若余额不足完整跑两臂，只报告已执行单配置数据或CPU准备，不给提速结论。此处仅补比较条件，不执行新测试或GPU。
