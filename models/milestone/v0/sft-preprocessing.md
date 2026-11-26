# SFT 预处理：源记录到监督编码与训练曝光

依据：2026-10-16 [DATA.md](/nas/nas8/users/yjx/scinetics-docs/DATA.md)第6节。
本页分开通用底座、首批核酸、GUE/BEACON 续训与后续专项。
本轮没有重新处理数据、编码或执行训练。

## 1. 冻结来源与阶段

| 来源 | 冻结身份或用途 |
|---|---|
| BioMatrix-SFT 七子集 | revision `846118569f08c0f58006d0a5f2956f62d651a5be` |
| MegaScience | revision `8df5586005374acba25aecc4f5469ce30fec605c` |
| 首批 DNA/RNA | D01、D03、D04、R01、R02、R03；专用核酸 token |
| 新 GUE/BEACON | step11688 续训；明文核苷酸＋任务 JSON 答案 |
| 后续专项 | 独立版本与模型分支，不反计入 step87951/step11688 历史用量 |

原始源行位置统一见 [SFT 路径索引](../../../archive/data/training-history/v0/sft/paths.md#公开-sft-源行)；本页维护冻结版本与处理规则。

SMILES 和 SELFIES 是平行表示，不是互斥分子集合。

## 2. 清洗字段并构造逻辑对话

BioMatrix 使用 instruction/input/output/history/source。
history 为 JSON 字符串，先解析成历史轮次。
当前 user 由 instruction 与非空 input 拼接，assistant 使用 output。
实体可能在 instruction 内，不强行移入 input。
MegaScience 以 question 为 user，完整 answer 为 assistant；不以 reference_answer 替换。
空 subject 不猜分类。

通用底座 24,845,272 行删除 270 条空输出，保留 24,845,002 行。
不能按数据库名称去重不同任务视图。

## 3. 内部划分与去重边界

确定性 hash 约 0.1%、每组最多 64 条形成底座内部验证，共 12,551 条。
相同输入/历史控制划分，自由文本按完整样本处理。
这不证明实体、近同源和外部 benchmark 污染全部隔离。
核酸保留已有 train/val/test，清理精确重叠、重复实体和不合格序列。
不同测量通道和同序列不同任务不等于独立实体。

## 4. 模板、长度与 loss 标签

Qwen3.5 使用原生 `qwen3_5_nothink`。
历史、当前 prompt 和 padding 不参与 loss，仅最终答案受监督。
结束标记为 `<|im_end|>`，该版本 ID 248046。
不要替换成 CPT 的 `<|endoftext|>`，该版本 ID 248044。
其他 tokenizer 不直接沿用这些常量。

| 数据版本 | 长度与表示 | 需要保留的限制 |
|---|---|---|
| 历史 1.7B / 最初 2B 底座 | 2048，截断/答案优先规则 | 后续 4096 packing 不恢复已丢失内容 |
| 首批核酸 | DNA/RNA 专用 token，4096，超长排除不截断 | 不能把通用底座的截断规则套到此处 |
| GUE/BEACON | 明文序列、任务 JSON、实际4096视图 | 不等于首批核酸模板，具体视图按 manifest |
| PDBbind 专项 | 最长10,786，不截断 | 不套用通用2048长度 |

编码和 tokenizer 必须与模型词表绑定。
旧 Qwen3 1.7B 编码不能直接当 Qwen3.5 编码。
packing 不改变来源身份，也不能当成去重。

## 5. 任务再平衡与首次混合

按来源/任务组使用 `max(1, min(3, sqrt(50000/n)))`。
常见 instruction 归组，自由问题按来源汇总。
组数不等于独立科学任务数。

底座形成 32,585,472 次训练曝光，含92条历史 batch 对齐重复。
首批核酸由1,012,419个训练视图再采样为1,187,502次曝光。
核酸权重的 n 使用已验收 train＋validation 计数，但实际只从 train 抽样。
首次混合保留底座既有权重，不再次重采样旧底座。
总训练曝光33,772,974；validation 123,163＝12,551＋110,612。

| 核酸任务 | 清洗后训练视图 | 重采样曝光 |
|---|---:|---:|
| D01：NT revised 18分类 | 437,162 | 587,200 |
| D03：DeepSTARR 双活性 | 402,292 | 402,292 |
| D04：MPRA＋GRCh38 | 30,374 | 36,219 |
| R01：bpRNA | 56,672 | 56,672 |
| R02：MRL | 76,319 | 76,319 |
| R03：OpenVaccine 五通道 | 9,600 | 28,800 |

R03 原始1,920条产生五通道视图，不能写成9,600独立实体。
核酸再平衡前为550,879,946输入＋答案 tokens、21,735,379监督 tokens。
再平衡后的 input+answer 与受监督 token 数统一见 [首批核酸统计](../../../archive/data/training-history/v0/sft/README.md#第一批-dnarna)。

**消费证据限制：** DATA.md 将首次混合8,068,853,756 tokens登记为首次9B用量。
已有 wzc 拓扑将其绑定到v2参考配方，并保留v5完成回执读取超时的限制。
本次没有独立读取该v5回执，不提升为“v5全链实际消费已核验”。

## 6. GUE/BEACON 新增与回放

新增 GUE/BEACON 使用实际 4096 训练视图，与旧数据混合回放。新增、回放、合计及 input+answer / supervised 分母统一见 [阶段统计](../../../archive/data/training-history/v0/sft/README.md#第二批step11688-新增-guebeacon-与旧数据回放)，不在处理流程中另存一张数量表。
test 不参与本次采样及提示选择。
评测表排除 CMP/DMP，不代表历史训练视图自动删除。

```text
source-catalog + replay-source-rows ─┐
                                  ├→ mixture-order → mixed-physical-rows → 训练
new-data-manifest + 新编码 shards ─┘
```

保存候选数、训练视图、抽样次数、源行号和物理行映射。
回放是既有来源再次曝光，不算新增独立数据。
来源两阶段8,068,853,756＋1,117,538,347＝9,186,392,103是其登记口径的算术合计。
不能据此把原总览10B解释成精确实际消费，也不能补造差额。

## 7. 专项分支的独立处理

| 分支 | 处理与结果 | 科学边界 |
|---|---|---|
| QM9复用 | 390,928公开记录；专项390,543训练视图 | 不是新增采集 |
| QM40 | 162,954源记录，162,676编码通过；每结构7视图，共1,138,732 | 无条件＋六性质，不是七倍独立结构 |
| Alchemy | 202,579源记录，179,410编码通过；1,255,870初交付视图排除14条后1,255,856 | 排除2个与QM9重叠结构；氢坐标经授权重建，不是源DFT氢坐标 |
| 三源修正版 | 2,785,131行；297,714,963输入＋答案、199,709,344监督 tokens | 无截断；性质保留冻结单位变换和归一化 |
| PDBbind v2020 | 18,013行/轮，90,453监督 tokens/轮 | 缺完整PDB ID/年份；严格时间隔离未验证；父模型可能已见 |

三源三轮599,128,032监督 tokens是计划曝光，不据此宣称全部更新完成。
437,519个canonical nonstereo SMILES不是严格立体实体数或构象数。
PDBbind测试359/363覆盖率不计入训练行数。
这些分支不合并为step11688的新历史训练总量。

## 8. 发布与可维护入口

新数据版本保存 manifest、recipe、sampling、validation、lineage 与最后写入的 READY。
冻结训练数据与编码 manifest 分别绑定哈希。
具体契约见 [数据版本规范](../../../data_lake/design/data-versions.md)。
历史数据已有自己的命名与回执，不能追溯性声称全部采用READY规范。

wzc 开发入口：

- [scinetics/data](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data)：当前编码与读取模块。
- [data/sft.py](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data/sft.py)：当前原生编码适配器。
- [data/packed_sft.py](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data/packed_sft.py)：独立版本的9B编码与packing契约。
- [AI4AI 数据治理](/nas/nas8/users/wzc/code/AI4AI/rsi_governance)：任务数据构造与实验接入。

当前适配器不是所有历史数据处理步骤的原样实现。
历史完整输入路径、回放与编码清单见 [step11688](README.md#step11688-历史资料)。
原始来源细表与专项完整产物路径可查 [本次来源快照](../../../archive/data/v0/source-20261016/DATA.source.txt)，第6.2、6.7、6.8节。
