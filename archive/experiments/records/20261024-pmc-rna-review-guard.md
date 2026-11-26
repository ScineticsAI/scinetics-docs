# PMC RNA 候选保守复核规则

**执行前冻结方案，2026-10-24。** 问题是新鲜32项语义holdout中RNA 2/4，两个失败分别为多基因-GFP载体构建体和qRT-PCR的5′-UTR靶区。旧15项的`LOC283507`误作RNA，是不同的gene/locus指代问题，不应用本轮两类新规则顺手调参。现定义最小**待复核标记**，仅处理候选`kind=rna`：

1. 词面含`GFP`，局部context同时有`vector`/`construct`/`polycistronic`之一，标记`rna_vector_construct_needs_review`；不把表面名称强行改成DNA、蛋白或gene。
2. 词面含`UTR`，局部context同时有`qRT-PCR`/`RT-PCR`/`PCR`和`target`/`region`之一，标记`rna_utr_assay_region_needs_review`；不把所有UTR都判成非RNA。

两规则互斥优先按上面顺序，只生成复核状态，原始候选、source/job/span和模型输出不改。冻结输入为旧canary-v5已审15项和本轮新鲜holdout已审32项；只以已保存的豆包审核为**代理标签**计算命中失败、命中已通过（复核负担/可能误杀）及漏掉失败。旧15项和新32项本身都是开发/回放集合，不是独立验收；即使两例都被标记，也不得称为修复或更新原13/15、30/32分数。使用单个规则代码对两组一次性离线回放，输出逐组分母和SHA；如误报过多或语义不稳定，不部署。PMC宽范围调用保持暂停，下一次验收必须新鲜样本或独立盲审。无模型调用、无Codex逐记录清洗。

## 离线回放结果与一次显式修订

首版规则严格要求UTR上下文出现完整单词`target`或`region`，[v1回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/rna-review-guard-v1/replay-v1.json)：旧15项命中0/15，旧失败仍漏2；新32项命中1/32，命中的是载体构建体错误，UTR错误因原文用`targeting`而漏掉。这个词形问题在冻结holdout上发现，故第二版把`target`扩成`target|targets|targeted|targeting`，保留其它条件与只标待复核的动作。[v2离线回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/rna-review-guard-v1/replay-v2.json)：

| 集合 | 原代理正确/失败 | v2标待复核 | 标记中代理失败 | 标记中代理通过（可能误杀） | 未标记的代理失败 |
|---|---:|---:|---:|---:|---:|
| 旧canary-v5 | 13/2，共15 | 0 | 0 | 0 | 2（Pdx-1、LOC283507） |
| 新鲜32项 | 30/2，共32 | 2 | 2 | 0 | 0 |

新32项的两个标记分别是`Oct3/4-Klf4-Sox2-c-Myc-GFP`载体候选RNA、`ZIKV-5′-UTR` qRT-PCR靶区候选RNA。v2是看过该holdout词形后的**开发修订**，其2/2只说明可解释地覆盖这两个已知例子；不能把30/32追改成32/32，也不能称为独立通过。旧15项的两种不同类型错误均残留，规则本就没有覆盖它们。[规则代码和全部代理标签分母](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/rna-review-guard-v1/replay.py)保留；没有调用豆包或其它模型。

对冻结32视图**全部**367个接受锚点只做影子运行：其中13个RNA锚点，v2标3个（载体2、UTR1）；已审的2个均为代理失败，另1个载体锚点**未进入32项语义审核**，没有正确性标签。[影子分母及locator回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/rna-review-guard-v1/shadow-all-anchors.json)。因此“可能误杀0”仅指47个已代理审核项目，不能推到其余候选。规则尚未部署，PMC宽范围仍暂停。下一步用与这些样本互斥的来源视图或独立专家盲审核查标记后的误报/漏报，再决定是否把待复核标记作为生产旁路；强类型自动纠错仍不在本方案内。
