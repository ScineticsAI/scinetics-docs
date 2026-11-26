# peS2o 与 PubMed/PMC 的显式来源键候选桥

**执行前方案，2026-10-24。** peS2o v3的45,200,821条G1已全量独立审计，S2AG标题摘要34,137,540条、S2ORC全文11,063,281条，原生`document_id`是peS2o/Semantic Scholar命名空间，不能把纯数字ID直接当PMID。S2AG的`metadata_json.external_ids`显式包含来源类型和值，样例含DOI、MAG；S2ORC样例没有`external_ids`，不能对全文猜DOI或用标题/文本相似度推断。PubMed只用已独立XML审计的文章自身PMID/DOI/PMCID，排除引用列表和`DeleteCitation`；PMC只用已独立G1审计的严格PMCID。

先对每种原生`source`分层pilot读取G1，统计`external_ids`来源名、键形态和一个peS2o记录多键/一键多文章的分母。仅将明确定义的DOI、PMID、PMCID来源类型按严格格式规范化；MAG、CorpusId、ArXiv等保持peS2o原生身份，不跨命名空间。若S2ORC存在同一`document_id`在S2AG中的直接对应，也必须另建“同源文档ID候选”并审计版本和一对多歧义，然后才能通过该链继承外部ID候选；单凭相同标题不建立关系。所有边保存peS2o原始ZST相对/绝对路径、记录序号、原始ID值、外部源类型、目标PubMed/PMC原始定位；一对多完整保留，不做论文实体合并。

门槛：输入 G1/显式边独立回执PASS；pilot与原始ZST分层样本回源一致；全量按S2AG/S2ORC分别闭合行数、提取键数、有效/拒绝/无键；独立程序重新从G1及目标文章自身边表复算候选全集，差集0，输出SHA冻结。若全量目标索引需要额外磁盘，先量测NAS1空余与源/目标大小，限制16 CPU/96 GiB内存，防止挤占其它任务。任何字段语义或同一S2 ID的冲突未解释前仅保留隔离，不扩大。PMC语义宽范围生产保持暂停；本任务全程规则处理，不使用LLM或Codex逐条清洗。

## 分层pilot与路由决策

从S2AG四个train分片、S2ORC三个train分片及一个valid分片有界读取G1共134,540条，并从每个对应原始ZST读取首条：8/8条原始JSON的SHA、`source`与`document_id`均与G1一致。[pilot回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/pilot.json)。S2AG 89,511条中86,074条有`external_ids`，来源类型累计DOI 77,449、MAG 59,608、ArXiv 2,261、PubMedCentral 614、ACL 5；S2ORC 45,029条样本的`external_ids`均空。`PubMedCentral`值样例是无前缀十进制数字，只有在该显式source类型下才可规范成`PMC`+数字；MAG/ArXiv/ACL不参与PubMed/PMC桥。

进一步只读扫描全45,200,821条G1的`source,document_id`列，S2AG 34,137,540个ID、S2ORC 11,063,281个ID各自唯一，**两集合交集0**。因此本版本不能从S2AG文档ID继承S2ORC全文的外部键，S2ORC应保留独立未连接范围；同一命名空间的数字ID不能凭标题猜配。该全量ID集合计算是第一层规则审计，仍需后续独立复核输出/原件样本。NAS1当时可用约3.08 TiB，高于2.5 TiB保护线。

## 全量键提取和独立复核

16个互斥进程处理196/196个G1分片、45,200,821/45,200,821行，50.53秒完成规则投影；另一套独立程序再读所有G1 `metadata_json` 并逐行逐字段对照输出键，196/196文件及全部键0差异，48.64秒完成。[生产汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/extract-summary.json)、[全量独立键审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-key-audit.json)。S2AG 34,137,540行中29,301,065行至少有一个本协议支持的外部键；4,836,475行无合格DOI/PMCID。S2ORC 11,063,281行在**全量**`metadata_json`中均没有`external_ids`，不得继承S2AG键。另用独立Python全量读取两侧45,200,821个`document_id`，各自无重复、交集0，[ID交集回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-source-id-overlap.json)。

S2AG原生 `external_ids` 中DOI出现29,298,667次，其中29,298,069个通过严格格式，**598个非法DOI**按来源ZST绝对路径、行序、字段序和原值保存在[60文件拒绝账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/invalid-doi-ledger-summary.json)，逐文件拒绝数与独立键回执60/60相符。`PubMedCentral`显式键118,511个，严格规范为`PMC`+数字；没有被当作PMID。MAG 25,289,921、ArXiv 529,378、ACL 1,674共25,820,973个其它命名空间字段保留在来源而不跨接PubMed/PMC。这些是外部ID字段次数，不是独立论文数。

## 目标来源精确候选与歧义

只有在PubMed全原始XML独立审计PASS和PMC CommonPile G1/PMCID独立审计PASS后，才对上述键执行精确候选连接。[双目标生产汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/join-summary.json)、[独立目标优先重算和全量多重集差集](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-join-audit.json)均通过：

| 候选目标 | 边数与键型 | 不同S2AG原始记录 | 一对多及冲突处理 |
|---|---:|---:|---|
| PubMed文章自身ID | 10,716,779条：DOI 10,605,350、PMCID 111,429 | 10,406,685 | 167,054组同一S2AG记录/键对应多个PubMed原始文章locator，原样保存于[歧义账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/ambiguity-ledger-summary.json)，不折叠baseline/update。 |
| PMC CommonPile严格PMCID | 39,031条 | 39,031 | 该目标下同键多定位组0；只表示PMCID候选，不代替全文版本同一性。 |

两条边文件分别引用S2AG原始ZST的绝对路径/记录序号、`v3-fos-license`、外部键原值/字段序和目标PubMed XML或PMC JSONL的绝对路径/记录序号；两桥独立多重集复算均**0缺边、0额外边**，所有涉及的源/目标文件当前存在。示例：S2AG `document_id=25228287` 的显式 DOI `10.1002/anie.201406843` 候选到PubMed `baseline/pubmed26n0809.xml` 第11,038条；`document_id=219487761` 的原生 `PubMedCentral:9054138` 候选到PMC `data/00011_pubmedcentral.jsonl` 第16,565条。候选保留来源版本，不宣布同一篇论文。

更重要的冲突：有100,379个S2AG记录的DOI和PMCID都各自命中PubMed，其中100,329个至少有一个**同一原始PubMed locator**，另**50个双键命中互不相交的PubMed locator**。这50项完整写入[双键不一致账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/dual-key-discordant.jsonl)，保留两侧候选但**禁止自动合并**；例如S2AG `document_id=39295042` 的PMCID与DOI分别指向PubMed baseline `pubmed26n0884.xml` 第14,882条及`pubmed26n0860.xml` 第2,465条。该差异可能涉及来源版本或原始元数据错误，当前不能推断原因。源DOI与PMCID键均未拿参考文献或`DeleteCitation`作文章身份。

本桥对S2ORC仍是**无可用原生外部键、无跨库关系**；不能把10,716,779+39,031条边相加成独立论文数。PMC宽范围语义支路保持暂停，任务没有模型调用。

2026-10-24 06:43 UTC [全套回执终检](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/finalizer.json) PASS，固定九项上游/独立/拒绝/歧义回执的SHA和最终分母；后续若任一输入或候选文件变化，必须重新审计而非沿用本结论。
