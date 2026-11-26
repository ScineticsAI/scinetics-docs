# 全部原始来源的登记与原生解析

状态：**执行中，覆盖范围动态扩展；尚未完成全来源验收。**目标是给每个实际落盘原始来源建立 G0 文件范围与 G1 原生记录分母，而不是只覆盖历史 D0、42 个文档条目或容易解析的样本。`G0` 要有存储域、发布版本、实际文件清单、字节/摘要证据、重复视图与缺失账本；`G1` 要有文件/记录边界、原生 ID、成功/隔离/失败分母、原文定位和独立复核。语义质量、跨来源实体同一和 D1 准入不在 G0/G1 完成宣称内。

**2026-10-23 核酸来源阶段更新：**NAS4整体raw内容哈希回执已覆盖JASPAR 3/3、Rfam 8/8、Ensembl 14/14文件；本日独立完成JASPAR 2026 CORE PFM 2,633条、SQL 375,763条INSERT及2,564条来源内候选accession桥的全量规则G1和逐记录独立审计。Rfam其余视图与Ensembl原始读取/剪接复验仍各自按其专页和来源回执推进，不随JASPAR结果一并验收。[JASPAR实验记录](20261023-jaspar-native-g1.md)。

## 工作池与并发

目前并行的 agent 承担蛋白/结构、分子/实验、文本/文献来源；本 agent 承担 DNA/RNA 及总覆盖矩阵。最多同时运行三个子 agent，长时扫描由普通资源托管器或用户服务执行，不靠 Codex 逐条处理。每个池只读现有闭合回执，避免重跑全源；未定位、权限不足、下载不完整和磁盘空间不足都作为明确状态。结构化字段用规则和领域解析器；长文本的**原生解析**仍先用规则做文档/段落和字节定位，语义提取另走 LLM 质量门槛。

## 新发现的核酸范围

历史清单的42项包含NAS4核酸七类来源，但实际 `raw/` 下还见 `human-dna`、`human-rna`、`azimuth`、`deepstarr-zenodo-5502060` 和 `epdnew-human`。前两类历史交付manifest声明 1,023 文件 / 751,632,909,084 B 与 18,359 文件 / 461,543,627,385 B；这只是历史声明，未与新根的实际文件逐项对账。另三个目录尚未在42项来源矩阵中独立登记。`staging/` 和 `processed/` 要按内容性质核对，不能直接计作新增 raw 来源。

本轮先写只读 inventory 脚本，扫描NAS4新根`raw/`下常规文件的相对路径、字节、mtime、设备号与inode；不跟随软链接、不读取大型文件内容。将实际路径/字节与两份交付manifest、先前44文件路径映射做双向差集，分来源列出登记外文件、声明缺失/大小差异、硬链接组及与七类来源可能重复的交付。计数和样本由脚本生成，Codex不处理数据行。若原目录权限要求sudo，只在只读扫描进程使用既有`sudo -n`授权，不改权限或原始文件。

验收这一步要求：inventory 自身记录条数等于各来源统计总和；manifest声明分母、实际存在/缺失/大小差异和路径多余项闭合；扫描前后源目录元数据快照保存。由于不重算约1.2TB全文件SHA，这一步仅完成 **G0物理范围/可达性子阶段**，不得标成完整G0。下一步逐来源选格式适配器做固定pilot、全量G1和独立审计，先处理高质量且可读来源；跨目录硬链接按inode识别，不能重复算作新记录。

## Attempt 01：NAS4 原始目录物理清单

2026-10-23 09:36 UTC 用[只读脚本](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/inventory_nas4.py)对 `raw/` 目录扫描，输出[逐文件inventory](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-attempt01/raw-files.jsonl)与[完整摘要](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-attempt01/inventory-summary.json)。共19,509个常规文件、1,227,075,372,073个逻辑字节，扫描错误0，顶层目录前后stat一致。两份交付manifest分别与新根 `human-dna` 1,023/751,632,909,084字节和`human-rna` 18,359/461,543,627,385字节**逐路径、大小、记录数完全对齐**，缺失/多余/大小不一致均0；旧44文件映射的路径/大小差异0。原始SHA未重算，不能把此检查说成内容完整性验收。

在同一NAS4视图内发现24组、48个路径组成的硬链接双路径，包含Ensembl、ENCODE等在独立源目录与`human-dna`/`human-rna`交付目录中的重复入口。因此这1.227TB为**逻辑路径字节和**，不能当唯一物理存储或独立科学样本数。除既有七类外，`raw/`还包含Azimuth代码/附带数据69文件、DeepSTARR Zenodo 12文件、EPDnew human 1文件。交付manifest另指向Change-seq、ENA DeepSTARR、Expression Atlas和三个RNAGenesis UTR GSM来源；`human-dna`/`human-rna`是聚合交付视图而非两个互不重叠的新科学数据集。新范围将补入raw登记与G0/G1矩阵。

## Attempt 02：核酸与启动子格式适配器

在 09:43 UTC 先冻结[解析器](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/parse_nucleic_native.py)与六类原文件路径：Rfam Stockholm seed、CM、full-region、clan；JASPAR PFM及SQL；EPDnew DAT。它只读取原始文件，输出压缩 JSONL 的原生ID、记录起始未压缩字节位置、终止行及格式字段/异常，原件不修改。每个回执记录输入SHA256、输出SHA256及成功/隔离分母；SQL 的一条 `INSERT` 算一条原生行，不能误当成独立 motif；PFM才是矩阵视图。Rfam CM/seed family 同源，也不能重复计数为两个新实体。

初次全量执行的[回执目录](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v1)显示：Rfam seed 4,227/4,227、CM 4,227/4,227、clan 151/151、JASPAR PFM 2,633/2,633、JASPAR SQL `INSERT` 375,763/375,763、EPDnew 29,598/29,598，所列格式均无 parser quarantine。seed 和 CM 的 accession 集合直接对照为 4,227 对 4,227，无单侧差集。Rfam full-region 大文件还在执行，独立回读和记录边界抽核未完，以上回执只算**首次G1解析结果**，不得标为最终验收。Rfam/JASPAR目录中的 README、许可、发布统计等属G0元数据范围，后续和数据记录一起做文件级摘要封存；EPDnew 来源 registry 的许可状态为 `license_review`，解析不表示可用于训练。

**失败与修复：**Rfam full-region 首轮 `v1` 错把原生10列设为11列，导致10,070,931行全部隔离；[失败回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v1/rfam_regions.receipt.json)与32条失败样本保留。为避免NAS7空间占用，删除了这份本轮生成的217,764,327 B错误隔离输出，不删除原件；回执原输出哈希仅作历史失败证据，原输出现已不存在。解析器改为10列后在独立 `nucleic-native-v2` 输出目录重跑；另起一个只读原件扫描独立统计列数和家族ID，结果未闭合前不宣称修复成功。这个错误说明不能用“全量执行完成”代替格式/分母验收。

修复后 `v2` 首次回执为10,070,931条接受、0隔离；独立原件扫描同为10,070,931行，全部10列，涉及4,096个原生家族ID。现正在逐行双流核对原件与解析输出，并抽样对照字节位置和ID；该检查通过前仍为解析候选。

09:49 UTC 双流审计通过：原始gzip与产出gzip同步读至EOF，双方均10,070,931行；包含首行在内的1,008个确定性抽样点，未压缩起始字节位置、行号、Rfam家族ID及接受标记全部相符，错位/缺行0。该审计支持Rfam full-region的**原生行解析与定位**，不证明各家族的科学归属或区域坐标语义正确。另对seed、CM、clan、PFM、SQL、EPDnew六种格式各抽首/中/尾3条，输出记录的字节位置均指向预期原生记录前缀，18/18无偏移；尚未独立逐记录语义核验。

NAS4内容完整性另启动[可续跑哈希器](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/hash_nas4_inventory.py)，以19,509项已冻结文件清单为分母、4线程只读计算SHA256；其中1,000项带上游MD5，可额外核对。其余文件的SHA256主要提供本地内容指纹，不能凭一个本地哈希声称与上游内容一致。SQLite逐文件回执和进度位于[运行目录](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v1)，未完成前不把NAS4标为完整G0。

约10:02 UTC，原node-3进程的四个NAS4读取线程一起进入`nfs4_client_recover_expired_lease`等待，Azimuth小文件打开也出现同样的node本地NFS恢复等待。已向自己启动的哈希进程发TERM，停机时SQLite有7,700项`ok`、772,186,259,653 B；通过SQLite backup复制到独立[v2续跑目录](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2)，7,700行数/字节逐项与v1备份一致。使用集群执行器在node-16启动`nas4-g0-hash-node16-v2`，继续按原inventory、文件大小/mtime和已验哈希跳过既有记录；原v1及失败迹象保留。迁移是节点挂载故障恢复，不把前7,700项重新记作新数据处理量。

node-16续跑已[完整闭合](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/receipt.json)：19,509/19,509常规文件、1,227,075,372,073个逻辑路径字节均有SHA256，源文件stat在读取前后与冻结清单一致；其中1,000项有上游MD5并全部匹配。另用独立程序把SQLite每条路径/大小/mtime/状态/摘要与冻结清单双向对照，19,509条差异0；跨13个顶层来源抽取65,592,895 B原件重算SHA，13/13匹配，见[独立审计](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/independent-audit.json)。这完成了NAS4 `raw/`**实际落盘文件的G0内容指纹与交付对账**；没有上游MD5的18,509项仅有本地SHA，不能据此证明与供应方内容一致，也不包括`staging/`/`processed/`或其他存储域的所有源。

## Attempt 03：DeepSTARR Zenodo 序列与活性原生对齐

新发现的 Zenodo 包含Train/Val/Test三对FASTA及activity TSV；模型JSON/H5、下载日志和Zenodo元数据是包内其他文件，不当作生物样本。先用[只读适配器](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/parse_deepstarr_native.py)按FASTA记录顺序与活性表行号配对，输出序列原生header、序列SHA、长度、两个原始文件的字节位置及6个原值列，保留异常账本。因活性表无独立记录ID，**行序对应是待复核的来源内假设**。验收需三组分母逐组闭合、无未配对活性行、序列非空/活性值有限、输出与原件独立抽核。当时将 `.download-exit-code` 的2字节文件大小误读成退出码2；2026-10-24 已回读文件内容为`0`并完成Zenodo记录8文件MD5核验，见[后继记录](20261024-nucleic-source-validation.md#attempt-07deepstarr-zenodo-原包清单与下载退出码)。

[首次回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/deepstarr-native-v1/receipt.json)为Train 402,296、Val 40,570、Test 41,186条，共484,052条序列—活性配对，三组均0隔离、0多余活性行。另一段只读程序独立逐文件计数FASTA header与活性数据行，三组分别一致（402,296/402,296、40,570/40,570、41,186/41,186）；各组从输出选首/中/尾3条回查原始FASTA header字节位置与活性表原值，共9/9一致。当前支持已落盘六个科学文件的原生配对解析，不能由此证明Zenodo整个上游包无遗漏或行序配对有官方元数据保障。原生header含`chr2L`等，不能把此Zenodo包误标为人类DNA来源；另一个ENA PRJNA762359 human来源要单列。

## 发现式扫描的项目数据边界

NAS4 `caiqingran/data/lig_labels` 与 `complex` 另列在[候选发现账本](/nas/nas7/AI4AI/experiments/data/20261023_nas4_discovered_project_data/README.md)，而不是算入外部raw的9个新增来源。前者64个JSONL、189,256,995 B，22,948条预测标签的原生行已全量解析并经独立审计，idx与NAS4 `complex` manifest 22,948 key精确一致；这只是项目预测标签到项目复合物ID的来源内关系，不能当实验binding证据。后者manifest及22,948个PDB共22,949路径、5,573,382,968 B；manifest绝对路径指另一文件系统的`/data`视图，虽两边路径数/字节数一致，内容哈希与PDB原生结构解析尚未闭合。代码、权重及训练中间产物另作项目派生/软件视图，不挤进科学原始来源分母。

Expression Atlas human 作为NAS4最大新增RNA来源之一，先由冻结inventory生成[逐实验文件格式计划](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-fileplan.json)：1,810个实验视图（bulk 1,651、single-cell 159），18,354文件、461,222,218,544 B；包含10,422个表格、2,014个矩阵相关文件、1,776个XML和159个h5ad，另有3,983个其他后缀/辅助文件。这是**G0路由与范围计划**，尚未逐文件解析细胞、基因或表达值，也不能把不同处理级别的矩阵相加为独立观测。

## Attempt 04：RNAGenesis 三份 UTR 原始表

NAS4 `human-rna/rnagenesis-utr-human` 下有三个GSM的CSV.gz，各自列结构不同但均包含`utr`序列与第一列源行索引。将每个CSV单独冻结、按原生行读到EOF，保存行序、未压缩字节位置、原生索引、UTR序列哈希、原始整行哈希及列宽判定；其他数值/实验列保持原文回查，不在G1阶段推断三份表的测量可比性。验收按每份原件独立计行、成功＋隔离＝源行数，随机位置回查，并记录索引重复、非ACGT字符和头部字段差异。这个格式试验不改变原文件，也不把三个GSM合并成一批同质训练样本。

[首轮回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/rnagenesis-native-v1/receipt.json)：GSM3130435 326,033条，GSM3130443 100,017条，GSM4084997 106,530条，总计532,580条，格式/UTR字母检查0隔离。独立原件—输出双流同步到EOF，三份文件行数逐一一致；按每万行及首行抽55个位置，行号、原件未压缩字节偏移、原始行SHA均一致。GSM3130443第一列原生索引出现46,988次重复，因此不能用这一列作为唯一分子或记录ID；行号和原文件位置才是稳定来源定位。三个表的列名/数值意义各不相同，尚未跨表统一。

## Attempt 05：Azimuth 混合包的原生数据与软件边界

`azimuth` 69个文件含源码、pickle模型、两份Excel训练数据、两份同名预测CSV及tests中的1000guides.csv。先按包内 `DATA_FILE_CANDIDATES.txt` 核对文件角色：只对 `data/V1_data.xlsx`、`data/V2_data.xlsx`、`data/FC_plus_RES_withPredictions.csv` 建立原生表格记录分母；根目录另一份CSV单独做内容哈希对照，不先加到新样本分母；tests CSV 作为测试夹具留在G0软件视图。Excel以ZIP成员/工作表/行号定位，CSV以原始字节/行号定位，保留单元格和整行哈希与异常账本。训练准入仍受上游许可状态`license_review`约束，格式解析不等于可用数据授权。

`v1`回执发现两份预测CSV大小和SHA不同，因此没有按字节副本合并；改版`v2`把根目录CSV也逐行原生解析。[v2回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/azimuth-native-v2/receipt.json)显示V1 Excel 1,843工作表行、V2 Excel 17,236行，两份CSV各5,310数据行，均0隔离。独立直接读取Excel ZIP成员中的`<row>`数和两CSV原始行数，四者逐项与回执相符；两份CSV逐行9个字段的解析值5,310/5,310完全相同，文件字节差异仅支持保留为**同一逻辑表的两个不同序列化视图**，不能重复加到样本数。Excel多工作表也尚未查明各表是否训练/验证/说明视图，不将19,079个工作表行直接相加为独立guide。源内模型pickle和tests夹具不计本轮科学原生记录。

## Attempt 06：Change-seq 与 ENA DeepSTARR 读段来源

NAS4交付视图内Change-seq PRJNA625995有996个FASTQ.gz（736,645,114,332 B）与1个GEO tar（6,241,996,800 B）；ENA DeepSTARR HCT116有4个FASTQ.gz（6,651,000,696 B）。FASTQ的原生单位是读段，关联到分子/调控区前先按run与文件整理：逐文件gzip完整读取，验证4行记录边界、`@`/`+`标记、序列—质量等长、可接受碱基字母，输出源文件的run、读段数、长度分布、首尾读段ID、失败位置。双端文件再按run核对读段数和header mate序号，单端保留单端，不因文件名强行配对；GEO tar列成员与ENA文件做名称/内容关系候选，不能不经哈希就当同一原始读段副本。全量解压需跨约743 GB压缩输入，先在冻结的四个ENA文件上做吞吐和质量pilot，再设CPU并发/存储余量启动可续跑的全部1000个FASTQ。此阶段不保存每条FASTQ原序列副本，也不把读段直接当唯一DNA实体。

4文件ENA pilot在node-16以执行器run `deepstarr-ena-fastq-g1-pilot-v1`闭合，使用[可续跑FASTQ适配器](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/parse_fastq_native.py)。[回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/deepstarr-ena-fastq-pilot-v1/receipt.json)为4/4原文件、6,651,000,696 B、72,960,228条读段、0格式隔离；两条run的双端记录数分别严格相等：SRR15844860各17,461,672、SRR15844861各19,018,442，读长全部150。[独立逐对审计](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/deepstarr-ena-fastq-pilot-v1/independent-pair-audit.json)对两条run的36,480,114对读段完整扫到EOF，所有对应ID相同，0不匹配。这个格式pilot只说明落地读段可解析，不说明其与Zenodo序列活动表是同一实验样本。

Change-seq将先用按路径排序的前12个FASTQ做固定分层前pilot，保留每文件耗时与全部读段格式异常；该子集可能偏向早期单端run，故吞吐可用于调CPU并发但不能单独推断全体996文件的错误率。pilot过后对全集采用8个解析进程起步，在H100-NAS节点读、NAS7只写小型逐文件回执；以完整996 FASTQ＋1 GEO tar的冻结清单为验收分母。若共享NAS4吞吐因8进程下降或其他原始任务受影响，降低并发并记入attempt，而不是用更高CPU占用替代有效读段/秒。

[前12个FASTQ的pilot回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-pilot12-v1/receipt.json)在node-12闭合：12/12文件、8,864,384,910 B、311,937,802条读段、0格式隔离。按冻结清单的全部997文件（996 FASTQ＋1 GEO tar）已启动执行器run `change-fastq-full-v1`，8个CPU解析进程，结果写入[逐文件回执目录](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-full-v1/)。截至启动时只能说全量任务在运行，不能将pilot的0错误外推到全部文件；原生解析只形成run/文件/读段计数与源定位，尚未形成每条读段的实体关系。

2026-10-23 12:49 UTC复核：[全量生产回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-full-v1/receipt.json)已COMPLETE，997/997文件、742,887,111,132 B、10,958,894,998条FASTQ读段、0格式隔离。另从冻结manifest和997个逐文件回执独立重算的[账本审计](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-independent-ledger-audit.json)通过：文件路径/大小/mtime/状态全覆盖，490个双端run的两端读段数及首尾ID一致，0缺失和重复回执。

2026-10-23 14:38 UTC完成双端 mate-ID 全量独立复读：[审核总回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-pair-audit-full-v1/receipt.json)为PASS，490/490个双端run、5,274,443,711对read；[逐run回执目录](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-pair-audit-full-v1/runs/)共490项。我另独立对照冻结manifest与逐run回执：配对集合及路径完全一致、缺项/多项0、状态全部PASS、每一run的独立配对数与两端生产回执计数相同，ID不匹配0。审计脚本[audit_change_fastq_pairs.py](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/audit_change_fastq_pairs.py)逐行读取两个gzip mate至EOF，并比对每条记录的header首token；任一侧提前EOF、FASTQ四行记录截断、源文件读取前后stat变化或生产记录计数不符都会使该run失败。此结果覆盖配对run内的全部10,548,887,422条mate reads；未配对FASTQ及GEO tar不在 mate-ID 审核范围，且不代表读段已映射到科学实体。

## Attempt 07：Expression Atlas 复杂文件格式路由

已从NAS4冻结清单建立1,810实验/18,354文件的格式计划，避免把同一实验的原始计数、标准化矩阵、decorated行标、h5ad及marker表重复算观测。固定pilot选择bulk `E-GEOD-26887`（10文件、10,757,199 B，含不同处理视图的表达TSV）和single-cell `E-MTAB-2983`（29文件、15,928,564 B）：先从IDF/SDRF/XML抽实验与样本原生记录，从Matrix Market头部核对行/列/非零元素与rows/cols标签长度，h5ad仅检查对象树与矩阵shape，不读取大矩阵值；每份原件保存版本、文件摘要、定位与异常。通过后按文件类型分池推进全量，h5ad的159文件/224.8 GB需实测读取开销后单独设置并发与空间门槛。已在本实验隔离venv安装h5py 3.15.1/numpy 2.2.6，首次打开E-MTAB-2983的h5ad确认X是CSR矩阵组且shape为38×12,470、obs索引38、var索引12,470；这只是固定样本结构探测，不是全库核验。

[固定pilot回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-pilot-v1/receipt.json)覆盖10/10个bulk文件与29/29个single-cell文件、26,685,763 B，0解析错误或本地结构不一致。E-MTAB-2983四个Matrix Market视图分别声明并解析131,847、122,973、122,973、122,973个非零条目，行/列标签数均吻合；h5ad X为38×12,470、非零数122,973，与过滤后的矩阵维度呈转置对应。独立程序重新读取四个矩阵的头部与全部数据行并核h5ad索引维度，4/4一致。此结果**只支持两实验39个文件的格式适配**；bulk中TSV不同修饰后缀的重复关系和全库h5ad版本/稀疏编码仍需扩大样本核验后才可全量托管。
