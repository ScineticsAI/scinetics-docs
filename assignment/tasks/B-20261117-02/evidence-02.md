# 1117 RNA缺口与对照建议

已有11端点L3原生train863,467条；当前编码MRL76,318+CRI-Off14,223=90,541，其余9端点772,925尚缺当前编码。历史11端点784,434旧编码不算当前264472就绪；MRL相对L3少1条，沿已有游标证据解释，未扫描正文。SSI14,049虽保存原生struct，却输入仅sequence，缺observed scores/missing positions，须修任务方向再编码。HeLa17-RBP来源PrismNet已有manifest，但端点监督映射未知。当前SFT实际消费回执不足。

建议首个统一对照RNA-FM：BEACON官方仓库明确包含rna-fm实现和任务脚本入口；单碱基token，登记长度1024。它是encoder，须给每任务适配官方分类/回归/结构head，不能当chat模型零样本比较。RiNALMo650M可作为第二阶段结构泛化对照，但本轮没有证明其本地任务实现/权重已就绪。

先做ncRNA分类、MRL标量回归、SSP二级结构三种输出接口，再扩11端点；SSI先修观测输入，CRI等保留真实配对上下文。沿已有train/val/test和scorer，不新增split；主结果固定共同目标/输入范围，明确长度限制和超长处置、不静默截断；同预算调参，实际模型与任务head/全量微调政策分开披露。我们生成式模型另报输出解析/无效数，不能把RNA-FM数值头的可解析优势当成纯表征差距。没有运行模型或下载。

来源：maps/T46-data-capability-inventory-20261117/tickets/03-dna-rna-other/report.md；https://github.com/terry-r123/RNABenchmark （模型设置及任务代码，2026-11-17访问）；https://github.com/ml4bio/RNA-FM ；https://github.com/lbcb-sci/RiNALMo 。
