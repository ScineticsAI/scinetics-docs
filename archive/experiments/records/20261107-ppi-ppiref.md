# G16：旧池加 PPIRef，10 个 epoch 与周期 FoldBench 监控

**状态（2026-11-07 18:02:42 UTC）**：h100-test 8 卡的干净 attempt 已完成 20 次更新、160 道题访问，当前 epoch 1；检查点已保存并核验，数值守卫通过，无失败文件。最终池为旧题 2,833 对＋PPIRef 9,154 对，共 11,987 对。目标精确遍历 10 次（119,870 道有效题目访问），每 500 次更新或 epoch 结束完成一次 FoldBench 评测再接续。前序 G128 与数据调查见[原实验第 15 节](20261104-ppi-grpo.md)。

## 问题与固定协议

检验增加 PPIRef 数据并长训后，G16 的 FoldBench 贪心与采样表现如何变化。本次只运行用户指定的一个混合池实验，不另启旧池对照；额外训练预算与新增数据的作用不能仅凭这一臂分离。FoldBench 已被多次观察并用于本轮定期监控，作为开发/回归集，不宣称封存确认。

| 项目 | 本次设置 |
|---|---|
| 起点 | an2 u120488，SHA256 `ee420cb40399f73b95e09eb2859afc2eda8f526a3ed8b84fc03032d79181b31a`；新 LoRA，不加载 G128 或旧 G16 adapter。 |
| 旧池 | 原 G16same 的 `ids-k128.txt` 清单，与 PPIRef 一起重新做本轮统一留出同源隔离与链对去重；统一隔离后本次保留 2,833 对。 |
| 新来源 | 官方 PPIRef50K，先前排除旧精确链对与留出 PDB 后的 47,852 个候选。使用可读取的 6Å ZIP 与 wwPDB mmCIF 恢复双链。 |
| 训练 | 每题 K=16、T=1、FP32、Euler50；LoRA r8/α16、lr 1e-5、KL β=0.02、clip 0.2、old_logp=replay，每组只更新一次；clash gate [0,0.1]，min_reward_std=0.02、std_floor=0.05。 |
| 硬件 | h100-test GPU 0–7，8 rank，每卡 1 rank，multi_group；每步最多 8 道题，共 128 个在线候选。训练使用固定容量缓存、单 token 编译与 inference_mode；CPU 评分进程在 CUDA/通信初始化前创建。 |
| 数据遍历 | 合格旧题与新题自然合并，不额外过采样旧来源；固定种子 20261107、一次打乱后在 1,024 题窗口内按长度排序。10 个完整数据遍历，低方差组跳过 optimizer 但计为已访问。末批不足 8 题时屏蔽多余 rank，避免跨 epoch 补题造成重复计数。 |
| 定期评测 | 起点一次；之后每 500 次有效更新或每个 epoch 结束，先到者触发。暂停训练，在同一 8 卡/同一分片安排上完成 FoldBench 269 对的 greedy 与每题 sample@16，再恢复。固定末个 epoch 的模型，不按中间 FoldBench 最优值挑结果。 |
| 指标 | 全集与非堆叠 235 对：平均 DockQ、单样本命中率、pass@16、clash；对同机起点做逐目标配对 bootstrap 5,000 次，区间未做多重比较校正。命中为 DockQ≥0.23 且 clash≤0.1。 |
| 终止 | 精确访问合格池 10 遍；数值/身份/数据失败时停止，不放宽守卫。监督器运行保护上限 14 天，磁盘保留 100 GiB。 |

## 数据接入与实际准备

1. 官方子集源 `anton-bushuiev/PPIRef/ppiref/data/splits/ppiref_6A_filtered_clustered_04.json`，Git blob `6970aabfaffbbcb9ec0b30141bdf373dd50eb008`。本轮候选清单沿用前序 47,852 对，不能当成已通过训练准入的数量。
2. 官方子集涉及 37,337 个 PDB 条目，其中本地 wwPDB 可读 37,316 个，21 个缺失，按明确缺失排除。传输为按清单读取源文件到 h100-test，源文件只读、不改权限、不移动或删除。源 node-16 只做文件传输及 2 线程 zstd 压缩，不占其 GPU；解析、筛选、训练、评测均在 h100-test。
3. 从 CIF 的 entity 序列与 label_seq_id 恢复完整观测链段，保留内部缺失行；每链至少 20 个 Cα，观测占跨度至少 75%，最大内部缺口 60，总长≤600。不把界面片段直接拼为连续序列。
4. 同时读取 PPIRef ZIP member，严格核对链名、作者残基号与插入码。共同界面 Cα 每链至少 5 个，联合刚体映射 RMSD≤0.2 Å、最大误差≤1 Å；全文参考坐标保持该联合构象关系。每侧至少 10 个界面接触残基，native clash≤0.1；保留 CIF SHA256、ZIP member CRC 和映射回执。
5. 全部候选与旧题一起对 FoldBench、cxval2、rlval400、val500 的全部链做 MMseqs 搜索，先用规范 uint8 氨基酸序列做精确相等排除，不依赖统计显著性或低复杂度屏蔽；MMseqs 关闭 masking 与 composition-bias correction，identity≥0.4、max(qcov,tcov)≥0.5、E≤1e-3 时剔除整对。之后训练链做 40% identity、双侧 80% coverage 聚类；每个无序链聚类对只保留一条，优先保留旧题。源内 iDist 去重不代替这里的训练/评测同源隔离。
6. 最终 NPZ、来源 JSONL 和 DATA_READY 写入 SHA256；只有旧来源与 PPIRef 均非空、数据 hash 核对及起点评测完整，才启动混合训练。

**已核验的小样本**：PPIRef `3hch_A_B` 恢复为 145+145 行，联合界面 Cα 映射 RMSD `2.60e-6` Å，native clash=0，两侧接触数 23/20。10 epoch 非整批计数、断点后剩余题连续性和单 rank 行为有 3 项测试通过（含多个池大小与 world size 子例）。

**17:39 UTC 观察**：恢复处理 24,600/34,364 个候选 PDB 分组，得到 17,217 对坐标候选；尚未进行该批的同源过滤与最终去重，不能称已新增 17,217 条训练题。FoldBench greedy 8 个分片已完成，sample@16 仍在运行。

## 准备阶段回执

原始传输与坐标恢复资料保存在 h100-test `/mnt/1102-5t/users/wzc/adt-rl-data/ppi/G16-ppiref-20261107/`。CPU 构建由 `ppi-g16-ppiref-data-20261107` 停止后，修复读取方式并由 `ppi-g16-ppiref-data-a2-20261107` 完成；起点评测 run 为 `ppi-g16-ppiref-baseline-20261107`。原协调器已完成其启动动作，不负责下方有效 attempt 的运行监督。

代码正本为 `/nas/nas8/users/wzc/code/adt-rl/ppi/ppiref_experiment/`；本地请求与探测回执在 `/nas/nas8/users/wzc/experiments/ppi-g16-ppiref-20261107/`。当前有效训练根、监督 run 和健康监控均以下方最终表格为准。

## 最终数据与有效 attempt（2026-11-07 17:58–17:59 UTC）

全量 47,852 个候选恢复得到 24,490 对坐标候选；首次统一筛选与去重后为 12,016 对。独立精确序列审计发现其中旧题 `5yan:B+C` 有一条链与保护集相同，原 MMseqs 筛选漏过；该 attempt 已停止，所有训练权重废弃，不参与后续恢复。由此确认“只有 MMseqs 统计门槛”不足以代替显式精确链排除。

修正时，先移除该精确重叠对，再关闭低复杂度 masking 与 composition-bias correction 重做同源筛选，又去掉 28 对（旧 10、新 18）；最终 **旧题 2,833＋PPIRef 9,154＝11,987 对**。该池是先前已做链聚类对去重集合的子集，未另行补回被去重丢弃的候选。独立 DATA_AUDIT 验证了唯一 ID、两链长度/行数/atom14 形状、所有坐标有限、氨基酸范围、每条来源映射以及与保护集规范序列的精确交集为 0。最终 pool SHA256：`4074d53d0878ef83013b87e33881ae0ee4d93a611f6e2ab33fa18d05335fec84`。

有效运行根改为 h100-test `/mnt/1102-5t/users/wzc/adt-rl-data/ppi/G16-ppiref-20261107b/`；没有复用失败 attempt 的 adapter 或 optimizer，从 an2 u120488＋新 LoRA 重新开始。source 包、pipeline、训练配置与数据 hash 已冻结在 `EXPERIMENT.json` 和 executor 请求中。起点 FoldBench 是相同 an2、相同 h100-test/8 分片的纯起点评测，可复用其原始评测 JSON；它没有评测失败 attempt 的权重。

| 本次起点 FoldBench | 全集 269 对 | 非堆叠 235 对 |
|---|---:|---:|
| greedy 平均 DockQ | 0.05246 | 0.04429 |
| greedy 成功率 | 5.58% | 3.83% |
| sample@16 单样本平均 DockQ | 0.04218 | 0.03506 |
| sample@16 单样本命中率 | 3.90% | 2.13% |
| pass@16 | 20.82% | 12.34% |

这些是本次同机起点，不能直接和 Pro 上旧结果逐题配对。首次 smoke 完成 update 3、24 道题访问、8 个 rank RNG 检查点；最后一组 gradient norm 0.4552，parity mean/p99 0.00365/0.01789，通过守卫。已自动恢复到下一训练段，目标 update 500，之后评测 FoldBench；这 3 次更新计入正式第一个 epoch，并非另开训练臂。

| 当前监督对象 | 实际回执 |
|---|---|
| 有效训练 run | `ppi-g16-old-ppiref-clean-10epochs-20261107`，监督器 PID 2227557，最长 14 天。 |
| 独立只读健康监控 | PID 2228266，每分钟写有效运行根 `health.json`；含监督器/管线状态及最新 FoldBench 结果。 |
| 管线进度 | `pipeline-status.json`（训练阶段每 5 秒）、`train/metrics.jsonl`、`train/latest.pt`。 |
| 评测 | `eval/epoch000/`、`latest-foldbench.json`；每次 checkpoint 评测后追加 `eval/epochXXX-uYYYYYY/` 并生成逐目标配对区间。 |
| 数据与审计 | `DATA_READY.json`、`DATA_AUDIT.json`、`mixed-provenance.jsonl`、`mixed-pool.npz`、复筛的 query/protected FASTA 与命中表。 |

原根 `G16-ppiref-20261107/` 保留源文件、坐标恢复产物及失败 attempt 回执；原训练 run 为 STOPPED，不能用它判断当前进展。早先 CPU 构建 attempt 因 NPZ 数组重复读取而停止，修复并通过回归测试后由 `ppi-g16-ppiref-data-a2-20261107` 完成；复筛与独立审计先于有效 attempt 的启动。


18:02:42 UTC 巡检：有效 attempt 更新至 20、cursor 160（第 1 个 epoch 的 1.33%），最后组长 196 残基、完整步 10.02 秒、rollout 5.39 秒、grad_norm 0.3113、KL 9.21e-5、parity mean/p99 0.00394/0.02233。此前独立 torch.load 已核验 update 15 / cursor 120 的 `latest.pt` 与 8 份 RNG；所有已读取训练回执 parity 通过，无 failure 文件。监督器及只读监控均存活，下一段目标 update 500，尚未生成训练后 FoldBench 分数。


## 第 1 轮结果与第 2 轮进度（2026-11-08 03:35 UTC）

已完成 update 500、1,000 与第 1 轮末 1,493 的全部 FoldBench greedy/sample@16 评测，每次都是 8 个完整分片。第 1 轮精确访问 11,987 道题，末尾评测于 01:32:43 UTC 完成；已自动恢复训练。03:35:52 UTC 的训练回执为 update 1,977、cursor 15,875（累计 1.324 轮，即总 10 轮预算的约 13.2%）。下次评测目标 update 1,993。

| FoldBench 269 对 | 起点 | step 500 | step 1,000 | 第 1 轮末 step 1,493 |
|---|---:|---:|---:|---:|
| greedy 平均 DockQ | 0.05246 | 0.04980 | 0.05507 | 0.06353 |
| greedy 成功率 | 5.58% | 5.20% | 5.95% | 7.81% |
| sample@16 单样本平均 DockQ | 0.04218 | 0.04411 | 0.04677 | 0.04835 |
| sample@16 单样本命中率 | 3.90% | 4.21% | 4.62% | 4.79% |
| pass@16 | 20.82% | 23.05% | 22.30% | 21.56% |
| sample clash 比例 | 27.37% | 24.95% | 22.70% | 22.07% |

第 1 轮末对起点的逐目标 5,000 次配对 bootstrap 95% 区间：采样平均 DockQ +0.00617 [0.00287,0.00984]；单样本命中率 +0.883 pp [0.256,1.603]；贪心平均 DockQ +0.01107 [−0.00117,0.02359]；贪心成功率 +2.230 pp [−0.372,4.833]；pass@16 +0.743 pp [−2.612,4.461]。这是重复查看的开发监控，未做多重比较修正；采样指标的小幅改善不等同于贪心已获得确认性改善。

非堆叠 235 对：greedy 成功率 3.83%→5.11%（差值区间跨 0）；采样平均 DockQ 0.03506→0.04060；单样本命中率 2.13%→2.79%，差值 +0.665 pp [0.106,1.330]；pass@16 12.34%→14.04%，差值区间跨 0。

监督复核：所有已读训练 parity 均通过，parity_skip=0，无失败文件，健康监控与 supervisor 均存活。最近 100 组平均长度 307.5 残基，平均完整步 13.72 秒（rollout 8.16、reward 2.38、parity 1.88、update 1.30 秒），平均 KL 0.00712、grad_norm 0.2893。8 张卡均有 GPU 计算与显存占用。证据为有效运行根的 `pipeline-status.json`、`epochs-status.json`、`health.json`、`train/metrics.jsonl` 及各 `eval/epoch001-u*/comparison.json`；当前最新完整评测为 `epoch001-u001493`。
