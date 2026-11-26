# D1-SFT 样本与 token 存储方案

**状态：方案已记录，待评审、未执行。更新：2026-10-31 UTC。** 用户本轮仅要求将方案写入文档；本文不授权数据转换、编码、迁移、删除、性能测试或训练。建议采用**未编码样本 Parquet + Zstd，训练 token 分片 uint32 二进制数组 + uint64 索引 + SFT 监督范围**。格式选择不改变样本准入状态，也不表示 D1-SFT 已发布。

与现状相比，拟将 JSONL 候选整理为可筛选的结构化样本正本，沿用历史 token 数组与索引分离的读取方式，并补齐 SFT 监督与样本边界信息。已有 Arrow 产物不因本方案自动转换或淘汰。准入与发布仍遵循[数据版本契约](../../../../../../data_lake/design/data-versions.md)及[编码阶段入口](../../../../../../data_lake/04-training-delivery/README.md)。

## 当前存储与证据边界

以下为2026-10-31查阅现有文档、代码和指定产物所得，不代表全盘所有训练数据均采用同一格式。

| 对象 | 已观察到的格式或实现 | 边界 |
|---|---|---|
| 新 D1-SFT 未编码候选 | 抽查 ChEMBL 构造目录的 `parts/part-000001.jsonl`，字段含 `sample_id`、`parent_group_id`、`instruction/input/output`、来源定位、答案证据与问题码；问题账本另存 JSONL | 只确认该构造产物；未完成训练准入 |
| 新 D1-SFT 编码发布 | 第06层没有本版正式 token 发布回执 | 不把历史编码资产当成本版成品 |
| 历史 D1/CPT 读取器 | token 为小端 `uint32`，offsets/筛选行号为小端 `uint64`，长度为 `uint32`；NumPy mmap读取，可复用原分片与稀疏替换数据 | 返回训练样本时转换为 `int64`；旧 CPT 的全位置监督不能直接复用于 SFT |
| 已有另一条 SFT 编码实现 | Parquet输入，生成 `input_ids/attention_mask/labels`，通过 Hugging Face Dataset `save_to_disk` 保存 Arrow 数据集 | 说明已有实现路径，不证明新 D1-SFT 已按此编码或验收 |

指定来源：[候选分片](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/parts/part-000001.jsonl)、[2026-10-30构造最终回执](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/final-receipt.json)、[历史读取器](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data/d2.py)、[SFT编码实现](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data/sft.py)。最终回执记录21,910,733条候选、训练准入数0，属于该次构造的时点结果；当前构造状态以[第05层](../../../../../../data_lake/03-tasks-samples/README.md)及后继验收为准。

token是整数ID，不是原文或embedding。磁盘上的整数类型与训练张量类型分别选择。历史扩展词表约264,472项，不能直接用仅有65,536个取值的`uint16`保存；每个未来编码版本还需独立检查最大token ID，而非假定词表永远不变。

## 拟采用的存储分层

| 层次 | 建议格式 | 保存内容与作用 |
|---|---|---|
| 未编码逻辑样本正本 | Parquet + Zstd | instruction/input/output或结构化messages、稳定样本ID、父对象/隔离组、split、来源/任务、答案证据与质量状态；用于筛选、审阅和重新编码 |
| 模型专属训练token | 未压缩、不可变分片 `tokens.u32` + `offsets.u64` | uint32连续token载荷，uint64定位每条样本；便于直接切片和内存映射 |
| SFT监督信息 | 多个答案token区间，或紧凑loss mask | 记录哪些位置参与监督；根据任务选择具体表示，不能丢失多轮边界 |
| 血缘与版本信息 | Parquet元数据侧表 + 小型JSON manifest | token行到样本ID的映射、来源、tokenizer/模板身份、文件哈希、统计和发布范围 |
| packing与采样配方 | 独立索引及manifest | 样本顺序、切片、pack边界、来源配额、随机种子与恢复位置；复用token载荷 |
| 冷备份与本地缓存 | 分片压缩归档；读取前解压到缓存 | NAS保留完整登记资产，训练节点按需缓存工作集；避免每个版本复制全量token |

Parquet适合压缩和按字段筛选；未压缩Arrow IPC适合内存映射，已有Arrow读取若满足要求可以继续使用。Apache Arrow官方说明了两者的空间与映射差异，见[格式说明](https://arrow.apache.org/faq/)。二进制载荷与索引分离也与Megatron的设计方向一致，但本项目自定义文件**不等于**兼容Megatron的`.bin/.idx`协议；若更换训练框架，需要单独适配并验收。[NVIDIA数据集接口](https://docs.nvidia.com/megatron-core/developer-guide/latest/api-guide/core/datasets.html)

## token与监督的表示约定

以下是待实施的布局建议，文件名不代表已经存在的产物：

```text
encoded/<encoding-version>/
  manifest.json
  shard-00000/
    tokens.u32          # 小端连续token ID，4字节/token
    offsets.u64         # N条样本对应N+1个token偏移
    supervision.*       # 答案区间或mask，格式在manifest中声明
    samples.parquet     # 行号、sample_id及血缘映射
  packing/<recipe-id>/  # 配方索引，不复制token载荷
```

`offsets`的单位明确为token个数，不是字节；首项为0，末项等于分片token数，单调且与样本数匹配。源文件使用显式小端类型，不能依赖主机默认字节序。样本到分片行号、原文及证据的映射必须保持稳定。

通常只持久化一份token载荷与监督范围。在读取时生成训练所需的`labels`，非监督位置设为`-100`；根据长度和packing规则生成attention mask。这一方案适用于标签等于相同位置输入token、由训练器完成causal shift的常规SFT。必须明确shift由谁执行，避免重复移位或错位；若标签与输入不同、存在逐token权重或其他目标，需保存相应独立字段，不能强行从输入重建。

多轮对话可有多个监督区间，不能仅保存一个答案起点。区间建议用样本内半开区间`[start, end)`；模板控制token、EOS、工具调用和工具响应是否监督，都需由模板规则明确，并在**最终编码后的token位置**确定。uint8 mask实现简单，位打包更省空间但增加解码步骤，具体选择待评审与验证；两者不是必须同时保存。

对10亿token，uint32载荷为4 GB，int64为8 GB；额外uint8 mask为1 GB，位打包mask约0.125 GB。这里GB=10⁹ B，仅为理论载荷，不含索引、元数据、文件系统开销及压缩收益。N条样本的uint64 offsets需要`8×(N+1)`字节。答案区间的空间取决于区间数。尚未测得本版压缩率或吞吐提升。

## 训练读取与packing建议

- NAS保存完整分片，训练节点本地NVMe按容量缓存当前和后续工作集，提前预取；按文件哈希共享节点内缓存，避免每个rank重复下载或解压。
- 初始分片大小候选为1–4 GiB，尚未确定最优值。避免大量小文件，也避免只能整体解压的超大训练文件；压缩冷备份应按分片恢复，而非在随机取样时反复解压整库。
- 保留样本级token，另存确定性的packing/采样索引。改变序列长度、配比或顺序时优先重建索引；改变tokenizer、模板、监督规则或截断规则时生成新的编码版本。
- 在既定采样分布下尽量提高读取局部性，不能为了顺序I/O擅自改变课程、来源配额或曝光顺序。manifest记录shuffle方式、种子、epoch、并行布局及恢复位置。
- mmap利用操作系统页缓存，不能保证NAS上的随机访问高效。应结合本地缓存与预取判断；NVIDIA也明确要求按文件系统比较mmap行为，见[规模化数据加载说明](https://docs.nvidia.com/megatron-core/developer-guide/latest/user-guide/data-loading.html)。

packing必须区分连续上下文与样本隔离两种目标。EOS不会自动清空注意力或模型的历史状态；如采用隔离模式，应保留样本边界并向实际后端提供所需位置/序列边界信息。Qwen3.5的混合注意力实现尤其不能仅凭EOS或普通二维mask宣称隔离成功。既有约束见[训练要求TR-002](../../../../../../models/v1/training.md#tr-002packing-的语义必须写入-plan)。存储方案不替代模型和kernel层面的隔离验收。

## 实施前需明确及验收的内容

实施须另行获得用户指令；以下仅记录未来的完成条件，不启动测试或转换。

1. **冻结输入与契约**：先形成通过准入的样本清单，再冻结schema、tokenizer文件及哈希、词表范围、模板、EOS/PAD、监督规则、截断、split和编码器版本；候选格式转换本身不提升READY状态。
2. **证明内容与定位正确**：JSONL到Parquet转换需核对逐字段内容、类型和样本ID；token/offsets/mask计数及边界闭合；编码结果、labels和监督token与参考编码器一致。逻辑等价不等于原JSONL逐字节相同，若要求字节恢复还需保留原字节归档。
3. **证明训练语义与恢复正确**：验证padding、shift、多轮监督、packing边界、分布式样本分配及断点续训顺序；记录样本数、有效token、监督token、截断和重复曝光分母。
4. **再决定性能参数**：在相同样本、顺序和训练配置下，确认分片、缓存和预取满足空间与读取预算；关注数据等待、实际训练吞吐、CPU/RAM/NAS流量、缓存冷热及尾部延迟，不仅比较文件大小。本方案暂无这类实测结论。
5. **发布与替换分开验收**：新格式通过内容、读取和恢复检查后才能发布。旧产物的删除或消费者切换属于另一步操作，仍受[数据保护规范](../../../../../../CONTRIBUTING.md#数据清理与实验依赖保护)约束；本文不构成删除许可。

本次仅保存设计及入口，未生成Parquet/token产物，未改读取器、训练配置、现有数据或运行任务。
