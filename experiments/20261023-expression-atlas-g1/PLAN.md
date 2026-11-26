# Expression Atlas human 原始文件 G1 计划

## 冻结范围

数据源为 Pro/H100-NAS4 上 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/`。冻结G0来自NAS4实际文件哈希台账：`nas4-content-hash-v2/file-hashes.sqlite`，只纳入`raw/human-rna/expression-atlas-human/`前缀；该清单应为18,354文件、461,222,218,544 bytes，全部已有SHA256。格式计划 `expression-atlas-fileplan.json` 也绑定文件/实验分母：bulk 1,651实验，single-cell 159实验；文件按该既有分类为tabular 10,422、XML 1,776、MatrixMarket及其标签/装饰行 2,014、h5ad 159、其他 3,983。

Nas4 I/O目前与Change-seq全量读段解析共享；NAS7剩余约198 GiB，其中至少保留151 GiB，因此工作输出预算最多约47 GiB。实际回执设计为每原始文件一行压缩JSON及紧凑全量摘要，无表达值复制、无解压文件落盘、无矩阵转储。pilot与全量任务均限定CPU规则解析、单节点、低并发；必须结合Change-seq状态和实测吞吐，不为填满利用率提高NAS读取压力。

## 分层pilot问题

1. 对照文件哈希G0与fileplan的18,354文件/字节数及两类实验视图，确认每个候选文件可映射到view/experiment。
2. 覆盖表格、XML、MatrixMarket维度/非零计数和行列标签、h5ad对象/X shape/obs-var index；按原始文件字节大小覆盖小、中、大层。选入既有`E-GEOD-26887`与`E-MTAB-2983`固定39文件，新增中位数级的`E-MTAB-6524`矩阵+h5ad视图及最大级别`E-ANND-5` h5ad/矩阵头部，并抽查最大bulk表达TSV。
3. 对有配对矩阵与h5ad的小/中型样本，比较转置shape、nnz、轴标签与稀疏坐标—值的无序强指纹。指纹一致只表示样本中为同值矩阵的不同序列化视图；大文件未做全值比较时只登记结构候选，不能当成精确重复。
4. 对bulk统计/表达表修饰版本保留各自文件及G0 SHA，记录行数、列数、原生首列ID指纹、首尾/字段宽度；同ID集合或相似文件名只作为版本/处理关系候选，不能折叠记录。

## 解析范围及边界

全量G1每个G0文件恰有一条结果，保留源路径、view、experiment、文件SHA、输入stat、格式/处理视图、原生行或矩阵分母、结构摘要和状态。文本/TSV/XML按格式解析并读至EOF；MatrixMarket校验banner、维度与逐项坐标记录数，行列标签校验行数；h5ad核对HDF5对象树、X维度与稀疏阵列长度以及obs/var索引分母。其他文件进行压缩/编码安全检查与保守分类，异常显式隔离。不要导出数值矩阵或聚合表达值。

允许的结论限于原文件可读性、原生文件/行/矩阵/索引分母及可复验的同实验数据视图候选。experiment、sample、cell、gene ID仍是各自来源原生标识，须保留ID空间/版本；本任务不验证生物学身份、实验质量、测量一致性，也不做跨实验/来源合并和D1准入。

## 资源门槛与验收

- pilot先用CPU1测试格式及中型矩阵完整读取；最大h5ad只读HDF5元数据，大矩阵只读header/标签并作显式局部试样，避免在Change-seq共享NAS4下无测量地全量扫大对象。
- 根据合格字节吞吐、CPU利用率、iowait和Change-seq吞吐选择全量1–2个CPU reader；数据读取优先顺序扫描，同一原件避免重复全读。输出使用NAS7、每文件一条gzip JSONL，预估不超过1 GiB，保留151 GiB底线。
- 全量完成要求18,354/18,354路径、全部G0 SHA绑定和输入stat前后稳定、文件分类/状态分母闭合；MatrixMarket各文件entries与声明nnz一致，相关label/h5ad index一致或显式review；无缺失/重复输出键。独立审计器按清单抽取固定文件重读、重算结构摘要/矩阵nnz与h5ad维度，并重新核对全量输出覆盖和哈希。

## 分层 pilot 与视图关系证据（2026-10-23）

- 由闭合的NAS4 SQLite哈希台账重新导出Expression Atlas子清单，18,354/18,354路径均有SHA256，合计461,222,218,544 B，与fileplan相符。五类文件的实际字节：tabular 10,422 / 42,030,428,642 B；XML 1,776 / 8,907,634 B；MatrixMarket及其行列/装饰标签2,014 / 165,048,490,499 B；h5ad 159 / 224,842,778,856 B；other 3,983 / 29,291,612,913 B。`matrix`是2,014个文件视图，不是2,014个独立表达矩阵；其中529个`.mtx.gz`，剩余为行列标签/装饰标签文件。
- 扩展pilot v4覆盖76个文件（既有39文件控制样本、E-MTAB-6524中型h5ad/矩阵视图、E-ANND-5最大级h5ad与矩阵header/标签、最大bulk TSV限32MiB前缀），总运行249秒。E-MTAB-6524的MatrixMarket 112 MB样本完整解析34,575,325个坐标条目，声明nnz相符、格式异常0。E-ANND-5大矩阵仅读header及首10,000条，h5ad只读HDF5对象树/轴标签元数据；大文件未做全值扫描。
- Matrix/h5ad并非能按shape/nnz简单去重。E-MTAB-2983中h5ad X为38×12,470、122,973 nnz，和三个过滤矩阵视图有转置维度/nnz吻合；细胞轴标签吻合，但基因轴标签不同，稀疏坐标—值的无序强指纹也不相同。故记录为有结构相似的不同处理视图候选，不折叠。
- E-MTAB-6524的`aggregated_counts.mtx.gz`为38,263×10,926、34,575,325条，h5ad X为dense 10,879×21,342，转置维度不符；固定前5个cell行的坐标位置没有完全相等值，行列标签也不完全一致，排除“这个矩阵的简单同值序列化副本”。同实验另有filtered矩阵shape与h5ad X转置相合，但未做全值/完整轴语义比对，只保留结构候选。
- 最大样本E-ANND-5的h5ad为911,873×33,538、2,063,638,631 nnz；同实验MatrixMarket为33,538×911,873、相同nnz，细胞轴标签完全匹配而gene轴标签不同。由于未扫描两份大对象全部数值，这仍只是结构候选，不能宣布精确重复。
- bulk `E-GEOD-26887`的`.analytics.tsv.undecorated`与`.undecorated.unrounded`各有33,298行且第一列ID顺序指纹一致，但G0内容SHA不同且测试值显示数值加工不同；属于同一行ID轴的处理版本，不能按重复字节或相同数值折叠。原始SHA与行ID证据保留在pilot receipt。
- v5尝试为dense X全量计算逐值fingerprint，在单核持续8分钟后未形成回执；按吞吐门槛USER_STOP并保留状态。由此生产G1不对全部h5ad/矩阵做昂贵的跨文件全值比对，只按来源原生布局解析；全值重复关系仅限另行固定的受控pilot。SQLite在NFS上直接打开出现`attempt to write a readonly database`，v3/v4以后先复制至节点`/tmp`并校验G0数据库SHA后查询；v4 pilot顺利完成。

## 串行首轮任务（历史快照；2026-10-23）

- `expression-atlas-human-g1-full-v1`已在node-16 / H100存储域以CPU1启动。Change-seq仍在同一NAS4读取，因此只用单reader顺序处理，不启动并行分片，不用GPU；任务最长24小时。输出至`/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-v1/`，空间计划估算20 GiB并硬性保留151 GiB。逐文件gzip member及checkpoint支持中断续跑。
- 当前进度快照（2026-10-23，运行约58分钟）：worker已完成13,712/18,354文件、58,926,958,034源字节、257,700,640个原生ID候选；最近metrics一拍为13,711文件、58,911,575,900源字节；0 review、0 failed。E-ANND-1的最大归一化MatrixMarket文件（压缩4,129,867,395 B）已全量读到EOF，28,527×584,884，声明nnz=1,141,707,577且实际坐标行数完全相符，坐标宽度/索引/数值错误均为0。近期源字节吞吐约17 MB/s；对剩余大矩阵/h5ad不能外推。NAS7余量约189 GiB，输出约3.8 GiB，远低于151 GiB保留线。任务未完成，整体覆盖和独立审计仍待闭合。独立审计脚本已扩展为对表格首列ID顺序摘要与locator、XML属性ID、h5ad轴ID及MatrixMarket标签的固定样本独立重读核验，已通过语法检查；审计尚未运行。
- 当前解析异常：`E-ANND-2.project.h5ad`（G0 SHA `422b9bdf00c31ee4bbc2a6d6fad83bb987fc486b5cb0b63ca3843b1123aa1d92`，5,626,828,657 B）被原始worker记录为`ERROR`，异常为`sparse layer Group`缺少`.shape`。代码中的`z.attrs.get('shape', z.shape)`会在Python求值默认参数时提前访问组对象`.shape`。不影响worker继续处理其他文件；该样本的临时ID输出按错误路径清空，须在修复后单独重解析并独立核验，不可把全量任务说成0错误完成。

## 并行接续（2026-10-23 13:41 UTC）

- 串行attempt `expression-atlas-human-g1-full-v1` 于13:40 UTC按授权停止（状态`USER_STOP`），没有覆盖其已提交结果。最后原子checkpoint绑定13,863/18,354文件、116,263,623,841源字节；未提交的`E-CURD-114.aggregated_filtered_counts.mtx.gz`仍在临时解析，保留的`.ids-13864.part.gz`为0字节且不在checkpoint，不算完成。冻结检查点、两个输出SHA256、active-progress、错误行及partial文件证据见[串行前缀冻结回执](receipts/serial-prefix-freeze-v1.json)。
- 原串行解析器在5个h5ad层数组上触发同一Python eager-default错误，包括`E-ANND-2/3`、`E-CURD-10/11/112`；未改写旧错误回执。复制版解析器将稀疏layer shape读取改为显式判断。五个实际原件试样均通过：obs/var维度与X shape一致，418,524个轴ID行，详情见[h5ad修复pilot](receipts/h5ad-fix-pilot-v1.json)。这是格式/索引解析修复，不是基因或细胞身份核验。
- 冻结manifest覆盖旧checkpoint以外的4,496文件、354,746,105,716 B，其中含5个失败h5ad重试；按G0字节数largest-file-first greedy分为两个互斥shard：2,247文件/177,373,052,825 B与2,249文件/177,373,052,891 B。manifest原始文件SHA256为`3c807cffde2b9efa83110dafc7eed4d431b68937d06f34c7a824923f694ddd13`，其内部canonical SHA为`3fc3a21fb7ef0b57d4194bbde416f41591b68a1b1f8870dff66e4a883161fb4a`，存于NAS7新输出根目录`expression-atlas-human-g1-parallel-v1/`。
- 固定分片runner小样覆盖一个TSV和一个XML，共2,098源字节、5条原生ID、0错误；首次无RESOURCE_RUN_DIR的harness失败已留在[runner pilot回执](receipts/shard-runner-pilot-v1.json)，修正初始化后重试通过。SQLite manifest生成器遇到NAS只读索引无法直接排序读取后，改为复制到PID独立`/tmp`并核SHA再读。
- 首个正式并行attempt由两个H100-NAS节点承载、总计4个CPU解析进程：`expression-atlas-human-g1-parallel-v1-s0`在node-16、`...-s1`在node-3，各placement 2核、各自分片内2个文件进程。运行约5分钟后按计划停止，以执行更高并发受控基准；停止时node-16 checkpoint为6文件/42,314,718,292 B，node-3为10文件/53,834,176,858 B，合计16个h5ad文件/96,148,895,150 B，均`COMPLETE`。4个活跃MatrixMarket未到EOF，仅保留partial与进度游标；恢复时整文件重读。NAS7当时约195 GB，GPU未使用，因为CPU规则解析是实测瓶颈。各checkpoint、partial SHA和活动路径见[4 worker停止冻结回执](receipts/parallel-v1-stop-freeze.json)。
- 有界8 worker基准使用8个G0 SHA绑定、大小/nnz相近的MatrixMarket，各读取30M条目，共240M条、预计读取压缩字节896,280,130 B。每节点4进程：node-16为120M/32.583 s（3.683M rows/s），node-3为120M/54.350 s（2.208M rows/s）；8/8文件达到行数、bad rows=0。合并以两节点较慢的54.350 s为壁钟，4.416M rows/s；对先前单节点4 worker基准2.092M rows/s约2.11倍。文件组、节点和缓存条件并非完全同一，故此比较支持扩容试验而非严格因果结论；原始回执在[8 worker基准receipt](receipts/benchmark-8cpu-v1.json)，两节点结果仍在各自cluster run目录。
- 当前生产attempt为`expression-atlas-human-g1-parallel-v2-8w-s0`（node-16）与`...-s1`（node-3），各分配4核、每个静态shard内4个文件解析进程，总计8 worker；复用同一manifest、输出目录和原checkpoint续跑，旧checkpoint未回退。13:49 UTC核对时，已提交checkpoint分别为7/2,247及11/2,249文件，均`COMPLETE`、0 Review/Error；8个活动MatrixMarket尚未EOF。用13:50:28与13:51:46 UTC逐worker行进度快照计算，8个在途矩阵的合计区间吞吐约6.21M坐标行/s（node16约3.81M、node3约2.39M）；计数按百万级取整，这只是当前8个矩阵的局部有效行吞吐，不代表全量文件/字节吞吐，也不能外推完成时间。NAS7余量最近一次约194.3 GB（约181 GiB），高于151 GiB保留线。Executor status曾短暂显示supervisor_alive=false告警，但直接SSH检查确认两节点supervisor和8个解析子进程均存活，随后status恢复RUNNING/true；本地status/metrics可能滞后，以节点进程和逐worker进度文件复核。run IDs、request SHA和checkpoint见[8 worker启动回执](receipts/parallel-v2-start-v1.json)，区间吞吐与逐worker进度见[监控快照](receipts/parallel-v2-monitor-v1.json)。

## 全量聚合后的独立验收（2026-10-23）

- 原全量独立审计任务 PID 739920 已退出并正常写出报告；未重跑这项 461 GB 审计。回执 `independent-audit.json` 与 `audit.log` 已归档至 NAS1 专属 Atlas 目录 `/nas/nas1/shared/wzc-expression-atlas-g1-audit-20261023/full-audit-rerun-01/`，与 FoldComp 证据树分开；两份归档文件 SHA256 分别为 `83d492d75d8293a6fa53f908e3bbb9160e48035d52018eb9c531c270ea7e168e` 与 `ca567265fe2e8d1c55a404f8f9a6419314448f774453b8faef54f74ac27c51e9`。归档校验后已移除FoldComp目录下的混放副本。进程退出码未保存在该定向stdout/stderr回执中；完整报告和结束日志均已存在，且报告的审计一致性`pass=true`。
- 独立审计对账结果：18,354/18,354 唯一源路径、461,222,218,544 B 源字节与worker账本一致；18,350 `COMPLETE`、4 `ERROR`。native-ID流独立 gzip newline 计数为442,376,123，与worker及逐源receipt总和相符；55个固定样本通过，52个样本源SHA重算通过。全量覆盖与账本一致性 `coverage_and_consistency_pass=true`，审计 `pass=true`；这表示审计结果与有证据的ERROR状态一致，不表示所有源文件成功解析。
- `clean_parse_pass=false` 的4个ERROR是原始H5AD文件内部声明EOF超过物理EOF，不是G1解析器缺陷：`E-CURD-120`（stored EOF 1,284,582,774）、`E-CURD-126`（2,261,358,018）、`E-CURD-98`（2,774,876,540）、`E-MTAB-9841`（2,028,333,513）；四者物理EOF均为1,090,293,440 B，源SHA与G0一致。保留错误，不标全量解析通过。此G1仍只覆盖原生格式读取和来源定位；细胞/基因科学身份、h5ad与MatrixMarket数值等价未验收。
- 首轮逐流独立gzip计数用时699.249 s。额外审计 `expression-atlas-three-member-gzip-audit-v1` 在node-16用3 CPU并行读串行前缀与两个互斥shard，COMPLETE、exit 0、耗时313.091 s，压缩吞吐相对单流高约2.23倍。三流共7,025,455,256压缩B，442,376,123行、18,359个gzip member均到EOF且CRC通过；与聚合输出压缩字节及summary行数一致。三份原流SHA已记入回执。此结果仅说明独立压缩流可并发审计，不替代已完成的全源与55样本审计，也不改变4个原始h5ad ERROR。报告 `/nas/nas1/shared/wzc-expression-atlas-g1-audit-20261023/three-member-audit.json`，副本与执行器状态回执见[三流审计回执](receipts/three-member-audit-v1.json)及`receipts/three-member-audit-run-status.json`。
