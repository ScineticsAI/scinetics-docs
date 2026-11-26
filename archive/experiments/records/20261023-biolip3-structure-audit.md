# BioLiP3 原始结构归档可读性与固定试样

截至 2026-10-23 08:32 UTC，Pro5000-3 的固定 pilot 已 COMPLETE。64 个 receptor 与64个 ligand `.tar.bz2` 包均可读取，归档错误0；包内成员名可枚举，抽取的994个PDB成员坐标行均可解析。该试样只验证读取路径、归档结构和少量坐标字段，不覆盖全量结构，也不验收BioLiP注释到结构成员的完整关联。

## 问题与冻结范围

已有关联产物覆盖 BioLiP3 的989,058条原注释以及受体/配体参与方，但当前证据没有逐条核验压缩归档中的结构成员与坐标。此pilot只回答：Pro存储域上原始包是否可读，包内结构成员是否能被规则枚举，固定抽样坐标字段是否符合PDB格式。它不重建注释关系，不修改原始数据，不调用LLM/VLM，也不做全量结构解析。

原始根目录是 `pro5000-nas:/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files/`。Pro5000-3探测确认目录可读。现场只读目录统计为3,882个文件、19,180,001,676 B：1,976个 `.tar.bz2` 包（988 receptor、988 ligand，合计19,069,283,691 B）、1,902个 `.part.meta.json`、2个`.gz`（110,475,172 B）及2个`.txt`（3,330 B）。目录条目数大于旧说明中的1,980个原始下载文件，因为它还包含1,902个传输元数据sidecar；不能将sidecar视为结构源。

固定抽样规则为分别对全部988个receptor包和988个ligand包，按 `SHA256("20261023-biolip3-pilot-v1" + NUL + filename)` 排序后各取前64个。pilot读取1,220,465,745 B压缩包（其中receptor 1,045,316,768 B、ligand 175,148,977 B），占1,976个压缩包登记字节约6.4%。源文件名单、大小与mtime、样本包成员名和解析统计都保存在pilot JSON中；脚本SHA256为 `1dc4829f22b540e18435ddde4f641225c1c490b328faa8738d7912a0d85e1875`。

## 执行与验收

托管任务 `biolip3-structure-pilot-v1` 在Pro5000-3以1 CPU、8 GiB内存运行，无GPU；最长40分钟，实际122.9秒。程序逐包枚举tar成员，对每包最多解析8个PDB成员的坐标行。128/128归档成功打开，错误0；归档成员80,104个（79,976个常规成员与128个目录项），发现79,976个PDB候选成员名。实际解析994个PDB成员：492个receptor样本有1,128,298条ATOM，502个ligand样本有27,042条HETATM；坏XYZ坐标0、空坐标样本0。这个结果说明读取及格式工具可用，不应外推为全量成员或坐标质量结论。

pilot结果文件为 [`biolip3-structure-pilot.json`](/nas/nas8/users/wzc/docs/experiments/20261023-biolip3-structure-audit/biolip3-structure-pilot.json)，SHA256 `025d20751cd7a0737e462be98d9ea1b83f18306144a9c459caf900e3ae7e6b62`；Pro任务回执在 `/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/biolip3-structure-pilot-v1/status.json`。GPU未用，符合归档解析的工作负载；本次没有进行GPU试验。

## 全量 archive/member manifest 运行与验收边界

全量处理前先冻结全部1,976个压缩包的逐包manifest与哈希；再枚举所有成员，建立唯一成员键和压缩包血缘，统计重复成员、无法解包及PDB成员分母。pilot显示一个归档中会含数百个PDB成员，因此不能把1,976个压缩文件当成1,976条结构记录。之后用Gemmi等结构解析器生成逐成员坐标/链/残基事实；按BioLiP原注释中的PDB、链、受体/配体字段精确连接，并报告匹配、歧义、缺失、冲突各自分母。任何链名大小写规范化、序列映射或配体CCD归并都需单独保留原字段和证据，不能只靠文件名推断全局身份。

验收分成三层：包与成员清单EOF/哈希闭合；逐PDB成员的坐标解析及review账本闭合；注释到结构成员的多参与方关系按源键独立核验。此pilot只通过第一层的抽样可读性与第二层的抽样格式检查；剩余全量工作尚未启动。

### 全量步骤计划与当前进度

固定pilot表明完整 `.tar.bz2` 顺序读取与成员枚举可行；单CPU旧试样读取1.22 GB用时122.9秒，约9.9 MB/s。新增8线程基准读取64包/类（128包，1,244,943,625 B）在33.305秒完成，约37.4 MB/s；128/128 SHA与EOF通过，tar错误0，成员75,148、PDB候选75,020。基准后启动全量扫描。

1. 在Pro存储域冻结1,976个archive逐包manifest（相对路径、bytes、mtime、SHA256），逐包读到EOF并校验bzip2/tar完整性；为每个成员生成包名、原始member path、类型、大小、tar header checksum/读取状态和稳定member key。统计成员总数、PDB候选数、路径重复、损坏包及无法读取成员，并对所有输入包与输出分片做覆盖闭合。
2. 将BioLiP配体筛选视图中的候选对与实际tar成员做精确join。当前Pro池有495,015条筛选后的protein–small-molecule候选对（112,483 PDB、271,068 receptor文件、423,541 ligand instances）；需要报告受体和配体各自的member命中、缺失、重复、键格式冲突，不能把行数当作唯一结构数。
3. 再单独覆盖原始989,058条BioLiP注释；不能用筛选后的495,015条候选对替代原始注释分母。H100 NAS7既有注释与Pro NAS5已有一个同内容副本：两侧实测均为78,570,940 B，SHA256均为`c92229bbc8c55c3bd84a9813c3e278ba62f4cfa44e6315cc98d9bf63ed64b6ec`。本轮没有复制数据，后续任务直接绑定Pro副本路径和哈希。
4. 对可精确关联的成员流式解析坐标，建立原始注释行→PDB ID/receptor chain/ligand CCD+chain+serial→tar member→坐标记录关系，分别统计坐标为空、链/配体缺失、同键多成员、键冲突和解析异常。链序列与BioLiP记录声明序列只作保留证据的对照；序列相同不能替代PDB/chain/member显式来源键。
5. 独立finalizer重扫全量输入清单和产物，检查EOF、源文件SHA、成员唯一性和输出分母；另抽核原始tar成员及坐标记录。验收仍分开报告包/成员解析和注释关系桥，不把二者合成一个“全量完成”。

**固定member join试样（v2，2026-10-23）：** Pro5000-3托管任务 `biolip3-member-join-pilot-v2` 以CPU1/GPU0运行，64条candidate annotation line固定样本实际耗时149.7秒。64/64原始注释关键字段与配对候选记录一致；122个归档包中受体/配体member均找到（128/128），每个坐标member均非空且XYZ解析异常0。受体链和配体chain+CCD在PDB坐标中各58/64直接相符；另6条均是多字符原始链名与PDB单字符链表示差异（如`AE→E`、`A1→1`），均保留待复核。BioLiP列20的ligand serial仅2/64与导出PDB resSeq数值相同（例如source serial=1、PDB resSeq=4000），因此单独报告，不用来判定归档member是否命中。v1试跑把serial直接当坐标resSeq强校验，证明该规则不成立；v1回执保留作失败尝试，不纳入验收。v2结果在[`member-join-pilot-v2.json`](../../../experiments/20261023-biolip3-structure-audit/member-join-pilot-v2.json)，manifest在同目录；序列身份、链重编码和全部原始注释关系尚未全量验收。

**全量 member manifest 与原注释精确键 join（2026-10-23）：** `biolip3-member-full-v1` 已在 Pro5000-4 / `pro5000-nas` 完成，executor 正常退出。全量读取1,976个tar至EOF并枚举1,225,093个成员，其中PDB候选1,223,117；原始目录1,980个文件、19,179,762,193 B。所有归档均为complete，归档错误0。原始 `BioLiP.txt.gz` 的SHA256为 `c92229bbc8c55c3bd84a9813c3e278ba62f4cfa44e6315cc98d9bf63ed64b6ec`；989,058条注释全部读取且无畸形行，受体和配体键各自均唯一匹配989,058/989,058成员，pair状态全部 `both_unique`。全量工作器摘要在 `/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1/summary.json`，SHA256 `5c359326ee46ccb07757189e523557f2b621beacbb5283b89486dbc87fc695e1`；join输出SHA256 `a61b0f97efaa6928336283febc0cd50a4fff726f9c6fc0c74cd44e9b130fb1ee`。这仅闭合包/成员清单和原注释→成员名精确键覆盖，不代表坐标/链科学关系已验收。

**独立审计（2026-10-23）：通过。** `biolip3-member-independent-audit-localdb-v3` 在Pro5000-4 CPU8完成，独立核对1,976个源归档路径及stat（差异0），重新读取1,225,093行成员manifest并校验其SHA `b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce`，逐条重算989,058条原注释与工作器join（source/output EOF一致，989,058条全部both_unique，差异0），并对32个原始tar做完整SHA256抽核（32/32一致）。审计耗时22.969秒，executor COMPLETE/exit 0；完整回执SHA256 `53582b404208f1bfceef601d44f4e349398af0e3c64431ab9788c94ff3741594`，见[`independent-audit-v3.json`](../../../experiments/20261023-biolip3-full-archive-audit/receipts/independent-audit-v3.json)。

**被保留的审计尝试：** v1在NAS上的SQLite随机索引读遇到低吞吐RPC等待，USER_STOP时未完成join；v2改用本地`/tmp` SQLite，完成join但最后写回因脚本变量覆盖而FAILED。两者均不计验收通过。v3全程使用本地临时SQLite后在22.969秒内通过同一完整范围。三个task/probe/plan及状态JSON保存在同一实验目录，可追溯优化前后执行证据。

脚本最终报告会分别给出1,976包分母、成员/PDB候选成员分母和989,058注释分母，以及精确member hit的unique/missing/multiple分类。它不解析全量坐标内容、不判定链重编码或生物身份，也不升级binding/实体same-as关系。**下一步**：进入全量PDB成员坐标、链与配体记录的规则解析和review分类；保留6个pilot观察到的多字符→单字符链重编码案例。完成坐标层之前，不升级为链/生物实体身份或结构质量验收。

H100与Pro注释文件内容哈希已证明一致；本任务直接绑定Pro原文件，不搬运。pilot及full任务回执、原始输出和哈希各留在其实际存储域。


## 坐标/链原生解析 pilot 与全量 G1（2026-10-23）

固定32包pilot覆盖19,827个PDB/ENT候选成员，坐标列、ATOM/HETATM记录、model、chain与residue语法解析全部通过，archive读取错误0，tar member集合与G0 manifest差异0。独立finalizer完整重读32个tar、重新计算sha256及19,827条坐标事实，包哈希与坐标字段差异均为0。相同固定cohort的8进程基准15.746秒、1,259 member/s、20.249 MiB/s，相较单进程69.561秒提升4.42倍；所有成员事实完全相同。协议、代码、样本结果和独立审计回执见[BioLiP3坐标G1计划与收据](../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)。

**全量坐标/链事实解析与独立审计（2026-10-23 10:40 UTC）：通过。** `biolip3-coordinate-g1-full-v1` 在Pro5000-4以8个CPU worker完成全部1,976个tar、1,223,117个PDB/ENT候选成员；墙钟671.509秒，1,821.445成员/秒。所有归档完整、SHA一致、tar成员集合与G0 manifest一致；坐标语法通过1,223,117/1,223,117，异常与空坐标状态均为0。独立finalizer重新核验全量G0候选键到G1输出覆盖、16个分片哈希，并从32个原始归档重解析122个成员；缺失、额外、键差异、哈希差异和事实差异全为0。任务与固定边界见[坐标G1计划、代码和回执](../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)。验收只到原生PDB/ENT坐标、model、chain、residue字段可解析；BioLiP chain注释语义、链重编码、序列身份和科学结构质量仍需独立关系核验。
