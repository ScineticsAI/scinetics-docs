# wwPDB mmCIF 内显式数据库 accession 与 polymer entity/chain 的关系投影

**状态（2026-10-23 11:30 UTC）：** 259,351/259,351文件原生引用投影自然完成，退出码0；全量逐行闭合和64文件独立原文抽核通过。后续只读规则诊断把128处accession值冲突定位到65文件、45处无效对齐区间定位到32文件，两类文件无交叠。固定的97个异常文件已全部回读原始mmCIF，三类引用字段和显式join均与投影一致；异常来自来源声明，仍原样保留。外部引用有效性、生物身份与D1准入仍未验收。上游wwPDB来源内解析也已对259,351个mmCIF闭合。本试验只读取mmCIF原生交叉引用类别，建立文件→`_struct_ref`→`_struct_ref_seq`→polymer entity及原始链字段的显式来源关系；没有使用LLM/VLM或序列相似性推断。

## 问题与判定

wwPDB原始mmCIF是否能确定性抽取结构文件声明的数据库名、数据库accession、entity、链与序列位置关系？首先固定256个文件样本，检查类别存在/缺失、`ref_id`→`_struct_ref.id`与`entity_id`闭合、原始链字段和对齐端点是否可追溯。试样若能稳定保留来源值和未闭合/矛盾记录，则再考虑全量投影；样本出现系统性类别语义不明、键不能回查或记录丢失时暂停扩量并修订解析规则。

## 冻结输入和关系语义

- 来源inventory：`/nas/nas7/AI4AI/experiments/20261023_wwpdb_nonllm_v1/input-inventory.jsonl`，259,351项，SHA256 `cc35e405f5135b331f1b22a74805950c4fa3e301d918ca636b5b1dcceb235e94`。
- 上游mmCIF解析及coverage finalizer已PASS，回执在同一实验目录；输入仍从 `h100-nas:/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb`读取。
- 固定样本：按`SHA256("20261023-wwpdb-explicit-ref-pilot-v1" + NUL + relative_path)`排序取前256个。
- `_struct_ref` 保存数据库名、数据库code、数据库accession、entity、isoform等原生字段；`_struct_ref_seq`通过`ref_id`声明序列对齐区间、链字符串及数据库accession；`_struct_ref_seq_dif`保存差异记录。字段缺失和`.`/`?`按原值保留，数据源定义的链字符串不随意拆分或规范化。
- 只有category内显式ref键可形成source-declared candidate edge。accession相同、序列相同或类似不能单独建立身份。与UniProt记录的桥接是后续独立步骤；本次不重新扫UniProt大库，不判断实验结构质量或训练准入。

## Pilot协议与验收

CPU-only、Gemmi读取CIF原生category，H100 NAS存储域就地读取/写入，不调用LLM/VLM/API。样本manifest、代码SHA、输出JSONL和计数回执均冻结保存。每个文件必须恰有一行；每个`_struct_ref_seq.ref_id`要能回连一个或多个原始`_struct_ref.id`行，所有相关`entity_id`必须能和结构解析产物中的polymer entity核对。报告无ref文件数、各数据库名数量、候选accession边数、缺失ref/entity、重复ref id、accession不一致、alignment端点缺失/异常及原始链字段覆盖；保留异常行，不丢弃。

样本门槛：256/256唯一输出，解析崩溃0；每条source ref和sequence ref原生行数都被保留；关系闭合和歧义/冲突有明确分母，至少从文件级样本中发现可供扩量的稳定提取规则。通过后才锁定全量任务。全量验收还须完成inventory路径集合闭合、ref原始行总数和输出行数闭合、所有candidate边唯一键/多映射/孤儿分母、source parser SHA匹配及独立随机原始CIF抽核。

### 固定样本结果与全量状态

托管样本run `wwpdb-explicit-ref-pilot-v2` 于node-16 CPU1完成，256/256文件输出，无解析失败；处理速度49.87 files/s。样本中有`_struct_ref`行575条（UNP 485、PDB 83、GB 7），`_struct_ref_seq`行1,117条，`_struct_ref_seq_dif`行3,759条。ref_id孤儿、ref→entity缺失、primary/sequence accession值冲突、缺链字段和无效对齐端点均为0；重复ref id为0。256个样本文件均含至少一条ref类别行。该分层只代表按路径哈希固定抽样，不作为全源分布估计的无偏证明。

第一次托管attempt `wwpdb-explicit-ref-pilot-v1` 因脚本顶层作用域错误，在执行解析前以NameError退出，没有产生样本输出；失败回执保留。v2修复后全样本通过。

全量任务 `wwpdb-explicit-ref-full-v1` 已在node-16/H100 NAS托管，CPU1、GPU0，代码SHA256 `801a70d25759eb9174a0447962a35bcedad9de9bb1bd2698cc585ad744d22177`，输入绑定259,351项清单和上游PASS回执。预计约1.45小时是按pilot约49.87 files/s线性外推，不含NAS波动；此为初估。生产结果目录为 `/nas/nas7/AI4AI/experiments/20261023_wwpdb_nonllm_v1/ref-accessions-full-v1/`。2026-10-23 09:10 UTC资源执行器报告RUNNING，references.jsonl抽查为8,867行；当时尚未查到应用侧metrics，不能据该样本报告完成分母。全量finalizer尚未运行。

**10:00 UTC 前缀抽核（新增观察）：** worker现写有每1,000文件更新的`run_metrics.json`，最近读取为176,000/259,351文件、累计56.00文件/秒；资源执行器仍报告RUNNING。先冻结[独立抽核协议](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/12/wwpdb-prefix-audit-protocol.md)，再从输出顺序前100,000文件按独立SHA种子固定取32文件回读原始CIF。[审计结果](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/12/wwpdb-prefix-audit-result.json)为`PASS_PREFIX_SAMPLE`：32/32路径、stat、entry/entity、三类原生行和显式join均一致，解析错误0；样本包含40条`_struct_ref`、125条`_struct_ref_seq`、423条`_struct_ref_seq_dif`、125条join，孤儿ref、重复ref id、entity缺失和accession值冲突均为0。此结果只核验固定前缀样本；后续仍须全量coverage、关系分母及独立原文抽核。审计代码与冻结摘要见[本轮监督记录](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/12/notes.md)。

**10:34 UTC 全量收尾验收：** node-16资源执行器报告`COMPLETE`且退出码0，worker [summary](/nas/nas7/AI4AI/experiments/20261023_wwpdb_nonllm_v1/ref-accessions-full-v1/summary.json)记录259,351/259,351文件、621,287条`_struct_ref`、1,198,605条`_struct_ref_seq`、3,972,837条`_struct_ref_seq_dif`，有引用文件259,325、无引用26；孤儿`ref_id`、缺失entity、重复ref id均0，accession值冲突128、无效对齐区间45。先冻结[最终审计协议](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/13/wwpdb-final-audit-protocol.md)，再用只读[独立审计](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/13/wwpdb-final-audit-result.json)逐行复算全部文件顺序、来源大小、原生行及显式join计数，与worker summary一致，闭合差异0；从全量清单独立种子固定抽64文件回读原始CIF，64/64来源stat、entry/entity、三类原生行及join均一致，错误0，其中43文件在先前10万前缀以外。判定`PASS_ENGINEERING`，仅限此投影的工程完整性；冲突及区间异常保持原样待复核，不作身份合并。审计脚本SHA256 `4d662baf67ed73d49c64c3acc4bf59d61a534eed90ad8adfb10a12738356b524`，协议SHA256 `f8728bec51f8dab42cc18f01b1cf4b7a79397c4fe4c6532faa35047669e84ece`。

## 结果边界

任何PASS仅表示mmCIF明示的数据库引用及其内部entity/chain对齐字段可追溯；这不确认引用仍有效、不证明目标序列完全一致、不代表两个条目是同一生物实体，也不接受实验结构质量。下一步独立核验冲突及区间异常的来源语义，再设计跨来源候选桥接与科学身份验收。

**补充独立收尾审计（10:35 UTC）：**另一个托管finalizer `wwpdb-explicit-ref-independent-finalizer-v1` 在node-16/H100 NAS完成，exit0，27.366秒。独立按全量output重算worker summary中的数据库、引用与差异计数，逐项一致；输出JSONL SHA256 `a393922e9f08585a6667a2cf48d5a51b629d9a7d65bd53ee996bd3f7863a0000`、3,009,570,831 B，259,351行路径全部唯一闭合；再从冻结inventory固定重读128个原始CIF，128/128 entry/entity/ref/seq/seq_dif/join与worker输出完全一致。完整回执SHA256 `99fc2cace8ad6c0b031f04a17c68514a4d4dcd12c6628ec76cd5cd9a0eb1e941`，执行脚本SHA256 `3eede62175ddfe144c6b7b62c90092f548f368bfbc63038b54d8f5e61a753aa6`，任务计划和收据目录见 [`WWPDB independent finalizer`](../../../experiments/20261023-wwpdb-explicit-accessions-finalizer/finalizer-task.json)。此补充结果与先前64文件独立审计相互独立，未改变冲突和身份边界。

**10:59 UTC 异常分层诊断：**先冻结[只读规则协议](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/14/wwpdb-anomaly-protocol.md)，再逐行扫描已审计的3,009,570,831字节候选JSONL；SHA256与既有收据一致，259,351文件行及128/45异常计数均与finalizer一致。[结果回执](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/14/wwpdb-anomaly-result.json)显示accession冲突位于65文件：UNP 70、PDB 22、NOR 31、GB 5次配对；109次为其他精确值差异、12次仅大小写、1次版本后缀、6次有子串关系。45处区间异常均为`seq_align_end < seq_align_beg`，全部是PDB声明，分布在32文件；两类异常所在文件无交集。这里的分类只描述来源字段的字符串/数值形态，不把任何差异视为可自动修复的身份等价。下一步对固定异常文件回读原始mmCIF，核验数据库字段语义和区间坐标约定，再决定是否生成单独候选桥或隔离规则；本轮没有修改原产物、模型调用或身份合并。

**11:30 UTC 异常文件原文核验：**按先前冻结的相同谓词固定97个异常文件，先写[原文核验协议](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/15/wwpdb-raw-anomaly-protocol.md)，再运行只读[规则脚本](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/15/wwpdb_raw_anomaly_audit.py)。[回执](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/15/wwpdb-raw-anomaly-result.json)判定`PASS_SOURCE_FIDELITY`：全量投影与inventory的259,351行、SHA均与冻结值一致；97/97原始mmCIF的stat、entry、entity、`_struct_ref`、`_struct_ref_seq`、`_struct_ref_seq_dif`、显式join及异常集合逐项一致，错误0。原文重算128处accession字面冲突（UNP 70、PDB 22、NOR 31、GB 5）和45处PDB引用的反向区间；后者`end-begin=-1`有26处、`-4`有19处。这证明投影保留了这些来源字段；不证明引用目标有效，也不提供区间纠错或生物身份合并依据。下一步若做跨来源候选桥，须保留原值、来源文件与异常标志，独立验证数据库引用及坐标语义。
