# 2026-10-30 原始数据大小与清理候选

本轮已为 [raw总表](../../../data_lake/01-source-records/datasets.md#磁盘大小统计)补充目录逻辑大小、分配空间和[逐路径CSV](../../data/raw-20261115/storage-20261030.csv)。**没有删除数据。优先考虑同源展开副本和已被完整文件覆盖的残片，不能把跨源内容重叠直接判作无用。** 以下是调查候选，未完成跨节点运行消费者检查，也没有批准任何删除。

**后续保护指令（2026-10-30）：** [protbench依赖清单](../../../reference/server/storage/protected-data.md)已明确禁止删除、移动或chmod相关路径。下表wwPDB改为PROTECTED；AFDB恢复树、AFDB50复用根和protein-tokenize等同样受保护。其余候选在整源无损整理、恢复和消费者验收前仍不可执行删除；用户后续授权不覆盖这些保护项。

## 观察范围与方法

2026-10-30 UTC，H100 `host-10-200-1-3` 本机挂载只读扫描；BioLiP3经 `pro5000-1` 只读扫描，二者同名NAS编号不是同一存储域。使用现有sudo只读权限统计受限路径，未改权限。原始审计留在 [scan.jsonl](/nas/nas8/users/wzc/audits/raw-storage-20261030/scan.jsonl)，[扫描脚本](/nas/nas8/users/wzc/audits/raw-storage-20261030/scan.py)记录目标选择和恢复扫描方式；后发现的PubChem 3D原包目录与ZINC20软链目标分别记录在 [extra.json](/nas/nas8/users/wzc/audits/raw-storage-20261030/extra.json)、[extra-zinc.json](/nas/nas8/users/wzc/audits/raw-storage-20261030/extra-zinc.json)，Pro5000见 [BioLiP3回执](/nas/nas8/users/wzc/audits/raw-storage-20261030/pro5000-biolip.json)。

文件逻辑大小用`st_size`，文件分配空间用`st_blocks×512`；目录项本身不计，硬链接按设备/inode去重，不跟随软链。GiB=2³⁰B，TiB=2⁴⁰B。没有做全库重新哈希，也没有统计底层快照、共享块或已删除但仍打开的文件。**分配空间是候选体量，不是保证回收量。** 除明确注明的历史项外，数值来自本轮stat。

CrossDocked展开目录有52,127,021个历史验收文件，单次元数据遍历开销明显；本轮中止了其展开扫描，只完成原包目录实测。2026-10-25[完整映射回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)中，坐标182,841,736,472 B、types 45,587,189,604 B，逻辑合计228,428,926,076 B（212.74 GiB）。这是历史逻辑量，**没有当前分配空间结论**；大量小文件可能使实际占用高于逻辑量。

## 优先调查的候选

| 存储域 | 对象 | 当前分配空间 | 依据与状态 |
|---|---|---:|---|
| H100 NAS5 | ZINC20 3D完整展开SDF | 2,647.81 GiB | 48,224个常规完整SDF；原包映射历史验收通过；查询可直接读gzip；其他消费者未全查，条件候选 |
| H100 NAS6 | ZINC20 3D恢复展开SDF | 715.26 GiB | 1,575个常规SDF，经NAS5软链引用；必须针对目标文件判断释放，不能仅删软链 |
| H100 NAS5 | ZINC20三个旧`.biomatrix-partial` | 0.68 GiB | 已完整比对为现有完整SDF的前缀；验收清单明确排除它们。内容冗余已证实，执行前仍需查写入/续传依赖 |
| H100 NAS5 | PubChem 2D SDF | 889.42 GiB | 原包→展开字节一致已有专页依据；当前消费者与恢复成本尚未核清，暂保留 |
| H100 NAS5 | TrEMBL DAT | 572.89 GiB | 原包→展开字节一致已有专页依据；当前消费者与恢复成本尚未核清，暂保留 |
| H100 NAS5 | PubMed XML | 468.42 GiB | 原包→展开字节一致已有专页依据；当前消费者与恢复成本尚未核清，暂保留 |
| H100 NAS5 | PMC JSONL | 153.78 GiB | 原包→展开字节一致已有专页依据；当前消费者与恢复成本尚未核清，暂保留 |
| H100 NAS5 | wwPDB mmCIF | 363.23 GiB | **PROTECTED**：lsz明确声明训练读取，禁止删除、移动、chmod；不再作为清理候选 |
| H100 NAS5 | PubChemQC 解包 | 69.96 GiB | 原包→展开字节一致已有专页依据；当前消费者与恢复成本尚未核清，暂保留 |

上述ZINC20完整展开物合计 **3.284 TiB**，分在NAS5与NAS6，不能当作一块盘的回收量。NAS5目录中的1,575条软链目标全可stat，目标逻辑合计767,988,717,991 B；加上NAS5常规完整SDF正好等于2026-10-26验收的3,610,740,885,604 B。没有发现该映射范围的字节总量差异；本轮没有逐文件重算完整SDF哈希。

ZINC20 [10月26日独立验收](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)已经解除[10月25日清理报告](20261025-cleanup.md)的内容映射阻塞。本轮检查查询实现，确认它从NAS6 gzip原件回读，并对一个最小非空包重新执行查询，源文件和索引SHA通过、记录命中，见[查询回执](/nas/nas8/users/wzc/audits/raw-storage-20261030/zinc-query.json)。这仅证明该查询入口可用，不证明所有训练/查询消费者已迁移，也未衡量大文件随机读取成本。

PubChem 2D的既有查询脚本仍按源偏移读取展开文件；PMC适配器在`scinetics-data/scidata/rule_topology_parquet_adapters.py`中仍固定展开根路径。PubMed历史拓扑也登记展开路径。删除前应迁移对应消费者、验证恢复/回读，再生成精确保留及删除清单。TrEMBL、PDB、PubChemQC本轮未完成运行依赖核查，不以缺少活跃进程证据推断闲置。

### 已证实的三个冗余残片

均位于 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/`：

| 相对路径 | 逻辑大小 B | 完整文件大小 B | 本轮比较 |
|---|---:|---:|---|
| `EE/ADRN/EEADRN.xcf.sdf.biomatrix-partial` | 222,298,112 | 455,206,434 | 全前缀字节相等、SHA相等 |
| `EE/ADRN/EEADRN.xeq.sdf.biomatrix-partial` | 352,321,536 | 454,969,370 | 全前缀字节相等、SHA相等 |
| `EG/ADRN/EGADRN.xag.sdf.biomatrix-partial` | 150,994,944 | 451,749,438 | 全前缀字节相等、SHA相等 |

合计725,614,592 B逻辑大小（692 MiB）；分配空间725,639,168 B。逐项完整前缀哈希见[残片比对回执](/nas/nas8/users/wzc/audits/raw-storage-20261030/zinc-partials.json)。这三项只涉及旧残片，完整SDF及gzip原件均应保留，除非后续另行批准展开视图清理。

## 不应按“重复/无用”直接删除的对象

| 对象 | 本轮发现 | 判断 |
|---|---|---|
| NAS4核酸raw聚合交付 | 24组目录内硬链接，逻辑重复入口约2.16 GiB；另有19,358个inode在该raw目录外仍有链接，对应1,127.81 GiB分配块 | 删除raw内的这些链接不会释放对应块；外部链接位置未穷举。不能宣称可回收整个1.1 TiB。 |
| AFDB original与restored | 既有审计按对象名/generation记录两树零交集；本轮按目录分别测量 | 同源不等于副本，不能整棵按重复删除；`.part`可能供Range续传。 |
| PubChem 3D旧284件与September修复284件 | 既有回执明确两批内容不同；旧安装目录284个文件还有其他硬链接 | 属跨时间快照差异，不是已证明的重复。选择September入口不自动授权删历史版本。 |
| FineFineWeb Health/Medical、PubChem 2D/3D、ZINC 2D/3D | 文献/实体可能重叠，但格式、文本、构象或时间范围不同 | 需要记录或实体级比较；目录名、体积、实体交集不能证明字节冗余。 |
| NAS4 Expression Atlas的4个截断h5ad | 专页保留原件ERROR及解析证据 | 应先确定可重取的同版本原件和替代路径；不能把失败记录直接当无用数据。 |
| PPIRef零字节`.noppi` | 历史专页将237,144个文件登记为负标记 | 零字节仍有来源语义，不因“空文件”直接删除。 |
| Pro5000 BioLiP3的1,902个`.part.meta.json` | 合计239,483 B，是下载元数据旁文件；真实原件仍为1,980件 | 收益很小，不应当成1,902个坏数据包；当前目录共3,882文件。 |

NAS4证据见[硬链接摘要](/nas/nas8/users/wzc/audits/raw-storage-20261030/nas4-hardlink-summary.json)；ZINC20软链逐项目标见[映射清单](/nas/nas8/users/wzc/audits/raw-storage-20261030/zinc-symlinks.json)。BioLiP3当前原件逻辑大小19,179,762,193 B仍与专页一致，目录多出的239,483 B全部由上述旁文件解释，见[格式分组](/nas/nas8/users/wzc/audits/raw-storage-20261030/pro5000-biolip-extensions.json)。

## 建议执行顺序

1. 优先审核三个已证实冗余的ZINC20残片；确认无续传/写入依赖后，以精确三文件清单执行，可回收约0.68 GiB。
2. 若希望释放TB级空间，优先核查ZINC20展开视图的全部消费者，并分别安排NAS5常规SDF、NAS6恢复SDF及NAS5软链的处理。保留49,799个gzip原件和审计/索引。
3. 其次核查PubChem 2D、TrEMBL、PubMed/PMC等未命中保护规则的展开物；PDB已被保护指令排除。逐项完成消费者迁移、代表性恢复测试和删除清单；不要同时删除原包与展开物。
4. 将“当前无需某种科学数据”作为单独的保留策略决定。此轮只证明存储形态和部分内容冗余，没有替用户决定舍弃哪类原始科学信息。

现场容量见[df回执](/nas/nas8/users/wzc/audits/raw-storage-20261030/df.txt)。本次针对raw登记数据，H100 NAS8的模型、实验输出和缓存未做新的盘点；清理NAS5数据不能缓解NAS8的空间压力。
