# 核酸、细胞、材料与通用能力库存首轮快照

观察截至 2026-11-17 05:24 UTC。依据为实际读取的小型生产 manifest、保存回执、现有资产表与必要接口代码。交付 [assets.csv](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/03-dna-rna-other/assets.csv)（125 行资产/版本视图）、[coverage.csv](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/03-dna-rna-other/coverage.csv)（82 行：核心17、目录39、选定外部4、能力6、目标家族11、补充诊断5）及 [摘录脚本](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/03-dna-rna-other/build_inventory.py)。脚本只读取列明元数据，不读取训练正文；输出自检只检查本票表格组装。资产行数不是独立数据集或实体数。

最显著变化是：DNA 四批 SFT 已实际接收并编码，旧“完整数据待接收”不再是阻塞；RNA 当前11端点都有原生 train L3，SSI的benchmark输入输出仍只构造部分；当前264472编码与历史11端点编码必须分开。细胞、材料、科学推理与通用保留各自仍有接口或任务映射缺口，不能由最近的SFT总量推出已覆盖。

| 范围 | 已有资产及计数 | 当前编码/消费 | 主要缺口 |
|---|---|---|---|
| DNA 分类 SFT | 四批 2,061,943 条，58 个来源任务端点；不是独立序列数 | 当前264472：592,208,919 input tokens、35,797,608监督tokens、4,033不可变批次 | TRAIN SFT loader/context消费回执；新变异/机制解释不是这七类分类覆盖 |
| DNA 序列 CPT | Ensembl97，3,535完整文档，593来源序列中保留的含非N片段 | 1,757,402,674含EOS tokens、930分片；TRAIN已接收，实际训练有step证据 | 原文档仍有长N段；reader修复后才保证跳过全N/EOS训练窗口，接受窗口总量未形成独立库存数 |
| RNA 当前原生 train | 11端点 L3共863,467条CANDIDATE | MRL 76,318＋CRI-Off 14,223＝90,541编码记录；9,011,077 input /3,473,729监督tokens | 其余9端点772,925条待当前合同编码/消费，其中SSI需先补正确输入；MRL比L3少1条的元数据边界需解释 |
| RNA 历史编码 | 2026-10-08旧版本，当前11端点784,434条 | 历史accepted=true；另有CMP/DMP两退役端点，13端点共819,367条/257,054,521tokens | 旧2B tokenizer路径/Arrow消费合同；当前264472兼容未建立，不填入当前就绪率 |
| 材料 | 13个Matbench来源视图408,062条；fold0准入217,284条视图 | 保留p2含217,284文档曝光/690,199,372含EOS文本tokens；有9条原生性质小样 | 现有正文含原目标；任务SFT发布/模型输入合同未建立，文本结构JSON不是ADT张量 |
| 细胞/组学 | 71,974实验/基因/run摘要；75,525,251精确正文tokens | 有3条研究摘要preview，其中表达谱0条；仅限此preview | hPancreas、Geneformer/CINEMA-OT、scQA所需原生向量、donor/study/target映射与模型接口 |
| 科学问答/推理 | MegaScience原件1,253,230来源行，已有1,253,229问答文本块；SciQ原生train11,679行 | MegaScience已有问答正文及1,002,824,036 body-only候选缓存tokens；不是任务SFT或L4 | 按subject/来源/目标映射SFT；原生答案不能自动称为正确推理链或工具轨迹 |
| 通用保留 | FineWeb/FineFineWeb原生文本，及Dolci/Tulu/Nemotron/SWE等登记来源 | 现存body-only候选缓存含FineFineWeb473,057,445,297＋FineWeb-Edu9,995,149,966 tokens；p2/9.9807B无general_retention | 缓存转实际回放的准入/EOS/loss/混合合同；数学/代码/指令/工具SFT映射 |

**DNA：当前回执优先于旧页。** [四批L3 manifest](/nas/nas6/users/wzc/datasets/sft-dna-four-batches-t45-03-20261116-r1/manifest.json) mtime为2026-11-16T16:06:02Z；[L4最终manifest](/nas/nas6/users/wzc/datasets/l4-dna-sft-t45-03-20261116-r1/manifest.json)的保存副本时点17:04:50Z。promoter-NT117,097、GUE737,502、FineDNA16,396、ChatNT1,190,948条；原messages/ID/答案保留，另附规则侧表。旧 [dna-stage1.md](/nas/nas8/users/wzc/docs/data_lake/03-tasks-samples/dna-stage1.md) 和 [assets.md](/nas/nas8/users/wzc/docs/data_lake/03-tasks-samples/assets.md) 的“完整接收待完成”落后于生产回执。CPT导出2,086,432出现项属于旧四批登记的另一用途，本轮未发现其当前CPT编码交付，不能与SFT或Ensembl CPT相加。

核心DNA九项目标有对应训练供给：non-TATA promoter27,097、NT acceptors30,000；GUE PD94,712、CPD94,712、SS36,496、TF_H128,344、TF_M80,018、EMP229,885、CV73,335。它们是四批内的任务视图，GUE端点聚合/scorer尚未因构造闭合。FineDNA原解释保留不等于新构造BioReason、FrontierVEP或GenomeQA推理监督。[逐目标证据](/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/03-dna-rule-sft/benchmark-delivery.csv)自身仍写“编码pending”，其后继L4最终manifest覆盖这一旧状态。

[Ensembl CPT交付回执](/nas/nas8/users/wzc/docs/maps/T37-dna-9b-training-delivery/tickets/01-build-delivery/ticket.md)记录54,640输入片段，按既有non_n_count排除51,105全N文档，保留3,535篇/3,519,162,490字符；混N文档原样编码。TRAIN的 [03:03验收](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/acceptance-20261117-0303.md)记录DNA step4956/累计1,299,185,664输入tokens；这是该时点进度，不声明05:00仍运行或最终保存。旧run4562中断，完整4400恢复；r2的32/32rank一次更新到4401 PASS。全N2048-token窗口造成旧异常低loss，恢复reader已跳过全N/EOS窗口；原L4文档未重写，低loss不作能力提升。

**RNA：11端点原生train已存在，SSI任务构造仅部分闭合，当前编码仍只闭合两个端点。** 下表数字直接来自各train manifest与相应L4 batch manifest；源时点分别为2026-11-16 16:04、16:11、16:28、19:58 UTC，逐行文件mtime保存在assets.csv。

| 端点 | 当前L3原生train记录 | 当前264472 L4记录 | 2026-10-08历史L4记录 |
|---|---:|---:|---:|
| SSP二级结构 | 81,854 | 未见当前交付 | 10,720 |
| SSI结构分数补全 | 14,049 | 未见当前交付 | 14,041 |
| SPL剪接位置 | 144,628 | 未见当前交付 | 138,552 |
| APA多聚腺苷酸化比例 | 145,463 | 未见当前交付 | 145,463 |
| ncRNA家族 | 5,670 | 未见当前交付 | 5,301 |
| Modif修饰 | 304,661 | 未见当前交付 | 304,564 |
| MRL核糖体负载 | 76,319 | 76,318 | 76,319 |
| VDP稳定性/降解 | 1,920 | 未见当前交付 | 1,947 |
| PRS开关 | 73,227 | 未见当前交付 | 73,061 |
| CRI-On在靶 | 1,453 | 未见当前交付 | 1,453 |
| CRI-Off脱靶 | 14,223 | 14,223 | 13,013 |

当前编码入口为 [MRL八批](/nas/nas6/users/wzc/datasets/l4-t45-rna-sft-20261116-r1/R02-mrl) 与 [CRI-Off单批](/nas/nas6/users/wzc/datasets/l4-t45-rna-cri-off-sft-20261116-r1/R-CRI-OFF/batch-00000/manifest.json)。MRL合计7,743,386 input/2,904,548监督tokens；CRI-Off1,267,691/569,181。9个未列当前L4的端点已有原生train L3，无需先找新来源；SSI必须先修输入方向，再进入编码；[03:19 health回执](/nas/nas8/users/wzc/docs/scratch/desk/sft-12h-20261116/health/20261117T031903Z/report.json)也只登记这些RNA编码run。此判断限已登记生产范围，不断言其他存储无副本。

SSI的14,049条原生train记录数保持不变、source_state=yes，但constructed_state=partial。[现有producer](/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/04-official-rna-train/build_official_rna_rule_sft.py:113)把struct放在assistant的native_context，user只有sequence，未把benchmark必需的已观测结构分数和待补位置放入输入；保存原生字段不等于完成missing-position-scores任务方向。下一步先构造observed-score/missing-position输入与相应待补分数目标，再编码；本轮没有改生产数据。

MRL首批manifest写selected=10,000而end_exclusive=10,001；下一批start=10,001。[producer代码](/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/07-rna-streaming-l4/encode_rna_sft.py)在取到下一行后才检查max_records，随后next_line=source_line+1，支持“游标多前进一行”的解释。未回读正文/index核实具体遗漏身份，故记“元数据少1/待解释”，不判定数据丢失或自行修复。旧map的“76,319全量编码”不能覆盖实际batch计数。

[历史9B acceptance](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-encode-v1/acceptance.json)明确2026-10-08编码成功；当前11端点共784,434条/217,067,448 input/105,935,242监督tokens。旧encoder加载2B `experiments/sft-packed-fa3-v1` tokenizer；保留历史Arrow/混合索引要求，不将其当当前264472已验收。历史2B DNA/RNA v4另有原生SSP56,672保留行、MRL76,319、VDP9,600通道展开行的回执，本轮只记录这些历史变换边界，不与当前实例相加。

**目标目录外也有具体端点。** GOAL-D3的HeLa17-RBP与MRL/APA不是同一任务。[PrismNet现存manifest](/nas/nas6/users/wzc/datasets/_incoming-t14/prismnet_clip_figshare_v1/MANIFEST.json)记录448,472,522字节原件、173个常规TAR成员（不是173训练例）；HeLa17协议/train映射未闭合，属于“已有来源、缺端点转换/监督映射”。RNA二级结构SSP也不替代FoldBench的全原子核酸结构输出；后者四类以deferred保留，不并入核心51/目录149完成率。

材料GOAL-M1/M2/M3按原生目标分开：形成能/剥离能，电子/光学，模量/声子；13包与fold0准入见 [L3汇总](/nas/nas8/users/wzc/docs/maps/T9-item-card/L3-asset-summary.csv)。[材料小样报告](/nas/nas8/users/wzc/docs/maps/T22-materials-understanding-brief/tickets/01-benchmark-contract/report.md)已纠正dielectric的n为折射率，不能称介电常数或自行平方。当前主要是“现有来源和原生目标可复用→SFT转换/模型输入接口”，不是笼统缺材料数据。

细胞GOAL-S1 hPancreas、S2 Geneformer/CINEMA-OT、S3 scQA仍需具体表达输入/标签或问答证据。[现有报告](/nas/nas8/users/wzc/docs/maps/T21-cell-understanding-brief/tickets/01-benchmark-contract/report.md)对三个指定候选目录无H5AD，有Google超时/Figshare403/Dryad403的历史证据；不能推断全库没有细胞数据。71,974摘要中1,810实验、69,658基因、506run；来源引用54,258,467,364行并不等于这些行的表达值都在正文，更不等于细胞SFT供给。

科学GOAL-X2可复用PQA-A211,269条原生标签正文（准入210,135）；人工生成监督须标为PQA-A。PQA-L3,358 context块不含问题/答案，不能算QA SFT。GOAL-X3已有 [SciQ train manifest](/nas/nas6/users/wzc/datasets/_incoming-t14/sciq_original_zip/MANIFEST.json)11,679行与MegaScience；后者 [A配方](/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text/build_a.py)已连接question+answer，旧约1.0069B tokens为n1003估计；现有候选缓存实编码1,002,824,036 body-only tokens，仍非实际L4。ChemBench精确版本/训练来源映射仍未知；工具工作流由独立轨迹、环境、验证器合同支持，不由问答字段推出。X-DDB核心行由分子蛋白票维护，官方82 eval-only任务不能转训练。

通用L1文档登记Dolci2,152,352、Tulu939,583、Nemotron335,142、SWE-smith代码50,928/轨迹24,120、no_robots9,500、GSM7,473、MBPP494等来源记录；若OpenR1只有20、OpenThoughts只有10/20/200条，就按已装范围报告，不能按220k/100K/1.2M标题扩量。此为2026-11-14模态表及继承来源记录，逐源当前精确数未知。[通用协议](../../../benchmark/protocol.md)只把四项问答输入接入，代码隔离执行/BFCL工具runner待接通；GPQA/MMLU/IFEval/MATH等评测数据不是回放训练来源。

p3的8,878,081,830 FineWeb含EOS tokens属于已删除历史编码；保留的delivery manifest不等于可读payload。p2仍在，RNA5,722,278文档曝光/2,332,585,316 tokens及材料217,284/690,199,372均为具体冻结交付量；p2和新9.9807B不含general_retention，不能以旧p3份额证明当前通用回放。L2旧表的2026-11-04 evidence行数（如nas4 371,108,012、RNA-ensembles100,794、MegaScience3,157,585）不代表当前全量；原生字段足够时L1可直接构造L3。

旧总量还遗漏了 [文本候选缓存票](/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/48-text-token-cache/ticket.md)的实际后继：四个data-text-prod生产summary均3479/3479分片结果、failed=0，共673,703,796正文行、618,834,940,601实编码tokens、989,236,261,865输出字节；最新metrics为2026-11-16T17:04:46Z。按11个dataset的现成summary结果聚合，不读取任何分片正文。FineFineWeb546,735,295行/473,057,445,297 tokens，FineWeb-Edu10,195,974行/9,995,149,966 tokens；MegaScience1,253,229行/1,002,824,036 tokens，文献其余计数在assets.csv。输出 `/nas/nas7/users/wzc/datasets/l3-text-token-cache-20261116-r1/production/`。该缓存沿248070旧Qwen tokenizerSHA5f9e4d…，add_special_tokens=False、无EOS、无截断，保存所有source_split，未绑定准入选择/混合/packing/loss/chat。它推翻“只有旧p3通用编码可用”的判断，但不能填为当前模型L4或SFT就绪；来源文本、候选编码、最终回放消费是三个轴。

更具体的L2现存产物在 [2026-11-08 expansion release](/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/release.json)；尽管位于protein/，DE、DeepSTARR与GTF属于基因/调控/组学。DE有效索引160,060,041条gene×comparison候选，159,245,444无角色冲突、814,597为contrast-role-conflict HOLD，消费1540文件、替换16旧base单元；不能把base160,044,983＋patch1,599,757＋effective再相加。DeepSTARR原生Train402,296/Val40,570/Test41,186条序列—6活性值配对，来源字段监督可转调控回归，Val/Test保留评测用途；GTF含9,811,158个Ensembl116外显子/CDS/UTR组成候选，保留1-based-inclusive坐标，无序列合成或功能推断。它们是列明范围的语义候选与观测证据，不是SFT、独立实验数、全库科学真值或细胞识别标签；release声明不扩大训练准入。

下一步优先级：先接当前DNA/RNA SFT消费接口，SSI修正输入后推进9个RNA现成L3编码，再说明MRL边界；随后将现成候选缓存绑定实际通用回放合同，并将已有材料/科学QA目标转成任务视图；细胞先拿到一个原生表达+donor/label可读端点；RBP先完成已存PrismNet的HeLa17映射。能力实测、本轮之外来源和精确未知均保留未知，没有新增训练、下载或全库审计，也没有修改现有生产作业。

coverage.csv新增source_state/constructed_state/encoded_state/consumer_state四轴，使用yes/partial/unknown/explicit_no/not_applicable；它们按本行目标必需项判定。仅接受格式、缺实际SFT消费回执写consumer_state=unknown；DNA CPT训练证据仅留独立asset，不借给DNA SFT。基础CPT和旧缓存不计SFT构造完成，当前MRL编码差1记encoded_state=partial；SSI缺已观测结构/待补位置输入记constructed_state=partial；deferred核酸结构目标保持not_applicable。

05:24定点修订：MRL每目标evidence已增加真实八批当前L4 manifest，CRI-Off增加当前单批manifest；历史acceptance只支持legacy_l4_records。BrowseComp/TB4的AG-BROWSECOMP、AG-TB4由[网页搜索与终端执行票](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/05-agent-training-gaps/report.md)独立覆盖，本票保留82行，不重复添加。以上修复对应review F1/F3；F2的两行完整范围补齐由05负责，数字与行身份均保留，等待原reviewer定点复检。
