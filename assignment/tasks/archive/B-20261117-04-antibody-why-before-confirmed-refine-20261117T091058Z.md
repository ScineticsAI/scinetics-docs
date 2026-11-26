---
format_version: 2
id: B-20261117-04
title: 抗体 benchmark 与数据缺口证据整理
assignee: why
reviewer: wzc
requester: wzc
status: assigned
source: data_lake/reports/20261116-antibody-data-gaps.md; data_lake/by-modality/protein.md; benchmark/scientific/foldbench.md; /nas/nas8/users/wzc/code/paperqa/scratch/agents/20261116-antibody-survey/report.md
created: 2026-11-17
due: 待确认
access: 内部非商业研究；指定输入只读；交付写 why 任务目录；不下载数据、不写 L1/L2/L3 正本、不启动训练或模型推理
---

# 1117-04｜抗体 benchmark 与数据缺口证据整理

请 why 基于已有抗体资料，整理抗体复合物预测、抗体生成、亲和力优化与可开发性四类能力的 benchmark 依据和数据缺口，形成一份可供 wzc 决定补料顺序与后续交接的 why brief。交付应把“现有证据”“建议来源”“仍未闭合的事实”分开写，不把结构指标写成真实结合或可开发性结论。

负责人：why；复核：wzc；首版时间：待确认。第一步先读取抗体数据缺口正本和 FoldBench 记录，回报输入是否可读、四类能力的覆盖矩阵草稿及最小阻塞。

## 需要回答的问题

1. FoldBench-AB、SAbDab2-Bench/Ab-FoldBench、AbBiBench 和 AIntibody 分别测量哪一种能力、使用什么输入/指标、证据边界是什么？四类能力中哪些已有评测入口，哪些仍只有候选来源或建议？
2. SAbDab2、OAS paired、FLAb 为什么属于训练支持候选；AbBiBench 实验表、mAbs 作者参考输入和 AIntibody 实验 XLSX 为什么属于评测候选；SKEMPI2 与 AB-Bind 为什么暂列后续？每个来源至少写明用途、最小必要字段和不能支持的结论。
3. 当前记录中哪些数字和判断可以直接复述，哪些仍是发布者口径、重建口径或未下载/未接入状态？如何避免把 172 个 interfaces 当成 172 个独立抗原、把 DockQ 当成结合概率，或把计算 decoy 当成实验阴性？
4. 若要交给蛋白 desk/T31 或用户继续处理，下一步最小需要确认什么：来源入口、评测固定输入、字段/单位、训练与测试边界，还是其他接口？没有证据闭合的项目要明确写为阻塞。

## 输入与已知情况

先读取以下入口；以文件记录的观察时点为准，不把本任务的编辑时间当成来源快照时间。

| 输入 | 已知结论与使用方式 |
|---|---|
| [抗体 benchmark 数据缺口与补料建议](../../data_lake/reports/20261116-antibody-data-gaps.md) | 当前正本。记录了四个优先 benchmark、三项训练支持候选、三项评测候选、两项后续来源，以及实际蛋白来源接入归蛋白 desk/T31；报告明确尚未执行这些专项下载或接入。 |
| [蛋白数据档案](../../data_lake/by-modality/protein.md) | wwPDB、UniProt、BioLiP、PDBbind 等既有蛋白资产可复用；抗体复合物、3D 表示、训练条目与模型接口仍不能据此视为 READY。 |
| [FoldBench 评测记录](../../benchmark/scientific/foldbench.md) | FoldBench 是结构预测评测，需要可评分结构文件；完整官方参考包尚未落盘，现有目标清单不能替代完整参考集。 |
| `/nas/nas8/users/wzc/code/paperqa/scratch/agents/20261116-antibody-survey/report.md` | 已整理的论文 survey；重点结论包括 FoldBench-AB 记录的 113 个 assemblies/172 个 interfaces、mAbs 的重建 200 complexes、AIntibody 的功能与可开发性盲测，以及 oracle/top-ranked、结构指标/实验功能的区别。 |

本任务采用以下工作口径：FoldBench-AB 和 SAbDab2-Bench/Ab-FoldBench 主要回答结构/界面预测；AbBiBench 主要回答实验结合值上的亲和力排序；AIntibody 回答实验结合与可开发性，不能作为 FoldBench 的替代。mAbs 的 decoy 尚未逐一实验确认；DockQ、enrichment、结构置信度等计算量不得改写为结合概率或实验 hit rate。训练数据与 benchmark 测试数据必须分开，测试题、答案和 rubric 不进入训练候选。

## 交付与验收

交付到 `/nas/nas8/users/wzc/share-tasks/why/assignment/tasks/B-20261117-04/`（若共享入口不可写，先回报阻塞）：

| 交付物 | 必须包含 | 通过条件 |
|---|---|---|
| `antibody-why-brief.md` | 四类能力、四个优先 benchmark、三项训练支持来源、三项评测来源、两项后续来源；每项的用途、证据等级、当前状态、最小字段/输入、边界和下一步 | 读者不依赖先前对话即可判断哪些是已知、建议、未知和阻塞；每个结论都能回指上述输入或明确标为建议；至少给出一项“无需新增来源即可复用”的判断和一项“不能据现有证据下结论”的判断 |
| `antibody-evidence-matrix.csv` | `capability,benchmark_or_source,role,task_or_measure,input_or_fields,evidence_status,known_scope,limitation,next_action` | 每个优先 benchmark 至少一行；训练与评测角色分开；数量带单位和口径；保留未知/阻塞，不用空白或猜测填充；字段与 `antibody-why-brief.md` 一致 |

验收重点：

- 明确区分结构预测、序列/配对建模、实验亲和力排序、实验可开发性四类证据，不将一个 benchmark 的结果外推到另一类能力。
- 明确写出 113 assemblies/172 interfaces、mAbs 200 complexes 的计数语义和来源口径；不把它们改述为独立抗原数或统一排行榜分母。
- 对 SAbDab2、OAS paired、FLAb 与 AbBiBench、mAbs、AIntibody 逐项写出“可支持什么/不能支持什么”；SKEMPI2、AB-Bind 标为后续，不提前承诺接入。
- 不声称已完成下载、L1 登记、训练、推理或实验；不因资料缺口自行创造性能数值、结合标签、阴性样本或许可结论。
- 复核者可仅据交付物决定下一项数据交接；允许结论为“当前不足以决定”或“继续阻塞”。

## 范围与边界

本任务允许读取指定本地资料及其中已经列出的论文、作者仓库和数据入口，做文献/benchmark 证据整理与交接建议；不需要 GPU、模型推理或大规模计算。交付只写 why 个人任务目录或共享任务目录，不修改 `data_lake/`、`benchmark/`、L1/L2/L3、内容库、`STATUS.md`、其他 desk 的 map 或正式词表。

本任务不包括下载 SAbDab2、OAS、FLAb、AbBiBench、mAbs 输入、AIntibody XLSX、SKEMPI2 或 AB-Bind，不包括实际 L1 登记、数据接入、训练条目构造、split 创建/检查、去重、来源内容校验、哈希扫描、独立对账、模型训练、模型推理或实验复现。实际蛋白来源接入归蛋白 desk/T31；若发现必须下载或需要生产数据写入，停在请求/阻塞说明，不代替该 desk 执行。

不要把通用 wwPDB、UniProt、BioLiP、PDBbind 的已有登记写成抗体专属数据已经闭合；不要把候选来源的论文规模写成本地入库量；不要以发布页面的计算指标替代实验结合、表达、稳定性、聚集或非特异性测量。

## 协作与时间

why 接单后先向 wzc 回报：四类能力覆盖矩阵、输入可读性、最小字段缺口和首版时间。首版与最终时间待确认，不自行套用其他任务的截止日期。交付后由 wzc 复核，若需要下载、L1 登记或字段决策，列出对象、用途、影响和待决定项，转给相应 desk 或用户。

执行账号为 why（`/nas/nas8/users/why/`）。权威任务书在 docs；共享交付入口为 `/nas/nas8/users/wzc/share-tasks/why/assignment/tasks/B-20261117-04/`。任务状态只由 requester 或 desk 根据实际交付更新，不以建立任务书代表完成。

## 变更记录

- 2026-11-17：新建抗体方向任务书，按 task-brief v2 六节格式整理；暂定负责人 why，范围限定为 benchmark/数据缺口证据 brief 与交接矩阵，不授权下载、L1 登记、训练或推理。
