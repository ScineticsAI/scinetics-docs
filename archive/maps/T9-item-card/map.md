---
id: T9
title: benchmark 驱动的 L3 条目库与 L4 阶段1候选
status: closed
outcome: 用户决定退役 T9，历史交付与数据依赖原位归档，未完成任务搁置。
updated: 2026-11-19T04:57:16+00:00
---
## Destination
这是唯一的训练数据交付主图：吸收 T10、T26、T29 的终点，建出以 benchmark 能力为约束、以 NTP 为主的 L3 训练条目库及覆盖与压缩报告，并由准入条目导出可复现的 L4 阶段1候选。原目录及票号保留，历史图只作导航。
(1) 覆盖盘点：L1 每个数据集组标明条目类型（A 文本原生 / B 实体包 / C 并入实体包的关系聚合）、锚点、桥、记录数；没有去向的写排除原因。
(2) 规格：条目 = 锚点 + 刻面清单（类型、L1/L2 引用、证据级别、许可）+ 渲染配方与版本 + `content_sha256` + 规模控制；池不再是存储组织。
(3) 建造（新目录，不改 R6、L1、L2）：必达 = A 类文本 + 蛋白包 + 化合物包；尽力 = 基因包与长尾；桥不完整可先在 L2 桥目录的新增目录里补强。
(4) 检查：渲染逐字节可重放；覆盖率（每条 L1 记录被引用或有排除原因）；条目数、token、字节对 L1 的比来自计时/计数；隔离与许可检查；同种子两次构建一致。
(5) L4终点：配置/来源修订/tokenizer/seed钉扎；逐成分实测token与占比，来源/模态/主题/skill覆盖和缺项明确；同seed两遍完整生成逐字节一致，真实导出原T-14/T-15 PASS，无messages体。临时配方与最终科学配比分开，后者归用户。
覆盖率是预登记度量；历史见archive/map-full-20261112T1540Z.md。
## Notes
- [T46 10B两类3D交付](../../archive/experiments/maps/T9-item-card/tickets/46-balanced-100b-3d-plan/ticket.md)用户#720批准直接构造/传h01；[开工备案](../../archive/experiments/maps/T9-item-card/tickets/46-balanced-100b-3d-plan/plan10b.md)，分子/蛋白seq2048全消费者与H8180文件＋metadata全SHA通过，见[交付报告](../../archive/experiments/maps/T9-item-card/tickets/46-balanced-100b-3d-plan/report.md)；T17 loader闸门独立；100B方案另交。
- [L3按包汇总](L3-asset-summary.md)；[扩展held-out登记与T41撤回](../../archive/experiments/maps/T9-item-card/tickets/42-heldout-registry-expansion/ticket.md)完成，按用户追加授权处理[T24-05新来源](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md)完成；[T2新增8来源](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md)完成；[Ensembl分片](../../archive/experiments/maps/T9-item-card/tickets/45-ensembl-reference-fragments/report.md)完成，旧revision不改。
- 锚点：UniProt 登录号 / PubChem CID 或 InChIKey / Ensembl 基因 ID / PDB 条目 / PMID·DOI。桥的限制见 `data_lake/02-scientific-evidence/20261108-bridge-expansion.md`（只并入明确标识符匹配；歧义保留为候选）。
- 现有列与规则：`data_lake/03-tasks-samples/{content-store,label-system,labeling-task}.md`；R6 是只读输入与对照；规格页 `data_lake/03-tasks-samples/training-item.md`。
- 桥目录 `/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/`；L1 读取器 `ops/l1_v3/reader.py`。
- L4已完成成分：[10B交付](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-10b-p2/README.md)与[100B p3交付](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)均PASS，原票[T10-08](../../archive/experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/ticket.md)保留；100B正文100000002408tokens，临时文献主导配方。
- 票归属：#499的3D加入100B p4交蛋白desk（w5:p1），T10 driver在原票写交接并回复#499；不归数据desk执行。其余L3与已授权L4候选由T9维护。
- 历史导航：[T10](../T10-l4-stage1-candidate/map.md)、[T26](../T26-l4-stage2-sft-pool/map.md)、[T29](../T29-benchmark-data-build/map.md)。当前候选验收、benchmark 覆盖和 L4 交接只在本图维护。
- 输入边界：T2 只提供已发布的 L1 manifest；T17/T30 只提供已发布的消费接口；这些输入不可在本图反向派工，也不形成票级互相依赖。
## Contract
- 度量：L3覆盖率、压缩比和重放；L4实测token/占比、两遍字节一致、原T-14/T-15及覆盖报告。分母明确，交付PASS不表示benchmark能力提升。
- 隔离（用户 2026-11-12 起）：隔离登记不再是门槛，也不再花时间做隔离检查，除非用户再强调；已建的搁置不撤回；BindingDB 立体层搁置与「仅全键匹配」连接层规则保持；R6 不动。
- 许可：取刻面中最严；用户 2026-11-12 起按“内部非商业研究”解读，见下 Decisions；不整条丢弃，只去掉刻面。
- LLM 规则：只在规则渲染做不到时用，只用火山方舟接口（`~/.config/scinetics/ark.env`，不抄密钥），不得用 Claude Code 或其子代理逐条打标/改写。
- 资源：用满各节点空闲 CPU 与内存（以 executor probe 为准），设内存上限，不碰 GPU，重活走 `cluster-resource-executor` 并记 run-id。
- 不经询问可做：读L1/L2/R6和准入修订；新目录写条目、配方、检查器、报告及已授权L4候选，沿用已验证导出器。最终配比、扩大批准范围或改变tokenizer/长度/EOS/loss须用户授权。
- 精简开发：按 [docs/agents/lean-dev.md](../../docs/agents/lean-dev.md)，验证门槛不减，报告末尾写跳过了什么与风险。 资源最大化：长任务（>10 分钟）开跑前按 [resource-max](../../../research-harness/skills/personal/resource-max/SKILL.md) 确认范围（用户已给的常设范围：所有可租核、约 90% 空闲内存、磁盘下限 nas3 300 / nas5 500 / nas6 500 GiB）、按任务定宽度，并开 `scripts/watchdog.py`；告警后按 `references/audit.md` 审查算法和 agent，报告里写忙核数与速率（n、单位/秒）。 数据本地性与全节点利用：先读 resource-max/references/topology.md，每个单元按输入所在盘的主机节点优先在该节点跑，再同池其他节点，跨池只传小输入；用 scripts/fleet.py 看 8 节点利用率，出现 PLACEMENT 告警就重新分配（桌面端已开 fleet.py --watch，告警在 scratch/desk/fleet-alerts.md）。
- 提交：只许本地 commit，不 push；删除 L1/L2/内容库段、切换 L1 目录、改 R6 须等用户。

## Decisions so far
- 2026-11-19 13:57:16 JST 按用户 bus3046 退出活跃执行，释放旧 T9-codex claim。[T9-48 正文候选缓存](../../archive/experiments/maps/T9-item-card/tickets/48-text-token-cache/ticket.md)四路生产均正常结束，交付 618,834,940,601 正文 tokens。[T9-23 账本剩余工作](../../archive/experiments/maps/T9-item-card/tickets/23-ledger-repointing/ticket.md)和[T9-47 蛋白独立交接](../../archive/experiments/maps/T9-item-card/tickets/47-protein-biomatrix-l3-handoff/ticket.md)搁置。既有 10B/100B、3D、L3 及消费引用沿用原路径。
- 用户 2026-11-13 经desk明确决定：[准入放宽revision](../../archive/experiments/maps/T9-item-card/tickets/41-relax-admission/report.md) HOLD默认放行，仅挡来源明确dev/validation/test、已登记benchmark held-out精确hash、内部研究禁止的许可/安全标签；取消近重复/未审查/隔离登记等额外门，non_test_pool按train、Matbench逐fold保留test排除；NAS6 additive sidecar，旧数据与R6/catalog不改。
- [F1接入](../../archive/experiments/maps/T9-item-card/tickets/27-f1-verified-intake/report.md)：15组/8,227单元消费者门PASS，迁移新增0；USPTO600回放与四文件附件通过，PLINDER完整三表300/300相等、旧78为检查器遗漏，T1部署HOLD保留。
- [F3/F4](../../archive/experiments/maps/T9-item-card/tickets/28-f3-f4-verified-intake/ticket.md)：F3 350正文+30读取PASS，PubMed630文件附件通过；BioLiP512,082候选、PDBbind157,597追加段已建；[授权放行与消费者](../../archive/experiments/maps/T9-item-card/tickets/40-structure-candidate-admission/ticket.md)实际准入502,445/155,997，余9,637/1,600保留隔离；[后续接收](../../archive/experiments/maps/T9-item-card/tickets/29-decimal-mtx-intake/ticket.md)：decimal MTX尾部已过门；GO790taxon+589,513ECO候选/1,451,533互斥来源引用，全HOLD。
- [T31](../../archive/experiments/maps/T9-item-card/tickets/31-candidate5-csv-fastq-intake/report.md)/[T32](../../archive/experiments/maps/T9-item-card/tickets/32-moltextnet-intake/ticket.md)消费者PASS、迁移新增0，51交接行已核完、闲置watcher已停；[T30](../../archive/experiments/maps/T9-item-card/tickets/30-go-outside-audit-pilot/report.md)/[T33](../../archive/experiments/maps/T9-item-card/tickets/33-go-expansion-census/report.md)/[T34](../../archive/experiments/maps/T9-item-card/tickets/34-go-stratified-evidence/report.md)新增64/4,662/93,190 GO追加候选全HOLD；用户取消deadline，[T35](../../archive/experiments/maps/T9-item-card/tickets/35-go-batched-source-comparator/prereg.md)655,988来源证明PASS；[T37](../../archive/experiments/maps/T9-item-card/tickets/37-go-streaming-body-parity/report.md)93,190旧正文流式校验PASS；[T38](../../archive/experiments/maps/T9-item-card/tickets/38-go-streamed-batched-pilot/prereg.md)112,613追加候选/368,825来源引用PASS，全HOLD，数据门槛不变。
- [已验证批次接收](../../archive/experiments/maps/T9-item-card/tickets/25-verified-intake/ticket.md)：MTX527均已有条目，71,974正文哈希与1,581字节回放PASS，新增计数0；新批次按handoff接收；[16组泄漏准入](../../archive/experiments/maps/T9-item-card/tickets/26-t14-leakage-admission/report.md)：6,407 scoped ChEBI train、474,152 HOLD；480,559消费者join/672正文样本/21源hash通过；仅声明参考范围，原条目不改。
- [T14直接条目](../../archive/experiments/maps/T9-item-card/tickets/24-t14-direct-items/ticket.md)：16数据集478,201来源行→480,559候选条目；21单元对账/序列化通过，消费者672来源/746条目0差异；源split/fold保留，构建时准入0，后继6,407见泄漏审查；跳过L2，新增分母不并入旧覆盖率。
- 许可（用户）：研究属性，NC/SA/ND 与未找到条款的来源改打 `INTERNAL_RESEARCH_USER_APPROVED` 而非 HOLD；R6 与 T1-19 登记不改；见 [许可核查](../../archive/experiments/maps/T9-item-card/tickets/13-licence-verification/ticket.md)。
- qm9/qm8/qm7 的 94,257 个条目（小分子条目 23.7%）留在库里但不在默认视图，待 FCD 输入集协议核查；`run-qc` 的 506 个条目不进默认第一阶段 NTP 混合。
- 145M 条未选中差异表记录暂不加第二条选择规则，等实体包工作完成后再看。
- 带（pubchem-3d 带 1–3、zinc20-3d 带 1）作为独立补丁段附上，各有标签 `band:<数据集>:mod<M>=<R>`，使用者可按标签排除；基础段与主带段未动。
- 账本重指（与 T2-27 的解析器约定一致）：新修订追加、旧修订不改，经活动目录解析；见 [账本重指](../../archive/experiments/maps/T9-item-card/tickets/23-ledger-repointing/ticket.md)。
- [覆盖盘点](../../archive/experiments/maps/T9-item-card/tickets/01-coverage-inventory/ticket.md)：L1 分母 75,613,866,371 条记录（53 表，差额 0）；自有条目约 2.77B（3.7%），排除 57.76B（76.4%）；桥状态仅凭文件名；UniRef50 的 74.1% 是推算；Fair/Spec/Code 二审 PASS。
- [条目规格](../../archive/experiments/maps/T9-item-card/tickets/02-item-spec/ticket.md)：规格页 `training-item.md`；刻面上限 1–64、A 类块长 16,384 字符、dev/test 各 0.5% 是设定值非实测；三样例两次渲染逐字节一致；Spec 首审 FAIL 已修，复核 PASS。
- [A 类文本](../../archive/experiments/maps/T9-item-card/tickets/03-build-a-text/ticket.md)：682,016,749 条 L1 记录、673,544,601 个条目（只存引用与哈希）；`coverage-final-r5`（许可恢复后）差额 0；隔离精确命中 85,163 个条目扣除（保守规则，不证明泄漏）；pmc-oa 约 51,800 条 txt 未处理；Spec 首审 FAIL 已修，复核 PASS。
- [蛋白包](../../archive/experiments/maps/T9-item-card/tickets/04-build-protein-pack/ticket.md)：150,006,383 条 L1 记录全部有条目（差额 0）；UniRef50 代表实测 34,327,824 条 = 22.88%（少 77.1%），token 16.9% 是抽样估计；43,536 条以补丁建成（`seq_withheld`）；不同种子 3.5% 哈希差异未查明；Spec 首审 FAIL 已修，复核 PASS。
- [化合物包](../../archive/experiments/maps/T9-item-card/tickets/05-build-compound-pack/ticket.md)：125,234,916 条 L1 记录 = 124,637,872 条目 + 26,331 + 570,710 + 3，差额 0；正文 96.30 GB，约 48.6B token，是展开不是压缩（1.30 倍）；受保护分子匹配 38,511 条；首审 FAIL 已修，二次复核 PASS。
- [检查与覆盖报告](../../archive/experiments/maps/T9-item-card/tickets/06-checks-report/ticket.md)：记录级验收仍不通过（预登记的线不动）；条目引用口径见下方覆盖头条；重放 0 失败但用同一代码，不是独立渲染器；A 文本重放 12,000；两轮复核，我按文件核对；`run_all.sh` 未端到端运行。
- [基因/RNA 包](../../archive/experiments/maps/T9-item-card/tickets/07-build-gene-rna-pack/ticket.md)：有正文 46,900,290 个条目，其中只有 86,345 个（0.18%）是整合基因条目，其余 46,813,945 为 RNAcentral/SILVA 逐条重渲染（展开）；账本 86,571,640 差额 0，被引用 57,071,356（65.9%）；RNA token 20.4B 为 0.1% 抽样估计；复核 2 PASS。
- [wwPDB 结构包](../../archive/experiments/maps/T9-item-card/tickets/08-build-wwpdb-structure-pack/ticket.md)：盘点的 268,332 是记录数不是条目数；有正文 257,681 个条目，3,945,845,288 token（精确计数）；选择性视图非无损压缩，坐标行只保留约 41.1%，86,451 个条目有省略行；被引用 266,662（99.3776%）；首审 Spec FAIL 已修，复核 PASS。
- [长尾](../../archive/experiments/maps/T9-item-card/tickets/09-build-long-tail/ticket.md)：53 组逐组给出去向；ZINC20 条目 1,884,016,434，正文 553.98 GB 是 L1 的 2.78 倍（展开），约 295.6B token 是 66,186 条抽样估计；pmc-oa 159,195 个块条目；ZINC/pmc-oa 无记录的许可文本；首审 FAIL 已修，复核 PASS。
- [蛋白包桥来源刻面](../../archive/experiments/maps/T9-item-card/tickets/10-protein-bridge-facets/ticket.md)：七个来源段落追加到 124,817,862 个蛋白条目（83.2109%）；账本 2,321,108,788 条差额 0；正文 +40.4%，约 +40.3B token 为抽样估计；v3 不得与基础包条目数相加；首审 Spec FAIL 已修，复核 PASS。
- [小数据集](../../archive/experiments/maps/T9-item-card/tickets/11-small-datasets/ticket.md)：lbdd 与 MoleculeNet 建成，默认视图 398,296 个条目；账本 18,721,201 条差额 0，被引用 411,183（2.20%）；另四组排除并附证据（pcqm4mv2 排除依据是 30,000 行样本）；qm9 的 94,257 个条目见上；首审 Spec FAIL 已修，复核 PASS。
- [细胞级聚合](../../archive/experiments/maps/T9-item-card/tickets/12-cell-level-aggregation/ticket.md)：对 54,557,461,977 条 L1 记录建 71,974 个聚合条目（摘要不是压缩）；54,258,467,364 条仅“被引用”（cited≠represented），正文 75,525,251 token（精确）；145,140,657 条差异表记录不在正文；首审 FAIL 已修，复核 PASS。
- [许可核查](../../archive/experiments/maps/T9-item-card/tickets/13-licence-verification/ticket.md)：41 行表（22 `CLEAN_ALLOW`、15 `INTERNAL_RESEARCH_USER_APPROVED`、4 按记录区分），复核重抓 33 页字串全属实；各包重标表为依据，`license_id` 列是构建者标签；旧 HOLD 构建器下次重建须改规则；表/重标/规格页复核 PASS。
- [STITCH 链接刻面](../../archive/experiments/maps/T9-item-card/tickets/14-stitch-link-facets/ticket.md)：7,737,384,724 条 L1 记录主要是有证据的排除；被代表的链接行 2,233,935 = STITCH 记录的 0.0289%；68,671 个化合物条目加小节；正文 84,157,420 token（精确）；预登记之外四处带日期修订；反向蛋白刻面不建；首审与复核 FAIL 已修。
- [化合物 CID 与 w1 刻面](../../archive/experiments/maps/T9-item-card/tickets/15-pubchem-cid-w1-facets/ticket.md)：124,625,685 个化合物条目追加类 C 刻面，正文 +23.7%，约 +11.3 B token（估计，n=7,443），是扩张；引用≠表示（规范 pubchem-cid 行 53.7%、w1 仅 3.4%）；副本是“假定未核实”；Fair PASS，Spec 措辞 FAIL 已修，Code PASS；中间集约 52 GB 待用户。
- [结构与复合物关系刻面](../../archive/experiments/maps/T9-item-card/tickets/16-structure-complex-relations/ticket.md)：六类刻面以补丁段附上，只变大不压缩（pubchemqc 3,507,725、ppiref 215,271、PLINDER 149,083 个条目等）；ligand_archives 只是推定为副本；此票未建 pdbbind（后续T28已建候选）与11个PLINDER索引表；3D 带为生成坐标文本；Fair/Code PASS，Spec 一条已修；中间文件 29 GiB 待用户。
- [基因/RNA 真正合并](../../archive/experiments/maps/T9-item-card/tickets/17-gene-rna-real-merging/ticket.md)：有正文条目 46,900,290 → 38,845,693（−17.17%），token 约 20.75 B → 约 16.96 B（估计，0.1% 抽样）；先到先得，每键最多比较 2048 个代表，不是上界；无独立的第二份基因配方实现；两轮复核；约 13 GiB `side/rna_bucket` 待验收后删。
- [二十二张票之后的覆盖表](../../archive/experiments/maps/T9-item-card/tickets/18-post-line-coverage/ticket.md)：被表示 4,453,935,501（5.89%；含带 6.03%），仅被引用 54,568,871,137（72.17%），排除 16,546,199,470（21.88%），未处理 45,167,251（0.06%：PLINDER 索引表、biolip3 结构单元、JASPAR/EPDnew）；差额 0；Fair/Code PASS。
- [测量关系行与 BindingDB 余量](../../archive/experiments/maps/T9-item-card/tickets/19-relation-measurement-facets/ticket.md)：四组 14,293,413 条 L1 记录差额 0；被表示 7,527,608（released增量+914,298；消费者1,200样本/15,594来源行0差异）；扩张（约 2.97 B token，估计 n=300）；BindingDB 立体层搁置保持；Fair/Code PASS，Spec 六条已改。
- [QM 构象刻面](../../archive/experiments/maps/T9-item-card/tickets/20-qm-conformer-facets/ticket.md)：5,078,343 条 L1 记录中 1,211,861 条（23.9%）被表示，只显示重原子坐标行；扩张 619,874,262 字节、约 474.7 M token（估计，n=3,000）；156 个（5.2%）是真正不同的构象；Fair/Code PASS，Spec 措辞已改。
- [Reactome BioPAX 与图片段](../../archive/experiments/maps/T9-item-card/tickets/21-reactome-biopax-facets/ticket.md)：未建，有证据的排除（18,245,419 条记录被引用 0）；排除规则是事后定的；遍历得 49,844 个登录号、草案 275,772 行 22.9 MB；图片段 14,494,017 条未遍历；Fair/Spec 措辞已改，Code PASS。
- [定义与注释文本](../../archive/experiments/maps/T9-item-card/tickets/22-definition-annotation-text/ticket.md)：132,942 个定义条目 + 322,308 个化合物小节，228.0 MB、71.4 M token（精确），扩张 1.19 倍；账本 867,991 条差额 0，被引用 588,490（67.8%）；15,804 个文本（3.5%）邻近命中留在表中；修正后未再复核。
- [账本重指](../../archive/experiments/maps/T9-item-card/tickets/23-ledger-repointing/ticket.md)：限定A/MTX新附件消费者门通过；非MTX私有索引1,322/1,387样本键可解、旧列不变，非全账本完成。[candidate4预检](../../archive/experiments/maps/T9-item-card/tickets/23-ledger-repointing/candidate4-count-reconciliation.md)21来源+3正文PASS，旧行保留；总量口径差额已单列；[slot4线上](../../archive/experiments/maps/T9-item-card/tickets/23-ledger-repointing/slot4-live-report.md)270账本+46新增单元/96读取0差异。
- 覆盖头条（两个口径，须同时引用）：T9-06 条目引用 4,679,242,602（6.19%，含带 6.33%）；T9-18 被表示 4,453,935,501（5.89%，含带 6.03%）；差 225,307,101 逐组对账（闭合部分按构造）；仅被引用 54,258,467,364（71.76%）单列。slot4线上candidate5-core46账本270/270、新增46单元/96读取门通过，0数据失败/差异；迁移不扩大旧分母，新T14条目另列。
## Not yet specified
- 用户已定：保持 BindingDB 1,063,289 条立体层搁置；372,900 条 epistasis 行按已渲染接受；全键匹配规则保持；隔离搁置集可加增量补丁放开（见 HANDOFF）。
- 用户已定（2026-11-12）：28.4 GiB 仅记日志集与 51.7 GiB 被引用中间集（仅 nas6）直接删除，路径与字节记在票里；这些被引用的检查此后不能原样重跑。
- 账本重指第二遍在candidate3-mtx核验；qm9 协议核查交用户/T7；训练阶段是否保留 `run-qc` 条目。

## Out of scope

- 阶段 2（SFT）；最终配比；删除任何旧数据；改 R6；GPU 作业。
