# 实验记录归档索引

目录内报告保留原观察时点。下列原索引中的状态描述也是历史快照。正在使用的两份契约和运行附件从 [在途实验](../../../experiments/README.md) 查找，可复用结论从 [项目文档](../../../docs/README.md) 查找。


- [11月17日训练、结构接口与读取结论](../../../docs/training-experiment-findings.md)：ADT主基线收益门槛未通过；语义消融、缺失结果与热工作集读取工程边界汇总。

- [仅ADT与SELFIES＋ADT两小时对照](20261117-molecule-understanding.md)：窗口结束，35完整/7截止未完成；同3轮七seed对MolStructTok改善1.02%、区间跨零，未过收益门槛。


- [共同SELFIES语义下的分子3D增益验证](20261117-molecule-semantic-3d.md)：三臂三seed完成；ADT相对MolStructTok MAE降低2.97%，未达5%预设门槛，对语义单独的增益尚不稳定。

- [N池流式加载两小时可靠性实验](20261117-streaming-reliability.md)：计划已编写，比较多种读取拓扑、混合采样、离线双3D及恢复，用户授权写完即启动。

- [SaProt 与旧 GCP 的蛋白理解对照](20261116-protein-encoder-comparison.md)：EC原划分与两路权重已定位；先冻结编码器、无CPT，逐链输入与GCP接口待适配。

- [64 卡从 N 池流式读取训练](20261116-n01-streaming.md)：64 rank 同输入短测：N 池优化 feeder 191,585 token/s、完整供数 1.11% 通过；保留 H 共享盘及旧同步远程对照。

- [梯度裁剪时间线与优化策略](20261114-clipping-optimizer.md)：DESK #82 两小时探索完成：七条1000步训练、六策略0/6通过；补充冻结权重同流1000梯度批支持参数适应参与norm下降，独立三轴PASS，18.016600 GPU·h、资源已释放。

- [2B 在 10B 交付上的梯度裁剪](20261114-gradient-clipping.md)：七条1000步运行完成，0/5变体通过原预登记联合门槛，独立三轴复核PASS；仅固定子集筛选。

- [PPU 与 Pro5000 服务器评测：精简结论](../../../docs/node-efficiency-findings.md)：面向非技术读者，概述整机训练、CPU数据处理、推理服务表现与选型边界；详细证据见完整评测报告。

- [首云 OSS 传输与公网带宽评测](20261111-oss-bandwidth.md)：2026-11-03 node-3 直连庆阳桶的探索性测速；512 MiB 分片上传 2 路 60.79 Mbps、8 路 82.49 Mbps，500 Mbps 端到端效果未验证；原始终端日志未单独保存。

- [三池训练资产：十小时自动化构建](20261109-three-pools-build.md)：候选包 `RELEASE_CANDIDATE` 已封装并验收为 `ACCEPT_WITH_HOLDS`；三池 89857/704/64315；未训练、未升格生产 L4。

- [两阶段科学迁移：实验设计基线](20261109-science-transfer.md)：任务、视图和两阶段边界已确定；配比、调度、模型 revision 和运行门槛待冻结，未训练。

- [PPU、H100 与 Pro5000 单节点效率评测方案与结果](20261108-node-efficiency.md)：两轮测量与自有进程收尾完成；99条指标、91份来源审计，模型基础权重全量SHA及关闭回执齐备。PPU优化4B／2K为43,199.76、4B／8K为38,492.50、27B／2K为7,890.38、27B／8K为7,349.10 target/s，均通过对应短门槛，27B2K含超时快照恢复例外；Pro4B优化为29,674.64／28,556.64。27B8K Pro质量失败、额外PPU MB2错过启动窗未运行均保留；H100／跨节点仅列方案。

- [四领域科学 NTP：五小时构建与验收](20261108-science-ntp-build.md)：限定数据合同已交付，独立审计PASS_SCOPED；L3知识文档与L4编码、来源及长度画像均已冻结，实际checkpoint/训练器与人类科学验收待完成；未训练。

- [G16 旧池加 PPIRef：10 epoch 与 FoldBench 监控](20261107-ppi-ppiref.md)：h100-test 8 卡运行中；第 1 轮完成、正在第 2/10 轮。首轮 FoldBench 采样 DockQ 0.0422→0.0483、单样本命中率 3.90%→4.79%；贪心成功率点估计上升但区间跨 0。

- [通用能力保留数据：L1–L4 首版建设](20261107-retention-build.md)：13 个发布物、57 个来源单元、3,519,862 行 L1/L2 已核；限域 L4 首版已发布，train 34 个 parent / 40 序列 / 11,553 监督 token，含独立回读与 TB4 66 题补查。仅内部非商业研究，未训练，规模与准入缺口明确。

- [蛋白质结构预测 DPO / GRPO：有效结论与待办](20261103-structure-dpo-grpo.md)：唯一当前正本。u076000 上离线 TM 偏好 DPO 使三套 benchmark greedy TM 提升（极值版 +0.012/+0.034/+0.028）；T11-67 首轮 D0/D1：模型最佳作正样本 ΔTM +0.009（显著），实验结构作正样本不优于它；AFDB silver 17,510 对已就绪；GRPO 工程闭环通过但断点恢复阻塞；含加速经验与下一步。14 份过程记录已归档至 [archive](../structure-dpo-20261103/README.md)。

- [PPI GRPO 与 G128 续训](20261104-ppi-grpo.md)：2026-11-07 h100-test 8 卡已从 update 545 续训至 900，最终检查点核验通过、GPU 已释放；450 步在 val500 有小幅收益、FoldBench 未见命中率或贪心改善，900 步最终质量待评测，PPIRef 扩池已初筛出 47,852 个待验候选，尚未训练 READY；详见第 13–15 节。

- [全局原始数据无损迁移与删除门槛](20261030-raw-migration.md)：用户授权无损整理后删除非保护原件；bioRxiv两处页目录和MoleculeNet共16,110文件已完成双位置恢复核验，消费者未切换不删除；三处受保护AFDB恢复根ENOENT待核实。

- [多格式小文件的 Parquet 无损整理试验](20261030-parquet-smallfiles.md)：4源4,317文件、1/4进程构建与全量字节回读通过；单份212.70→73.41 MiB，当前单文件随机读取更慢，原始数据保留。

- [AgentBench+FoldBench：2B 评测与产物](20261028-agent-full.md)：已合并另一会话的 FoldBench 与 TB2.1 产物及待办；BrowseComp 完成并自评 26/1,266 题后因配额停止，TB4 oracle 通过、模型全量未启动，3 个 H100 任务等待 node-3 空闲卡；完整成绩尚未形成。

- [D1 纯科学模态 SFT 信息卡试验](20261028-d1-sft-topology-cards.md)：9 个父对象生成 18 条详细/简短卡，165 个输出陈述有来源映射；全部 `PILOT_HOLD`，训练 READY 为 0。

- [通用 Agent benchmark 补全与 Qwen3.5-2B 基线](20261028-agent-benchmark.md)：node-3 与 yjx 共卡实测完成；fix-git一次non-thinking通过，v2 thinking超时失败；Web双模式各5题工具链通过，全集与独立答案评分未完成。

- [Qwen3.5-2B init 的 Terminal-Bench 2.1 基线](20261028-terminal-bench-2-1.md)：89 题已下载；Scinetics init 模型与服务已部署，但 r9 因 oracle 无效失败退出，0 个有效 reward。旧 Pro5000-3 服务仍存活；作为独立分支并入 AgentBench+FoldBench 接续。

- [通用 Web Search 后端与 Qwen3.5-2B 对照](20261028-websearch-backends.md)：调研 30 分 40 秒后实现 18 个后端选项，67 项测试通过；Exa 免密钥入口真实成功但模型调用时限额，自主臂未搜索，真实材料缓存诊断答对阿司匹林但未附引用。

- [T10 PDB-mix 训练速度诊断](20261028-t10-speed.md)：源码和16rank日志确认fast trainer为BF16；启动器强制关闭GDR，在线ESM与通信仍需profile；已复核步时，现有跨节点/数据比较不能归因FP8。

- [D1 实体查询鲁棒性试用](20261026-d1-entity-lookup.md)：固定两卡扩为任意已安装 CID/Swiss-Prot accession 查询；14 个真实查询、4 个非法输入通过，41,676 条图解析 review 行恢复原件 CID，跨库字段保持候选转写限制。

- [Qwen3.5-2B 的 web_search 工具调用小测](20261026-qwen35-2b-toolcall.md)：旧单题显式请求触发调用，但搜索未提供实体名称；10 月 28 日补充停止 token 混杂和 A 行答案更正，新协议见后继实验。

- [D1 第四层 Ready 来源的实体查询抽样](20261026-d1-ready-topology-sampling.md)：65 源逐项复核登记证据和 HOLD 边界；63 源读取当前侧表记录或文件登记，2 源使用既有审计样本；11 类样本深入检查字段与关系。

- [Qwen3.5-0.8B 训练与 FP8 集成验收](20261025-qwen35-08b.md)：四卡 BF16/FP8 各10步、step2→10恢复及原生权重复读通过，已合入本地 main。

## 这个目录解决什么

这里保存各个实验从问题、协议、实际运行到证据和决定的**独立正本**。同一实验的进展写回同一记录；下面的清单只帮助定位，不把不同实验的样本数、速度或通过状态相加。原始日志与大型产物仍由各实验链接到运行位置。

## 当前阅读结论

本索引的结论口径截至 2026-10-25 UTC。数据来源、科学拓扑、模型训练与评测有各自的验收门槛；某个实验完成，不能推出 D1 数据版本或模型已整体发布。当前最相关的阅读顺序如下：

| 想判断什么 | 先看哪份正本 | 当前可得的判断 |
|---|---|---|
| D1 候选数据是否形成科学拓扑 | [规则拓扑执行记录](20261024-d1-rule-topology.md)及[数据 v1 入口](../../../data_lake/README.md) | 冻结候选的来源内规则拓扑已有验收；完整跨源拓扑仍有明确缺口。 |
| 原始来源与已交付范围能否交给后续层 | [第 01 层当前结论](../../../data_lake/01-source-records/README.md) | 以 raw 登记的实际交付范围和逐项状态为准；部分下载不能称全库完成。 |
| 文本与化学候选关联处在什么边界 | [文本显式关系](20261024-text-explicit-g2.md)、[化学来源审计](20261024-chemistry-source-validation.md) | 候选边须保留原文或原始键证据；候选不等于实体身份确认。 |
| FP8 训练优化可支持什么决定 | [性能总结](20261025-fp8-performance.md)、[四卡合入门槛](20261024-fp8-merge-gates.md) | 只按各记录绑定的模型、硬件、预算与质量指标解释结果。 |

实验记录里的“完成”表示该记录声明范围的执行或分析完成；“通过”还要看该记录事先规定的门槛和独立核验。“进行中”“暂停”与“未验收”的原因在对应实验正本说明。以下为逐项记录，带日期的内容保留当时口径；判断当前数据或模型状态仍回到其主题 README。

## 逐项实验记录

- [2B 共享 H100 算子优化](20261027-2b-shared.md)：共享单卡测试完成；RMSNorm 在 batch8 的真实层前后向两轮吞吐 +12.11%/+11.39%，数值及 FP8 状态检查通过；紧凑 FLA 缓存比原缓存少占 8/32/64 MiB，尚无完整训练步提速结论。
- [ADT BF16 优化筛选](20261027-adt-bf16.md)：共享续测完成；FLA缓存完整训练步两组80步对照吞吐 +2.23%/+1.04%，两臂各158步长对照降至 +0.56%；短程数值和实验入口恢复检查通过，增加约0.768 GiB显存，尚未采用。
- [ADT 0.8B FP8 半小时调优](20261027-adt-fp8-tuning.md)：26分钟完成六种FP8候选及BF16复测；最快额外吞吐+2.82%但数值超门槛，固定状态全梯度差22.80%；未采用FP8，八卡已释放。
- [ADT 0.8B node16 训练效率优化](20261026-adt-efficiency.md)：约11小时41分钟测试完成，八卡已释放；两臂各7500步，同配置吞吐提升9.05%，训练loss趋势接近；梯度诊断完成，正式入口与下游质量尚未验收。

- [v23 GPU Direct 启用后的速度](20261026-v23-gdr-speed.md)：GDR真实通路及25步训练通过；同环境GDR/主机中转为3.836/3.708秒，GDR吞吐低3.35%，本轮未见提速；单轮短测不定因，GPU已释放。

- [Qwen3.5-0.8B 单节点 FP8 训练效率](20261026-qwen08-fp8-speed.md)：8×H100实测，TE FP8相对原生BF16吞吐+14.6%，相对TE BF16+2.7%；完成重复数1/2/2，按用户要求停止，node7/node12均无GPU任务。

- [ADT 0.8B FP8 与性能核查](20261026-adt-fp8-audit.md)：两份代码副本均未接入FP8；结合v22/v23区分组合优化收益，定位重复边界同步与混合精度路径，尚未运行新GPU对照。

- [v23 相同 batch 单、双节点扩展](20261026-v23-scaling.md)：microbatch8、全局batch1024；8/16卡各25步对照为7.127/3.721秒，双节点吞吐1.915倍。相对历史v22为3.510倍，仅作跨实验参考；用户收窄后结束额外重复，GPU已释放。

- [v23 两节点 16 卡通信与完整训练步剖析](20261026-v23-16gpu-profile.md)：16 卡诊断完成；RDMA 主机中转将小 batch 同配置步耗时从 5.040 秒降至 1.784 秒，GPU Direct 仍受阻，ACS 为主要嫌疑。

- [D1 SFT 来源内资料卡：12 小时连续构造与监控](20261029-d1-sft-construction.md)：ChEMBL 37 来源内字段生成未编码候选，逐条保留证据与问题码；每 10 分钟留进度及健康回执，训练准入另验。
- [D1 文献采集效率与增量全文试验](20261025-d1-acquisition-optimization.md)：PMC 官方 S3 与 Europe PMC 单篇/批量路线试验已结束；下载按用户要求提前暂停，最终并集及原件复核通过，未自动进入 D1 冻结四层或 SFT。

- [v23 FP8 训练优化报告](20261025-fp8-performance.md)：node16 八卡验证缓存/预取、fused CE 与 MLP checkpoint；后续简化版使用原整文读取和原生 amax 同步，已交接 v1 训练 TR-007。

- [D1 限域科学数据拓扑：12 小时规则构建](20261024-d1-rule-topology.md)：五组冻结候选、5,668 个作业的来源内规则拓扑与完整性审计通过；技术验收发现 ORD 定量语义与跨源关联缺口，12 小时监控已结束，本轮未用 LLM。
- [FP8 训练代码四卡合入验证](20261024-fp8-merge-gates.md)：node7 GPU 0–3 运行 11.692 小时至 step 4706，四卡恢复、FP8 覆盖与原生导出前向通过；可作为显式开启 FP8 的代码合入候选。
- [非蛋白原始来源路径、完整性与关联推进](20261024-nonprotein-coverage.md)：文本、化学、核酸及新增来源共66行动态队列；先补原始路径并复核G0/G1，再对通过门槛的记录做候选关联；进行中。
- [W1 新发现非蛋白原始来源路径与内容审计](20261024-w1-raw-extension.md)：NAS1 W1现存非蛋白原件2,155/2,155独立内容复核通过，SPICE原件仍缺；部分G1/G2候选桥已审计，其余在途。
- [文本来源逐文件路径矩阵](20261024-text-source-paths.md)：9个已落地原始视图的路径/清单核对；peS2o S2AG与S2ORC的来源分组已从同一批原包复核。
- [PMC、PubMed、bioRxiv 原文标识候选桥](20261024-text-identifier-bridge.md)：用可回源的显式标识投影，PubMed 参考文献 PMID 误入文章身份的问题已在 pilot 中隔离并修正。
- [文本显式身份与来源证据关系](20261024-text-explicit-g2.md)：peS2o、PubChem描述、MolTextNet、USPTO和网页原生标识的全量候选投影及原文定位样例。
- [新增 bioRxiv API 与 PMC OA 原始部分视图](20261024-text-adjacent-views.md)：两套此前未入队的可读原件路径、内容与旧视图精确标识交集；未完成采集不充作全源。
- [非蛋白文本 GPU 标注队列审计](20261024-text-gpu-queue-audit.md)：检查空闲H100是否有通过语义闸门的真实模型任务，记录现阶段保持暂停的证据。
- [化学来源路径、内容与候选关联](20261024-chemistry-source-validation.md)：首批15项逐源路径与G1边界、ZINC配对正式任务、PubChem CID复核和缺原件账本。
- [PubChem 2D/3D 原生 CID 候选桥](20261024-pubchem-2d-3d-cid-bridge.md)：冻结359个2D来源与3D已验收范围，独立审计源输入，并分桶核对同CID结构键及未匹配记录。
- [W1 ChEMBL、COCONUT 与 ORD 原生解析](20261024-w1-chembl-coconut-ord-g1.md)：按各自原生格式和字段建立G1，保留COCONUT三视图字段及顺序差异。
- [W1 ChEBI PG 原件与原生关系](20261024-w1-chebi-pgsql-g1.md)：14表原生记录、414,215条 typed relation 与PG↔SDF 505,514条来源视图边均独立审计通过。
- [W1 ChEBI 外部 accession 语义审计](20261024-w1-chebi-xref-semantic-audit.md)：区分出处与目标ID，ChEMBL参考文献候选桥全量审计进行中。
- [W1 MassBank JSON↔MSP 原生 accession 桥](20261024-massbank-json-msp-bridge.md)：修复首版ID截断后，完整候选与独立审计通过。
- [核酸来源路径、校验与候选关联](20261024-nucleic-source-validation.md)：NAS4逐路径核对及既有G1分片独立复核；序列与原生ID关系只输出可回源候选。
- [ZINC20 2D/3D 全来源最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)：2D 8,550文件、3D 49,799原包与旧盘/NAS1正式回执一一闭合；116,698份输出重算SHA均匹配，跨来源实体身份仍待验收。

新的 Scinetics 实验从问题到结论，在本目录维护一份 Markdown 正本。记录方法采用 `experiment-lifecycle` skill：先写要回答的问题和判断标准，执行后在原文件追加 attempt、观测、分析、决定与下一步。只整理文档不代表获准运行实验。

- [v23 两阶段 D1 FP8 CPT 实验](20261023-v23-cpt.md)：已闭环，node16 正式 FP8 训练停于 step 8347，最近完整 checkpoint 为 8000；保留 v22 对比、loss 与梯度结论及性能交付。
- [v23 三节点续训与稳定性评测](20261025-v23-resume.md)：从完整checkpoint-8000迁移到node3/7/12共24卡，保留冻结数据后缀与token预算，接入两项EvalScope及半小时健康检查。
- [v23 完整 optimizer step 性能剖析](20261025-v23-fullstep-profile.md)：停止 node16 正式训练后，对八卡 GA16 的两个完整更新做 PyTorch Profiler 与 Nsight Systems；定位输入等待、FP8 缩放小归约、输出头与重计算成本。

- [PMC 原文精确位置的小批次验证](20261023-pmc-batch.md)：8 篇困难开发视图的原文回读与逐位置分类完成；467/467 位置可回指，6 个表面词仍隔离，语义质量未验收。
- [豆包 PMC 引文定位修订试验](20261023-pmc-doubao-pilot-v2.md)：旧失败案例回放32/32通过门槛；新原文32篇的引用拒绝率10.44%，略超门槛，生产保持暂停。
- [FineWeb-Edu 段落质量门槛与精确提及小批次](20261023-fineweb-gate.md)：16条冻结原始行的两轮有界试验；修复证据长度误拒后，5行接收、11行排除，70处位置可回指，语义质量待验收。

## 新记录放哪里

新实验命名为 `<UTC日期>-<简短主题>.md`，直接放在本目录；标题写清科学问题，不在文件名堆叠模型、机器、状态和全部参数。若同一协议重试，继续更新原文件并给每次 attempt 标识。改变问题、主要指标、数据选择或可比性条件时，创建后继记录并互相链接。

每份记录优先呈现当前状态和已经得到的结论，再给问题与方案、执行差异、证据、适用范围和决定。计划与结果明确分开；指标注明单位、分母和对照条件。原始日志、权重、预测和大型表格留在真实运行位置，记录只链接路径与回执。未核验的内容写明缺口。

完成实验后在下方索引增加入口，并从相关的 data、models 或 benchmark 页面就近链接。跨实验总览只总结有证据支持的结论，不复制实验正文。实验页仅管理员可读；普通文档可以写公开结论，但不得包含私有 D1 数据或从私有页复制细节。


- [H100 CPU 规则解析效率与并发试验](20261023-cpu-efficiency.md)：Atlas矩阵2/4核受控基准、Change-seq全读段双端ID审计及ZINC20 3D并发试验；以合格记录吞吐和空间门槛决定扩容。

当前原始结构来源的确定性解析任务仍在运行：

- [wwPDB mmCIF 原始结构的确定性关系解析](20261023-wwpdb-source-map.md)：259,351/259,351文件及coverage finalizer通过；32条独立原始结构抽核一致，跨结构身份仍待验收。
- [wwPDB mmCIF 内显式数据库 accession 与 polymer entity/chain 的关系投影](20261023-wwpdb-explicit-accessions.md)：259,351文件全量原生引用投影及独立工程审计通过；97个异常文件已全部回读原文，128处accession冲突、45处无效区间是来源原值，跨来源身份仍未验收。
- [PPIRef 原始结构文件与链对候选解析](20261023-ppiref-source-map.md)：2,359,337/2,359,337源路径闭合，独立marker对账通过；26,644条文件名链对/坐标不一致待复核，实体和界面关系尚待验收。
- [AlphaFold Swiss-Prot CIF v4 的来源内 mmCIF 关系解析](20261023-afdb-swissprot-map.md)：542,378文件全量解析及独立coverage/hash finalizer通过；文件→entity/polymer/chain边界见记录。
- [AFDB Swiss-Prot 文件 accession 到 UniProt 主 accession 的显式桥接](20261023-afdb-swiss-accession-bridge.md)：512样本覆盖闭合，510序列exact、1连续片段、1冲突；542,378全量桥接托管运行中，secondary accession歧义与非exact均保留。
- [AlphaFold 47 proteomes v4 的多格式结构映射](20261023-afdb-47proteomes.md)：47个UP子目录的1,107,224文件来源解析和独立coverage finalizer通过；结构质量及身份仍待验收。
- [BioLiP3 原始结构归档可读性与固定试样](20261023-biolip3-structure-audit.md)：Pro5000-3固定128包读取pilot及64行注释/member join pilot通过；Pro5000-4全量member/注释join及1,223,117成员坐标G1独立审计通过；注释链语义及6例重编码待复核。
- [Expression Atlas human 全量文件G1](../../../experiments/20261023-expression-atlas-g1/PLAN.md)：G0 18,354文件/461.22GB闭合；全量原生解析覆盖与独立审计账本一致性通过，4个源截断h5ad保留ERROR（clean_parse=false），55个固定样本通过；未验收细胞/基因科学身份。

## 记录索引

- [原生FP8稳定测试版本与精度回退依据](2026-10-23-fp8-quality.md)：用户已选择原生2B、不扩词表，仅交付v1代码、token保存与W&B监控；129项CPU测试、输入身份核验完成，新增编排尚未GPU冒烟，生成质量未验收。

- [蛋白/结构原始对象发现与 G0 对账](20261023-protein-source-discovery.md)：AFDB原始与恢复对象目录分母已独立对账；恢复控制面的计划pending清单仍因权限未对账；AFDB50原始三表未定位。
- [AlphaFold 原始归档 source.tar 全量SHA核验](../../../experiments/20261023-afdb-raw-tar-integrity/PLAN.md)：1,520个原始归档对象、74.237 GB内容SHA与download.json声明全量匹配；24个分层样本独立复读通过；tar内结构成员和实体关系未验收。
- [FoldComp AFDB-v4 D21M 当前可读性与清单复核](20261023-foldcomp-audit.md)：路径已可读，340个Parquet shard的17,016,219行footer盘点闭合；压缩载荷与AFDB accession语义未验收。
- [FoldComp AFDB-v4 D21M 原生载荷G1](../../../experiments/20261023-foldcomp-g1/PLAN.md)：340个Parquet shard、17,016,219行到EOF，逐行blob SHA、全量输出gzip/receipt独立核验通过；结构解码与实体桥接未验收。
- [全部原始来源 G0 登记与 G1 原生解析](20261023-all-source-g0-g1.md)：从实际落盘文件扩展历史 42 项范围；NAS4 已完成 19,509 文件清单、内容哈希及交付manifest双向核对，核酸来源原生记录解析逐步推进。
- [JASPAR 2026 CORE 原生解析与独立审计](20261023-jaspar-native-g1.md)：PFM/SQL 全量回读、来源键候选引用与验收边界。
- [PubChem 描述、MolTextNet 与 S2AG 原始来源定位](20261023-text-source-discovery.md)：PubChem 431页 live API 原始响应与 MolTextNet 固定 revision 原始 JSONL 已完成文件级 G0；确定性 G1 方案已写，S2AG 搜索范围与阻塞已记录。
- [Proteina 官方训练索引的原包审计](20261023-proteina-index.md)：先核验五个 ZIP 成员的 CRC、原生记录分母与格式；索引 ID 不直接计为新结构实体。
- [UniRef50 代表 accession 关系的独立核验](20261023-uniref50-links.md)：38,840,027条FASTA与Parquet逐行对照通过；仅验收原始头部→representative候选边，不证明cluster全成员身份。

- [STITCH v5.0 四张原始表的规则投影与关联检查](20261023-stitch.md)：四表全量解析及独立审计通过；link→chemicals精确键行命中7,018,601,644/7,019,540,872，flat/stereo、alias/InChIKey、CID suffix覆盖与歧义统计完成，byte-span独立抽核通过。所有关系保持candidate，未合并实体；四表实测287,864,706,853 B，历史登记36.02 GB。
- [Qwen3.5 FP8 存储与通信优化](2026-10-23-fp8-memory.md)：2B/9B三对吞吐1.227/1.364倍，allocated减少6.5%/19.9%。2B/9B长程已完成，NLL相对差+0.0774%/−0.0310%；生成严格有效分数缺失，后继精度回退待验证。
- [PMC 的固定视图位置分类能否通过真实 Qwen 验证？](20261023-pmc-live-pilot.md)：固定8个困难视图，Qwen返回4完整候选、2部分、2失败；22次调用101,934 tokens，未通过准入门槛，生产队列保持暂停。
- [PubChem 五个未完成来源的后缀接续方案](20261023-pubchem-remaining.md)：五源1,343,187条后缀完成，独立源审计与v10候选登记/只读消费审计通过；359/359来源候选完整，科学身份仍待验收。
- [PubChem 月度 SDF 原始快照规则整理](20261023-pubchem-monthly.md)：242个来源文件全量解析及独立哈希/行数核验通过；159,145条通过、119条隔离。
- [化学结构与 PubChem 属性源的非 LLM 规则解析](20261023-non-llm-chemistry.md)：PCQM4Mv2原始SDF解析及输出复核完成；ZINC20 2D 8,550文件全源规则扫描已托管运行；PubChem CID属性表、可读PubChem 3D SDF仍在处理中，后者严格限定为6,843文件部分范围。
- [原生 Qwen3.5 四卡 FP8 八小时优化](2026-10-22-fp8.md)：2B/9B 长程吞吐为 BF16 的 1.239/1.368 倍，稳态 GPU 时间减少 19.3%/26.9%；诊断 NLL 相对差 +0.079%/+0.00135%，四份原生权重复读一致，长期科学质量与生产接回待验收。
- [BindingDB 多链记录的链级证据对应诊断](20261023-bindingdb-chains.md)：5,501锚点属同一签名，其16,502次链出现无精确跨链对应；原文与独立审计通过，暂不支持换序修复，身份冲突保留。
- [BindingDB 靶标证据分指与编号歧义诊断](20261023-bindingdb-conflicts.md)：6,890链固定范围及独立审计通过；5,531分指链的两侧taxid不相交，37链保留共享次级编号歧义；后继多链核验见上项，全部candidate。
- [BindingDB 靶标链与 Swiss-Prot 的候选证据桥](20261023-bindingdb-swiss.md)：3,237,052条原始记录全量回查、3,514,837链证据分母与独立审计通过；3,136,811链同记录双证据，6,853链证据分指；均为candidate，生物身份与实验质量未验收。
- [PMC 精确位置协议的离线修复验证](20261022-pmc-selectors.md)：21项测试通过，八视图中六份旧完整响应的243处位置复核一致；两份截断保留，真实模型验证仍受既有预算核验阻塞，新增调用0。
- [PubChem 候选登记的只读监控接入](20261022-pubchem-monitor.md)：CPU自动监控分别呈现旧352/359与候选354/359；365项元数据摘要及10项测试通过；页面生成器仍待消费新字段。
- [PubChem 部分后缀的接续、EOF与候选登记](20261022-pubchem-eof.md)：再增10,459条并完成真实EOF；恢复登记354/359，两份恢复来源980,395条可查询，五源余1,343,187条；后继CPU监控接入见上项。
- [PubChem 固定范围的部分接续](20261022-pubchem-partial.md)：当轮60,000条接续及独立审计通过；后继已补完最后10,459条并登记，见上项。
- [PubChem 恢复候选登记与查询核验](20261022-pubchem-registry.md)：359来源恢复登记闭合，1个恢复文件489,936条可追溯查询通过；六文件冻结队列的后继部分接续见上项，旧自动统计未改写。
- [PubChem 旧池交接与单文件有界接续](20261022-pubchem-handoff.md)：旧池退出后七锁核验通过，59,936条新后缀与430,000条旧前缀闭合；后继已完成恢复登记与单文件查询，六文件待续。
- [PubChem 单文件流式接续验证](20261022-pubchem-stream.md)：固定10,004条、10,000条分片提交与中断恢复一致，2条超时仍隔离；整池交接和生产接续待执行。
- [PubChem 原生 Parquet 后缀与合并清单验证](20261022-pubchem-parquet.md)：166 个前缀分片及固定 28 条两种中断恢复通过；生产流式入口与锁交接尚未完成。
- [PubChem 断点接续与源文件身份验证](20261022-pubchem-checkpoint.md)：7文件全源摘要及checkpoint边界通过，固定28条中断恢复一致；生产Parquet续写及锁交接待验证。
- [PubChem 单记录超时隔离验证](20261022-pubchem-timeout.md)：固定14条通过，7次超时隔离后控制结果全部一致；生产接续及锁交接待验证。
- [PubChem 七个未完成文件停滞诊断](20261022-pubchem-stall.md)：七个尾部窗口复现严格 SDF 解析超时；生产仍为 352/359 完成，后继隔离验证已完成。
- [Ensembl 四文件关系投影完整性审计](20261022-ensembl-audit.md)：产物完整性复验通过；1,057项GTF无FASTA链接已有规则缺口账本；原始读取、未匹配覆盖及生物身份验收仍未完成。

旧实验仍以 [AI4AI 实验索引](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/README.md)及其原文件为正本；原路径有效，不因新规范而复制或批量搬迁。重新开展的独立问题在这里创建新记录，并链接相关旧实验。

- [双3D与BioMatrix的12小时对照](20261116-dual3d-overnight.md)：用户授权8个H节点，匹配输入与预算，结果待执行。

## 其他原始记录

- [GO本体显式关系与Reactome非蛋白事件的原生图审计](20261024-go-reactome-graph-plan.md)
- [peS2o 与 PubMed/PMC 的显式来源键候选桥](20261024-pes2o-literature-exact-bridge.md)
- [PMC RNA 候选保守复核规则](20261024-pmc-rna-review-guard.md)
- [PMC canary-v5 语义失败诊断与受控修订方案](20261024-pmc-semantic-failure-diagnosis.md)
- [PMC 类型语义新鲜 holdout](20261024-pmc-semantic-fresh-holdout.md)
- [PubChemQC JCIM2017 B3LYP 原始归档回查](20261024-pubchemqc-archive-audit.md)
- [PubChemQC 接收归档的 PostgreSQL 记录级 G1 方案](20261024-pubchemqc-pg12-full-g1.md)
- [已登记公开来源的发布原件核查](20261024-public-source-origin-audit.md)
- [文本来源规则关联缺口复核](20261024-text-g2-gap-audit.md)
- [W1 未入队来源的非蛋白记录发现审计](20261024-w1-remaining-source-discovery.md)
- [结构 RL / DPO 代码整合与 h100-test 迁移方案（2026-11-05，已迁移并验收；本地冗余目录待单链 M0 结束后删除）](20261105-h100-test-migration.md)
