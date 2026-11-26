# v1 架构设计

状态：设计中；最新基线选择 Qwen3.5-4B 后训练模型系列，实际权重 revision、结构编码器和完整配置待冻结。以下列出已有依据及待确定项，不将历史 9B 或 2B 配置直接作为 v1 实际导出配置。

| 设计项 | 已有依据 | v1 待确定项 |
|---|---|---|
| 基座与规模 | 既有 [v0 架构](../../../models/v0/architecture.md)仅核验 9B step11688；训练候选沿用 Qwen3.5 相关工程经验 | Qwen3.5-4B 后训练 checkpoint revision 与完整配置 |
| 科学词表和 reserved token | [v7 保留 token 对齐](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T163437Z_qwen-2b-reserved-vocab-v7.md)保存 CPU 扩词表、旧行与 token ID 核验 | 最终 tokenizer、词表映射、特殊 token 与哈希 |
| embedding / head 绑定与预热 | [v14 词表预热对照](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T234019Z_qwen-2b-domain-warmup-ab-v14.md)、[v21 配对 NTP](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261019T023500Z_qwen-2b-v14-paired-ntp-v21.md)及 [TR-004](../../../models/v1/training.md#tr-004词表预热与仅新增行训练) | 绑定方式、可训练行集合及逐行冻结验收 |
| 分子、蛋白结构表示 | [v0 技术说明](../../../models/v0/architecture.md)记录既有离散结构表示 | 是否更换 3D tokenizer、编码器版本和重构验收指标 |
| attention / packing 接口 | [训练工程要求](../../../models/v1/training.md#tr-002packing-的语义必须写入-plan) | 连续或样本隔离语义，以及实际 GPU 后端验证 |

词表预热的收益证据和局限见 [跨实验结论汇总](/nas/nas8/users/wzc/code/AI4AI/memory/slow/cpt/20261019_recent-experiment-conclusions.md)。仅新增行预热仍是候选；本页没有证据支持将其写成已验证最优方案。3D tokenizer 若另行重设计，应链接独立实验记录并登记数据、损失和几何重构指标，当前不编造实验结论。

正式冻结时记录 base/config/tokenizer/编码器身份、代码提交和校验回执，再登记具体 v1 产物。

## 起点选择

当前采用[两阶段实验基线](../../experiments/records/20261109-science-transfer.md)中的 Qwen3.5-4B 后训练起点；准确 revision 尚待登记。旧 Base/后训练对照不是本轮已冻结实验。原生词表、扩词表映射、绑定方式和新增行初始化仍需独立核验；模型名或已冻结 tokenizer 不替代实际训练权重的身份绑定。

## Agentic RL 执行框架

2026-11-02 将 Agentic RL 纳入 v1：SFT 后的策略模型通过工具调度器与环境进行多轮交互，接收观察并产生下一步动作；终止轨迹经验证器和奖励计算后用于策略更新。工具 schema、环境重置、上下文和执行预算待冻结；参考策略、价值模型或奖励模型是否需要取决于待选算法。该执行闭环不等于更换语言模型主干，详见 [Agentic RL](agentic-rl.md)。
