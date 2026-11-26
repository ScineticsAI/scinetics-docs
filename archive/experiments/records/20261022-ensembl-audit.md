# Ensembl 四文件关系投影能否通过独立完整性审计

状态：**产物完整性复验通过，完整来源验收未完成**。2026-10-22 18:30 UTC，Ensembl 116 human GRCh38 四文件投影的 495 项哈希核对、11,918,540 条记录分母、16 项完整性检查和四组双向差集均通过。2026-10-23 08:00 UTC 又以规则建立 1,057 个 GTF 无 FASTA 链接的全量候选缺口账本；这 1,057 个 stable ID 均不在冻结的 cDNA/ncRNA FASTA 范围内。另有 24,027 条 FASTA 未匹配；普通账号无法直接读取四个原始路径。产物仍为 candidate，确认生物身份数为 0。

## 问题与判断

既有程序报告 11,918,540 条记录、646,577 个 gene–transcript 版本关系及 669,547 条 FASTA 转录本记录。原审计和查询优化等价性检查不足以独立证明全部产物哈希、外键、坐标及来源定位闭合。本次检查这些性质，并解释未匹配范围；不以相同序列或去版本 ID 合并实体。

比较对象是冻结的输入回执、输出回执、release manifest、Parquet 与只读 DuckDB。成功条件：所有已登记产物和输入分片哈希吻合，四来源及分片行数闭合，无重复来源键/定位，无无证据或多义声明关联，关系表与证据表双向一致。任一差异均保留并阻止对应验收。来源范围导致的未匹配可以显式保留，不能归为已确认身份。

## 协议 v1

1. 核对原始实验的最终 audit、HANDOFF 和查询等价性回执；确认 H100 四节点无 Ensembl worker。生产代码与既有产物冻结，仅在独立审计目录新增代码和结果。
2. 固定全部 4 个输入来源、241 个输入分片和 241 个输出 Parquet；流式重算输入/输出哈希，核对上游回执链、原始文件可读性及每个 Parquet 行数。原始文件不可读时据实记录，不修改权限；不能宣称原始字节独立复验。
3. 用独立 SQL 检查来源键、payload 行号、版本声明、gene/transcript 外键、范围/strand/assembly、关系证据数、序列链接分类及引用证据。缺陷检测先用合成 orphan、重复键和错误关联等故障注入测试验证。
4. 规则汇总 24,027 条未匹配的 stable-ID、版本及 contig 覆盖，核对现有诊断，不逐条人工判别；不运行基因组切片或外显子剪接。
5. H100 存储域内运行，申请 4–8 CPU、16 GiB 内存、0 GPU，最长 600 秒，磁盘保留 50 GiB；无模型请求、无自动重试。用资源技能探测、规划、锁和托管；本轮总期限仍为 20 分钟。

审计目录：`/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/`。原实验：[方案](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_relations/PLAN.md)、[最终审计](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_relations/production/audit.json)、[查询入口](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_relations/QUERY.md)。

本协议属于工程完整性复验，不评估生物学准确率或全 Ensembl 覆盖。仍需独立剪接/序列验证、其余登记来源接入和全局身份验收。所有记录仅在内部 docs/experiments 与 D1 验收页维护，不同步 open_docs。

## Attempt 01

执行时间：2026-10-22 18:30:00–18:30:37 UTC。资源任务 `ensembl-acceptance-20261022-r01` 在 node-3 / h100-nas 使用 8 CPU、DuckDB 内存上限 16 GiB、0 GPU，36.72 秒完成，exit 0；托管器已退出。本次没有模型调用，也没有改动生产代码、旧结果或监督期限。方案在执行前保存为不可改写的 [protocol-v1.md](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/protocol-v1.md)。

审计代码 SHA256：`064958d80f7aaa024c0c83e071a2438d664ebf0d82f74868fb72ba5a91561a69`；输入回执 SHA256：`230d00f66aadfc5dceb7cbc370c3d10bb313a68dc508b8150cc0b3d552b14607`。Python 3.11.16、DuckDB 1.5.6、PyArrow 26.0.0；输入清单、环境、资源计划和代码均保存在审计目录。

| 观察 | 分母与结果 | 解释 |
|---|---|---|
| 文件与回执链 | 241 输入分片、241 输出 Parquet、8 项原发布清单、4 上游回执、1 上游清单，共 495 项 SHA256 全部吻合 | 全部本次检查的派生文件未偏离冻结回执；不是原始压缩文件重新哈希。 |
| 记录与定位 | 四来源共 11,918,540 条；其中 5 条 metadata；所有分片行数闭合 | 来源键、payload 行号、来源路径/SHA、字节定位字段均无检查发现的异常。 |
| 关系与证据 | 646,577 个版本关系；16 项检查零异常；gene_transcript、transcript_declarations、relation_evidence、sequence membership 四组双向差集均为 0 | GTF gene/transcript 外键、范围、strand、assembly 及存储关系与证据一致。 |
| FASTA → GTF | 669,547 条中 645,520 条同源字段一致、24,027 条未匹配 | 未匹配中 cDNA 19,635、ncRNA 4,392；stable ID 均不在 GTF 声明中，contig 均不在冻结的 primary-assembly DNA 范围内。保留未匹配，不能据此确认生物学原因。 |
| GTF → FASTA | 646,577 个 GTF 转录本中 1,057 个没有 FASTA 链接 | 分布于 23 个染色体名称，原因尚未诊断；完整覆盖验收仍有缺口。 |
| 原始路径可读性 | node-3 普通 wzc 账号对 4/4 原始路径均获 PermissionError | 与[原始登记说明](../../data/raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验)中普通账号受限一致；本轮未改权限、未使用 sudo、未复读原始文件。 |

9 项合成测试通过，验证了孤立引用、版本错配、重复来源键/定位、坐标冲突、损坏溯源和多重集差异的检测能力。测试不衡量生物学准确率。

证据：[完整审计结果](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/attempt01/audit.json)、[逐文件哈希](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/attempt01/hash-checks.json)、[回执链及权限结果](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/attempt01/manifest-checks.json)、[测试记录](/nas/nas7/AI4AI/experiments/data/20261022_ensembl_acceptance_v1/tests.json)。

## Attempt 02：GTF 无 FASTA 链接的规则缺口账本

2026-10-23 08:00 UTC 在 node-3 / h100-nas 只读打开同一生产查询库；执行前确认无 Ensembl worker 正在写既有实验。固定方案、规则脚本、[汇总回执](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/08/ensembl-gap-diagnostic.json)和[全量缺口账本](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/08/ensembl-gtf-without-fasta.jsonl)保存在本轮监督目录。查询库 SHA256 为 `344ffc541b428eca161b5c87b4cfc3373af3e4ccca1098665aad06b84fdcac69`，账本 SHA256 为 `c967946b2cf9e9d3416cc3c0c698f65ddc2287f9cc5b0c1a10b2ae267032b385`。Python 3.11.16、DuckDB 1.5.6；模型调用 0、GPU 0，既有产物未改。

按 `(transcript_id, transcript_version)` 对 646,577 个 GTF 声明与 FASTA 链接做反连接，得到 1,057/1,057 个缺口；从 `records` 独立反连接也得到 1,057。每项恰有一条 GTF transcript 来源记录，原始来源 SHA、记录 SHA、payload 行号及字节定位均齐全；账本行数、唯一键、哈希和分类总数复核通过。按相同 stable ID 复查冻结的 cDNA/ncRNA FASTA，1,057/1,057 均无该 ID，故没有“同 stable ID 不同版本”类。GTF 明示 `transcript_biotype` 为 TEC 1,038 个、artifact 19 个，分布于 23 个染色体名称；1,038 个带 `Ensembl_canonical` tag。这些是来源字段的规则汇总，不解释 FASTA 未包含它们的生物学或发布原因。

## 决定与下一步

接受“这四文件既有投影的产物完整性通过复验”，保持全部 candidate 标签；A05 不勾选整个来源阶段完成。原始字节哈希/CRC仍引用上游证据，未逐条重放全部输入 payload，也未做基因组切片、剪接或真实序列内容比对。

1,057 项 GTF 缺口现有全量候选账本；仍需核对 Ensembl 上游四文件各自的发布范围，不能把 TEC/artifact 或 tag 当作缺失原因。若开展原始字节或剪接复验，应核对已有授权读取机制，不能把普通 worker 可读性视为已解决。24,027 条范围未匹配保持原状，不补猜身份或重跑已完成的 241 分片投影。
