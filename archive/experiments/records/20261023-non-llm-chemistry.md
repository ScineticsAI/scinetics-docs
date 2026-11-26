# 化学结构与 PubChem 属性来源的非 LLM 规则解析

状态（2026-10-24 04:50 UTC）：**PCQM4Mv2、PubChem 月度 SDF、CID-PMID 和已安装范围的 PubChem3D 已闭合；ZINC20 2D、3D 的旧盘与 NAS1 正式分片全部完成，并通过独立清单并集及正式输出 SHA 审计；PubChem CID-SMILES 仍在处理。**ZINC20 的两套 NAS1 续跑服务因两个分片均 COMPLETE 而正常退出。这里只记录原始来源规则解析与字段保真；关系仅作为带来源的候选断言，不据此做跨数据集实体合并、不回连 D0、不生成压缩/改写文本，也不代表训练准入。全程 CPU/RDKit；未调用 LLM、外部 API 或 GPU。

**ZINC20 完成后的核验：**[最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)读取旧 NAS6/NAS7 和新 NAS1 的正式回执，确认 2D 8,550/8,550 文件、3,860,620,052 行、17,100 份输出 SHA 全匹配；3D 49,799/49,799 原包、810,395,542 行、99,598 份输出 SHA 全匹配。两来源的跨数据集身份、结构质量和 D1 准入仍待单独验收。以下 2026-10-23 的 RUNNING 数值保留为历史快照，不再表示当前运行状态。

## 共同验收原则

每个来源独立冻结分母、输出目录和回执。保留原始文件身份、字节范围和哈希；结构/字段不合格的记录隔离并保留来源证据，不静默丢弃。只有 EOF 分母闭合、源 SHA/字节数一致、`records = accepted + needs_review`、分片回执独立复核通过后，才报告其冻结范围解析完成。源声明数、展开文件数和历史登记字节数不相互替代。

执行证据位于 H100-NAS：`/nas/nas7/AI4AI/experiments/data/`。进度以资源执行器状态和各实验 `metrics.json` 为准；本页的实时数字是 2026-10-23 UTC 时间戳快照。

## PCQM4Mv2 原始训练 SDF

**问题与范围。** 对登记的唯一官方 train SDF 做逐条确定性结构/几何投影，确定实际完整 SDF 记录分母，并解释文档中的 3,378,606 与 3,378,006 差异。输入位于 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf`；冻结大小 9,746,078,962 bytes，SHA-256 `fe7818174a92bd226511f1b20ba930d48c06950049f5dce47ab39b753af842a8`。

**规则与门槛。** 按 `$$$$` 逐块流读，保留原始块 SHA 与位置、原生 ID；RDKit sanitize 并生成 canonical isomeric SMILES、InChIKey、分子式及原坐标检查。解析失败、ID 缺失/重复或几何异常进入隔离记录。试跑 10,000 条全部通过。CPU-only，不涉及 D0、PubChemQC 或验证/测试集。

**当前执行。** `pcqm4mv2-full-20261023-a2`，node-16、2 CPU，资源执行器状态 COMPLETE，exit 0。EOF receipt：3,378,606条，3,378,550 accepted、56 needs_review；0个缺失ID、0个重复ID，消费字节恰为9,746,078,962，源SHA匹配冻结值。这支持实际SDF分母3,378,606，并解决了登记的3,378,606与3,378,006差异。56条均为`rdkit_parse_or_sanitize_failed`，与旧专项审计提及的28条不同；本次采用当前固定RDKit版本和严格sanitize规则，保留原失败块待审。对accepted与failure输出独立重算SHA并核行数，分别为3,378,550行 / `53852073abaf6a5eada6c877047c897d853ec08a5fa0baf6c1f87dc213b89e66`，及56行 / `1fb4b80e89a83109fdff1fde1f52558101ee024d735a6e61fbfed8d9dcf77a53`。这是冻结原始SDF的解析闭合证据，不代表跨来源身份合并或D1准入。

**证据。** 计划和代码：`/nas/nas7/AI4AI/experiments/data/20261023_pcqm4mv2_rules/plan.md`、`worker.py`；部分输出：同目录 `production/`；进度：`metrics.json`；执行器回执按 run ID 保存在 wzc 的 cluster-resource-executor 状态目录。旧失败启动 attempt `a1` 未读入记录，不计入数据分母。

## ZINC20 2D 原始 tranche 记录

**问题与范围。** 解析冻结的2D目录，不把121个tranche等同于全ZINC20。范围为121个tranche、8,550个源文件（4,275 `.smi` + 4,275 `.txt`），冻结当前字节和331,805,448,341。来源路径 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D`。逐文件当前stat与历史采集SHA清单冻结在 `source-manifest.json`（SHA-256 `684dfb7632f229b3748600baf4138a6ee8998d76b4499e48b84eaaa76b8eedc8`）；历史回执说明采集时SHA并非发布者校验和，因此生产时重新计算完整内容SHA并逐文件比较，仍不宣称发布者签名验证。

**规则与并发实测。** `.smi` 按空格分隔，`.txt` 按TAB分隔；每条校验ZINC ID、字段数、UTF-8、tranche、SMILES sanitize及可用数值字段。RDKit InChIKey保留立体信息，与`.txt`来源键逐条比较；差异进入review，不自动改写结构或强并。记录投影包含ZINC ID、来源/计算InChIKey、原文件字节范围，原始字段继续从不可变源文件按locator读取。十文件pilot计6,227条（6,225 accepted、2条键冲突review）。前缀吞吐实验中，4文件76,630条：单进程1,489条/秒、4进程5,503条/秒；8文件160,000条：单进程1,598条/秒、8进程6,643条/秒；每个对照的通过/隔离计数相同（后者159,970/30）。吞吐提升支持用8个CPU进程处理；该基准未采集NAS/iowait指标。

**关系语义与当前执行。** `.smi` 与 `.txt` 保持为不同source record。每个有效ZINC ID是来源内原生ID关系锚点；InChIKey作为独立结构断言，与ID、来源路径和字节位置一起保留。键不匹配是冲突账本候选，不允许靠ZINC ID或InChIKey无条件合并盐、立体异构体、互变异构体或构象。停止前两个互斥剩余分片均触发`OUTPUT_RESERVE`，executor exit -15、supervisor均已退出。基于逐文件正式回执重算：旧checkpoint 254文件/5,741,070条（5,736,272 accepted、4,798 review）；新shard00闭合856文件/187,189,502条（187,144,276 accepted、45,226 review），shard01闭合1,109文件/256,833,687条（256,760,491 accepted、73,196 review）。非闭合停止窗口共10文件不计入完成；故累计闭合2,219/8,550文件、449,764,259条（449,641,039 accepted、123,220 review），待处理6,331文件。原本的completed∪remaining分片证明覆盖8,550、交集0；停机后闭合回执仍需运行新的最终集合审计，再续跑。NAS6停止线为1,100 GiB；11:34 UTC `df`可用825,272,303,616 B（约768.4 GiB），低于停止线约331.6 GiB。已停止run的正式目录实测：旧checkpoint 299,077,279 B、shard00 9,934,578,322 B、shard01 11,118,440,976 B；未闭合partial分别32个/4,203,542,336 B与32个/3,194,827,219 B，均保留，不作为可回收垃圾。controller状态`HOLD_NON_RESUMABLE`。当前无证据表明本任务有可安全删除的临时/重复产物；共享盘余量还在下降，因此不能用现有保留线恢复，不能自行下调阈值。恢复需NAS6先增加至少约332 GiB安全余量，并重新审计新闭合集合与剩余分片。已完成索引容量基准、RSS与压缩比例仍适用；输出estimate本身不是NAS可用空间保证。旧checkpoint与两shard的receipt、partial均独立保留，不覆盖。

**证据。** 实验目录 `/nas/nas7/AI4AI/experiments/data/20261023_zinc20_2d_rules/`，包括 `plan.md`、`source-manifest.json`、`pilot-attempt02/receipt.json`、两份benchmark回执和 `production_worker.py`。当前checkpoint与逐文件receipt在 `/nas/nas6/AI4AI/experiments/data/20261023_zinc20_2d_rules/production-checkpoint02/`；停机集合审计见NAS7实验目录的`post-stop-closure-snapshot.json`、`partition_audit.py`和两个`remaining-shard-*.json`。执行器run ID `zinc20-2d-full-20261023-a2`已USER_STOP；当前压缩基准run ID为`zinc20-prod-compression-rss-bench-02b`（COMPLETE）；分片manifest为`remaining-shard-00.json`和`remaining-shard-01.json`，启动前审计输出`prelaunch-partition-audit-02.json`为PASS。生产run ID分别为`zinc20-2d-rem-00-20261023-a1`（node-3）和`zinc20-2d-rem-01-20261023-a1`（node-16）。首个空目录启动失败 `a1` 未读取任何数据，单独留作执行证据。安全续跑协议与实现位于NAS7实验目录 `resume-controller-protocol.md` / `resume_controller.py`。用户级systemd服务 `zinc20-resume-controller.service` 已启用并运行，PID 3042220；11项故障注入通过。它只监控上述node-3/node-16两项CPU任务，只有executor状态精确为`RUNTIME_LIMIT`且旧supervisor确认退出，并通过回执、partial哈希、空间和新placement检查才会续跑；不管理node-7或GPU。服务SHA-256 `e2651e9415d9414bd66e5954d9ddf39c6d0de41cde1dfe8d63a7c9af817bd562`，controller SHA-256 `e384b2e6397eb681048ba21d998947048211310e685e9c227aeff4a5bb64ebe3`；部署回执及测试日志哈希见NAS7的 `resume-controller/deployment-receipt.json`。12:52 UTC复核两run均为`OUTPUT_RESERVE`、exit -15、supervisor已退出；NAS6仅825,271,255,040 B（约768.4 GiB）可用，低于1,100 GiB保护线。controller service虽active，但state为`HOLD_NON_RESUMABLE`，不会重启；两shard闭合集合与partial均保留。

**NAS1续跑状态（2026-10-23 19:00 UTC）。** 原NAS6输出保留，旧run因`OUTPUT_RESERVE`停止，不再写入。新run `zinc20-2d-nas1-prod-s0-20261023-a1`（node-3）和`s1`（node-16）均RUNNING，分别处理互斥3,165/3,166个剩余文件；executor状态、supervisor和heartbeat正常。两输出目录可见各64个`.partial`文件（worker在途文件对应accepted/review投影），当前partial总量约6.55 GB；25秒间隔抽查中，多条在途文件分别增长约1–3 MB且mtime前进。首批输入文件仍未闭合：尚无`metrics.json`或闭合receipt，因此当前不能报告已处理文件/行数或有效吞吐。user service `zinc20-nas1-resume-controller.service` active，自动续跑只在精确`RUNTIME_LIMIT`、旧supervisor退出、回执/partial/空间/新placement检查通过时触发。NAS1的2D生产任务与下述3D任务使用不同目录，共享同一3,000 GiB保留线。详见2D `nas1-resume-plan.md`与partition audit。

## PubChem CID 属性表

**问题与范围。** 对当前四张未完成的原始表做逐行字面值保真投影：CID-Date、CID-IUPAC、CID-Title、CID-SMILES。四表冻结源合计 37,751,013,423 bytes，逐文件 SHA 和 stat 记录在 manifest，manifest SHA-256 `57ff69633d7a0a697d264776e258656305c8a244de761f1120d5ea461bbc21aa`。CID-Synonym-filtered 和保留的 CID-PMID 表不在此任务内；不同属性行不做去重或身份合并。

**规则与门槛。** 保留原始行、CID、值、行号、字节范围和 raw-line SHA；CID-SMILES 由 RDKit解析并给 canonical view，原始 SMILES 原样保留。畸形行隔离。四表各自 EOF 闭合后复核输入字节数、行数和输出 SHA。

**效率对照。** node-16受控前缀试跑中，顺序读取 200,000 行耗时20.369秒（9,819行/秒）；四进程并行耗时19.896秒（10,052行/秒），仅提升2.4%，输入/输出计数与哈希相同，199,994通过、6条 SMILES 隔离。因增益很小且未采集NAS/iowait对照，生产保持顺序运行，不重启或覆盖已有 partial。

**当前执行。** `pubchem-cid-attributes-20261023-a1`，node-3、2 CPU、RUNNING。2026-10-23 11:11 UTC metrics显示当前CID-SMILES 12,150,000行，12,149,743 accepted、257 rejected，约1,489行/秒；表尚未EOF闭合，不能将四表任务称为完成。CID-Synonym和已独立闭合的CID-PMID不属于这四表任务。

**范围口径差异。** 四个 manifest 文件条目的字节和为37,751,013,423；manifest顶层 `total_bytes` 字段为36,951,333,423。冻结manifest未改写，实验采用逐文件值及其算术和。

**证据。** `/nas/nas7/AI4AI/experiments/data/20261023_pubchem_cid_rules/plan.md`、`benchmark.py`、`worker.py`、`source-manifest.json`、`metrics.json`、`production/`。

## PubChem 3D 单构象 SDF

**问题与分母。** 对冻结范围内的原始展开 SDF 逐条解析并验证 CID 与文件名范围、RDKit parse/sanitize、坐标原子数、有限 xyz 和三维构象标记。登记的上游package分母为7,127个包、178,380,513,687 bytes（包字节口径）。2026-10-23 07:32冻结的展开目录manifest为6,843个 SDF、711,414,162,825 bytes；对应文件名与当时的package清单一致，任务分母固定为这6,843项。其余284个尾部文件（CID范围171,975,001–179,075,000）后来已在recovery目录找到，并在本日12:52观察到同一批文件已硬链接进入installed目录；不更改旧attempt分母。当前installed目录现为7,127个展开SDF，但展开字节738,656,623,206与package登记字节178,380,513,687口径不同，不据此推算压缩比例。已安装SDF范围内另检测到16个文件名CID区间空档；保留为范围关系事实，不猜测缺少的实体或记录。

冻结的展开文件元数据manifest SHA-256 为 `b4459d3309571769aba976ecdad9f24cf2428a7c40e9ea13db2981d2085191bd`。manifest锁定每个文件路径、大小、mtime、inode、device，但冻结时没有全文件内容SHA；全量内容SHA在流式处理时逐文件计算。2026-10-23 07:44 UTC对6,843项逐个核对路径及 stat，0项不匹配；抽查首、中、末路径与冻结清单一致。

**规则与小样本。** 五个大小分位文件试跑462条，全部通过。16文件、每文件最多1,000条的基准：4 worker 1,309条/秒；8 worker 2,340条/秒；16 worker 3,190条/秒。三种配置输出及分类计数一致：15,062条中15,061通过、1条因 `conformer_not_3d` 隔离。该异常原始坐标仍有限且原始记录保留，不放宽 `Is3D` 门槛。读入约114.9 MB、输出约6.79 MB；没有操作系统NFS/iowait计数，故不能声称已证明无NAS压力。

**生产执行与磁盘限制。** 首次资源执行器启动 `a1` 在读取manifest时遇到manifest顶层结构差异而失败，确认没有处理SDF记录；保留失败回执。修复后以独立 run `pubchem3d-6843-20261023-a2` 在node-16启动，16 CPU worker。历史快照（11:11:51 UTC）曾闭合5,594/6,843文件；该快照已被下列12:52 UTC终态替代。每个文件闭合后写压缩JSONL、SHA、计数和文件回执；任务按预设NAS7空间阈值停止并保留partial。

**验收与边界。** 生产需证明6,843/6,843文件闭合，记录守恒，文件stat稳定，源字节数及每文件SHA写入receipt，最终记录数可复算。284个未展开尾部包与16个SDF CID区间空档分别列账；不将RDKit投影当作CID跨来源身份确认或训练合格判断。

**证据。** `/nas/nas7/AI4AI/experiments/data/20261023_pubchem3d_rules/plan.md`、`source-manifest.json`、`production_worker.py`、`production-plan-attempt02.json`、`production-task-attempt02.json`、`production-attempt02/metrics.json`及`file-receipts.jsonl`。首个失败attempt的执行器回执保存在资源执行器状态目录，未与正式数据计数合并。

**2026-10-23 13:13 UTC 更新。** `pubchem3d-6843-20261023-a2` 已COMPLETE：6,843/6,843文件，97,651,000条（97,648,489 accepted、2,511 needs_review），711,414,162,825源字节，0 fatal、0 unstable；资源执行器exit 0。该run以07:32冻结的6843项manifest为分母。独立审计attempt01 `pubchem3d-independent-audit-6843-20261023-a1` 已结束，exit 2；它把跨节点`st_dev`数值差异（冻结节点54、node-16为57）错误标为源stat变化。6,843/6,843文件的size、mtime_ns、inode一致，且其全部6,843个错误均只有该device差异；所有13,686个压缩输出SHA/大小、gzip/JSON、来源/status和记录计数检查已完成，汇总完全吻合生产receipt。失败报告保留在`independent-audit-attempt02.json`。修正device语义后，独立审计attempt02b `pubchem3d-independent-audit-6843-20261023-b1` 在node-16 COMPLETE、exit 0，errors_count=0：6843/6843唯一receipt与冻结manifest对应，97,651,000=97,648,489 accepted+2,511 review，源receipt字节711,414,162,825；13,686个压缩输出共11,781,249,469 B，逐文件SHA/大小、gzip/JSON、来源/status和行数全部复核通过。报告`independent-audit-attempt02b.json`的SHA-256为`ac39c632a471a6e6f0917d6b6556898ca120ba37827e34db15b981eb02bf9608`。因此G1仅对冻结6843项范围独立验收通过。

尾部缺口定位：当前installed目录经文件级清点已有7,127个展开SDF、738,656,623,206 B；恢复目录`/nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-recovery-20261023`含284个、27,242,460,381 B的SDF。它们与installed目录相对冻结6843 manifest新增的284文件名完全相同，CID范围连续171,975,001–179,075,000；两路径284/284同device+inode，属于同一文件对象的硬链接视图。登记7,127包的178,380,513,687 B仍是独立的包字节口径，不与展开SDF字节混算。逐项清单/stat证据：`/nas/nas7/AI4AI/experiments/data/20261023_pubchem3d_rules/missing-tail-reconciliation-20261023-a1.json`；尾部独立stat清单`recovered-tail-source-manifest-20261023-a1.json`（SHA-256 `17943b9aaf9c3743c433bdb0d968755005294196eebe389459bf92f1bbbcda94`）。284尾部另立计划`recovered-tail-plan-a1.md`、284项stat manifest SHA-256相同，未混入旧attempt。16个大小分层包pilot于node-16 COMPLETE：239,038条（239,015通过、23隔离），1,555,315,255源字节，0 fatal/unstable，4,100条/s；输出31,003,290 B，占输入1.9934%。独立pilot审计`recovered-tail-pilot-audit-attempt01.json`通过16/16文件和32个压缩输出，0错误。正式run `pubchem3d-recovered-tail-284-20261023-a1` 于node-16 COMPLETE、exit 0：284/284文件、4,217,439条（4,217,114 accepted、325 review），27,242,460,381源字节，0失败/不稳定。独立审计284/284唯一receipt、记录守恒、输出SHA/大小、gzip/JSON及状态全部通过，errors_count=0；输出543,371,553 B，审计报告SHA-256 `5553633296e6a6dacee55001d16dfddc2c7c7a5853bffbf0195d20288a681b18`。和此前独立通过的6,843项attempt02b合计，当前installed 7,127个SDF范围共101,868,439条（101,865,603 accepted、2,836 review），source bytes 738,656,623,206 B；包登记字节仍为178,380,513,687 B，不与展开SDF字节混算。历史13:25快照曾闭合227/284文件，现由上述最终回执替代。

## PubChemQC JCIM2017 B3LYP 克隆 pilot

**问题与保护范围。** 在只读隔离 PG12 一致克隆上验证原生 JSONB 字段形状及可复查的轻量结构投影；绝不在原始 PGDATA 上启动服务或导出生产数据。克隆中的表为 `public.b3lyp`，此前 clone schema/计数核验为 3,982,415 行，主键 CID。坐标 pilot 只读取 CID 升序前 1,000 行，保留原字段键、记录 SMILES/InChI/InChIKey/分子式，并用 RDKit 独立解析 SMILES；坐标仅检验 `3N` 展平数组、原子数和有限数值，不输出坐标、能量或完整 JSONB。

**观察（2026-10-23 10:02 UTC）。** 执行器 run `pubchemqc-rdkit-clone-pilot-20261023-a1` 在 node-16 COMPLETE，exit 0；1000/1000 行按 CID 顺序到达，产生一个 83,022-byte Parquet，运行 416.85 s、峰值 RSS 116 MiB。克隆会话只读、原库未触碰、未导出 payload，PostgreSQL 干净关闭。RDKit SMILES 解析 968/1,000，失败32；计算 InChIKey 与源字段匹配0/1,000；分子式相同957/1,000、不同11；坐标存在且形状/有限性核验1,000/1,000。证据回执：`/nas/nas7/AI4AI/experiments/data/20261023_pubchemqc_pg12_snapshot/clone-attempt01/pilot-attempt01/receipt.json`。

**解释与决定。** 坐标 JSON 形状门槛在该样本通过，但源键全不匹配、部分 SMILES 无法解析，说明当前字段映射/表示假设尚未成立；分子式比较也有差异。不能据此把这些记录判为科学结构错误，也不能启动全量结构关系导出。保持原库不动，先在隔离克隆上核查源字段代表/版本、RDKit/InChI 实现兼容性和 CID 对应；修正后用独立困难样本重测，再决定是否继续。当前仅是 pilot，不是 G1 全量闭合。

**2026-10-24 复核纠正。** 上述“源键全不匹配”指原样字符串比较的 0/1,000，不代表全部化学结构冲突：冻结 pilot 的 1,000 个源 InChIKey 全带尾随换行，仅在比较时去除外围空白后，968 个有计算键的记录中 927 个匹配、41 个仍冲突；另 32 个无法计算键。SMILES 原值也全带尾随空白，但去除后可解析数仍为 968。源字段和旧 pilot 均不改写；[诊断回执](20261024-chemistry-source-validation.md#attempt-3pubchemqc-键比较假阴性诊断)只修正解释，不将 pilot 升为全量 G1。

## ZINC20 3D 原包 archive-only 小样

展开目录与压缩清单对账发现 46,993 个配对路径、2,806 个 archive-only 包；不得把展开目录说成覆盖全源。为估算未展开尾部的索引体量，在2,806个包中按压缩大小分层抽取24包。运行 `zinc20-3d-orphan-pilot-20261023-a1` 于node-12，在 2026-10-23 10:19 UTC COMPLETE：24/24文件、2,397,696条；RDKit解析2,397,613条、83条解析失败，18,736条同文件重复ID；缺失ZINC ID、缺失/异常3D坐标、非有限值、原子/坐标数不符和InChIKey计算失败均为0。输入压缩包1,941,171,488 B，详细gzip JSONL投影221,164,511 B（11.39%）；运行2,331.94秒，1,028条/秒。

后续固定同一24包/2,397,696行进行紧凑格式基准 `zinc20-3d-orphan-compact-bench-20261023-a1`，node-12 CPU1，COMPLETE：24/24输入投影SHA通过；TSV.gz紧凑关系索引65,640,069 B，83条record-level失败locator账本8,791 B，合计65,648,860 B（压缩原包的3.38%）；21.04秒、113,961条/秒。每条记录守恒，失败账本保留序号、字节定位、raw block SHA、ZINC ID和解析原因；同文件重复ID仍保留为来源记录，不去重。按6个大小分层加权外推，archive-only 2,806包的compact+review产物约8.00 GB（7.45 GiB）。配对24包紧凑索引实测为压缩原包的3.23%；以此粗估46,993个配对包约10.74 GB，总49,799包约18.75 GB（17.47 GiB）。这是两种抽样估算的合计，不能代替全量实际写出分母。

NAS7剩余约202 GiB，151 GiB预留线之外约51 GiB；抽样估算输出约18.75 GB（17.47 GiB），目前容量满足，但仍要预留共享任务增长。两种样本按压缩输入字节推估全源约765,560,093条；这只是代表样本外推，不是原生记录数。单worker约1,028条/秒，约206.8小时。并发基准中，固定6包的1/4/8配置达到1,103/3,085/5,756行/秒，但8进程只有6个文件任务可跑，不能作为8路完整对照；6文件16-core attempt因最多只有6个独立任务、6个输出均未闭合而USER_STOP，不计入吞吐。

之后采用完整24包（2,397,696行）的同一固定工作集进行比较：原pilot单worker 1,028行/秒；8 worker 7,791行/秒（307.77秒）；16 worker 11,719行/秒（204.60秒）。每组都是24/24文件，2,397,613条RDKit parse通过、83条失败，独立内容审计24/24通过。随后将24包按大小层分成互斥12+12，并用直接原始输入→紧凑TSV+失败账本worker，在node12/node3各用12 worker并发处理：总分母2,397,696行，2,397,613 accepted、83 rejected；双节点并行墙钟136.97秒、聚合17,505行/秒。每包源SHA、计数/分类和输出哈希/大小与详细解析回执核对24/24匹配；分片交集0/并集24。合计压缩输入1,941,171,488 B，紧凑索引及拒绝账本65,649,367 B，占输入3.38195%，与先前紧凑基准65,648,860 B只差507 B（2.4M行样本，<1KiB）。按加权估计全源约765,560,093条，17.47GiB紧凑输出；估计不代替生产分母。**全源任务已启动：**node12 shard0和node3 shard1各12 worker，实际分母与更新后的闭合计数见下方快照；archive-only 2,806项计入49,799包分母。

**2026-10-23 18:27 UTC快照。** node12 shard0仍RUNNING，闭合2,930/24,899文件、292,196,112行（292,178,019通过、18,093拒绝）；node3 shard1仍RUNNING，闭合3,033/24,900文件、302,308,984行（302,287,443通过、21,541拒绝）。合计5,963/49,799文件、594,505,096行（594,465,462通过、39,634拒绝），两run文件失败均0。NAS7可用165.06 GiB，运行器按151 GiB保留线继续检查，距硬停止线约14.06 GiB；无停止请求或保留线触发记录。固定96文件并发对照另见[CPU效率记录](20261023-cpu-efficiency.md)。

证据目录：`/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/`，包括 `archive-manifest.jsonl`、`expanded-manifest.jsonl`、`orphan-pilot-attempt01/summary.json`、`orphan-compact-bench-attempt01/summary.json`、`orphan-throughput-attempt03-full24-w8/summary.json`、`orphan-throughput-attempt03-full24-w16/summary.json`、`orphan-throughput-audit-attempt01.json`、双节点详细解析回执与`orphan-two-node-audit-attempt01.json`、直接紧凑worker `compact_source_worker.py`、`compact-two-node-attempt01-shard{0,1}/file-receipts.jsonl`、独立审计`compact-two-node-audit-attempt01.json`、全源分母预检`production-full-preflight-attempt01.json`、生产分片清单`production-full-partition-a1.json`、有界运行计划/当前状态`full-source-plan-20261023-a1.md`和两生产目录`production-full-attempt01-shard{0,1}/`及无效6文件attempt的stop receipt。


## ZINC20 3D NAS1迁移与受控续跑

**迁移原因与原任务闭合。** 49,799包冻结manifest SHA-256 `4adf35592e532b633c6f4513c88f0a0ec45b95481d322aef952e155626553a2d`。原NAS7双分片在保留151 GiB前因余量逼近阈值而按确切run ID停止：shard0已闭合2,971包/296,277,324行，shard1闭合3,094包/308,366,955行，合计6,065包/604,644,279行（604,604,269 accepted、40,010 review），0文件失败。48个未闭合partial全部保留。停止后闭合与余项审计通过：完成6,065、待处理43,734，交集0、并集49,799；余项源字节122,796,824,000 B，manifest SHA `3e8b5bfeca539ed9b8889b6563d1aa80c493a56ad2cf07c5568e3d14feb7a41d`。

**NAS1身份、容量和pilot。** 通过32字节探针跨node-3 `/data0`、node-12与node-16 `/nas/nas1`读取相同SHA，确认node3本地挂载和10.10.10.3:/data0共享同一NAS1数据。node3固定96包/9.6M记录pilot成功：32 worker，409.14 s、23,464记录/s、96/96 closed、9,599,410 accepted、590 review、0失败；写出index 273,201,705 B和review 59,353 B，目录实测约273.4 MB。与旧生产96/96 receipt的计数、结构序列hash、逐包解压index/review内容比对全部一致。pilot JSON审计`nas1-pilot-audit-a2.json` PASS。**修正容量估算：**此前以 pilot 的大文件样本输出率外推，得到43,734包124.8 GB（116.2 GiB），该值受抽样偏差影响，不能作为全量期望。依据已闭合的6,065包生产receipt按压缩输入字节加权：输入418,589,220,372 B、index+review输出17,249,666,898 B，输出/输入4.1209%，输出/记录28.53 B；对余项122,796,824,000 B的加权估算为约5,060,341,277 B（4.71 GiB）。96包pilot本身偏向大文件，不能代表全源文件大小分布；加权估算也只是历史闭合集外推，仍需以最终写出为准。两分片各65 GiB是保守容量预算而非产物预测；NAS1硬保留线不降低，固定3,000 GiB。初始NAS1空闲约3,541 GiB，扣除2D估算220 GiB与3D预算130 GiB后仍约191 GiB高于保留线。

**生产状态（2026-10-23 18:59 UTC）。** 以可复查LPT大小/路径规则分为两互斥manifest，各21,867包、61,398,412,000源字节，交集0、并集43,734；分别送node-3和node-16，各32 worker，两run `zinc20-3d-nas1-prod-s0-20261023-a1` / `s1` 仍RUNNING且supervisor/heartbeat正常。18:59:29/36 metrics：shard0 3,163/21,867文件、33,714,114行（33,704,036 accepted、10,078 review），shard1 3,424/21,867文件、36,369,902行（36,359,021 accepted、10,881 review）；合计6,587包、70,084,016行、文件失败0。吞吐约35.0k/37.6k条/s。NAS1余量约3,528 GiB；新3D任务只写NAS1，旧NAS7数据不删不覆写。

**普通程序监督。** `zinc20-3d-nas1-resume-controller.service`用户级systemd已enabled/active；仅监控node-3/node-16这两个CPU run。控制器每30秒读取状态；只对executor精确`RUNTIME_LIMIT`且supervisor明确退出的run，审计所有closed receipt及输出SHA、校验来源stat与分母守恒、保存.partial内容SHA，再生成只含未闭合文件的新manifest、新目录、新suffix、新run ID；需NAS1 free≥reserve+65GiB、fresh resource plan可用。`OUTPUT_RESERVE`、`USER_STOP`、FAILED、状态与supervisor矛盾、receipt异常、节点身份错误或未知状态一律HOLD；不删除partial、不覆盖attempt，也不会使用GPU或调用模型。控制器5项离线故障注入通过，初始化后`--once`在正确node3/node16上观察到RUNNING且未重启。测试、service、controller的哈希及first polling事件在`resume-controller/deployment-receipt.json`。

证据目录 `/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/`：闭合快照`nas1-post-stop-closure-snapshot-a1.json`、剩余分片审计`nas1-remaining-partition-a1-audit.json`、pilot审计`nas1-pilot-audit-a2.json`、任务/probe/plan和controller记录。NAS1目标根 `/nas/nas1/shared/wzc-zinc20-3d-nas1-migration-20261023-a1/`；2D另用其独立NAS1根。
