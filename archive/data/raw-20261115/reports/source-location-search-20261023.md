# 亲和力来源的原始路径搜索记录

观察时间：2026-10-23 UTC。目标是定位历史登记的 `jglaser/binding_affinity` 与 `Open-AlphaSeq` 原件，不以 D0 或其他加工副本代替原始来源。

检查了维护的来源总表和两份数据集专页，确认登记只有来源级信息，没有本地精确路径。对 `/nas/nas7/AI4AI` 做了深度 5 的路径名搜索，查询 `jglaser`、`binding_affinity`、`open-alphaseq` 和 `alpha-seq`，没有命中。随后尝试对 `/nas/nas2` 至 `/nas/nas7` 做深度 7 的路径名搜索，并对 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data` 单独搜索；目录遍历 30 秒未返回，因存储目录 I/O 影响而中断。没有把中断搜索记录成“全盘不存在”。

因此两项仍只有历史登记，没有独立确认的原始路径、字节分母或冻结 manifest。`jglaser/binding_affinity` 的 1,836,729 行和 Open-AlphaSeq 的 9 个配置、1,705,908 条记录是旧登记数，并非本地原件计数。下一步需在经确认的上游下载/缓存根开展窄范围路径核对，或由来源所有者提供原路径与 manifest。不得以 D0 派生文件充当原件。
