# W1 未入队来源的非蛋白记录发现审计

状态：方案冻结，待有界探针与登记。时间：2026-10-24 UTC。

## 问题与边界

W1 冻结清单共有 5,101 个下载目标、19 个来源组；当前非蛋白队列只登记其中 11 组。本审计只读检查其余 8 组：`S06_interpro`、`S06_pfam`、`S07_go`、`S08_proteingym`、`S31_plinder`、`S34_biogrid`、`S35_intact`、`S36_reactome`。来源冻结依据为 `/nas/nas8/users/xux/code/data-wrangle/W1-FROZEN-MANIFEST-20261019.csv`、`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/_meta/jobs.tsv` 与 `status.tsv`；路径以 `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl` 的逐文件绝对路径为准。已有路径/下载回执摘要不能代替新增范围的独立 G0 内容校验或 G1 全量原生解析。

先从冻结清单列出各组版本、路径数、当前存在/可读与历史回执，不扫描其他大目录；再对每种格式至多读取文件头、压缩流前 10 个非空记录或 ZIP 中央目录前 20 个成员。只打印字段名与少量脱敏结构示例，不把 Codex 用作逐记录清洗。记录实体判据：具有稳定原生键的通路、GO 术语、反应、复合体、实验相互作用或其他非蛋白主体，可独立于蛋白身份解析保留来源记录；单纯蛋白序列/家族/变体评测则保留在蛋白或 holdout 池。混合数据按记录类型和字段拆分范围，不能把整个蛋白来源算作非蛋白已完成。`ProteinGym` 和 `PLINDER` 的 holdout 禁止进入训练候选。

对于确实独立的非蛋白原始视图，先登记独立来源行和逐文件路径清单；G0 要求字节数、下载哈希或新增独立哈希与压缩 EOF；G1 先冻结记录边界、原生键、参与方类型、源定位和 accepted/review/failed 守恒，再做小样本与独立回源审计。原生标识只产生候选关系，不根据标签同名合并实体。队列行明确写 `g1_pending`，不能把有界探针写成全量通过。

## 预设决策

GO 术语本体和 Reactome 通路/反应如有独立主键则入非蛋白图来源；GOA 蛋白注释、InterPro/Pfam 家族/位点另计蛋白侧。BioGRID/IntAct 仅当原生记录确为可溯源的实验相互作用且参与方类型不是强制纯蛋白时登记混合相互作用视图，并保留蛋白参与方待解析。不能从字段名推断真实覆盖率；探针后写数量与依据。S08/S31 一律维持 holdout。

## 验收

八组逐项记录绝对根路径、版本、文件数与纳入/暂缓理由；新入队来源有冻结逐文件清单、G0/G1 待办和不与旧来源重复的说明。队列总行数与文档清单行数重新对账，`git diff --check` 通过。

## 有界探针结果与登记决定

原始W1逐文件正本为[5,101条总清单](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl)。以下路径均以 `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/` 为绝对根；新增四组的[10条过滤后精确路径](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/included-absolute-paths.jsonl)和[大小/原下载SHA回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/summary.json)已冻结，10/10当前可读、大小与下载回执匹配。下载回执不是本轮独立全内容G0。

| W1组、版本 | 文件/现存 | 有界证据与决定 |
|---|---:|---|
| `S06_interpro/interpro110.0` | 7/7 | `entry.list`表头`ENTRY_AC/ENTRY_TYPE/ENTRY_NAME`，`protein2ipr.dat.gz`为蛋白→域注释；域/位点分类随蛋白池整理，本轮暂缓，不把7个文件计入非蛋白完成。 |
| `S06_pfam/pfam38.2` | 8/8 | `Pfam-A.clans.tsv.gz`前3行为PF家族/Clan描述，`Pfam-A.regions.tsv.gz`为蛋白区域；与InterPro同属蛋白域侧，暂缓。 |
| `S07_go/go-2026-08-05` + `S07_go/goa-gcrp-20261011` | 6/6 | 只新增3个本体文件：`go-basic.obo`、`go.obo`、`go.owl`；OBO `[Term]`有稳定`GO:`键、`namespace`、定义与`is_a`，是可独立解析的术语图。另3个GOA `gaf/gpa/gpi.gz`是蛋白注释，留蛋白侧；三种本体表示不能当三套术语。 |
| `S08_proteingym/v1.3` | 26/25 | 原始README明确评测holdout，且`clinical_msa_files.zip`未落成；禁止训练入队，本轮不补。 |
| `S31_plinder/2026-09` | 2,891/2,891 | 原始README明确评测holdout；含结构/测量字段也不能导入训练候选，本轮不补。 |
| `S34_biogrid/5.0.262` | 1/1 | 单个MITAB ZIP含一份文本；原生表头有两参与方、检测方法、publication、interaction ID。新增**相互作用观察事件**来源，蛋白身份仍待蛋白侧；不把参与方当已解析非蛋白实体。 |
| `S35_intact/2026-01-09` | 3/3 | `intact.zip`与`intact-micluster.zip`各含正/负相互作用文本，另有一份负集文本；42列MITAB含参与方类型、publication、interaction ID、Negative。新增观察事件来源；聚类/原始、负集重叠须在G1识别，不能简单相加。 |
| `S36_reactome/97` | 3/3 | `reactome.graphdb.tgz`、`biopax.zip`、`all_species.3.1.sbml.tgz`为同版本通路/反应不同表示；BioPAX首个OWL有`bp:`命名空间和Reactome 97基URI，SBML包有`R-...sbml`成员。新增通路/反应来源；三表示同键对齐后才去重。 |

四组新增队列行为`GO ontology`、`Reactome pathways`、`BioGRID MITAB`、`IntAct MITAB`，目前71行。所有新增行均为`G0独立内容待验/G1原生待验`，不声称已有全量关系图。后续G0对10个文件逐个重新读取并计算SHA-256，与冻结下载回执比较；ZIP做成员CRC和中央目录检查，TGZ读到gzip EOF并枚举成员，OBO/OWL/plain text以完整字节哈希为主。每文件独立结果落盘、失败保留，绝不修改原始文件。G1 pilot：GO读取各OBO前20个`[Term]`块，核查`id/name/namespace/is_a`及跨视图键；Reactome取BioPAX首个OWL前20个BioPAX对象、SBML首10个成员，以稳定Reactome ID和包内成员路径定位。试跑通过只证明解析协议可实施，正式全量须另做独立复核。

G0程序[独立哈希与压缩完整性审计](../../../experiments/20261024-w1-new-views-g0.py)以`systemd --user`的`w1-new-views-g0-20261024.service`托管，2026-10-24 06:47:26 UTC启动、PID 2718985；逐文件回执保存在`/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/g0-independent/`，若中断重启会跳过已有PASS回执。运行中只读10个原件，压缩包遍历成员校验CRC/解压EOF。服务最终结束后必须合计10/10 PASS，再更新队列G0；不以已通过的前几个文件代表全体。

06:49 UTC服务退出码0，[G0终审回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/g0-independent/finalizer.json)按10条冻结manifest逐项核对独立SHA、大小和压缩成员回执，10/10 PASS、差集0：GO 3、BioGRID 1、IntAct 3、Reactome 3。BioGRID ZIP 1成员、IntAct两个ZIP各2成员、Reactome BioPAX ZIP 15成员、SBML TGZ 23,605成员、GraphDB TGZ 111成员均读至压缩EOF/CRC，0失败。只意味着本次内容完整，不意味原生关系已解析。

### GO本体全量G1冻结协议

以`go.obo`与`go-basic.obo`分别作为来源内两个表示，按`[Term]`、`[Typedef]`和其他块边界流式解析；每条保留绝对文件路径、起止原始行号、块类型、原样多值字段、GO原生ID、`namespace`、`is_obsolete`、`alt_id`、`is_a`与`relationship`。未知字段原样存放，不能丢失；缺ID、重复ID、字段语法异常单列review，不静默覆盖。`go.owl`已有G0但需单独RDF/OWL parser，不能只因OBO成功就宣称OWL G1完成。主`go.obo`的术语与边可按GO ID形成候选本体图，`go-basic.obo`仅做同版本投影视图比较，不加成第二套知识。独立审计重开原件，另写计数与键集合核对，记录每类块数、缺ID、重复ID、obsolete、GO ID在两视图的交集/差集；有差异需解释，不强行等同。先对双OBO全量执行；GOA三个蛋白注释仍暂停。

[双OBO全量原生解析与来源优先复核](../../../experiments/20261024-w1-go-obo-g1.py)已经完成，证据[summary.json](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-obo-g1/summary.json)：`go.obo` 1个Header、48,340个Term、11个Typedef；`go-basic.obo` 1个Header、48,340个Term、5个Typedef。两视图所有块均`accepted`、无重复原生键；独立重开源文件计数/原生ID多重集均PASS，缺/多键为0。48,340个Term ID两视图集合相同，含10,248个obsolete、3,646个alt_id；但完整`go.obo`有16,178条`relationship`字段，basic仅14,040条，二者不是关系同量镜像。原样字段已保存，边的语义类型与目标闭包仍待独立审计，因此只验收OBO原生块/键，不宣称GO图G2完成。OWL G1仍待做。

[有界G1试跑程序](../../../experiments/20261024-w1-go-reactome-pilot.py)与[原始输出](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/g1-pilot.json)：两个OBO各前20术语核心`id/name/namespace`均20/20完整、各19条`is_a`、前20 GO ID顺序相同；Reactome BioPAX首个OWL前20有1个BiochemicalReaction与1个Dna等对象，SBML前10个成员都含model。需修正正式G1设计：BioPAX样本`rdf:ID=BiochemicalReaction1`之类只是文件局部顺序标识，不能作为跨文件稳定Reactome键；必须从`UnificationXref`或可证实的Reactome accession提取。SBML member名`R-CEL-70171.sbml`和内部`model_id=pathway_11001391`也不同，不可盲目同键合并。BioGRID/IntAct原包以蛋白互动为主，本轮只保留可独立定位的互动事件原件，**不启动全量G1**；参与方类型与蛋白身份解析待蛋白侧，不能计作全体非蛋白关系已验。
