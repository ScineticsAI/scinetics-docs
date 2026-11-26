# GO本体显式关系与Reactome非蛋白事件的原生图审计

状态：2026-10-24方案冻结，执行中。原件均为W1 10文件独立G0 10/10 PASS后的只读视图；执行脚本只处理原件/既有G1输出，不用Codex逐记录清洗。

## GO三表示

输入为`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/`下`go.obo`、`go-basic.obo`、`go.owl`。两个OBO已分别G1回源审计，均含48,340 Term。主图仅以`go.obo`为事实源，basic视图和OWL是同一发布版本的交叉表示，不将重复边加成独立证据。对每个Term以`GO:`原生ID作术语键；`is_a`取首个目标ID，`relationship`按第一个空格拆为关系类型和目标ID，保留完整原文字段、源路径、起止行与第几个字段。`alt_id`和`replaced_by/consider`分开存放，不自动合并术语。每个显式关系候选只在端点格式和类型满足规则时接受，否则review；目标不存在本版本时单列dangling，不补造实体。过时术语仍保留原生记录，但不得把obsolete误判为当前有效训练知识。

OWL用标准库`ElementTree.iterparse`按顶层`owl:Class`流式读取：仅`oboInOwl:id=GO:*`或`rdf:about`明确GO URI的类进入术语视图；直接`rdfs:subClassOf rdf:resource=GO_URI`才是显式`is_a`；带`owl:Restriction`的子类边需读取`owl:onProperty`和`owl:someValuesFrom`，只保留可一一映射到GO术语的显式关系。复杂交、并、否定及无明确目标的表达式单列review，不从OWL推断新事实。三表示之间核对术语ID集合、同类显式边交/差；OWL中可能有额外注释/逻辑公理，不强行要求总边数一致。先100个Class pilot，确认内存、URI规则及差异类型，再全量；独立审计用与投影分开的源优先扫描程序重算Term/边多重集、源定位和拒绝数，门槛是无未解释缺/多边。

## Reactome v97

三原包路径在`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/`：BioPAX15物种OWL的`biopax.zip`、SBML 23,605成员的`all_species.3.1.sbml.tgz`、`reactome.graphdb.tgz`。本轮只找有原生Reactome稳定accession的反应/通路事件，以及类型明确为`SmallMolecule`、`Dna`或`Rna`的参与方；`Protein`、`Complex`、泛`PhysicalEntity`暂缓。BioPAX局部`rdf:ID=BiochemicalReaction1`只作包内locator，不是跨成员实体键；必须经`UnificationXref`明确`db=Reactome`且有稳定id，或经可核原生xref才能形成跨视图键。SBML文件名`R-...`与model内部数字ID不自动合并，GraphDB包暂只G0，不读取内部数据库作为科学关系。

先选BioPAX首个物种OWL中前100个反应、核酸/小分子对象，以XML事件流采样其Xref、参与者ID、左右/模板角色及证据；另取SBML前20个成员核对反应和物种字段。试跑要给出有/无稳定accession、可识别非蛋白参与方和蛋白/复杂体排除的分母。只有accession与参与方语义门槛满足且独立回源核对通过才扩量；如局部键不能回连则停在包内事件视图，不生成全局实体合并。

## GO执行回执

[双OBO原生块审计](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-obo-g1/summary.json)已通过。以主`go.obo`投影73,634条显式边：`is_a`57,456、八种`relationship`合计16,178；basic视图71,496边，两者差2,138均是basic删减的显式关系。独立程序直接重读两份OBO，按术语起始行、源GO ID、字段序号、类型、目标及原文重建边多重集，主/基本视图缺边和多边均0；所有边端点都在各自术语键集合，无review/dangling。[OBO G2回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-explicit-edges-v1/summary.json)。这只是本体显式边，不推断祖先闭包。

OWL前100类pilot有100个GO类、91条直接`is_a`和30条显式restriction边，未出现无映射关系；全量`go.owl`原生解析得到51,986个GO类、57,456条直接`is_a`和16,178条restriction。OWL多于OBO的3,646类恰与OBO 3,646个`alt_id`集合一致，不能把别名类计作新术语。独立SAX程序重新回读OWL原件：类和边与正式XML投影多重集完全相同；将八种OWL关系URI显式映射到OBO关系名后，73,634条OWL边与主OBO同一来源三元组完全一致，缺/多0、未知关系0。[OWL独立回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-owl-g1/independent-audit.json)。GO三表示G1与显式G2在这些定义下验收通过；GOA蛋白注释仍不在本轮。

## Reactome受限pilot

[单物种BioPAX原始试跑](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/reactome-pilot.json)完整扫描`Mus_musculus.owl`的包内局部索引、只保留前100事件/前100非蛋白实体。该成员共有18,547个事件对象；样本100事件中85有Reactome xref，25含明确小分子/核酸参与方，25/25事件有`R-`稳定Reactome ID且其非蛋白参与方也均可由Reactome xref稳定定位，局部参与方ID未解析0。余75事件不得因属于Reactome就算非蛋白候选。首例`BiochemicalReaction1`只能作为成员内定位，其显式Reactome xref是`R-MMU-9733795`，左侧`Dna1`、右侧`Protein1`；该事件仅保留DNA侧参与事实，不宣称蛋白身份完成。需对这25个样本候选独立回源复核，再决定是否扩大到15物种；GraphDB仍只G0。

[独立重读回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/reactome-pilot-independent-audit.json)已对首100事件的原生局部键、类型、稳定Reactome键、非蛋白参与方及其稳定键作源优先多重集复核，0缺/多，25/25严格候选复现。因此仅对BioPAX15个物种成员扩量；其他两个原包维持G0/有界样本，不将BioPAX成功转写为整个Reactome三包G1完成。

### BioPAX15成员正式G1/G2规则（扩量前冻结）

每个OWL成员单独流式解析顶层对象，暂存局部`UnificationXref`映射及类型明确的`SmallMolecule/Dna/Rna/DnaRegion/RnaRegion`，另记录事件类型`BiochemicalReaction/Transport/ComplexAssembly/TemplateReaction/Degradation/Conversion/Control/Catalysis/Pathway`的原生左/右/template/pathwayComponent局部引用。只有事件存在`db=Reactome`且`id`满足`R-`前缀，参与方类型在五个非蛋白类型中且其自身也有显式`db=Reactome, id=R-*`，才生成带物种member、原包绝对路径、局部事件与参与方键、role、两端Reactome键的候选边。没有稳定键、局部引用不闭合、多重Reactome ID不一致、无法确定类型及蛋白/复合体分支各自计数；不拓展复杂体，不假定R-ALL与物种键为同一实体，不跨member去重。所有事件原件仍保留定位，即使没有合格非蛋白边。正式每member独立回执，失败成员不合并进完成分母；另一个程序重读BioPAX源并以事件/参与边多重集、计数和路径核对，15/15审计通过后才可声称BioPAX本范围完成。
