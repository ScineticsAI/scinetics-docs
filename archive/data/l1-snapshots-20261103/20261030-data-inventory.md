# 2026-10-30 全局数据台账与迁移保护

> 2026-10-31更新：[全盘根目录盘点](20261031-full-storage.md)已确认本页旧raw清单存在漏项。此前完成量与剩余量只代表旧清单，不代表全NAS覆盖；最新占用、候选和权限边界见后继报告。

本页按“路径、用途、大小、Owner、保护要求”统一登记已有数据资产。**用户现已授权在无损整理并验收后删除对应原始数据，但 lsz/protbench 保护清单中的数据一律不删除、不移动、不改权限。** 未通过全量回读、完整范围和消费者切换核验的来源不进入删除。已进入授权后的逐批原件删除；实际删除量以本页删除任务回执为准。

范围是现有 raw 逐路径大小表、CPT/SFT 路径索引、D1主要加工目录、已登记评测输入及本次48条protbench保护规则。它不是全NAS所有账号的穷举清单；没有把无法访问、未登记或目录未枚举的内容视作不存在。完整逐路径列表见[CSV](20261030-data-inventory.csv)。

**大小口径**：raw复用2026-10-30实测；protbench约数来自用户清单，不冒充重新测量；其他目录未计量就写未计量。Owner指责任/目录归属，CSV另列本机stat得到的fs_owner，两者不必相同。目录包含、跨路径硬链接、模型与数据引用均可能重叠，不合计为可回收空间。H100与Pro5000同名NAS分开。

本轮路径元数据观察：2026-10-30T06:07:08.555393+00:00；仅本机H100挂载lstat/realpath，没有chmod、移动或写入任何来源目录；原始回执见[元数据检查](/nas/nas8/users/wzc/audits/global-data-inventory-20261030/metadata-probes.json)。保护规则来自本次用户消息；提到的common/protein-data.md未独立读取。

**后续存储调整（2026-10-31）：** 本文历史回执中的四批 nas8 归档副本已迁到 nas6 的数据整理目录；当前状态、地址登记及恢复入口衔接见[归档迁移记录](../../../server/reports/20261031-archive-relocation.md)。历史时点路径不静默改写。

## 当前执行：48小时持续调度（2026-10-30 15:48 UTC起）

用户要求处理所有已登记raw来源、允许校验后删除原件，并在48小时内每半小时检查、异常退出后恢复。已在node-3启用用户级systemd定时器 `raw-data-48h-20261030.timer`，每个UTC整点和半点执行一次检查，登录退出后继续运行；固定截止时间为 **2026-11-01 15:48:43 UTC**。资源任务各自带剩余时限，到期停止；后续检查关闭定时器。有未完成队列且进程退出时重新探测资源并启动；已完成、受保护或校验失败保留的项目不会为了占用CPU重复执行。

截至2026-10-30 15:52 UTC，node-3、node-7、node-12和Pro5000-3的整理/校验任务、node-3原件删除任务已确认运行；大文件独立删除通道已提交启动。共接入4,103个尚未完成删除的Parquet批次，以及H100此前登记但延后的45,596个文件条目（包括大文件、原生格式和硬链接等保留项），不把这些候选数写成成功数。Pro5000-3另外处理BioLiP的1,978个压缩文件及1,904个JSON/TXT小文件。两个存储域仅传递代码和清单，不相互搬运原始数据。

| 执行位置 | 工作与范围 | CPU配额上限 |
|---|---|---:|
| H100 node-3 | NAS1/2延后文件；全H100已验收产物的原件删除；大文件删除单独排队 | 整理16核、批次删除16核、大文件删除4核 |
| H100 node-7 | NAS3/4大文件压缩、原生格式校验及保留原因登记 | 32核 |
| H100 node-12 | NAS5/6大文件压缩、原生格式校验及保留原因登记 | 32核 |
| Pro5000-3 | 本池BioLiP压缩文件校验入册，JSON/TXT合并Parquet并校验后删除 | 16核 |

配额不是实际CPU利用率。其余节点未被分配无本地待办的重复任务。大文件使用独立ZSTD文件保存原始字节，两份产物分别解压并核对完整SHA-256；已有gzip/bzip2/xz/zstd/zip保留其可直接读取的压缩格式并校验，Parquet逐批解码，其他原生格式当前仅核对文件SHA-256，不冒充业务结构验证。原生格式保留在原位置作为整理后的正本，不删除唯一副本。硬链接、源文件变化、未完成下载、权限或校验错误分别保留并登记，lsz保护范围不删除、不移动、不改权限。

删除前重新验证两份产物与源文件；每个文件的恢复身份、属性和删除意图先持久化，再unlink。压缩生产尽量本节点读写；H100删除集中在具有现有权限的node-3，跨节点产物仍需读取复核，不能声称完全没有网络流量。历史4路删除任务已停止并交接；旧回执保留，完成批次从新队列排除，中断批次在新的尝试目录恢复，避免覆盖审计记录。

运行事实以[定时检查记录](/nas/nas8/users/wzc/audits/raw-48h-20261030/watchdog-state.json)、[完整检查历史](/nas/nas8/users/wzc/audits/raw-48h-20261030/checks.jsonl)、[范围](/nas/nas8/users/wzc/audits/raw-48h-20261030/scope.json)和[删除队列进度](/nas/nas8/users/wzc/audits/raw-48h-20261030/delete/status.json)为准。已通过11项针对性测试，覆盖原件删除后恢复、保护/硬链接/原件变化拒绝、损坏副本拒绝、大文件双份往返与断点跳过、异常退出重新启动、活跃任务不重复启动以及48小时截止停止。

小文件恢复沿用已有 `restore.py --receipt <新队列items/*/尝试/receipts/000000> --source <原路径> --destination <新路径>`。大文件通过[restore_zstd.py](/nas/nas8/users/wzc/audits/raw-48h-20261030/restore_zstd.py)指定 `--receipt <archive/节点/items/哈希/status.json> --destination <新路径>`，从有效主产物或副本恢复并核对完整SHA-256，拒绝覆盖。原属性记录在回执中，不自动应用权限和所有者。

本轮覆盖的是本页CSV内登记的raw范围及其已枚举待办，不代表全NAS所有账号未经登记的目录均已发现。48小时是托管和恢复窗口，不是对全量完成时间的保证。下文为已停止或已被接替的历史任务快照。

## 历史并发接续：128核、32路子目录分片

2026-10-30用户再次要求提高CPU并发。node-3旧整理任务已停止并保存最后快照；其余删除队列继续执行。PPIRef和两处CrossDocked的剩余范围拆成6,079个子目录，分为最多32个互不重叠的工作组，在node-12分配128个逻辑CPU核，每组4核。只读SQLite排除索引冻结3,206,412个已验收路径；已删除原件也不会因此重复提交。分片覆盖及互斥检查通过，初始约80秒新增640,000文件、20,780,404,786 B通过双份校验，暂未出现失败批次；这是该窗口观察，不代表CPU持续100%利用率或受控加速倍数。

| 任务 | 当前证据 |
|---|---|
| node-12子目录分片整理 | [进度](/nas/nas8/users/wzc/audits/raw-global-20261030-sharded/status.json)、[资源计划](/nas/nas8/users/wzc/audits/raw-global-20261030-sharded/plan.json)、[排除索引与范围回执](/nas/nas8/users/wzc/audits/raw-global-20261030-sharded/preparation.json) |
| 新分片批次在node-3删除接续 | [进度](/nas/nas8/users/wzc/audits/raw-delete-20261030-sharded-node3/status.json)；node-12无免密码sudo，启动失败且未删除文件，改由已有权限的node-3执行 |
| node-3已有冻结删除队列 | [v2进度](/nas/nas8/users/wzc/audits/raw-delete-20261030-v2/status.json) |
| node-3旧生产者的尾部批次 | [接续进度](/nas/nas8/users/wzc/audits/raw-delete-20261030-follow/status.json)；旧生产者停止后排空队列 |

新整理产物位于 `/nas/nas1/shared/wzc-raw-global-20261030-sharded/`，副本位于 `/nas/nas8/users/wzc/archives/raw-global-20261030-sharded/`。新批次恢复入口为 `/nas/nas8/users/wzc/audits/raw-delete-20261030-sharded-node3/restore.py`。跨H100节点访问同一文件时，挂载客户端的st_dev不同；现场对照确认inode、大小、mtime和ctime一致。新接续只将st_dev从跨客户端身份比较中排除，仍校验其余身份字段、单链接数、完整SHA-256、两份产物和最新保护规则；unlink前再次比较本客户端完整stat身份。新增测试确认设备号变化可处理、inode变化仍拒绝，共6项测试通过。历史与新任务的成功计数分开保留；本节是最新接续安排，下文64核及4核任务保留历史观察。

## 原件删除与旧入口退役（2026-10-30 UTC）

用户已明确允许停用依赖旧原路径的构建/审计入口，保留从整理产物恢复原文件的方式；这解除消费者兼容性阻塞，不解除lsz/protbench保护。删除范围只包含成功批次清单中的普通原始文件，不删除目录，不修改源目录权限。未整理的大文件、原生格式、硬链接和未完成批次继续保留。

首个真实删除于2026-10-30 08:33 UTC完成：AqSolDB CSV共3,750,208 B，原路径文件已移除；随后通过恢复工具写入独立验证目录，SHA-256与原文件一致。普通账号首次尝试因父目录删除权限不足被保留；使用现有sudo权限精确重试成功，没有修改目录权限。后续同样保留所有原件身份检查与保护规则。

[当前删除任务状态](/nas/nas8/users/wzc/audits/raw-delete-20261030-v2/status.json)记录实际成功unlink的文件数和逻辑字节；[冻结候选清单](/nas/nas8/users/wzc/audits/raw-delete-20261030/candidate-batches.jsonl)不是已删除清单。每批重新校验主产物与副本的完整内容、索引及元数据；每个原件再次验证身份、单链接数和SHA-256，并复查最新保护规则后才能unlink。恢复身份和原始mode、uid/gid、时间及xattrs在unlink前落盘，删除结果另记事件。路径缺失只计跳过，不归为本任务删除。已通过4项针对性测试：实际unlink后从副本恢复、原件变化拒绝、保护/硬链接拒绝、损坏副本拒绝。

删除尝试v1因NFS只读文件描述符不能获取独占锁而暂停，实际删除17个文件、43,938,190 B；其余锁失败文件保留。[v1最终汇总](/nas/nas8/users/wzc/audits/raw-delete-20261030/final-summary.json)与原始事件账本保留。v2使用读写描述符获取锁（不写文件内容），并保留请求用户的real UID，使监督进程能正常发送停止信号；相关信号控制与4项保护/恢复测试均通过。当前v2按冻结的1,487批接续，已经缺失的原件只计跳过。

2026-10-30续作：新增自动接续任务 `raw-delete-20261030-follow`，4个CPU并行执行新完成批次的完整重核和删除，和v2冻结队列严格按主产物路径去重。首次只读发现测试找到108个新批次、1,032,176个文件、21,331,915,275 B；这些是新增候选，不是已删除数量。[接续状态](/nas/nas8/users/wzc/audits/raw-delete-20261030-follow/status.json)与[接续候选清单](/nas/nas8/users/wzc/audits/raw-delete-20261030-follow/candidate-batches.jsonl)单独记录。任务持续发现成功批次，生产者结束后排空队列；不会自动接收失败批次、大文件或硬链接HOLD项。累计实际删除量应合并v1最终汇总、v2成功计数和接续成功计数，不能把缺失跳过数算成删除。接续批次的恢复回执位于其 `receipts/` 下，使用同目录的 `restore.py`。

恢复入口为 `/nas/nas8/users/wzc/audits/raw-delete-20261030-v2/restore.py`，使用 `--receipt <receipts/批次编号目录> --source <原路径> --destination <新的目标文件>`。该命令验证恢复后的完整文件字节，拒绝覆盖和受保护目标；原权限、所有者、时间及扩展属性保留在回执中，不自动应用。恢复索引同时保存在两份产物的 `paths.parquet` 和 `index.parquet`，删除回执用于定位批次及记录原文件属性。旧脚本、SQLite中的原路径作为历史来源信息保留，不再保证直接可读；需恢复或改用整理产物读取器。

## 提高并发的接续任务（2026-10-30 UTC）

用户要求提高CPU利用率。旧任务 `raw-global-20261030-0724` 已通过资源执行器停止，44个批次通过校验；与第一批合计78,095个已校验路径写入冻结接续清单，未完成批次保留但不计入成功。新任务 `raw-global-parallel-20261030` 申请并获计划分配64个逻辑CPU核：最多16个独立来源并发，每来源4个打包进程，来源间CPU集合互不重叠；还需枚举的81个来源按队列调度。未重复提交已枚举完成来源，其大文件和原生格式待办仍保留在旧回执。

新任务的[处理状态](/nas/nas8/users/wzc/audits/raw-global-20261030-parallel/status.json)、[资源计划](/nas/nas8/users/wzc/audits/raw-global-20261030-parallel/plan.json)、[接续清单](/nas/nas8/users/wzc/audits/raw-global-20261030-parallel/previous-verified.jsonl)与[执行代码](/nas/nas8/users/wzc/audits/raw-global-20261030-parallel/driver.py)保留在独立目录。原任务和新任务的完成量分别统计；64核是分配上限，不代表实际CPU持续满载或16倍加速。并发后关注全量字节校验吞吐、失败批次、NAS读写与磁盘余量；两份产物验证、200 GiB余量、保护排除及不删除原件的条件不变。下节是原4核任务的历史快照，不表示它仍在运行。

## 全量整理续作（2026-10-30 UTC）

已启动覆盖本台账原始来源条目的独立托管任务 `raw-global-20261030-0724`，在 H100 node-3 使用4个CPU、无GPU。任务回执和代码位于 `/nas/nas8/users/wzc/audits/raw-global-20261030-0724/`；[实时处理状态](/nas/nas8/users/wzc/audits/raw-global-20261030-0724/status.json)与[批次校验记录](/nas/nas8/users/wzc/audits/raw-global-20261030-0724/batches.jsonl)是进度依据。启动不等于全量完成。

本轮进度快照（2026-10-30T07:32:04Z）：112个来源根路径入队，已枚举完成12个；新增9,974个文件、10批通过双份逐字节校验，失败批次0。对应原始逻辑字节2,480,298,889 B，单份整理产物569,330,718 B。这是进行中的快照，不能据目录枚举完成数推断全量迁移率。

| 对象 | 本次处理 |
|---|---|
| H100原始来源目录 | 路径保护检查，合并父子目录覆盖，跳过上一批16,110个已整理路径；逐目录枚举 |
| 普通小文件 | 每批最多10,000文件或512 MiB，Parquet+ZSTD保存完整原文件字节及索引；主产物、副本分别全量校验 |
| 原生Parquet、Arrow、HDF5、SQLite等 | 登记路径、大小及stat身份，保留原生格式；不将登记当作内容验收 |
| 超过32 MiB的文件 | 登记为需要大文件处理器，不冒充已转换 |
| 缺失、软链接、不明硬链接、受保护路径 | 分别记录并跳过；缺失不等于已无损迁移 |
| Pro5000来源 | 独立存储域，保留待处理状态，未由H100任务代替核验 |

主产物位于 `/nas/nas1/shared/wzc-raw-global-20261030-0724/`，副本位于 `/nas/nas8/users/wzc/archives/raw-global-20261030-0724/`；各自保留至少200 GiB磁盘余量。任务最长运行24小时，磁盘余量不足则停止。已有打包及保护代码8项测试通过。每批校验只证明对应文件字节和索引完整，整源一致性、业务字段解析和消费者切换仍需单独验收；此处理任务不执行原件删除，也不改源目录权限。

## 保护规则与未决路径

**当前异常（06:13 UTC）**：H100 NAS2/3/4的AFDB restore-encoded三处受保护根均ENOENT，父目录和挂载可读；原因未确认，保护规则继续有效。本轮未删除/移动这些目录。用户已明确：不存在的目录跳过，不再作为其他来源整理的全局阻塞；路径保护规则继续有效。[只读核验回执](/nas/nas8/users/wzc/audits/global-data-inventory-20261030/protected-missing.json)。

完整强制保护范围见[protbench保护清单](../../../server/storage/protected-data.md)及[机器可读规则](../../../server/storage/protected-paths.json)。保护包括子目录和别名指向的实际对象；不能通过删除祖先目录、软链接目标或chmod硬链接别名绕过。当前路径不存在、PermissionError或目录名含cache/partial/old均不解除保护。

`~/models`在本机lsz账号解析为`/nas/nas8/users/lsz/models`，其他节点家目录映射待核验；来信“his data/bench-af/”缺少绝对路径，标记待lsz确认，不自行猜测。运行状态只是2026-10-30转述，没有据此宣称所有任务此刻仍在运行。

## 1. 来源与原始工作视图

raw全部已登记路径的用途、大小、状态仍以[raw总表](../raw-20261115/raw.md)及[逐路径统计](../raw-20261115/storage-20261030.csv)为唯一大小正本；本CSV补充Owner和保护匹配，不复制维护另一套字节数。

| 范围 | 路径与用途入口 | 大小依据 | 迁移/保护状态 |
|---|---|---|---|
| 文献、序列、结构、分子、核酸与W1原件/视图 | [逐来源专页](../raw-20261115/datasets/README.md)，CSV类别1逐路径列出 | 2026-10-30 raw快照；CrossDocked展开为历史逻辑量 | 未整源验收的来源 HOLD；匹配protbench的路径 PROTECTED |
| 跨资源池来源 | Pro5000 BioLiP3原始文件目录 | raw表中明确pool=Pro5000 | 本轮未跨池执行迁移或删除 |

## 2. 编码训练集和历史SFT输入

| 路径 | 用途 | 大小 | Owner | 保护/迁移状态 |
|---|---|---|---|---|
| `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/stream-v1/encoded` | 已编码AFDB流，来信登记37.9M记录/GCP codes；#18 · AFDB piece-1 encoded tokens | 未计量 | jiaxianyan | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-03-v2` | ADT family epochs v2 ep01..ep15，无过滤 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-03` | ADT family epochs v1 ep01..ep15，search-A过滤 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-pdb-handoff` | ADT PDB pools v1，337137 chains及staged coordinates | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-pdb-handoff-v2` | ADT PDB pools v2，477682 chains及staged coordinates | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-phase2` | PB1-PB3、mix_epoch.py、pdb-val和exclude list | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/repro-adt-fold-v1-stage/data/t11-phase2` | 混合epochs ep09-PB2至ep15-PB3，训练流 | 未计量 | yjx | PROTECTED；目录存在 |
| `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding` | 数据版本、T10流、T11回执和pinned eval | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_cpt` | 数据版本、T10流、T11回执和pinned eval | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas7/lsz/scratch/protbench/T7-02/out` | D21M/长链GCP tokens；#24 · T7-02 GCP tokens | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas7/lsz/scratch/protbench/T7-04/out` | D21M/长链GCP tokens | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T7-08-gcp/store-p16-v2` | T8连续token store，暂停路线 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/cpt-selected-v1` | 来信标作9B CPT corpus；路径位于2B项目根；#3 · cpt-selected-v1 | 未计量 | yjx | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/five-modality-catalog-v1/catalog.json` | #1 · 五模态 CPT catalog | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/catalog-final-v1/catalog.json` | #2 · catalog-final | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1/selected` | #5 · protein-tokenize v1 | 未计量 | jiaxianyan（路径推定） | PROTECTED；目录存在 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-text-tokenize-v1/selected` | #6 · text-tokenize v1 | 未计量 | jiaxianyan（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-cpt-15b-v1/selected` | #31 · molecule-cpt-15b selected | 未计量 | jiaxianyan（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-cross-entity-9b-v1/catalog-v1.json` | #7 · cross-entity-9b | 未计量 | jiaxianyan（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/local` | #52 · afdb-cluster-reuse local | 未计量 | jiaxianyan（路径推定） | PROTECTED；目录存在 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-pdb-encode-v1/production-v1/shards` | #38 · pdb-encode-v1 | 未计量 | jiaxianyan（路径推定） | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/sft-adaptation-v1-frozen` | #9 · SFT adaptation frozen | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/sft-dnarna-v4-frozen` | #10 · SFT DNA/RNA v4 frozen | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-task-balanced-v2/task-balanced-shuffle.arrow` | #16 · task-balanced-shuffle | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-encode-v1/shards` | #16 · GUE-beacon continuation encode | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-qm9-qm40-alchemy-full-3ep-v1/data/train.arrow` | #16 · QM9/QM40/Alchemy full-3ep train | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-pdbbind2020-dual-init-5ep-v1/train-dataset/data-00000-of-00001.arrow` | #16 · PDBbind 2020 dual-init-5ep | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；文件存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/unified-sft-1p7b-v1-frozen` | #11 · unified-sft-1.7B v1 frozen | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/biomatrix-sft-public-v1` | #12 · BioMatrix SFT public v1 | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/megascience-public-v1/data` | #12 · MegaScience public v1 | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |

## 3. 加工、生成与增强数据

| 路径 | 用途 | 大小 | Owner | 保护/迁移状态 |
|---|---|---|---|---|
| `/nas/nas4/lsz/scratch/T11-18/pivot` | AtlasFold test-family relatives；97328 folds，82053 pLDDT≥70 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas2/lsz/scratch/T11-33` | AlphaFold2 relatives folds与MSA | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas2/lsz/scratch/T11-39` | AlphaFold2 relatives folds与MSA | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold/T11-24` | Family views与混合流，其他流有软链引用 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold/T11-30` | Family views与混合流，其他流有软链引用 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold/T11-32` | Family views与混合流，其他流有软链引用 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold/T11-35` | 交付模型及扩展的data、gen*、af2与相关依赖 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/scratch/T11-22/handoff-grpo-hard-v1` | GRPO hard-chain set | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation` | 来源原生索引、实体/关系侧表及回执 | 未计量 | wzc | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/wzc/audits/d1-sft-construction-20261029` | D1未编码SFT候选首段与阶段回执 | 未计量 | wzc | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas1/shared/wzc-d1-sft-activities-20261029` | ChEMBL activities续段，未编码候选 | 未计量 | wzc | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas1/shared/wzc-d1-sft-raw-activities-20261029` | ChEMBL原始报告值候选 | 未计量 | wzc | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas1/shared/wzc-parquet-smallfiles-20261030` | Parquet小文件试验；两套对照产物与原始文件均保留 | 未计量 | wzc | HOLD_NOT_MIGRATED；目录存在 |

## 4. 模型、检查点及工具依赖

| 路径 | 用途 | 大小 | Owner | 保护/迁移状态 |
|---|---|---|---|---|
| `/nas/nas4/lsz/T11-adt-fold/T11-35/run-base/out` | 交付模型t11-combined-20261029及扩展 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold/migrate-v1` | 工作代码、环境和EMA u094000起点 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/repro-adt-fold-v1-stage` | AtlasLM-3B、ADT codec checkpoint-340000、models/out及运行依赖 | 未计量 | yjx | PROTECTED；目录存在 |
| `/nas/nas7/lsz/scratch/protbench/T7-03/trunk_esmfold_v2` | T7-03离散臂trunk；checkpoint-11706必须永久保留 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/archives/RSI-BioMatrix-node16-legacy/models` | GCP-VQVAE Large、ESMFold v1 | 未计量 | yjx | PROTECTED；目录存在 |
| `/nas/nas8/users/lsz/envs` | Python环境，含AtlasFold | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/lsz/code` | 项目代码 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/lsz/models` | 模型权重；本机getent passwd lsz映射~/models | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/models/Qwen3.5-9B-BioMatrix-DNA-RNA-init-v1` | 模型初始化权重 | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/models/Qwen3.5-2B-BioMatrix-DNA-RNA-init-v1` | 模型初始化权重 | 未计量 | yjx（路径推定） | HOLD_NOT_MIGRATED；目录存在 |

## 5. 运行中依赖（来信时点）

| 路径 | 用途 | 大小 | Owner | 保护/迁移状态 |
|---|---|---|---|---|
| `/nas/nas2/lsz/scratch/protbench/T7-11` | pLDDT≥70池的40%聚类；来信估计还需约2天 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas2/lsz/scratch/T11-41` | 数据库下载工作区 | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas4/lsz/T11-adt-fold` | 训练/评测启动根，整树保护 | 未计量 | lsz | PROTECTED；目录存在 |

数据库下载还包括受保护的`/nas/nas2/lsz/external/`，见保护清单。没有独立查验四节点实时进程。

## 6. 评测集（禁止混入训练）

| 路径 | 用途 | 大小 | Owner | 保护/迁移状态 |
|---|---|---|---|---|
| `/nas/nas4/lsz/T11-adt-fold/migrate-v1/stage/data/bench-af` | CAMEO22/CASP14/CASP15 references | 未计量 | lsz | PROTECTED；目录存在 |
| `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-03-pinned-eval-v1` | 固定蛋白评测集 | 未计量 | lsz | PROTECTED；模式登记，未枚举 |
| `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-cameo-2610.23265-v1` | 固定蛋白评测集 | 未计量 | lsz | PROTECTED；模式登记，未枚举 |

此外，全局CSV纳入[科学评测输入](../../../benchmark/scientific/inputs.csv)及[通用评测目录](../../../benchmark/general/catalog.csv)的已登记路径，标记RETAIN_EVAL_NO_TRAIN；具体子任务不在这里重复维护。

## 当前迁移门槛与执行状态

| 状态 | 含义 | 允许的下一步 |
|---|---|---|
| PROTECTED | lsz明确要求保留的依赖，包括父根内后续新增子项 | 本轮只读登记，不删除/移动/chmod |
| HOLD_NOT_MIGRATED | 只有原件、派生视图或试验，未完成整源无损整理 | 全量manifest、构建和独立恢复验收 |
| HOLD_CONSUMER | 完整整理可恢复，但现有服务/训练/查询仍引用原路径或未核清 | 建立新读取入口，切换并验证消费者 |
| RETAIN_EVAL_NO_TRAIN | 评测输入，保持划分和版本 | 不进入训练清理队列 |
| READY_REMOVE_ORIGINAL | 全量范围、字节恢复、持久性和消费者核验都通过且不受保护 | 依据固定逐文件清单执行；删除前再次校验来源身份和保护规则 |

早期4源小文件试验仅覆盖4,317路径，含受保护的wwPDB样本；不能直接据此删除。后续已完整整理bioRxiv两处页目录和MoleculeNet共16,110文件，主产物及另一挂载设备副本均逐文件回读通过，但消费者仍HOLD_CONSUMER，实际删除0。见[全量迁移记录](../../experiments/records/20261030-raw-migration.md)。代码、压缩和恢复观察见[Parquet试验](../../experiments/records/20261030-parquet-smallfiles.md)。新增全量整理必须绑定保护清单和具体来源范围。

原[raw清理候选](../../../server/reports/20261030-raw-cleanup.md)中的wwPDB已由新保护指令覆盖，不能继续作为待迁移后可删的普通展开副本。其余同源内容相等也不代表消费者已切换。
