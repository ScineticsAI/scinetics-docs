# 1118 两阶段 SFT 配方

本页是特定 1118、Qwen3.5-9B、260376 词表版本的配方记录，供复核该版本阶段与数据选择。跨模型当前阶段设计见[框架概览](../../../../../development/reference/framework.md#训练框架)；其他模型版本须按自身训练契约确定起点、配比和是否运行 CPT。

第一阶段让新增模态 token 和 ADT、SaProt 两个 adaptor 学会把输入接到已有语言模型，只选答案需要相应输入的性质或结构理解任务。第二阶段从对齐权重接续，解冻语言主干，用本版全部准入任务联合 SFT。该配方用于官方后训练 Qwen3.5-9B 的 260376 词表版。阶段顺序、数据选择与采样默认值已写入[机器可读配方](1118-sft-recipe.json)，供 DATA 生成批计划、TRAIN 实现训练切换。

## 1118 比 1117 增加了多少

| DATA 冻结的候选清单 | 记录或视图 | 输入 token | 监督 token |
|---|---:|---:|---:|
| 1117 九路 | 25,705,482 | 5,086,138,866 | 1,903,499,696 |
| 1118 D18 r1，九路加 MegaScience QA | 26,958,712 | 6,100,209,063 | 2,799,786,607 |
| 增量 | +1,253,230 | +1,014,070,197 | +896,286,911 |

两版使用相同的 264472 词表口径。D18 已冻结候选成员，训练侧准入另计。T44 五路另外发布 40,020,820 条，尚在 D18 r1 清单之外；D18 加 T44 的来源名义合计为 66,979,532 条。SwissProt 名称/关键词、GO 和 Dolci 也有单列候选。各来源的视图可重复描述同一对象，旧词表计数不能直接当作新版 token 预算。[1117 九路清单](../../../../experiments/maps/T51-sft-eval-l4-delivery-20261117/tickets/03-consumer-handoff/freeze-20261117-r1/candidate-manifest.json) · [1118 D18 冻结清单及待准入项](../../../../../scratch/agents/night-plan-20261118/D18-frozen-inputs-r1.json) · [扩量来源及规模](../../../../../experiments/20261118-sft-validation.md)

## 对齐任务与三路已重编码输入

| 1118 来源 | 对齐阶段 | 完整 SFT 阶段 | 选择依据 |
|---|---|---|---|
| AqSolDB 实测性质，26,856 行 | 只选同一 L4 行已绑定真实 ADT 特征、原子位置和原回答的样本 | 按正式配比使用准入行，有绑定的行保留特征 | 例如根据分子表示回答实测溶解度。仅有文本的样本能监督回答，但不能训练 ADT 投影。 |
| T55 蛋白结构理解，待同版准入 | 选有真实 SaProt 特征、最终残基位置，且回答依赖结构的样本 | 加入同一批已准入结构理解行 | r5 的结构描述视图可作为候选。坐标或序列标注本身不能给 SaProt 投影提供训练信号，单凭序列可回答的名称、关键词问答不进入对齐池。 |
| GSM8K，7,473 行 | 跳过 | 纳入正式配比 | 保留数学推理监督。 |
| NoRobots，9,500 行 | 跳过 | 纳入正式配比 | 保留通用指令监督。 |

2026-11-19 16:16 JST，H 端实读通过的新版**文本**快照合计 43,829 行、6,611,089 个输入 token、3,295,345 个监督 token。该快照包含上表三条文本来源。ADT 和 SaProt 都仍缺可交给本配方的逐行特征绑定，因此当前可组成的双头对齐批为 **0**。T17 当时仅放行这三路用于该次训练，T65 随后按同一范围重编码。完整第二阶段另以 D18 为候选来源，需绑定本版逐路准入清单及采样预算。[T17 运行范围](../../../../experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/17-d18-9b-science-night/ticket.md)[三路源行清单](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/data-reencode-source-plan-3089.json) · [H 端文本读取回执](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/data-reencode-h-reader-r1.json) · [双路交接](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/ticket.md) · [SaProt 逐行核对](../../../../experiments/maps/T55-biomatrix-sft-raw-construction/tickets/03-handoff/t65-row-binding-readonly-20261119.json)

## 阶段一 · 对齐

- **取数。** 各路沿冻结顺序取行，每路先取相同条数，以上述两路中较小的准入行数为上限，各路内部不重复。批计划须满足每个全局更新两头都有真实位置；按可组成的完整批确定最终行数，余量留给第二阶段。1∶1 是本版按结构样本数设的初始配比，各路实际输入和监督 token 另计。沿用生产者最终 assistant 回答的监督区间。
- **训练参数。** 冻结 Qwen 语言主干、视觉塔和原有词表行。输入 embedding 只开放本阶段有效输入实际出现的新增模态 ID，输出头只开放原 assistant 标签实际出现的新增模态 ID。两侧分别按 token 身份选行，排除 PAD、保留符号和被忽略标签。官方权重已有 248,320 行，其中只命名了前 248,070 行；按矩阵追加起点选行会漏掉复用空位的新增符号。冻结行也须免于 AdamW 权重衰减。两组 adaptor 均参与更新；SaProt 和 ADT 提供冻结的预计算特征。[初始化回执](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/01-official-expanded-init/expanded-init-receipt-v260376.json) · [词表契约](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/vocab-v260376/contract.json)
- **切换条件。** 对齐计划消费完，分别记录两侧新增 ID 的实际覆盖、两头有效样本和监督 token、两头实际参数变化及冻结行保持情况。只有输入模态符号而回答全部是原词表时，输出侧新增行正例覆盖记 0。保存完整阶段末 checkpoint 和下一阶段起点。这个条件确认对齐训练已执行，能力收益由原定评测独立衡量。

## 阶段二 · 完整 SFT

从阶段一末的模型和两个 adaptor 权重开始，解冻 Qwen 语言主干、完整输入 embedding 和输出头，继续训练两个 adaptor。Qwen 视觉塔与外部编码器维持冻结。原计划若要更新 **SaProt 编码器本体**，需要单独绑定在线前向和相应的训练输入，当前缓存接口只支持训练 SaProt adaptor。[模型接线](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/sft/model.py)

第二阶段以 D18 为候选底表，DATA 按任务列明已准入、待重编码或继续暂缓的范围；T44、SwissProt、Dolci 作为另列增量逐路决定。沿用各任务现有准入与暂缓范围。TRAIN 与 DATA 在 260376 词表的正式清单中固定各路输入、监督 token 及目标曝光；同一文本在三路子集和正式清单中只按对应来源计一次。完整阶段的分母以该正式清单为准，目前待定。AqSolDB 已绑定的行以带特征形式出现一次，新增准入的蛋白结构行并入清单；阶段一用过的行在本阶段再次曝光，分阶段记账。按正式清单约定的各路曝光配比组批，分散安排两类结构行，使每个全局更新满足现有双头约束。若实际结构行数不足以覆盖全部批次，公布可组批数和缺口，完整训练保持待执行，不能用反复复制少量结构行或跳过通用样本来填齐。

阶段交界按新参数组建立第二阶段优化器与学习率计划；阶段内断点则恢复同阶段的优化器、调度器、随机状态和下一批游标。每阶段公布计划与实际的各来源行数、输入及监督 token 和双头覆盖，比较单阶段基线时匹配两阶段合计曝光。[既有读取与恢复接口](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/sft/README.md)

**执行状态。** 本页是 L4 配方定义。DATA 仍需交付完整第二阶段的同版准入清单、绑定两路真实特征的冻结行清单及两阶段批计划，TRAIN 仍需实现阶段一按行冻结与阶段切换。当前训练入口从首步即开放语言主干，T65 训练维持暂停。[现有训练入口](../../../../experiments/maps/T65-1118-dual3d-sft/tickets/02-dual3d-launch/sft/train.py) · [执行合同](../../../../experiments/maps/T65-1118-dual3d-sft/run-plan.md)
