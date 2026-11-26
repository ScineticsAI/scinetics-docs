# D2 数据发布实现记录

这份 2026-10-19 核验记录保存旧 D2 的 manifest、READY、读取器和目录布局。当前新数据发布需遵守[数据版本契约](../../../data_lake/design/data-versions.md)。


2026-10-19 只读检查实际目录、manifest/READY/validation 及训练读取源码。未重扫 69B token 本体或重做全量独立血缘审计。

当前课程发布根：`/nas/nas7/AI4AI/experiments/cpt_data/20261017T164300Z_d2_four_stage_v2/`。

```text
四阶段课程发布（181,429,833 卡 / 67,528,458,782 input tokens）
  manifest.json          # schema=scinetics.curriculum.v1，id=d2-four-stage-v2
  recipe.yaml            # P1–P4、路由、seed
  documents.u64          # 入选父文档的逻辑索引
  ends.u64 / chunks.u64  # 累计成本与块范围
  curriculum.u64         # 四阶段块顺序
  static.u64             # 同库存静态对照顺序
  inputs.json / compiler.py
  validation.json / READY.json
  delivery.json / 各专项读取、配置和测试回执
        |
        v parent（路径与 SHA）
全量归层父版：20261017T113300Z_d2_evidence_classification_v2
  manifest.json          # schema=scinetics.d2-training-data.v1
  admission-catalog.json # 分区、证据账本及其引用
  partitions 引用        # 选中行、长度、原 tokens/offsets、稀疏 overlays
  validation.json / READY.json
        |
        v
静态准入版 → D2 v1 → 原 catalog、分片、来源映射与冻结排除
```

| 旧模板条目 | D2 实际实现 | 判定 |
|---|---|---|
| data_versions 固定根 | experiments/cpt_data，版本目录已固定 | 位置不同，保留已有身份 |
| manifest.json | 静态数据与课程各自有 schema、父引用、数量、产物哈希 | 已实现；不是旧模板的同一 schema |
| recipe.json | 初版有 recipe.json；课程使用 recipe.yaml，并被 manifest 哈希绑定 | 已实现配方职责 |
| sampling.json | 父版有 sampling；课程使用 seed、exposure 和五个 u64 索引 | 已实现选择/顺序职责 |
| records/train.parquet | 没有重新物化全量正文，通过原 token 文件、行索引及 overlay 读取 | 有意复用；不是少存了一份训练材料 |
| encoded/manifest.json | 已预编码文件与 tokenizer 由父 manifest 绑定，课程继承 | 没有独立同名目录；编码与运行 packing 要沿实际引用核验 |
| lineage.jsonl | 没有统一同名文件；来源信息分布在父 catalog、分区 source metadata、行映射与 overlay | 可追溯读取位置；不宣称全量科学来源/关系已完整闭合 |
| validation.json / READY.json | 当前课程及归层父版均存在，READY 绑定两者哈希 | 本轮重新计算四个小型元数据文件的哈希，均匹配 |
| owner、创建时间、统一版本字段 | 课程 manifest 无 owner/created_at，使用 id；父版使用 data_version_id/created_utc | 未满足原模板的统一责任与字段要求 |
| 版本 README | 当前课程和归层父目录未有 README.md；说明在现行 D2 策略、delivery 及实验记录中 | 文档位置分散，不能称为旧模板完整落地 |

本轮核对的课程 manifest SHA：`bcdfbca4464d2ed18ba6de46445c5e7f56d0d2fa19850d98e999b1017e855bc2`；父 manifest SHA：`50252d25cc8fa7a4efbf693c0507fcfd547be00e210f6d9f440a12a3607adc1e`。课程 READY 范围为 `data_order_and_reader_not_gpu_training`。发布时 validation 声明合格文档恰好一次、块成本检查和静态/课程多重集一致；这是继承的发布审计，本轮没有重跑这些大规模检查。

证据：[课程 manifest](/nas/nas7/AI4AI/experiments/cpt_data/20261017T164300Z_d2_four_stage_v2/manifest.json)、[READY](/nas/nas7/AI4AI/experiments/cpt_data/20261017T164300Z_d2_four_stage_v2/READY.json)、[validation](/nas/nas7/AI4AI/experiments/cpt_data/20261017T164300Z_d2_four_stage_v2/validation.json)、[归层父 manifest](/nas/nas7/AI4AI/experiments/cpt_data/20261017T113300Z_d2_evidence_classification_v2/manifest.json)、[现行 D2 总说明](../../models/v1/cpt-preprocessing.md)。
