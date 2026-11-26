# RNA · BEACON 评测

BEACON 是当前 RNA 评测输入的来源集合。NAS7 的 `scientific-v1/prepared/BEACON/` 保存历史输入快照；当前登记保留 11 个端点，共 **96,323 条输入请求**。另外两个历史端点 CMP、DMP 各 7,527 条，只保留溯源，不计入当前评测范围。12月4日阶段候选只选 ncRNA、MRL、Modif、APA 四项；不能把四项当作全RNA库。SSP等暂缓端点仍在下表可见，具体是否运行由阶段协议决定。输入数不是去重 RNA 数、有效输出数或已评分数。[输入清单](scientific/inputs.csv)与[规模汇总](sizes.md)记录每个端点的来源路径和口径。

## 输入和评分怎样连接

每个端点目录包含 `cases.jsonl`、`scorer-labels.jsonl` 和 `train-exemplars.json`。例如 `BEACON/SSP/test/1` 的 case 有 `id/source_id`、`prompt`、`spec.kind=dot_bracket`、`spec.shape=[124]` 和 `prompt_sha256`；对应的 scorer-labels 用同一 `source_id` 指向评分所需标签/源文件。这是**实际快照中的字段示例**，不是模型输出，也不表示标签已重新科学审计。SSI 的 case 使用 `spec.kind=real` 与待补位置；有些请求的位置集合为空，评测时需按原协议处理，不能凭记录数假定全部可评分。

运行时应固定输入快照、任务/提示版本、模型 checkpoint、解码设置和评分器；逐项报告请求数、成功生成数、可解析数、有金标数及实际评分数。任一样本输出无效时，当前 GUE/BEACON 全量主指标记为 `null`；有效子集得分单列，不把 `null` 写成 0。[通用评分规则](README.md#测量规则)和[指标说明](metrics.md)适用于本页。

## 当前保留的端点

| 端点 | 测量目标 | 历史输入请求 | 指标与检查重点 |
|---|---|---:|---|
| SSP | RNA 二级结构 | 1,305 | F1；输出长度、点括号语法和解析覆盖 |
| SSI | 缺失位置的结构分数 | 3,095 | Pearson r²；仅对待补位置与有效标签评分 |
| SPL | 剪接受体/供体位点 | 16,505 | mean top-k accuracy；位置与 k 的定义 |
| APA | 近端 poly(A) 异构体比例 | 49,755 | logit 后 Pearson r²；边界值处理 |
| ncRNA | 非编码 RNA 类别 | 2,600 | Accuracy；标签集合与类别映射 |
| Modif | RNA 修饰多标签 | 1,200 | 12 标签 AUROC 平均；缺类/无效分数 |
| MRL | 平均核糖体负载 | 7,600 | Pearson r²；数值输出与单位 |
| VDP | RNA 稳定性/降解多目标 | 629 | MCRMSE；公开 test 金标可得性 |
| PRS | RNA 开关 ON/OFF/ON_OFF | 9,154 | 三目标 Pearson r² 平均；目标顺序 |
| CRI-On | CRISPR 在靶效率 | 416 | Global Spearman；并列预测值 |
| CRI-Off | CRISPR 脱靶效应 | 4,064 | Global Spearman；常数输出时指标未定义 |

这些数字来自 2026-10-20 的[输入快照](scientific/inputs.csv)，不是本轮新增推理结果。原始任务名称、金标与评分协议仍要和具体模型结果绑定；RNA 端点之间不合成一个总分。

## 现有诊断与下一步

[历史初始核验](rna.md#历史诊断)整理 SSP、SSI、VDP、CRI-Off 和 SPL 的解析/指标线索，**没有重新读取预测或重评**。优先核对 case 与标签的 `source_id`、任务分母、输出格式和金标可得性；再用冻结预测与评分代码复现异常。若修复评分规则，先在同一原始预测上统一重评，不以个别模型答案修改参考标签。

存储快照与哈希范围见[科学评测库](README.md#科学评测)。模型成绩仍在具体[模型结果](../models/v0/results.md)登记，本页只维护输入、协议、状态和诊断入口。

## 历史诊断

来源：用户提供的 v0.12 规范，原记录日期 2026-10-10。
以下是历史证据摘要。本次没有重新读取预测或评分。
附件 `Benchmark测评表现 - RNA.csv` 提供 11 个任务—指标项。
CSV 仅作展示。诊断依据是原始 summary、预测和评分代码。

| 任务 | 原记录中的现象 | 首项检查 |
|---|---|---|
| SSP | 仅 1/1305 条解析有效；全量 F1 未得到 | 区分 JSON 格式、输出类型和结构长度问题 |
| SSI | 1542/3095 条解析有效；需补全的 1780 条中仅 227 条有效 | 单独统计有待补全位置的样本；检查截断与数组长度 |
| VDP | 公开 test 缺真值；0/629 条解析有效 | 分别登记标签阻塞和输出问题；不给科学 test 得分 |
| CRI-Off | CSV 写 0；原始 summary 的 Spearman 为 null；附件称预测全为 0.0 | 核验常数输出；保留未定义指标 |
| SPL | 展示值 0.181818… 对应原始比例 0.00181818… | 注明百分数与比例尺度后再比较 |

## 原始证据入口

- SSP：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/SSP/`
- SSI：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/SSI/`
- VDP：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/VDP/`
- CRI-Off：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/CRI-Off/summary.json`

原规范将 SSP/SSI/VDP 记录在 CRI-Off 同级任务目录。
以上是展开后的来源路径，不代表本轮确认文件现状。

RNA CSV 的历史 SHA-256：
`4c597f034a96fa9386598c5f9d931739db536ce2dfa2dfa3e1ea547519fb0215`。
原粘贴内容没有提供该 CSV 的完整路径。

RNAGenesis、HybriDNA 等论文分数仍需逐项核验协议。
