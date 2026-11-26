# 蛋白质结构预测 DPO / GRPO 的历史实验记录

这里是 2026-10-26 至 2026-11-03 这条研究线的逐次实验正本：协议、运行回执、失败与修订过程都按原样保留。2026-11-03 已归档，**当前结论和待办只在 [DPO / GRPO 有效结论与待办](../records/20261103-structure-dpo-grpo.md) 维护**。这些页面中的“进行中”“今晚”“未启动”等说法，只代表写入时的状态。页内链接到 `/nas/nas8/users/wzc/experiments/`、`code/` 的原始产物，路径已按新位置修正过。

| 记录 | 内容 |
|---|---|
| [20261026-esmfold-preference](20261026-esmfold-preference.md) | ESMFold 候选排序器 DPO 首轮：文献调研、多维打分工具、60 条固定 benchmark，结果为负。 |
| [20261026-esmfold-scaling](20261026-esmfold-scaling.md) | 文本和图像领域 DPO 数据量调研；85 万对模拟对照；ESMFold 真实候选扩充采样。 |
| [20261027-esmfold-dpo-design](20261027-esmfold-dpo-design.md) | ESMFold 续轮设计：打分与排序策略、10 小时夜间实验、20 epoch 长程训练。 |
| [20261028-esmfold-diversity](20261028-esmfold-diversity.md) | ESMFold 训练序列覆盖扩充，以及采样停产的根因诊断。 |
| [20261029-tm-reward](20261029-tm-reward.md) | TM 奖励模型设计、百万候选生产、u076000 三臂 DPO、medoid@32 部分结果。 |
| [20261029-adt-grpo](20261029-adt-grpo.md) | u076000 GRPO 框架、训推一致性、无 GT 打分器 readiness 实测。 |
| [20261101-adt-inference-acceleration](20261101-adt-inference-acceleration.md) | SGLang 采样适配：十小时试验与 300 条三臂确认。 |
| [20261101-decode-pipeline](20261101-decode-pipeline.md) | Euler50 解码、AR 先落盘再分批解码，以及生产切换。 |
| [20261102-family-dpo](20261102-family-dpo.md) | 18 万条序列的 A/B/C/D 偏好表、β 消融、极值配对版 benchmark、社区加速调研。 |
| [20261103-adt-dpo-algorithm](20261103-adt-dpo-algorithm.md) | DPO 损失变体对照（长度归一化、标签平滑、ODPO、DPOP、来源权重）。 |
| [20261103-dpo-speed](20261103-dpo-speed.md) | DPO 训练加速：GDN 快路径、物理 batch、reference 缓存。 |
| [20261103-native-positive-dpo](20261103-native-positive-dpo.md) | T11-67 上实验 PDB 结构作正样本：数据构造与回环 TM 审计。 |
| [20261103-afdb-silver-dpo](20261103-afdb-silver-dpo.md) | T11-67 AFDB 20,000 条 × 8 候选采样协议与跨域部署。 |
| [20261103-native-grpo](20261103-native-grpo.md) | T11-67 GT 奖励 GRPO 分支（G0/G1）的实现与工程试验。 |
