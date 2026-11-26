# 评测协议

这页规定不同 checkpoint 怎样用**同一批题、同一套评分规则**比较。当前通用运行器已加载四项选择/问答任务；代码和工具任务仍在接入中。

## 比较哪些模型

分别登记原始后训练 Qwen、实际 D1 CPT 起点和后续候选 checkpoint。每次运行记录权重、tokenizer、chat template、推理服务版本和 thinking 模式。科学词表扩展、warmup、CPT、SFT 的影响需按阶段解释。

## 一次运行怎么做

1. 固定输入版本、逐题 ID 和 quick/milestone 选择。
2. 通用四项由 EvalScope 1.13.0 加载：MMLU-Pro 使用 5-shot，其余三项 0-shot。初版候选配置为 temperature 0、输出上限 8192 tokens、seed 42、并发 4。
3. 首次基线先看截断率，再冻结最终生成预算。若修改预算，创建新协议版本并公平重跑；服务端的模板和 thinking 设置也要核对。
4. 保存每题原始输出、解析结果与评分。依次报告请求数、完成数、截断数、解析失败数、执行失败数和实际评分分母。

IFEval 主报 prompt strict，另报 instruction strict 与两种 loose；MMLU-Pro 报总体和 14 学科；MATH-500 按难度分项；GPQA 固定 Diamond 198 题。模型输出失败不能事后手工修成正确答案。

代码任务用官方 EvalPlus 0.3.1 的完整 plus_input，先接通隔离执行。BigCodeBench 固定 v0.1.4、Instruct 候选协议、依赖和超时。BFCL-v4 只评固定 9 类，单轮与多轮分别报分；不把它写成完整官方总榜。

## 怎样解释差异

基础设施缺失不能伪装成模型零分。不同任务独立报分，不把不同指标平均为单一“总能力”。优先同题配对比较相对起点的百分点变化；小子集的一两题差异不足以断言退化。阈值等基线复测后再定。

原始快照与已发布 prepared 不原地修改。下载目标由 sources.lock.json 固定，download.json 和 preparation.json 分别绑定原始文件与转换视图；变更创建新版本。数据和答案只用于评测，不加入回放训练池。GPQA 的数据许可随来源登记；MATH-500 的再分发条款仍需核对。模型已有预训练曝光未知，成绩不能证明完全无污染。

## 题目规模

quick用于开发监控，milestone用于里程碑评测。quick固定按sha256(["quick-v1",benchmark,source_id])排序选样；按学科/难度分层后保留上游原顺序。这里的quick分数不是官方全量分数。milestone是全量集合，包含quick，不能称作完全独立的最终holdout。

|任务|quick已固定|milestone|执行状态|
|---|---:|---:|---|
|MMLU-Pro|14学科×20=280|12032|输入加载通过|
|IFEval|128|541|输入加载通过|
|MATH-500|5难度×20=100|500|输入加载通过|
|GPQA Diamond|198|198|输入加载通过|
|HumanEval+|164|164|清单固定，隔离执行待接通|
|MBPP+|128|378|清单固定，隔离执行待接通|
|BigCodeBench|128|1140|清单固定，隔离执行待接通|
|BFCL-v4选定类别|9类×50=450|2040|清单固定，工具runner待接通|

当前runner只执行通用四项：quick706题，milestone13271题；MMLU另有70条validation作为5-shot示例，不能加入测试分母。其他任务的清单已登记但未挂到可执行套件。

建议先对原始后训练模型与CPT起点跑基线；随后约每1000步quick、阶段结束milestone。频率是规划，需按真实成本调整，没有创建自动GPU任务。
