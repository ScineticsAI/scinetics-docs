# 未分类分子SFT的能力盲区

观察时点：2026-11-17 05:39:02 UTC。数量摘录见[source-breakdown.csv](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/06-unclassified-sft/source-breakdown.csv)，脚本为[extract_metadata.py](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/06-unclassified-sft/extract_metadata.py)。只读既有`files[].rows`、保存的任务元数据、模板与转换代码；没有打开SFT正文、重标任务或改写生产侧表。

**9,573,178条不是缺答案的数据，而是缺少可靠任务身份的已有SFT表示视图；另45,390条因方向路由过宽被保守降为方向待定。** 现有元数据能解释盲区成因、找到部分已抽取的任务资产，但不足以给全部9.6M逐目标补数量。只有补齐行定位到权威上游任务/方向的映射，才可能仅更新元数据；来源名或更长的关键词规则不能替代该映射。

## 数量与分母

数量直接加总`maps/T39-existing-sft-task-intake/tickets/02-build/delivery-overrides.json`各文件的`rows`。其中source名称由原生产代码规定的`<task>--<row.source>--<part>.jsonl`文件键读取，**不是根据正文或来源名称重新猜任务**。权威override覆盖409文件/18,900,448行；本表只摘出其中207个待定文件、14个config×source×state组。

| 原始来源 | 状态 | SMILES视图行 | SELFIES视图行 | 两表示视图行合计 |
|---|---|---:|---:|---:|
| SMolInstruct | unclassified | 3,039,701 | 3,039,701 | 6,079,402 |
| ToMG xlarge | unclassified | 1,200,000 | 1,199,258 | 2,399,258 |
| KnowMol | unclassified | 499,798 | 499,798 | 999,596 |
| ChEBI-20 | unclassified | 47,584 | 47,338 | 94,922 |
| SMolInstruct | unclassified_pending_direction | 17,149 | 17,149 | 34,298 |
| KnowMol | unclassified_pending_direction | 197 | 197 | 394 |
| ChEBI-20 | unclassified_pending_direction | 5,230 | 5,468 | 10,698 |
| 全部普通未分类 | unclassified | 4,787,083 | 4,786,095 | **9,573,178** |
| 全部方向待定 | unclassified_pending_direction | 22,576 | 22,814 | **45,390** |

两个分子config共9,407,182+9,425,897=**18,833,079个表示视图行**。普通未分类为9,573,178/18,833,079=**50.83%**；两类待定合计9,618,568/18,833,079=**51.07%**。这些是视图行占比，不是缺失分子比例、模型错误率或能力缺失比例。不能把SMILES与SELFIES相加当独立实体，也不能把45,390写成已实测错标数。

## 为什么会未分类

实际生产使用的[build-r1.py](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/02-build/build-r1.py:15)只读取`instruction/input/output/history/source`五字段。`route()`对SMolInstruct/KnowMol/ChEBI仅识别少量英文短语；没有名称转换分支，性质识别也只看`predict the property/solubility/activity`等措辞。权威模板中的“What is the log solubility…”、“Can … pass through the BBB?”等无需含这些短语，不能把未匹配解释为没有性质监督。

ToMG的`tomg_bench_xlarge`在原生产`route()`中**没有任何分支**，所以这次来源下2,399,258行全部进入默认`unclassified`是代码行为，不是对其编辑/约束/优化任务不存在的测量。KnowMol/ChEBI的family范围即使已知，也不能仅凭来源判具体方向。

后继`build.py`收紧描述双向的显式方向匹配，但[交付修正记录](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/02-build/report.md)明确它**没有重新运行生产**。当前有效事实是文件级override把旧`molecule_captioning/text_to_molecule`两标签45,390行统一标为`unclassified_pending_direction`，`output_target=original_output`；它并没有恢复逐行方向。

原指令、input、output、history仍保留，`logical_id=biomatrix:<config>:<original_shard>:<row_number>`和`source_ref`保留原Parquet定位。任务身份未知与答案不存在是两回事。`config_representation=smiles/selfies`只说明config视图；有效`input_representation`仍是unknown，不能把文本→分子误当“分子输入”。

## 哪些能力统计受到影响

| 来源组 | 已有权威/原生元数据能说明什么 | 当前缺什么；不能据此计量什么 |
|---|---|---|
| SMolInstruct 6,079,402普通未分类+34,298方向待定 | 本地上游builder声明14任务：四名称转换、六性质、描述双向、正向反应和逆合成；模板文件逐任务保存 | 缺BioMatrix每行到原task、sample_id、target、template_id的连接；每性质/方向在这批待定行中的N未知 |
| ToMG 2,399,258普通未分类 | 既有路由说明及上游数据卡声明编辑、约束生成、优化family；原生产完全未实现该source分支 | 缺具体操作Add/Del/Sub、原子/键/官能团约束、优化目标和方向的原生行映射；不能给各子任务均分或全填同数 |
| KnowMol 999,596普通未分类+394方向待定 | 本地BioMatrix卡片声明描述/文本条件生成family；保留原生答案 | 缺每行方向与原生样本ID/配方映射；不能把整来源填captioning与design两行 |
| ChEBI 94,922普通未分类+10,698方向待定 | 同上，实体—描述对是相关基础 | 缺当前SFT每行输入/目标方向；另一份ChEBI原生配对可证明相关资产存在，不能直接给这批旧行分配方向 |

上述family是数据卡/代码的**范围声明**，不是本票对未分类行的覆盖分配。受影响的核心目标包括SMol性质、分子描述与正逆反应，完整目录还包括四名称转换、SIDER、文本设计、编辑、约束及优化子型；哪些已被其他已知来源覆盖由领域票逐行表达，不能把“这批未分类”写成“该能力无数据”。

## 已有元数据可以复用的具体入口

SMol原生builder位于`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/source/evaluation/upstream/SMolInstruct.py`。其144–160行schema含`sample_id/task/split/target/input_core_tag_*/output_core_tag_*`；238–334行从原task、样本idx、template_id、target生成输入输出，`sample_id`由task、split、原idx、target组成。BioMatrix发布schema只有五字段，未声明这些原生任务键；本轮未定位该合并发布的逐行反向crosswalk。

同一保存树的`data/smolinstruct/template/instruction_tuning/`有14个任务模板文件；13项各13模板，SIDER为160个含`Target`的模板。这个小型模板集合能提供权威任务/性质语义，但不能凭它的存在推算当前各任务N。旧name-conversion代码已出现多任务模板歧义记录，故“套所有模板即自动完整恢复”也不是已成立结论。

更直接的复用入口是已经完成的历史任务池；以下只读小型manifest/meta，没有重读其样本：

| 现成任务池 | 已保存数量 | 能证明什么；不能替代什么 |
|---|---|---|
| `/nas/nas8/users/wzc/code/RSI/data_versions/name_conversion/pools/NC-pool-expanded-v2/` | 2026-10-08 FROZEN，948,250任务实例；kept I2S274,052/S2I231,553/I2F189,608/S2F253,037 | 四方向监督实例确实已构造，包含formula输出；不是9.6M待定行的逐行恢复量，也不是当前264472编码 |
| 同池原train子集 | I2S246,578/S2I208,393/I2F170,620/S2F227,617 | 各方向有明确历史train数量；不能与母池相加，不能把原选择/处理规则作为本轮新增门槛 |
| `/nas/nas8/users/wzc/code/RSI/data_versions/property_prediction/datasets/PP-D0-v3/` | 2026-10-09保存READY manifest；train ESOL695/Lipo2,533/BBBP1,141/ClinTox826/HIV24,249/SIDER14,636 | 六性质均有历史任务实例；尚未给当前unclassified行分配性质或监督token |

数量分别来自上述`manifest.json`和`meta.json`，不是发布卡约数。`name_conversion/pool.py`写入task与`source_locator(file,row_group,row_in_group,physical_row)`，`property_prediction/build.py`保存task/endpoint和同类locator及lineage；这些既有定位字段可供后继导出**只含任务与定位的旁表**。本轮没有执行这些脚本，也没有沿用其中扫描、split、去重或检查步骤。

这些现成实例会修正“未找到formula/相关性质输出实例”的库存表述；它们不自动改变当前T39有效task标签、当前L4逐任务数量或模型消费结论。

## 能否只补元数据解决

**可以避免重造答案，但不能只把source名称换成task名称。** 满足下列两种已有证据之一才可补任务路由：原合并生产者交出发布行位置→原生task/sample/endpoint/方向的crosswalk；或现成任务池已保存的task与原Parquet物理位置能直接回接该发布行。后者当前只证明部分历史子集有这条连接，未测得其与本批9.6M待定行的精确交集，因此本票不宣布已恢复多少行。

最小交接旁表以既有`logical_id`或`config+original_shard+row_number`为键，带`native_task_id, endpoint_or_target, direction, input_representation, output_representation, upstream_locator, template_id(若原生存在), mapping_evidence`。名称转换需明确IUPAC/分子式/序列方向；性质需明确endpoint/原单位与条件；编辑/优化需明确操作或目标性质/约束。缺少的字段保留unknown，不从模型输出文字推造原生真值。

当前override是文件级，而且一个`unclassified--source`文件可包含多个任务，不能对混合文件统一改成一个任务。后继应追加逐ID旁表，在现有文件override之后应用；匹配不清楚的行继续保留有效待定标签。旧正文、原输出与当前编码索引无需因分类标签变化而默认重写；若后继真正改变输入表示、chat模板或监督mask，则按实际变化另出模型绑定版本。这里只提出最小接口，未编辑生产或生成该逐行旁表。

若生产者没有原生task键/位置映射，仅靠当前五字段与来源family汇总，**纯元数据不能闭合全量任务身份**；那将需要另一项明确授权的数据提取工作来读保留的原指令、按权威模板和原字段恢复方向。本票不执行，也不以新regex匹配率冒充答案。原生模板、旧任务池和现有locator已足够让后继先做映射交接，而不必新增科学标签或扩大模型路线。

## 编码和消费边界

[现有SFT L4回执](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/04-streaming-l4/final-receipt.json)观察时点2026-11-16T17:20:10Z：18,900,448行，2,187,751,651输入tokens、889,932,686监督tokens，264472词表、`qwen3_5_nothink`、EOS248046、最终assistant监督、无截断/packing/重采样；其读取的正是本票统计的权威override。因此这9.6M**已经包含在源级编码总量**中，不等于未编码或被丢弃，任务精确编码分母仍未知，不能按行占比分摊总tokens。

`encode.py:60,79-80`应用override，并在已有index保留logical_id、L3 manifest/file/line与token offset、task/表示/目标字段，适合后继以同ID连接修正旁表。回执仍标TRAIN loader adaptation pending，没有本票所需的新消费证据；任务标签恢复不自动证明模型已消费或能力提升。

## 可执行缺口

1. 先向原生/发布转换方索取**已有**task/sample/template/target到发布行的元数据导出，优先SMol约6.08M；模板与生成器已有，缺最后一跳发布locator。现成名称/性质池同时可作为明确任务资产复用，不等全量旧标签恢复。
2. ToMG约2.40M需接原始编辑/约束/优化子型映射；直接补一个source分支只能得到family，仍不能给九个具体子目标分量。
3. KnowMol/ChEBI普通未分类1,094,518条，以及三个来源合计45,390条方向待定保留原文与定位，索取原生方向/模板键；后继逐ID修正，不能把整个source全划到任一方向。
4. 任务旁表与现有L4 index连接后分别报告每任务已构造、已编码、实际消费；这一步改变统计可解释性，不把“标签已补”写成能力或正式评分已完成。

这些动作属于数据desk后继任务建议。本票实际只完成文件级数量摘录、路由代码解释和现成权威/历史任务元数据定位，未重标一行、未新增下载或训练作业，也未改写其他票。
