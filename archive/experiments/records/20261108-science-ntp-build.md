# 四领域科学 NTP：五小时构建与验收

状态：**限定范围交付完成：DATA_READY_TOKENIZER_BOUND_CHECKPOINT_PENDING，独立审计PASS_SCOPED；实际模型与训练器绑定、人类科学验收仍待完成。** 用户于2026-11-08授权用五小时构建科学NTP数据，沿用已评审方案。窗口为04:15:09–09:15:09 UTC，独立审计agent `/root/science_ntp_review` 每600秒复核。此前只做方案；本轮授权构建L3/L4，不启动模型训练。

本轮优先四域合格知识与可扩展批次准入，不把少量技术样本作为全量任务完成。蛋白质、小分子、DNA、RNA均需明确原文解释与注释范围；不足标partial。以已有L1/L2为输入，新建隔离namespace，不修改55个原处理组、评测保护集或通用retention发布，不删除原件。

## 最终交付

观察时间：2026-11-08T09:01:52.115427+00:00。交付为四域科学普通causal NTP数据，未启动训练、未删除原件、未改原55组生产数据或旧retention发布。

| 产物 | 实际范围 | 正本 |
|---|---:|---|
| L2隔离字段证据 | 411,749行 | [fields.parquet](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l2/document-evidence/science-ntp-research-v1-r2/fields.parquet) |
| L3已准入知识文档池 | 109,486条，392,829,234文本token | [L3 manifest](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l3/science-ntp-research-v1-r2/manifest.json) |
| L4实际选入 | 65,882文档，65,889连续独立序列 | [验收说明](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l4/science-ntp-research-v1-r2/README.md) |
| 训练/验证有效loss token | 99,984,047 / 2,036,826 | [L4 manifest](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l4/science-ntp-research-v1-r2/manifest.json) |

[当前数据交付指针](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/SCIENCE_NTP_DATA_READY.json) · [限定交付回执](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l4/science-ntp-research-v1-r2/release.json) · [独立最终验收](/nas/nas8/users/wzc/audits/science-ntp-build-20261108/audit/final-acceptance-r2.json) · [知识主题与来源画像](/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108/l4/science-ntp-research-v1-r2/coverage-profile.json)。v1保留为已验证但被范围修订取代的父版本，不激活；r2只移除一篇新增范围HOLD，保留文档的原文与token载荷逐项不变，L3/L4再次完整验证。

| 主域 | train有效token | validation有效token |
|---|---:|---:|
| protein | 29,999,994 | 612,188 |
| small_molecule | 29,999,295 | 612,180 |
| dna | 19,984,862 | 406,740 |
| rna | 19,999,896 | 405,718 |

实际train序列长度桶的loss权重为≤2K 10.46%、2–8K 33.62%、8–16K 50.97%、16–32K 4.95%。这与初始软目标25/45/25/5有偏差，8–16K占比更高；不复制或串接短文来凑长度。声明扫描范围内literal表示占总loss 2.39%，不当作穷尽识别。train正文/原生注释实际为83.83%/16.17%；独立条件观测与纯表示流尚未构造。

全部181,621条冻结评审输入精确一次对账通过；候选视图194,695、去重候选193,487，与最终L3准入量分别计数。未选入模型评审范围的低置信正文及重复父对象视图继续HOLD，不把完成模型评审叫作科学验收。

验收包括全部候选源字段回放/原L2锚定、所有13版逐案override和已知范围项零入选、source/text与typed split keys、选中原文官方HF全encode/decode、65889条序列reader/offset/hash/label/EOS/128overlap/目标唯一、混合顺序、EOF/空split、损坏与mask反例。源内化学公式/电荷一致性不证明Name/Definition真值；独立有界AI审阅也不包装成人类专家或总体真值置信区间。未发现冲突不等于事实正确，失败的语义critic扩扫已停止，只纳入独立逐案确认项。

已冻结官方Qwen3.5-4B tokenizer revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`及官方LICENSE；无chat包装，不生成SFT问答或合成CoT。实际后训练checkpoint/embedding/训练器及混合注意力SSM状态重置仍待绑定核验。没有科学推理增益、通用能力保留效果或完整无污染结论；benchmark只覆盖冻结引用与声明通道，语义/同源序列/化学scaffold完整隔离尚未证明。

## 协议与身份

- [冻结执行协议](/nas/nas8/users/wzc/audits/science-ntp-build-20261108/protocol-v1.json)；运行/独立审计位于同目录。
- 代码：`/nas/nas8/users/wzc/code/scinetics-data/ops/science_ntp_v1`。
- 数据：`/nas/nas3/users/wzc/datasets/science-ntp-v1/20261108`。
- tokenizer比较起点为官方Qwen3.5-4B冻结revision；实际后训练权重未绑定。技术数据交付与模型绑定分开，不能冒称训练效果或完整模型ready。
- 延续node-3/7/12/16空余资源授权，CPU优先靠近数据；网络仅有界元数据/许可核查，沿用≤1TB约束，不下载巨大原库。

## 当前事实

已读冻结库存、原L2证据和现有L1实际schema。发现Swiss-Prot旧目录已迁移至v3，绑定实际v3；PMC L2 v1.1保留机械转换proof及独立抽查final，部分不存在旧verification.json，须结合具体回源而非沿用文件名假设。PMC逐记录有许可metadata，可按许可allowlist筛选；核酸原件权限不修改，使用已验L1。

## 05:56 UTC 运行检查点

已抽取194,695个候选视图，按doc_id去重为193,487篇/条候选。其中新增核心论文43,949篇，补充DNA/RNA解释性知识；原生注释包括Swiss-Prot、ChEBI、Ensembl转录本与基因位置卡片。候选数量不是准入量，也不等于独立分子或生物实体数。

- 1,301个候选文件的独立源字段/文本回放全部PASS；193,487个候选的既有L2原生字段或身份关联全部PASS。回放不证明科学结论正确。
- 冻结benchmark保护屏完成，10,504个候选视图命中保护或重复风险；短文本保护通道经独立反例验证。仅覆盖已冻结参考集及明确声明的通道。
- 候选编码缓存约676.85M token，尚未作为L4发布。低信息、未审、非可逆编码、许可不符、撤稿/关切及限制范围命中均不直接准入。
- 181,621条独立评审输入已冻结；node3上8个单GPU分片执行只读27B分类推理，依据原文摘录判断主要领域、知识用途和内容范围。不是专家事实认证，也不修改学习文本。
- 独立审计每10分钟持续运行，已要求隔离两个不符合基础知识构建范围的论文parent及其全部别名；只记录ID和非操作性原因。
- 首个技术样包正在构建，随后核验官方tokenizer参考编码、单次shift、EOS、padding、重叠上下文、独立序列状态与恢复游标。实际模型checkpoint和训练器仍待绑定。

L2会被实际使用：既有L2负责来源、实体/原生表示锚定；本轮增加隔离的文档字段证据补充视图，连接L1字段及独立回放凭证。不会要求每句话先变成知识图谱，也不会修改原L2正本。

## 06:30 UTC 运行检查点

修正规则后的首个L3技术快照为22,390条、77,120,602个文本token；它只覆盖当时已评审部分，其余HOLD，并非本轮最终准入量。已完成约67,520/181,621条独立输入的模型筛选。

修正版L4技术样包为2,887条文档/序列、5,095,869个有效loss token。生产侧官方HF参考编码/解码全回放和独立审计读取均通过，包含首token、padding、单次shift、EOS、重叠目标一次归属、EOF与空split恢复、文件hash与冻结混合顺序反例；训练集32K窗口loss份额4.568%。这是格式合同试包，尚未应用随后新增的所有源质量隔离，不能作为最终发布。

独立抽样确实发现了源内名称/定义或科学类型矛盾、显式聚合物混入小分子、近空定义，以及不属于本轮范围的配对序列记录。统一冻结版本化override，以doc_id和parent隔离全部视图，不改原文。RNA原生描述进一步按HGNC/Rfam证据准入；其余未闭合的描述来源HOLD。原生卡片与机制性解释正文分别统计，不把源curated状态当作每条声明均有实验支持。

上游CommonPile固定revision的17个LFS文件hash与既有归档回执均匹配。当前旧压缩包路径多已不可用于重新hash，不能宣称本轮重新核验了全部ZIP；已有L1当前字段/文本的完整候选回放与冻结转换proof是本轮回源依据。原件、本版生产数据与模型权重均未由本轮删除或修改。

初版配方采用70%说明性正文/30%原生配对注释的软目标；成熟方案中独立条件观测10%和纯表示0–5%尚无单独准入流，这部分预算暂给正文。实际比例逐域报告，不把正文中的测量叙述伪计为独立观测卡，不用重复曝光填槽。四域目标30/30/20/20、32K窗口loss≤5%及声明范围内原生表示跨度门禁继续保留。

最终链已托管：等待全部分片对账，再新建L3、构建目标100M train token的L4、独立全量回放并生成待审包。只有最终独立审计后才登记限定范围的数据合同状态；实际checkpoint仍pending。

## 验收要求

全量来源/字段/文本守恒、稳定parent去重与保护划分、按风险质量批次独立审计；实际token、长度、表示跨度占比、源/领域曝光分别统计。NTP不用chat模板，shift一次，padding/重叠上下文不监督，人工EOS单列；L4独立回读、恢复与反例通过才发布限定范围。后续填入实际数量与限制，不以规划数字替代成果。
