# PubChem 2D／3D 原生 CID 候选桥与结构键审计

状态（2026-10-24 06:54 UTC）：首段 pilot 与359源输入审计在运行；正式候选结果尚未验收。全量生产已按独立门槛托管，门槛通过前不会启动。

## 问题与输入边界

同一冻结 PubChem 2D `compound-full-2026-09-11` 的359份展开 SDF，和已安装 PubChem 3D 单构象的7,127份展开 SDF，按各自记录中**原生 CID**到底有多少版本内对应？同 CID 的结构表示，在相同计算口径下有多少完整键相同、只后段不同、连接层不同或一侧无键？两侧都必须保留原件绝对路径、源记录序号/字节区间、原始记录SHA与投影版本。没有相同 CID 的记录要分侧计数，CID 多记录或键多值必须保留并另列审查；不能按键强并实体，也不能认为所有3D结构都必然有2D视图。

2D 主要产物是359份来源的 Parquet 投影，字段有 `native_cid`、`source_start_byte`/`source_end_byte`、`raw_record_sha256`、`canonical_isomeric_smiles`、`status`，**没有 InChIKey**。当前 v10 登记为359份 `REGISTERED_CANDIDATE`，其中354份继承旧生产回执而未在 v10 中独立复读，7份有续接视图、两套 part 路径；这与全量独立 G1 通过不是同义词。pilot 必须对选中2D源做原件SHA、回执/每part SHA、Parquet EOF/schema/ordinal/源字节区间核验，并抽原始SDF记录SHA；全量前先生成359份不重叠、无缺 part 的来源分片清单，对每片做同类独立验收。不以注册表数值代替全源输出证据。

3D 6,843份 attempt02b 和284份恢复尾部的两组 G1 独立审计已PASS，互斥合计7,127份、101,868,439记录，其中 accepted 101,865,603、review 2,836。accepted/review 两路都保留 CID 和源定位，review 不作为合格构象，但其 CID 存在性仍计入来源覆盖。3D 产物提供计算 InChIKey，解析环境 RDKit 2025.03.5；2D 解析为 RDKit 2026.09.1。**两版键不直接作为结构冲突结论**：在桥内从双方已审计的 `canonical_isomeric_smiles` 用同一冻结 RDKit 版本重算完整键，旧3D键另存作版本差异诊断。2D 的显式 H SMILES 按原文解析，不移除组分/盐、不做中和或互变异构归并。

## 冻结流程和门槛

1. 从2D v10 `sources.json`、7份 `query-manifests.json` 和各源历史回执解析精确 part 清单；每个2D CID范围对应20份25,000 CID范围3D SDF，尾部不足20份按实际范围。冻结每个 part 的路径/SHA/行数与原件身份，禁止重叠 part、重叠序号或隐含缺口。3D 两份独立审计回执及 file-receipt清单也绑定 SHA。
2. 固定首个 1–500,000 CID 的单来源 pilot：独立复核2D原件及Parquet全记录、3D 20文件的已审计回执/输出，试算相同 CID 的双方键。输出按 `CID × 2D源记录 × 3D源记录` 候选，保留双方源 locator、原始SHA、各自状态、原有3D键与统一环境复算键；无键或解析失败单独计数。pilot 独立程序重新读两端投影、重算匹配与抽样RDKit键、逐边和分母核对，PASS且测吞吐/磁盘后才扩大。
3. 正式任务按2D源范围互斥分片并行，在 H100 CPU 上用普通可恢复进程、每源原子回执与写入SHA，优先有效记录每秒而非空转。检查NAS1剩余空间及NAS5/NAS7读压；遇输入身份变化或审计失败停止该分片。3D源范围只由所属2D范围的任务读取一次。最终独立汇总359份2D源和7,127份3D源的并集/交集、原始记录守恒、接受/review分层、同CID候选/2D-only/3D-only、多值、键分桶及产物SHA。对连接层不同、后段不同和原3D键与统一版本重算不同的样例回读两端原始SDF，保持冲突账本。

本实验只建立来源版本内 CID 存在与结构表示**候选**，不证明不同发布快照是同一化学构象，不把 CID 共同出现等同结构一致，也不回连 D0。

**范围预检与门槛修订（06:47 UTC）。** 首版冻结脚本错误地要求3D的7,127份25,000-CID范围连续，并要求每份2D范围对应20份3D文件；该先验导致脚本以 `3d_cid_range_gap_or_overlap` 拒绝写出正式scope，未生成候选数据。只读列举证明当前3D发布范围内有16段缺文件名，共900,000个 CID 号位；另尾部179,075,001–179,500,000未被3D当前文件范围覆盖。修订为**拒绝重叠、显式记录空档**，不把缺文件臆测为该CID一定不存在分子或解析失败。修订后的[冻结scope回执](/nas/nas1/shared/wzc-pubchem-2d3d-cid-bridge-20261024/scope-receipt.json) PASS：2D 359份、124,664,206记录、12,661个Parquet part；3D 7,127份，16段/900,000号位空档，10个2D分片对应少于20份3D文件。每个2D源的精确part和3D关联文件列于[逐源scope](/nas/nas1/shared/wzc-pubchem-2d3d-cid-bridge-20261024/scope.jsonl)。这仍只是路径/回执范围冻结，2D 全量独立内容验收与CID关系未做。

**输入复核与任务托管（06:49 UTC）。** [首个2D源独立审计](/nas/nas1/shared/wzc-pubchem-2d3d-cid-bridge-20261024/pilot-first-source-input-audit.json) PASS：CID范围1–500,000的源SDF 2,754,119,497 B、45个Parquet part及其全部444,822行，原件/分片 SHA、Parquet schema/EOF、连续ordinal/字节区间、首中尾原始SDF记录SHA均吻合；444,792 `source_graph_parsed`、30 `needs_review`，未见CID重复行。首个CID桥服务 `pubchem-2d3d-cid-pilot.service` 已启动，只处理该2D源与20份对应3D文件，产物在`/nas/nas1/shared/wzc-pubchem-2d3d-cid-bridge-20261024/pilot-first-range/`，独立重算/逐边审计脚本已编译，正式回执仍待服务结束。另启动4个互斥 `pubchem-2d-source-independent-audit@0..3.service`，对全部359份2D来源重算原件SHA、每个Parquet SHA/schema/全部记录locator及固定原始SDF记录SHA，逐源原子回执写入`audit-2d-source-v1/`。这些后台服务活动不是验收；只有逐源及并集复核PASS后才可启动全量CID桥。

**可恢复全量编排（06:54 UTC）。** 已冻结[单源生产程序](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem2d3d_full_bridge_source.py)、[单源独立重算](/nas/nas1/shared/wzc-chem-bridge-20261024/audit_pubchem2d3d_full_bridge_source.py)和[8分片运行器](/nas/nas1/shared/wzc-chem-bridge-20261024/run_pubchem2d3d_full_shard.py)。每个2D来源独占一份原子回执及独立审计，失败停在该分片并保留部分文件供诊断；NAS1剩余不足250GB即停止。`pubchem-2d3d-cid-pilot-audit.service` 已排队，依赖 pilot 正式完成。`pubchem-2d3d-cid-full-gate.timer` 每2分钟检查359来源总审计和pilot独立审计，两者均PASS后才发起 `pubchem-2d3d-cid-full@0..7.service`；`pubchem-2d3d-cid-full-finalize.timer` 等359份逐源独立审计后核对来源集合、2D/3D分母、两侧未匹配、键冲突类别和产物SHA。06:54时逐源输入审计312/359份均PASS，但总审计与pilot均未完成，8个正式分片均未启动。
