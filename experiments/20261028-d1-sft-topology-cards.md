# D1 纯科学模态 SFT 信息卡试验

**状态：试样执行与本轮分析完成；训练准入 HOLD。** 第 04 层来源内字段生成了接近用户偏好的“名称＋属性＋简要信息”自然语言答案，每个可见陈述均有来源映射。产物是第 05 层未编码候选，不含工具轨迹，不进入训练 READY 清单。

## 问题与冻结协议（2026-10-28 14:48 UTC）

问题：高信息密度的信息卡能否只从当前拓扑的来源内字段构造，同时避免跨库候选身份、预测结构和无条件药理结论混入答案？

- **输入版本：**第 04 层[交接契约](/nas/nas8/users/wzc/audits/d1-topology-handoff-20261025/contract.json)，以及 2026-10-26 的[实体查询样本](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/lookup-samples)。本轮选 4 个 PubChem CID（2244、1983、3672、962）和 4 个 Swiss-Prot accession（O26147、P23219、P01308、P69905），每个父对象一张详细信息卡和一张简短卡；候选分母固定为 8 个父对象、16 条样本。
- **生成规则：**只取 `SOURCE_LOCAL` 的原生值、明确标为来源注释的文字及有原行定位的来源内交叉引用。中文常用名仅作为 4 个英文 PubChem Title 的人工核对翻译，逐项标 `CURATED_NAME_TRANSLATION_PILOT`，不冒充原字段。输出数值、单位和来源语气须与输入一致。跨源 ChEMBL/BioLiP/AlphaFold 候选边只用于 HOLD 边界，不写为实体事实。蛋白功能用“Swiss-Prot 注释”归属，不把复合物催化功能转写为小亚基独立催化。
- **样本形状：**`instruction/input/output` 加结构化事实清单、每项答案到证据的映射、父对象 ID、来源卡 SHA、生成规则版本和质量状态。输入给出来源事实，让任务学习整理科学模态证据；不把闭卷记忆当作本轮目标。
- **检查：**生成前逐字段验证来源实体、状态、值和原件定位；生成后检查每个输出字段有对应事实，身份/单位/数值不丢失，未用跨源候选，16＝生成＋待复核＋拒绝。人工按小分子和蛋白各抽至少 2 张详细卡，核对表述与原卡。记录短/长输出的实际长度和去重父对象数。
- **准入边界：**本试验只判定结构、可回源性与局部科学表述；来源使用许可、原包逐条答案回读、跨视图去重、benchmark 污染和 train/eval 划分尚未完成时，全部样本维持 `PILOT_HOLD`。第 05 层训练 READY 数保持 0。

产物位置：`/nas/nas8/users/wzc/code/d1-sft-data-survey/prototypes/topology-cards-v1/`。本页随后记录实际 attempt、产物清单、失败项和决定。

## 协议修订 v1.1（2026-10-28 14:58 UTC，执行前）

首版结构卡无法展示用户期望的药理和实验信息，因为 PubChem CID 2244 与 ChEMBL CHEMBL25 在第 04 层仍是候选关联。为测试来源内的实验卡，增选 **CHEMBL25 作为独立第 9 个父对象**，从本地 ChEMBL 37 原表只读回查化合物、结构、机制注释与两条 30 μM 抑制率记录；各做一张详细卡和一张短卡。修订后分母为 **9 个父对象、18 条候选**。旧 8/16 结构卡仍可单独比较；不能把 CHEMBL25 的机制或测定转写为 CID 2244 的已确认属性。新卡也保持 `PILOT_HOLD`。

## 实际执行与结果（2026-10-28 15:02 UTC）

**Attempt 1，结构卡：**按原协议渲染 8 个父对象的 16 条卡。独立校验先发现 `CID-Title` 的查询卡没有原文件路径；生成器从冻结稀疏索引读回原始行，校验字节范围与 SHA，再把真实路径写入每条名称证据。编辑抽查又发现 P01308 的 110 aa 易被误读为成熟胰岛素长度；改为“UniProt 条目序列”，并根据 Swiss-Prot 的信号肽、C 肽、A/B 链标注写出前体加工区间。修复后重生样本，原 attempt 不作为正式试样。

**Attempt 2，v1.1：**按修订协议新增 CHEMBL25 的详细/简短卡，使用本地 ChEMBL 37 SQLite 原表回查机制行、目标家族及两条 assay/activity。最终[生成器与完整样本](/nas/nas8/users/wzc/code/d1-sft-data-survey/prototypes/topology-cards-v1/README.md)留在代码项目；[四张可直接阅读的样例](/nas/nas8/users/wzc/code/d1-sft-data-survey/prototypes/topology-cards-v1/preview.md)包括 CID 2244、CHEMBL25、O26147、P01308。两种来源没有被合并为同一已确认实体。

| 来源内对象 | 父对象 | 详细卡 | 简短卡 | 当前状态及原因 |
|---|---:|---:|---:|---|
| PubChem CID | 4 | 4 | 4 | `PILOT_HOLD`；原字段局部回读通过，许可/去重/划分未完成。 |
| Swiss-Prot accession | 4 | 4 | 4 | `PILOT_HOLD`；来源卡及定位可读，原 DAT 逐字段回读/划分未完成。 |
| ChEMBL CHEMBL25 | 1 | 1 | 1 | `PILOT_HOLD`；原 SQLite 表重查通过，机制仍是来源注释，许可/划分未完成。 |
| **合计** | **9** | **9** | **9** | **候选 18＝HOLD 18＋准入 0＋拒绝 0。** |

[机器校验回执](/nas/nas8/users/wzc/code/d1-sft-data-survey/prototypes/topology-cards-v1/verification.json)为 `PASS_PILOT_STRUCTURE`：18 条样本，165 个输出陈述逐项映射到来源字段/规则和定位；对 47 个不同 PubChem 原字段实际回读 SDF/CID 行，ChEMBL 字段从原 SQLite 表再次查询。详细卡平均 407 字符，短卡平均 235 字符，分别覆盖 9 个父对象。生成后同一工作者通读 18 条输出，未在修复后的样本里发现新的字段或语气错误；这不是独立科学 judge，也不是大样本准确率估计。

## 解释与决定

本轮支持**来源内高密度信息卡可规则生成并可追溯**的局部判断。信息丰富度主要来自原生结构属性、Swiss-Prot 序列/特征注释，以及 ChEMBL 的机制和带条件实验行；它们的来源语义不同，样本结构保留这一差异。CID 2244 的 PubChem 卡没有直接写入 COX 药理，是因为相关机制行属于独立的 CHEMBL25，现有拓扑只给出候选跨库关联。CHEMBL25 卡可以单独展示这些来源记录。

**决定：试样可供用户评阅，18 条继续 `PILOT_HOLD`，第 05 层训练 READY 仍为 0。** 下一检查是 H1–H6 独立 judge，尤其是来源使用许可、Swiss-Prot 原 DAT 逐字段答案回读、同分子候选簇去重、benchmark/旧 SFT 污染和 train/eval 划分。随后按同一准入方法扩展 DNA/RNA、谱图、反应和结构来源；这些模态未被本轮 18 条覆盖。
