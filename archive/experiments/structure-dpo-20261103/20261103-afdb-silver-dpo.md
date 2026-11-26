# T11-67 在 AFDB 序列上的 8 候选采样与负样本构造

**状态（2026-11-03 13:32 UTC）：跨池采样运行中。** 已冻结 20,000 条 AFDB v4 序列、20,000 个不同 l2 family，三个长度段 80–160/161–300/301–500 分别为 6,667/6,667/6,666 条；每条以 T11-67 EMA 采样 8 个模型候选。原 H100 27 分片在用户要求释放 node-7 后迁移：已完成的 277 条保留，node-12/node-16 各 8 卡继续原 16 分片，未处理的 7,868 条改在 Pro5000 的 18 张空闲卡上采样。node-7 已释放；Pro5000-1 当时没有空卡。13:29–13:31 UTC 的两域监控快照合计处理 1,977/20,000 条，其中 1,917 条通过回放及产物检查、60 条剔除；这不是最终合格库存。当前没有本轮 AFDB 数据的 DPO 训练或下游收益结论。

这是一轮与[实验 PDB 正样本试验](20261103-native-positive-dpo.md)相连但来源语义不同的探索性数据构造。AFDB 序列源自真实蛋白条目，而本实验所用 AFDB v4 参考**结构是预测结果**；相对它计算的 TM 是伪参考分数，不是相对实验 PDB 的真值。AFDB 正样本与实验 PDB 正样本分开统计、建表和训练对照，不合并为一种监督标签。T11-67 的已有 CAMEO/CASP 同家族与精确条目暴露仍须单独审计，不能据此宣称封存 benchmark 泛化。

选池复用此前 `adt-dpo-million-20261029/source-batches/*/admitted.json` 的 AFDB 真实序列、来源 ID、参考 PDB 哈希、FoldComp 地址和 pLDDT，以及 `adt-family-sampling-20261031/family-map.json` 的 family 映射。381 个来源批次中，长度 80–500、平均 pLDDT≥90 且有映射的序列覆盖 107,494 个 l2 family；每个 family 优先保留参考 pLDDT 较高的条目。按长度段各抽 8,000 条作相似序列筛查，24,000 条中 18 条满足对既有 309 条 benchmark 的 MMseqs 排除规则（identity≥0.3、max(qcov,tcov)≥0.8、E≤0.001），随后每段分别取 6,667/6,667/6,666 条。最终 20,000 条同时具有 20,000 个不同 l1 和 l2 family；family_size为单条/2–9/10–99/≥100的条目分别有3,231/5,434/7,270/4,065条，平均参考pLDDT为92.84。这只是现有 family 映射与该规则下的覆盖，不证明完全无远缘同源或未进入 T11-67 早期训练。冻结清单与原始搜索记录在 H100 NAS `/nas/nas8/users/wzc/experiments/adt-dpo-afdb-20261103/manifest-afdb.json`、`selection-audit.json`、`afdb-screen-hits.tsv`。

采样协议沿用 T11-67 EMA u098000，checkpoint SHA256 `79ea1760a2b2eaefacdddc4e786be0411122148eae261da8ba1a130e538791db`；策略 FP32、温度0.5、ADT Euler50/tau0、固定残基对应 TM、逐条回放概率一致性门槛最大/平均绝对差≤0.15/0.025。AFDB 参考结构先编码为 ADT token 再解码，其回环结构作为 silver 正样本候选。8 个模型候选中，负样本须几何检查通过、相对参考回环 TM 差至少0.05、相对 AFDB 参考 TM≥0.40；优先在差值≤0.20者中选差值最小的困难负样本，若无则选满足其余条件的最近负样本。仅当 silver 回环结构几何合格且其 TM 不低于模型最佳候选 TM−0.02 时配对。所有相对 AFDB 的分数、负样本索引和拒绝理由保存，配对标为 `pilot_only_not_train_ready`，不能直接当实验 GT 的 DPO 结论。

3 条 H100 小批量覆盖 114/269/354 残基，3/3 完成、3/3 通过候选哈希、形状、有限坐标和回放检查，也均得到符合规则的负样本；银参考回环 TM 为0.9856/0.9934/0.9951，所选负样本 TM 为0.9108/0.9388/0.9411。Pro5000 独立环境再用3条小批量验收，3/3结构与回放通过，其中2条有合格负样本、1条保持无配对。小批量只验证接口，不估计全池产率。

原清单由 `SHARDS-afdb.json` 分为27片，每片740–741条，按长度平方平衡（最大/最小负载比1.00012）。`LAUNCH-afdb.json`记录原27/27启动回执，后因资源调度计划停止，保留0–10分片已完成的277条并冻结其`progress.json`哈希。11–26分片由node-12/node-16各8卡以`-retry1`续跑；余下7,868条按长度平方负载重新分成18个Pro分片（437–438条）。Pro5000-2 GPU5–7、Pro5000-3 GPU1–7、Pro5000-4 GPU0–7共18张卡均已启动且有实际进度；Pro5000-1无空卡。跨域T11-67权重、ADT工具、序列编码器、TM-align、参考文件及manifest在Pro端核验；Pro输出位于其NAS4 `/nas/nas4/users/wzc/adt-dpo-afdb-20261103/experiments/`，不可把相同路径的H100 NAS当作它。迁移清单在H100实验目录`pro-transfer/TRANSFER-PLAN.json`，节点分配与回执分别在`PLACEMENT-pro.json`、`LAUNCH-pro.json`。

加速仅使用已通过本轮条件检查的Euler50，并将9次独立TM-align评分并行：在同一试样中串行约0.90秒、8线程约0.17秒，三条小样本的分数差约3×10⁻⁸。旧u076000 SGLang适配和分阶段批解码虽有收益，本轮T11-67/温度0.5/AFDB正样本路径未做数值等价验收，故没有热切换。长链仍有少量采样/回放不一致被剔除，原始诊断文件保留，不能放宽门槛换产量。

两域分别每5分钟监控：H100 `MONITOR-afdb-h100.json`、Pro `MONITOR-afdb-pro.json`，Pro异常失败最多自动重试2次，显式停止不自动复活；`monitor_afdb_mixed.py`由node-12 CPU托管。全部分片完成后，它会从Pro NAS4同步产物到H100 `pro-import/`，用`finalize_afdb_mixed.py`核验20,000条目标唯一覆盖、哈希、张量与偏好规则，写`SUMMARY-afdb-mixed.json`和`pairs-silver-hard-afdb-mixed.jsonl`；完成回执尚未产生。旧`finalize_afdb.py`只适用于未迁移的27分片原计划，不用于此次混合结果。
