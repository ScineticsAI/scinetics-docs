# Proteina 官方训练索引的原包审计

状态：**原包物理与语法审计通过；主索引—聚类—FASTA关系通过；`d_FS`子集假设不成立。**本任务核验已登记的 ZIP 原始来源及其内部显式关系；不把索引 ID 当成独立结构，也不做跨源实体合并或 D1 训练准入。

## 冻结范围与问题

输入为 `h100-nas` 的 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/proteina-training-data-indices-v1.0/proteina_training_data_indices.zip`，观察到字节数 1,545,066,921，五个成员是 `d_21M_index.txt`、`d_FS_index.txt`、`seq_d_21M.fasta`、`cluster_seqid_0.5_d_21M.tsv`、`cluster_seqid_0.5_d_21M.fasta`。历史登记的 20,874,485 ID、2,094,880 reps、588,318 d_FS 尚需逐成员实读核对。ZIP 与解压视图是同一来源。

问题是：五个成员能否在原包中完整流式读取至 CRC 验证，并按其真实文件类型给出行数、FASTA 标头/空序列和双列 TSV 分母、异常样本及源字节摘要？这里不据相同 ID 推断同一结构或聚类成员的科学身份。初看 `seq_d_21M.fasta` 前两行是连续同名标头，因此扫描必须允许发现空序列并隔离，不假设全部 FASTA 都有有效序列。

## 执行与验收

以只读脚本逐字节哈希 ZIP，再用 Python `zipfile` 顺序读取五个成员至 EOF；解压过程验证 ZIP 成员 CRC，另记录各成员解压字节与 SHA-256。索引 TXT 按非空 ID/空行/格式异常计数；聚类 TSV 按两列关系/异常计数；FASTA 按标头、非标头序列行、空序列和格式异常计数，保存少量可定位样本。每成员真实字节数、ZIP 元数据及读取计数必须一致；无法读取、CRC 错误、成员缺失或输入 stat 变化均失败。成功回执只表示物理和语法闭合，后续精确去重、聚类成员唯一性、训练划分及与 AFDB 结构的交叉引用要另做。

运行使用 H100 存储域就近 CPU，0 GPU；先实测单进程顺序解压，避免多进程反复读取同一压缩包。脚本写独立实验目录，输出 `receipt.json` 与 `metrics.json`，不修改原包。应用层数据扫描不调用 Codex、LLM 或 API；失败保留日志后诊断，不能把部分字节读数记为全包完成。

## Attempt 01

2026-10-23 08:31 UTC 将[任务契约](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/task.json)、[资源快照](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/resource-snapshot.json)和[计划](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/resource-plan.json)冻结后，以 `proteina-index-audit-v1-20261023` 在 node-16 托管启动：2 CPU、8 GiB 内存上限、0 GPU、最长1小时，输出预估小于0.1 GiB，NAS7预留50 GiB。启动后状态为 `RUNNING`；[流式脚本](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/audit.py)先计算 ZIP SHA，再逐成员读取并写[回执目录](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/attempt01)。此处尚无全包结果，待完成后复核 CRC、成员大小与异常账本。

同次任务最终 `COMPLETE`、exit 0，耗时137.12秒。原包1,545,066,921字节、SHA-256 `b53521b8cbb14a0c0351d1b8bc9a3342c660a687fb3a906912eb77e2c0f378aa`，五个成员都读到EOF，逐成员字节数等于ZIP目录，CRC由完整解压读取校验。[完整机器回执](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/attempt01/receipt.json)保留成员SHA、CRC和异常样本。

| 成员 | 实读记录或关系 | 结构观察 |
|---|---:|---|
| `d_21M_index.txt` | 20,874,485 ID行 | 格式异常0 |
| `d_FS_index.txt` | 588,318 ID行 | 格式异常0 |
| `cluster_seqid_0.5_d_21M.tsv` | 20,874,485双列关系 | 格式异常0；其中2,094,880自指关系 |
| `cluster_seqid_0.5_d_21M.fasta` | 2,094,880标头及序列行 | 无空序列或坏标头 |
| `seq_d_21M.fasta` | 22,969,365标头、20,874,485序列行 | 2,094,880个空序列标头；样本为连续同名标头 |

主FASTA的空标头数恰等于聚类代表数，只是计数一致，尚不能说明每个空标头均为代表ID或与后续同名标头成对。下一步另做**精确集合关系审计**：索引ID唯一性、`d_FS`是否属于主索引、聚类成员是否与主索引一一对应、聚类代表FASTA与TSV自指行是否一一对应、主FASTA非空记录ID是否与主索引一一对应，并核对空标头的前后ID。使用有界内存的集合/分批扫描，保留异常账本；这些检查仍不推断AFDB结构是否存在或训练划分是否合理。

## Attempt 02 方案：精确ID关系

在已核验的同一 ZIP SHA 上，先建立主索引精确ID集合，检查索引重复和`d_FS`子集；再以聚类代表FASTA标头集合核对TSV每条 `(rep, member)`，逐成员从主索引集合移除以发现重复、外部ID及遗漏，逐代表从自指账本移除。最后重新读取主索引并逐条消费主FASTA的非空记录ID；每个空标头必须紧接同名标头，空标头ID集合须与代表FASTA集合相等。每类异常保留计数和最多12条样本。通过条件为上述差集/重复/外部ID全部为零，原包运行前后stat不变，且记录的完整源SHA与Attempt 01相同。计划请求4 CPU、24 GiB内存、0 GPU、1小时上限，输出仅小型回执；若内存或时间门槛触发则保留部分进度，不宣称集合关系通过。

08:36 UTC 已冻结[任务契约](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/task-relations.json)、[资源快照](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/relation-snapshot.json)、[计划](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/relation-plan.json)及[规则脚本](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/relations.py)，托管run `proteina-index-relations-v1-20261023` 已在 node-16 启动；完整回执待生成。输入绑定Attempt 01的ZIP SHA，不以文件名相同替代内容校验。

同一run已 `COMPLETE`，精确集合回执为[relation-receipt.json](/nas/nas7/AI4AI/experiments/data/20261023_proteina_index_v1/attempt02/relation-receipt.json)，耗时118.35秒。主索引20,874,485行全唯一；20,874,485条聚类TSV成员与主索引**一一对应**，代表引用全在2,094,880条代表FASTA中，每个代表恰有一条自指关系。主FASTA的20,874,485个非空记录ID也与主索引一一对应；2,094,880个空标头都紧接同名标头，其ID集合恰等于代表FASTA标头集合。上述差集、重复和不匹配计数均为0，ZIP SHA与Attempt 01一致。

**例外必须单列：** `d_FS_index.txt`的588,318个ID自身全唯一，但有484,225个不在主索引中，只有104,093个与主索引精确重合。因此原先测试的“`d_FS`是`d_21M`子集”假设被数据否定，完整回执的`all_checks_pass=false`是如实报告，不是物理读取失败。后续需核对上游对`d_FS`的定义及其结构对象范围；不得仅因位于同一个ZIP就把两个索引合并。已通过的是主索引—聚类—FASTA这一明确范围，尚未核验它们引用的AFDB结构是否在当前原包中存在。
