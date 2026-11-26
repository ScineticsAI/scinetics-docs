# W1 新发现非蛋白原始来源的路径与完整性审计

状态：执行中。`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1` 是 2026-10-20 落地的 W1 外部原始数据，不在当前 53 行 G0/G1 队列内；它表明当前 40 行非蛋白范围并非全部现存原始数据。本轮先只读核对冻结来源、逐文件绝对路径、大小、已有校验状态及缺口，再把可用的非蛋白来源纳入关联，不把别人的加工或持有测试集当作训练源。

## 协议

- 冻结依据为 `/nas/nas8/users/xux/code/data-wrangle/W1-FROZEN-MANIFEST-20261019.csv`、同目录说明和落点 `_meta/jobs.tsv`、`_meta/status.tsv`；记录这些输入的 SHA-256 与逐文件最新状态。`jobs.tsv` 是下载执行清单，实际路径按 `dest` 解析，而不猜测 URL basename。
- 对清单内每个对象检查当前文件存在、大小、普通账号可读性和最新下载校验回执；列出清单外文件、未完成与冲突。现有 `OK` 回执是下载方提供的内容校验，先复核输入与状态对应，不把当前 stat 等同重新计算全内容 SHA。
- 先纳入 ChEBI、COCONUT、SPICE、MassBank、GNPS、AqSolDB、MoleculeNet、ChEMBL、PubChem BioAssay、ORD、Rhea 的非蛋白数据路径。InterPro/Pfam/GO/GOA/ProteinGym/PLINDER 及蛋白交互为本轮暂缓；W1 原始 README 指明 ProteinGym、PLINDER 为评测 holdout，绝不进入训练候选。
- G0 路径及内容回执通过后才为每种格式设计 G1 解析与来源内关系；结构键只作候选，保留原生标识、语境、证据和冲突。主任务顺序与验收门槛见[非蛋白总方案](20261024-nonprotein-coverage.md)。

## 初步观察（2026-10-24 05:02 UTC）

W1 目录当前约 124 GiB；执行清单有 5,101 个文件，下载状态表有 5,160 条尝试记录。最新状态需以逐 `dest` 归并后的只读审计为准；不能将历史失败尝试计为当前失败，也不能将一个 `OK` 当作全部来源 G1 通过。审计产物写入 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/`，后续填入逐来源结论和缺口。

首次逐路径审计发现：非蛋白 S12/S14/S22/S24/S25/S27/S28/S29/S30/S37 共 2,155 个文件的现存大小与下载方最新成功回执一致；S20 SPICE 的唯一 37.48 GB HDF5 未落成，历史失败是第一个分段短读。S08 ProteinGym 另有一个 holdout ZIP 未落成，属本轮暂缓。S29、S31 的清单大小字段是 `approx`，不能与实际字节做精确相等判断；初版审计误按 exact 比较，已修正并保留上述差异。最新路径与回执摘要：`/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/summary.json`；非蛋白清单共 2,156 个文件，其中 2,155 个现存且可供独立全内容复核。

2026-10-24 05:04 UTC：`w1-nonprotein-content-audit-a1.service` 已完成独立全内容复核，2,155/2,155 个现存文件的 SHA-256/MD5 与下载回执一致，ZIP 中央目录均可打开；唯一缺口仍是 SPICE，完整报告见 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/summary.json`。每文件独立回执支持断点续跑；哈希通过只验收 G0，不代表原生记录或科学关系通过。SPICE 原件缺失保持阻塞，不能用半截分段替代。

### SPICE 原件恢复方案（执行前冻结，05:27 UTC）

冻结W1清单仅接受Zenodo记录10975225的 `SPICE-2.0.1.hdf5`，期望37,479,271,148字节、MD5 `bfba2224b6540e1390a579569b475510`。原owner目录仅有多个短读分段，不拼接、不覆盖；新下载落到本任务NAS1独立目录，使用可恢复的单文件HTTP续传及有限重试，只有完整大小与全内容MD5一致才登记为原件副本。网络HEAD返回准确内容长度，1,024字节Range请求返回206与准确Content-Range，故可以启动恢复；完成后另用HDF5原生EOF/样本组扫描，再设计G1。下载过程、HTTP错误和重试保留systemd日志，未验收前不更新原始W1落点的G0结论。

### SPICE G1 与关系投影方案（G0闭合前冻结，06:41 UTC）

只有完整字节数、MD5与HDF5 EOF均验收后才开放G1读取。已托管的schema preflight会记录根组、有限深度子组、属性、shape与dtype；它只是设计输入，不能作为完整G1。根据实际schema确定原生分子/构象记录边界，按根组或稳定键前缀做互斥分片；每分片遍历全部所属对象，记录源HDF5绝对路径、内部group/dataset路径、原生键、原子序数/构象/能量/力等字段的shape、dtype、缺失和不相容情况。大数组分块读取，不将37.48 GB整文件装入内存。输出以`accepted + review + failed = observed`守恒，保留每一异常的内部定位；只有明确的原生键和同组包含关系可形成分子→构象/计算观测候选，不因名称相似与ChEBI/PubChem自动合并。

独立审计在全部分片回执齐备后重开已验收的原件，重算顶层键集合、各字段shape/dtype与计数、分片边界差集和正式输出SHA，并抽取固定哈希样本比对源数值与来源定位。若schema不适合稳定互斥分片，先修改方案并做试跑/二次审计，不直接扩量。G1完成以后才设计跨源结构候选桥；此前W1 S20保持`source_download_incomplete`。

05:30 UTC 单连接试跑与独立10 MiB Range测速均约94 KiB/s，照此37.48 GB需数日，不能满足本轮高优先级恢复。单连接服务已停止，已落的本任务前缀保留。改为32个互不重叠的固定字节区间并行续传：每次响应必须是206且`Content-Range`起止及总长与冻结值一致；每段可从其当前长度恢复，组装时同时计算全件MD5。遇内容长度/Range不符或最终MD5失败保留异常并拒绝登记G0。32连接上限只用于当前已验证可并发Range的缺件，不改变其他原件。

05:38 UTC 32段服务持续运行并可断点接续，当前仅是部分字节，尚未通过全件MD5。已在本任务NAS1隔离环境安装`h5py 3.16.0`，托管`w1-spice-schema-preflight.service`：只在全件MD5 G0 PASS后用HDF5打开并输出有界根/子层schema样本，不能把该样本冒充全量G1。正式构象、能量/梯度的原生解析方案待实际schema证据后冻结。

## G1/G2 首批规则投影方案（执行前冻结）

### Rhea EB-eye XML 原生引用补全（执行前冻结，05:47 UTC）

`rhea-ebeye.xml.gz` 已通过逐文件 G0 哈希；它与反应 SMILES TSV 是同版 Rhea 的不同视图。按 XML `<entry>` 边界流式解析，不用文本正则推断记录。每条保留来源绝对路径、原件 SHA、记录顺序、`acc` 与 `id`、每个 `<ref>` 的 `dbname`/`dbkey` 与位置，另保留 `<field>` 中原生 `chebiIdEquation` 字符串。仅把显式 ChEBI 引用连接到本轮 ChEBI SDF 原生 ID 索引，关系类型为 `rhea_entry_explicit_chebi_reference_candidate`；没有命中保留未匹配，重复引用保留出现位置，不推断底物/产物角色或化学实体同一性。先跑100条试验，再全量生产；独立程序重读整份 XML，逐条比较完整引用数组、分母、来源 SHA 和输出哈希。RDF/OWL 视图及其身份关系另行设计，不能因为此 XML 通过就计为三文件 G1 完成。

05:47 UTC：100条试跑及全量74,444条 XML `entry` 均经独立原件复读 PASS，与 XML 声明的 `entry_count=74444` 闭合。全量有540,852个显式跨库引用，其中350,476个 ChEBI 引用出现位置；按本轮 ChEBI 完整SDF原生ID直接匹配350,408个，68个出现位置未命中（10个独立 ChEBI ID），保留为版本/视图差异待复核，不推断已经失效。证据为 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-xml-v1/full/independent-audit.json` 与逐条原生记录；生产/审计脚本分别为 `20261024-w1-rhea-xml.py`、`20261024-w1-rhea-xml-audit.py`。RDF与OWL尚未G1。

### Rhea RDF 与同包 ChEBI OWL 的视图校验（执行前冻结，05:49 UTC）

两份均为 XML/RDF，`rhea.rdf.gz` 表示 Rhea 的反应、方向、侧、参与记录与 ontology 属性；`chebi.owl.gz` 是 ChEBI 词表视图，不是新的一批独立反应或分子。对两份原件按根的一级元素边界流式读取到 EOF，保留元素顺序、主语 URI、一级子元素中显式 `rdf:resource` 指向及其原生谓词、完整一级元素规范序列化哈希；空主语、重复主语、非一级资源引用、嵌套复杂内容分别计数，不把未展开的嵌套语义当完整三元组。独立程序重读原始压缩流，逐元素复算主语、边、哈希与总数。先1000元素试跑，PASS后跑全量；后续反应侧/参与方关系必须另做语义边审计，不能仅凭这个G1结构视图算完成。OWL同包 ChEBI ID只可和SDF ID形成来源候选，不自动并实体。

05:50 UTC 两份全量独立复读PASS。Rhea RDF有326,097个一级元素、1,383,168条直接 `rdf:resource` 引用、220,499个不同主语；105,598个一级元素的主语此前已出现，属同一主语分散的XML描述片段，不能按行数当不同实体。随包 ChEBI OWL有335,364个一级元素/同数不同主语、1,093,359条直接引用。两源 `complex_children=0`，按本轮顶层直接资源解析已覆盖全部一级子元素的非嵌套指向；文字字面字段保留在原件且纳入元素SHA，尚未逐字段语义解析。回执为 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-rdf-views-v1/{rhea.rdf.gz,chebi.owl.gz}/full/independent-audit.json`。

### Rhea RDF 显式反应参与链（执行前冻结，05:51 UTC）

只有在RDF G1独立回源PASS后，才取原生直接谓词 `Reaction --rh:side--> Side --rh:contains--> Participant --rh:compound--> Compound --rh:chebi--> ChEBI URI`，逐级保留每段RDF一级元素序号、同元素边序号、原始主语/目标URI及整段原件SHA。`contains1` 是另一谓词，不能和 `contains` 重复计边；`rdfs:subClassOf` 同理不冒充 `rh:chebi`。若中间节点缺失或多目标，保留未闭合/多重候选账本，不能推断角色或唯一化学身份。先有限反应试跑并与 EB-eye XML 的同 ID 显式ChEBI引用做交集/差异账本，再全量；独立程序从原件RDF或已全量回源审计的G1逐条重建整条链与分母。`_L/_R`只是源URI字面侧标识，未检验反应方向前不可改写为统一底物/产物。

05:52 UTC：前1,000条side边试跑及全量链均独立重建PASS；正式37,222条显式side边产生90,303条路径，其中82,655条到达原生ChEBI URI、7,648条只到Compound而该节点没有`rh:chebi`谓词。82,655条候选中82,638条ChEBI ID存在于本轮SDF，17条未命中；所有82,655条候选的反应/ChEBI二元关系也在同ID EB-eye XML显式引用中出现，去重后80,069个reaction–ChEBI候选对。每条路径保留四段直接谓词的一级元素序号和子元素位置，独立程序复读已全量回源审计的RDF G1、XML G1与ChEBI SDF G1，重新展开全链并逐条比较；回执 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-participants-v1/full/independent-audit.json`。这仅证明RDF源内显式参与链与SDF原生ID候选，不把侧字面或同键解释为反应方向、分子结构等价。

优先处理原生身份明确、较小且和D1候选关系直接相关的Rhea 142反应SMILES与AqSolDB官方CSV；两文件已经G0复核。Rhea的每行应有原生Rhea ID和反应SMILES，按`>>`分出左/右参与侧，再按`.`保留原文组分字符串、角色侧与顺序；只有结构解析成功才另挂计算结构键，通配原子与反应方向不强行规范化。AqSolDB保留官方`ID`、SMILES/InChI/InChIKey、溶解度原值/单位语境及原文件行号；重复ID、空结构、数值不可解析与结构键冲突单列。两者只输出来源记录→表示/观测候选边，不因为SMILES或InChIKey相同就把实体合并。

原始行数＝接受＋待复核＋失败；输出每条都带绝对原件路径、文件哈希、行号与规则版本。试跑先检原始字段分布与少量样本，正式产物完成后用独立程序回读原件和输出核对分母、字段值及哈希。其余W1来源按格式和许可各自设计，未经过G1/关系审计前保持未验收。

### Attempt 02：Rhea 与 AqSolDB 原生字段（2026-10-24 05:07 UTC）

两原件全量结构扫描：Rhea TSV 36,552行，均为两列、恰一个`>>`、原生ID无重复；AqSolDB CSV 9,982行，所需ID/SMILES/InChIKey/溶解度字段均非空且数值可解析、ID无重复。规则程序 `20261024-w1-rhea-aqsol.py` 输出 Rhea 36,552条反应候选记录（左右参与片段保留原样及顺序）、AqSolDB 9,982条观测候选记录（保留官方全字段）；隔离0。独立程序 `20261024-w1-native-audit.py` 重新回读两个原件并逐行核对输出、参与方分解、G0回执哈希、输出哈希及分母，两源均 PASS。回执与数据在 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/native-v1/`。这仅证明原生字段和来源内候选表示完整，不证明 Rhea SMILES 的化学有效性、AqSolDB 测量单位语义或跨来源实体同一性；这些仍须后续门槛。

### ChEBI G1 方案（执行前冻结）

四份 SDF.gz 均为同一 ChEBI 2026-10 发布的不同视图，不重复当成四套独立分子。按原始 `$$$$` 记录边界流式读取，保留文件、记录序号、未压缩字节偏移和原文 SHA；投影 ChEBI ID、名称、STAR、SMILES、InChI、InChIKey，字段缺失、重复ID与同一ID跨视图冲突各自单列。先每文件100记录 pilot 检查标签格式与分母，再四文件正式解析；独立审计应重读原始压缩流、逐行哈希/定位和输出分母。G1 不自动认定这些结构表示与其他来源的全局实体相同。

MoleculeNet 的 15 个原始 CSV/CSV.gz 属不同任务、标签与版本，不能把 `smiles` 字段相同的行当成重复观测。G1 按文件保留完整表头、原始行字段、任务名、行号和源哈希，独立核对 CSV EOF、列宽、记录数与输出回读。仅在源列明确为 `smiles` 时投影结构字符串候选；缺失结构列、空值、重复ID和任务标签缺失分别计数，不能臆测其测量语义。小文件先做各100行 pilot，通过后正式处理，输出按任务分片以便后续关联与许可审查。

MoleculeNet首轮pilot发现 `qm8.csv` 四个字段名各重复两次，`DictReader` 会覆盖前列，故旧尝试已弃用，正式协议改为“表头数组＋同位原值数组”，绝不按重复列名折叠。HIV/MUV/PCBA文件中的空物理行在首轮试跑被错误算作字段宽度异常；修复后单列`blank_rows`，不把空行计入科学记录分母。保留失败pilot证据，重跑新pilot再启动正式任务。

### MoleculeNet SMILES 结构有效性与跨任务候选（执行前冻结，06:02 UTC）

15份任务表G1均已独立回源，下一步对每条来源记录的原生`smiles_literal`用固定 RDKit 2026.09.1 解析，保留原始SMILES、源行号/原件SHA、RDKit版本与解析失败原因；解析成功才增加canonical isomeric SMILES和计算InChIKey。缺SMILES列/空值、含不支持表示、RDKit sanitize失败只标review，不丢原任务记录、不修改原生标签，也不把计算键当科学真值。每任务前100条试跑；正式15个互斥任务文件可并行。独立程序从已全量回源审计的G1逐条重算RDKit结果、输出哈希、分母和EOF；通过后才用完整计算InChIKey作**跨任务同结构表示候选**，所有不同任务标签和来源行仍分开，结构键相同不代表实验条件相同。先确认任务表有无SMILES列，不能对其他字段猜测化学意义。

06:03 UTC 15任务各100条试跑独立PASS，正式15个互斥任务已托管。检查发现BACE原始表没有名为`smiles`的列，其第一列明确名为`mol`，首行值是可解析的SMILES；现v1规则如约将其1,513行记为`no_smiles_column`，这个状态只是规则未覆盖，不是数据缺结构。为避免改写进行中的v1正式审计，另冻结BACE专用`mol`→SMILES补充视图：只对原始header第一列恰为`mol`、G1同位字段数组第0项的1,513行投影；与v1输出并存而不双计来源行。专用视图同样跑100条pilot与全量独立重读G1/原始header，结构计算失败留review；后续跨任务键候选对BACE只取该专用视图，v1的`no_smiles_column`仅保留发现过程。

06:04 UTC BACE专用首100条及全量1,513条已独立重读原件header、G1同位数组与RDKit结果PASS，1,513/1,513条可生成计算键，0解析失败。证据 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-bace-mol-v1/full/independent-audit.json`。v1的BACE `no_smiles_column`不应被解释为数据质量失败；后续统计替换为此补充视图，仍只是一种结构表示候选。

### MoleculeNet 跨任务结构表示候选（执行前冻结，06:05 UTC）

待15任务的RDKit逐行独立审计及BACE专用视图PASS后，只取每条任务记录中`status=candidate`且完整计算InChIKey的条目。BACE只使用专用`mol`视图，v1 `no_smiles_column`视图不进入边表，以防同一来源行双计。输出“来源任务记录→计算结构键”一条边，保留任务、原始文件、序号、原行SHA与计算规则版本；另统计至少被两个**不同任务**引用的完整结构键，但不展开O(n²)任务记录对。原始任务标签、split与测量条件仍随原任务行保存，不因结构键相同而合并观测。独立程序逐任务复读已验收结构输出并重建全部边、键组、各任务分母与BACE替换范围；未到门槛不写正式边。

06:11 UTC：15个任务的全量结构投影独立审计均PASS。源表763,520行；BACE的1,513行已只取`mol`补充视图，余任务按原生`smiles`，最终763,466条来源行有可计算完整InChIKey候选，50条RDKit解析失败、4条InChIKey生成失败留review。跨任务桥再次独立重建并PASS：626,069个不同计算键，其中120,792个键被至少两个不同任务引用，涉及254,499条原任务行，原标签均未合并。[桥审计回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-task-key-bridge-v1/independent-audit.json)。

PubChem BioAssay W1 源含2,015个ZIP，每ZIP嵌多份 `<AID>.csv.gz`；AID表的前几行可能是 `RESULT_TYPE`/`RESULT_DESCR`/`RESULT_UNIT` 等字段定义，不是 assay 观测。校验先逐ZIP核成员CRC、内层gzip EOF和CSV列宽，按首列显式区分元数据行与观测行；观测保留 AID、SID、CID、原生结果标签和源定位，暂不把 Active/Inactive 或各终点混成统一实验结论。先取前两ZIP pilot 量测吞吐与异常，再按互斥ZIP分片并发全量，出每ZIP原件/成员/记录分母与独立抽核；超大来源只存索引与回执，不复制全部数值表。

前两ZIP的全成员pilot已于05:18 UTC闭合：1,716个嵌套CSV.gz，64,469,233条观测行、元数据行另计；ZIP CRC、内层gzip EOF、UTF-8解码和列宽均无错误或待复核成员。首ZIP有776个成员/24,268,810观测，次ZIP940个成员/40,200,423观测。回执位于 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-twozip-v1/`。据此按互斥ZIP启动全2,015文件生产读取；最终须独立核成员分母与回执，再抽核观测源定位，当前不能以两ZIP推断全源健康。

MassBank/GNPS 的四份 MSP 谱库按空行界定原生谱记录，保留来源文件与字节范围、原始记录SHA、名称/DB ID/结构字段和声明峰数；峰行逐条统计与解析，声明峰数不符、缺主键/峰信息单列 review，不跨不同谱库把同名或同一InChIKey记录合并。先每文件固定前100谱 pilot，核对记录边界与异常类型，再对原件完整扫描、独立复核。MassBank JSON 是另一同源表示，先核同源ID覆盖，不把JSON与MSP相加为新谱数。

四文件各100谱pilot结构门槛通过后，第一正式尝试在独立审计前发现字节范围把记录间空行包含到 `byte_end`，而记录SHA只覆盖谱正文；这会让来源定位与哈希不一致。已停止仍运行的GNPS大文件任务，原 `msp-full-v1` 留作失败尝试，不计G1验收；规则修订为范围止于空行之前后，使用新 `msp-full-v2` 重跑并逐记录回源审计。

05:23 UTC 对修订后MassBank NIST前100谱作来源字节范围、原文SHA、字段和峰数的独立回查通过；四份原件的v2正式服务已启动，三份较小原件已有正式回执，GNPS全库仍在扫描。`w1-msp-independent-audit-v2.service` 等四份正式回执齐全后自动执行全记录来源区间、SHA、字段、峰数、分母与未计原文字节核对。只有该审计PASS才将v2计入G1验收；v1仍为失败尝试。

05:30 UTC v2四原件独立审计已全部PASS：MassBank NIST 139,006谱、RIKEN 139,006谱；GNPS ALL 2,090,500谱（2,090,422候选、78待复核），GNPS LIBRARY 16,100谱（16,024候选、76待复核）。154条待复核的主因是声明峰数与可解析峰行数不一致，仍保留原文跨度及异常，不纳入合格结构身份。独立程序逐谱核原件字节范围/哈希、字段、峰数、输出分母和未计源字节；回执 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/msp-full-v2/independent-audit.json`。这是四份MSP的原生谱记录G1通过；MassBank JSON同源对照、结构合法性与跨谱库身份尚未验收。

### MassBank JSON 与 MSP 同源证据（执行前冻结，05:31 UTC）

### GNPS 谱记录到 ChEBI 的原生结构键候选（执行前冻结，06:10 UTC）

两份 GNPS MSP 与 ChEBI `chebi.sdf.gz` 的 G1 已各自独立回源通过。只使用 GNPS 中 `status=candidate` 且原生 `inchikey` 恰有一个合法完整值的谱记录，和 ChEBI 中 `status=candidate` 且 `INCHIKEY` 恰有一个合法完整值的记录做**完整 InChIKey 字符串相等**连接。每个谱记录保留 ALL/LIBRARY 来源、序号、原文区间与 SHA；每个 ChEBI 候选保留原生 ID、序号与原文 SHA。多个 ChEBI ID 或多个谱匹配同键时逐条保留候选，不折叠为同一实验，也不把谱峰或名字相同解释为实体相同。缺失、`N/A`、格式错误或多个不同键列为 review。先前1000条 pilot，再全量输出；另一个独立程序重读两个已审计 G1，核输入哈希、边集合与所有分母。此关联只是来源声明结构键的一致性线索，不代表谱图与 ChEBI 实体已被证实等同。

06:09 UTC：每份 GNPS 前1,000谱的 pilot 已由另一程序独立重读 G1 并逐边核对通过；ChEBI 199,794记录中188,342条有合格原生完整键，试跑两份 GNPS 各520条有合格键、各330条命中 ChEBI，合计674条候选边。首轮 pilot 分母曾把停止前预读的第1,001行计入，已修复并重跑，验收回执中的分母为每源1,000行。正式全量关联与独立审计已托管 `w1-gnps-chebi-key-v1.service`；未取得全量审计PASS前不计为完成。

06:11 UTC：全量独立审计PASS。GNPS ALL 2,090,500谱中1,736,759条有合格原生完整键，471,528条谱匹配至少一个ChEBI键；LIBRARY 16,100谱中12,224条有合格键，6,163条匹配。因一键可对应多个ChEBI ID，逐条保留的候选边共503,849条。缺/坏键分别353,741和3,876条，仍保留原生谱记录；此处未验证谱图本身或跨两个GNPS视图的同源性。[完整边表与审计回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/gnps-chebi-key-v1/full/independent-audit.json)。

### GNPS ALL 与 LIBRARY 原文谱记录同源候选（执行前冻结，06:13 UTC）

两份MSP均已逐记录回源独立PASS。观察到前16,100个同序号对有15,751对原文SHA完全相同，但其余349对中至少存在名称/内容变化；同序号不是同一谱的充分条件。正式规则只按`raw_record_sha256`完全相等产生“原文记录同字节候选”，保留两份原件路径、序号、字节区间和源SHA。先把ALL谱原文SHA建立索引，统计重复哈希及每条LIBRARY谱的命中数；为防大量同文重复导致边数爆炸，输出按哈希分组的双侧序号列表，不展开笛卡尔积。独立程序复读两个已验收G1并逐组核对集合/分母，任何同名但哈希不同的记录仍分开。哈希等同只说明解析出的谱正文原文字节相同，不能单独证明发行版本、元数据或实体身份相同。

06:13 UTC：全量独立审计PASS。LIBRARY的16,100条中15,809条在ALL中有完全相同的原文谱正文（该范围无重复哈希导致的多对多歧义），291条没有逐字节同文候选；ALL 2,090,500条均被遍历。比“同序号逐个比较”的15,751条多出58条，说明有记录移动，不能拿序号直接等同。291条仍独立保留，之后可再研究具体差异。[分组索引与独立回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/gnps-original-overlap-v1/independent-audit.json)。

### GNPS 原生结构键与原生 SMILES 的一致性检查（执行前冻结，06:18 UTC）

GNPS→ChEBI 的503,849条边仅根据谱库声明的原生完整InChIKey相等，还没有独立核它是否符合同条记录的SMILES。用固定RDKit 2026.09.1对每条同时具有单值SMILES和完整原生键的GNPS谱尝试解析、生成计算完整InChIKey，与声明键严格比较；缺失/多值、解析失败、键生成失败和完整键不等分别保留来源定位与类别，不自动改写原键或撤销已审计的“来源声明候选”边。先前1,000条试跑并人工核结果类别，再对ALL/LIBRARY互斥原件完整遍历，按源分片并行；独立程序重新读G1、校验输出分母、来源行号和异常清单。该检查只能说明SMILES和InChIKey表示是否一致，不能单独证明真实谱峰结构或ChEBI实体身份。若差异显著，后续对外实体合并门槛另设，不用已产候选边直接升级。

06:20 UTC：两份GNPS各前1,000条试跑与逐行独立重算PASS，均为515条SMILES→计算键与原生键一致、480条缺单值可解析的SMILES、5条完整键不一致。这是按来源顺序选的先导样本，不推断全库比例。正式ALL采用16个RDKit工作进程、LIBRARY采用4个工作进程；两份产物各自完成后自动运行独立全量复算，当前未出最终回执。[脚本](/nas/nas8/users/wzc/docs/experiments/20261024-w1-gnps-key-consistency.py)、[审计器](/nas/nas8/users/wzc/docs/experiments/20261024-w1-gnps-key-consistency-audit.py)。

06:23 UTC：LIBRARY 16,100条全量独立复算PASS：11,114条键完全一致、3,824条缺单值SMILES、43条缺合格完整键、6条RDKit解析失败、1,113条声明键与SMILES计算键不同。差异中1,094条连接层（InChIKey前14字符）相同，主要可能是立体信息/质子化层差异；19条连接层不同，优先人工复核。ALL 2,090,500条已产首轮统计，独立重算尚在运行，不提前计PASS。结构键一致仍不等于谱图身份正确。

06:28 UTC 审计效率调整方案：ALL首轮16进程产物1分余完成，但独立审计单核重复RDKit预计耗时远长于生产；原审计已读约45%压缩G1且尚无正式回执。保留已冻结产物与原审计日志，停止单核审计后另写**独立并行审计器**：主进程完整重读已审计G1、校输入/输出SHA和序号分母，16个互斥批次工作进程重新做RDKit键分类，主进程按源序号核每条异常与“正常记录不可出现在异常表”，最终与生产状态多重集相等才写PASS。先对现有1,000条pilot复算，再跑ALL全量；并行化不放松原校验条件，也不复用生产代码的分类函数。

06:29 UTC：并行独立审计器在既有1,000条pilot全行复算PASS；单核ALL审计服务已停止，保留其无回执尝试和原生产产物不变。16进程正式全量审计已托管 `w1-gnps-key-consistency-all-parallel-audit.service`；完成前仍不将ALL一致性判为PASS。[独立并行审计器](/nas/nas8/users/wzc/docs/experiments/20261024-w1-gnps-key-consistency-parallel-audit.py)。

06:30 UTC：ALL 2,090,500谱的独立并行全量复算PASS：1,626,799条声明InChIKey与同记录SMILES计算键完全相同；448,970条缺单值可解析SMILES、727条缺合格完整键、491条RDKit解析失败、13,513条不同。不同中13,261条连接层相同、252条连接层不同。LIBRARY的独立复核亦PASS。已验收的GNPS→ChEBI 503,849条原生键候选边再按谱来源与序号附加同记录结构证据，逐边独立复核PASS：435,530条计算键完全一致，6,047条仅键层差异但连接层相同，130条连接层不同，61,609条无单值SMILES，533条RDKit解析失败。后两类是不可验证或解析失败，不等于确认结构错误；连接层不同优先复核。两视图可能同源，边数不代表独立谱数。[ALL一致性回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/gnps-key-consistency-v1/full/gnps-all/independent-audit.json)、[证据增强边表与审计](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/gnps-chebi-key-evidence-v1/independent-audit.json)。

### GNPS→ChEBI 候选边附加同记录结构证据（执行前冻结，06:23 UTC）

待ALL与LIBRARY结构键一致性全量独立审计均PASS，再按谱来源+序号把两份全量异常清单回连到已验收的503,849条GNPS→ChEBI原生键候选边。未在异常清单者标记`same_record_smiles_key_match`；差异者分别标记`no_smiles`、`no_full_key`、`parse_failed`、`key_layer_diff_same_connectivity`、`key_layer_diff_connectivity`。只增加每条候选的证据等级，不改写来源声明的原生键、ChEBI原生ID或源行，不能把计算结构同一自动升级为谱峰确认。独立程序复读三份已验收边/异常产物，按源序号逐边重建分类、分母、来源路径与输出SHA；任何未验收输入都不得进入增强视图。此分类将帮助后续只把高置信候选用于D1筛选，对不一致项保留可回源复核。

JSON是单个534 MB顶层数组，不能把它与NIST/RIKEN MSP的139,006条各自相加成三套独立谱。先全量解析JSON对象，保留对象顺序、原生accession/identifier/结构标识和需要的原文定位；统计唯一accession、重复/缺失、与两种MSP原生`DB#`/Name映射的精确覆盖、多命中与冲突。MSP字段中若不是同一原生accession格式，就只报无法直接关联，不能按顺序或同名强配。先对前100对象及前100谱核字段，再正式生成来源记录间的候选`same_accession_view`边；独立程序复读JSON和MSP G1、全量检查边与未匹配账本。整个关系仅用于同一来源的两种表示对账，仍须隔离字段值冲突。

BioAssay正式解析同时由`w1-bioassay-g1-full.service`按24个互斥ZIP worker运行；`w1-bioassay-independent-audit.service` 等2,015份回执齐全后按12 worker重新解开全部ZIP→gzip→CSV，逐成员核原始表头、字段宽度、元数据/观测行数与正式回执。05:23 UTC 已有706份完整回执，合计704,341个内层成员，无待复核成员；这些仍只是生产回执，独立全量审计未完成，不能标G1完成。独立回查程序曾在一份小ZIP（`0669001_0670000.zip`，1,000成员/4,667观测）通过试验。

### PubChem BioAssay 原生观测关联（执行前冻结，05:29 UTC）

必须等待2,015份ZIP的G1独立重读PASS，才启动G2正式生产。每个非`RESULT_*`行作为独立观测，以`ZIP路径+成员路径+CSV逻辑行序号`作来源身份；成员文件名投影原生AID，原列保留`PUBCHEM_RESULT_TAG`、SID、CID与activity outcome原值；其他数值列保留在可回指的原CSV，不统一终点。只把显式、全数字SID/CID投影成候选参与者；缺失或非数字保留观测并单列，不丢行。`AID+RESULT_TAG`是否唯一必须通过统计验证，不能先把它当全局主键。每ZIP独立压缩产物与回执，原始观测行数＝候选关联观测＋待复核观测，输出行数与G1同ZIP计数相等；跨ZIP同AID/成员异常另账本。试跑挑一个小ZIP及前两大ZIP量测格式和吞吐，正式产物经独立程序回读至少全部ID字段及来源定位，最终才可称来源观测→多个分子标识的候选关联完成。

05:32 UTC `0669001_0670000.zip` 的1,000个成员/4,667条观测试跑及独立原文逐行回放PASS；全部观测的AID、RESULT_TAG、SID、CID字段均合格。小ZIP仅验证逻辑，没有满足原计划的前两大ZIP吞吐试跑，正式服务将把大ZIP作为全量范围的一部分并监控读速/异常。`w1-bioassay-observation-g2.service` 已托管：仅在G1 2,015 ZIP独立审计PASS后启动16 worker全量候选投影，然后12 worker逐行独立回源审计；未到门槛前不产正式边。此阶段只投影activity outcome原值，其他数值列仍在原CSV中，没有进行终点统一。

05:40 UTC 在正式G2启动前额外扫描当前全部G1成员表头，发现45个成员重复命名`PUBCHEM_CID`列；这不是G1列宽/ZIP完整性错误，却会被普通字典表头解析静默覆盖。45个成员共548,119条观测，两处同名列有2,118条值不同。因此G2代码已改为**第一个标准CID列原值＋后续同名列按位置逐一保留**，这些成员的观测全部标`review`，不得把后列当作官方CID自动接受；独立审计同步按列位置核验。修订后的小ZIP试跑须重做，含重复列的正式ZIP扩展试跑及独立审计通过后才允许G2大范围生产。原G1内容审计仍可独立完成，它只证明原生列/行完整，未宣称CID语义唯一。

05:41 UTC 全2,015 ZIP的G1正式原生读取闭合，1,981,698个内层CSV.gz成员、274,394,103条观测、5,542,875条元数据行；全部ZIP生产回执为COMPLETE，没有成员级格式/解压错误。`w1-bioassay-independent-audit.service` 已在等待条件满足后启动全部ZIP再次回原件检查；独立审计PASS前不能把上述生产数作为最终G1验收。重复CID表头属G2标识解释问题，在下一层复核，不改变原始行计数。

05:44 UTC 含重复CID列的`1259001_1260000.zip`完整扩展试跑产6,348,325观测，其中5,497条来自2个重复表头成员，全部按位置保留并标review；其中325条两列值不同。独立程序回源逐行核对6,348,325/6,348,325条、表头位置、AID/SID/CID/outcome及回执SHA，PASS。全45重复表头成员预扫描合计548,119观测/2,118条两列值不同，最终正式账本将重算这些分母。规则版本已升为`w1-bioassay-explicit-observation-v2`，另对新版本的小ZIP 4,667条重跑独立PASS；旧v1试跑仅留诊断。v2正式G2等待服务已恢复，只在全G1独立审计PASS后启动，当前尚未生产正式边。

06:02:40 UTC G1全2,015 ZIP的独立再次解包、内gzip/CSV逐行复读PASS：1,981,698成员、274,394,103观测与正式生产分母一致；回执 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1/independent-audit.json`。G2 v2随后按冻结门槛自动启动16 worker对全量观测生成带来源位置的AID/SID/CID候选；正式关联与其独立审计仍未结束，重复CID表头548,119观测必须保持review直至最终账本重算。

### AqSolDB↔ChEBI 原生结构键候选桥（执行前冻结）

两侧已通过独立G1审计，可在不调用模型和不做化学标准化的情况下，仅用原件显式 `InChIKey`/`INCHIKEY` 的完整字符串精确连接。以完整 `chebi.sdf.gz` 作为ChEBI主视图，避免四个包含关系视图造成四倍假命中；保留每条AqSolDB观测原生ID/行号、ChEBI ID/行号/原件跨度、双方原始键与源SHA。计数分母为AqSolDB 9,982行＝有键命中＋有键未命中＋空/无效键；ChEBI重复键、多命中均单列，不自动合并实体，也不把同键解释为同一实验条件。先统计键分布与100行试跑，正式全量输出后独立程序从两份G1产物重建索引，并回读原件抽核与源SHA；没有独立审计PASS前只称候选。

05:25 UTC 候选桥全量完成且独立审计PASS：ChEBI主视图199,794条，其中188,342条带有效原文InChIKey，11,452条无键；AqSolDB 9,982条观测中3,959条有完整字符串精确命中、6,023条无命中。共4,089条候选边，114条观测多命中，全部保留在候选边/未命中账本；两份G1输入、两份产物SHA及先前独立G1审计回执均由独立程序检查，并逐条重建候选边。正式与审计回执见 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/aqsol-chebi-exact-v1/`。这证明来源键的候选连接，不证明分子同一性、AqSolDB实验测量语义或结构有效性。原计划中的原件抽核已由上游全量G1独立原件回读覆盖；本层没有重复扫原件。

可查询样例：AqSolDB 原生观测 `A-17`（原件第11条）的键 `BGNGWHSBYQYVRX-UHFFFAOYSA-N` 与 ChEBI 原生 `CHEBI:91114`（完整SDF第50,487条）相同，产物关系为 `exact_inchikey_candidate`。边中同时有两端绝对原件路径、来源序号、ChEBI未压缩原件跨度，可继续回溯观测值和结构原文。

### Attempt 03：ChEBI 四视图全量 G1（2026-10-24 05:11 UTC）

四份SDF.gz各100记录pilot通过后，四个互斥服务正式解析：`chebi.sdf.gz`与`chebi_lite.sdf.gz`各199,794条，两个3-star视图各52,963条。独立程序重新从四份压缩原件读到EOF，逐条比对未压缩偏移、原始记录SHA、全部投影字段和输出哈希，四视图均PASS；来源内ID无重复，按ChEBI ID合并视图索引后共有199,794个原生ID，共享的ID/名称/STAR无冲突。证据见 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/chebi-full-v1/independent-audit.json`。`lite`视图不能凭缺少的SMILES/InChI字段补造结构；化学有效性和跨来源分子身份仍未验收。

### Attempt 04：MoleculeNet 任务表全量 G1（2026-10-24 05:14 UTC）

修正重复表头与空行协议后，15/15个CSV/CSV.gz正式解析763,520条科学记录。独立程序对全部15文件复读原文CSV和G1输出，逐行比较位置、同位字段数组、SMILES列位置、源/产物哈希与分母，15/15 PASS；`qm8.csv`的四个重复字段名保留为不同列。HIV、MUV、PCBA分别有41,128、93,088、437,930个空物理行，独立列账，不算记录或格式失败。回执 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-full-v1/independent-audit.json`。任务标签、测量单位、分子结构和跨源身份尚未验收。

### SPICE 恢复原件 G0 验收（2026-10-24 07:24 UTC）

独立恢复目录 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/` 已取得完整 `SPICE-2.0.1.hdf5`，实测37,479,271,148字节。恢复回执记录32个HTTP Range及全文件MD5 `bfba2224b6540e1390a579569b475510`；本轮另独立执行 `md5sum` 重算同值，与[Zenodo 2.0.1发布页](https://zenodo.org/records/10975225)列出的原件MD5一致。因此此独立副本的发布原件G0通过，原owner目录的下载落点仍为0/1，不能把它写成owner目录已修复。`schema-preflight.json` 能打开HDF5并看到113,986个顶层组，检查只覆盖根和有界子组schema；完整读取所有字段、原生记录分母和独立G1复核尚未进行。旧段落中的“SPICE缺失/G0阻塞”是恢复前状态，保留为过程记录，不代表当前结论。

### AqSolDB 发布原件独立重取（2026-10-24）

从[Harvard Dataverse V1](https://doi.org/10.7910/DVN/OVHAW8)对应的官方datafile 3407241原始格式接口 `https://dataverse.harvard.edu/api/access/datafile/3407241?format=original` 重新下载CSV到独立审计目录。新取文件与W1 `S25_aqsoldb/official/curated-solubility-dataset.csv` 均为3,750,208 B、MD5 `02f732e52de921b8adaf4ef03cf747bf`、SHA-256 `7c47e021d03a5720f53cfddb7aef90c8911ea276a36306c839798733d8630332`；`cmp`逐字节一致。[比对回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/aqsoldb-dataverse-original-3407241-receipt.json)通过。因此AqSolDB的登记文件发布身份G0闭合，先前9,982行G1审计仍有效；这个比对不验证溶解度观测语义或跨来源化学身份。

### SPICE 2.0.1 全量 G1 与独立审计（2026-10-24）

冻结MD5通过后，对独立恢复的37,479,271,148 B原件逐个读取HDF5顶层组和全部现存字段值，记录原生键、组路径、subset、字段shape/dtype/属性/数值SHA、构象数和异常。100组pilot先通过，随后全量输出113,986组、2,008,126构象，按固定字段规则为113,864接受＋122 review＋0读取失败。独立程序重新打开同一原件，复核全部113,986组键及字段集合、shape/dtype/属性、输出SHA，并重算3,255个固定哈希抽样字段的数值SHA，0差异；[正式回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/full.receipt.json)、[独立审计](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/independent-audit.json)均保留。此结论为**全量原生读取覆盖和产物一致性通过**，不是全部组字段合格。

122组[review账本](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/review-summary.json)：93组DES370K Supplement/3,631构象及28组Ion Pairs/1,428构象缺四个MBIS字段；`54X VAL` Amino Acid Ligand组有49个原子，但构象和观测数组长度为0。合计5,059构象处于缺MBIS组，零构象组不加构象数。上游[历史issue #48](https://github.com/openmm/spice-dataset/issues/48)曾记录部分构象缺`mbis_charges`，但不能据此断言2.0.1这些组应自动接受。原件字段不补造、不丢行，review先保持，科学质量及跨源身份另验。
