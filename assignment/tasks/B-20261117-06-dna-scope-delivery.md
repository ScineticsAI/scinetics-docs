---
format_version: 2
id: B-20261117-06
title: DNA独立9B SFT：数据迭代、原生编码、训练与评测
assignee: dzh
reviewer: wzc
requester: wzc
status: assigned
source: 用户2026-11-17数据任务；2026-11-18补充两节点独立9B SFT训练及评测
created: 2026-11-17
due: 待dzh与wzc约定首批及后续阶段时间
access: 内部非商业研究；已有数据只读；新增批次写个人新目录；生产接收由wzc协调
---

# 1117-06｜DNA独立9B SFT：数据迭代、原生编码、训练与评测

请dzh在现有DNA数据交付基础上，完成**两节点独立9B SFT训练＋评测＋数据迭代**。先建立同一原始9B模型的训练前基线，再用分类SFT建立可复现结果，随后补计算/格式遵从等数据，用同一评测协议判断提升。只做SFT，不安排CPT；统一使用对应Qwen官方原版tokenizer，不扩词表。

负责人：dzh；复核与验收：wzc；节点名、GPU型号、执行时长和首版时间由wzc/RESOURCE具体确认。**两节点是本次资源计划，不是已经分配的机器**，不得占用当前四节点27B训练、优化或评测节点。先读本页“独立实验操作说明”，在个人目录准备数据/配置；训练配置包未交付或节点未明确时可先推进CPU工作。

## 需要回答的问题

1. 当前交付已完成了哪些输入→目标，哪些仍只是候选、来源线索或待接接口？
2. 下一批如何限定为可实际完成的任务和来源，同时保留全部后续能力及恢复条件？
3. 怎样先补DNA精确计算与格式遵从，再补问答分析、变异解释与续写，而不把CPT量代替这些监督？
4. ACGT≥90%、长度和来源前缀等选择会排除什么，应该如何标明适用范围？
5. 每个CPT片段和SFT任务如何追到上游发布版本、原始记录及其物种/组装/坐标信息，哪些信息仍未知？

## 输入与已知情况

先读个人交付入口 `/nas/nas8/users/dzh/work/stage1-delivery/HANDOFF.md`，用现有manifest和报告更新状态，不重跑已有构造。本页是dzh DNA任务的唯一当前执行正文，已合并原1116-01的能力目标、既有输入和格式要求；旧“两阶段”或串行验收描述不再作为当前安排。来源细分、完成路径与流式L1方法见[统一技术附件](B-20261117-06/technical-reference.md)。

### 保留并复用的交付

| 已有产物 | 当前已知边界 |
|---|---|
| 四批分类SFT 2,061,943条 | 已完成L3及当前264472 L4；592,208,919 input tokens、35,797,608监督tokens。此项不用重做，实际训练消费仍由训练侧接入 |
| 四批CPT导出2,086,432出现项 | 同来源另一用途；不能与SFT相加为新增独立序列，也不等于已完成当前模型CPT编码 |
| 新基因组CPT首批 | HANDOFF报告1,812,502片段、10,000,000,000碱基、七类来源，最长8192碱基，ACGT≥90%；是生产者有界首批声明，不是本任务新验收结果、全库或全部Carbon-X配方 |
| 流式L1小样 | HANDOFF报告11,971条、三组本地回放与恢复试验；保留结果，尚无真实网络流式吞吐结论 |
| GenomeQA六类覆盖表 | 已如实区分相关训练任务与精确题型；不要求把“部分对应”改成“完整覆盖” |

新CPT总碱基不是token数；七来源组不是七物种；已报告未接mRNA配置。序列—功能文本配对、物种/组装与精确benchmark映射仍应逐项说明，不能由文件量推断齐备。现有原件保留，旧报告的停止/未验证状态与新完成版本分别标时点，不能互相覆盖或混算。

### 当前需要纠正的问题

- HANDOFF仍从分类直接跳到“第二阶段变异问答”，没有交代计算、格式遵从、问答、多轮、序列分析和续写的执行状态；这些目标仍保留，不因CPT扩量而消失。
- “第一阶段验收后再做下一阶段”会让外部接收/loader等待变成构造前置。已有来源与原生目标可读时可继续下一批，当前交付单独验收。
- 新CPT采用ACGT≥90%等额外选择，比此前“只排全N，保留含真实碱基片段”的口径更窄。这可作为单独候选视图，但不能当默认政策或原要求的等价实现。直接引用现有排除统计说明影响，不为本次说明重扫或重建100亿碱基。
- 大规模CPT与较窄首批本身可以保留；需要修正的是全局完成含义与下一步安排，不是否定已有生产者结果。

历史提交报告和相关回执已按项目/版本归档，见[报告存档入口](B-20261117-06/report-archive.md)。报告存档不等于训练数据迁移或验收。

新增来源信息要求：本批基因组来自Carbon Pretraining Corpus固定revision，真核上游为GENERator，原核上游为OpenGenome2/GTDB/IMG-PR。已有source_file/source_row/source_metadata_json保留了追溯起点，但物种、assembly和坐标含义未全部闭合；不能只交“100亿碱基”。具体字段、当前CPT/SFT归位和最小交付入口见[DNA来源与CPT/SFT组织说明](B-20261117-06/data-organization.md)。

### 独立实验操作说明

**阅读顺序：**先确认下面的数据入口和原始9B模型交接，再做编码小样、训练烟雾和正式实验。下列旧分类数量是2026-11-18审查时记录，旧L4的token数不能当原生重编码的新token数。

#### 数据在哪里、先做什么

| 用途 | 路径与当前状态 |
| --- | --- |
| 本人总交付 | `/nas/nas8/users/dzh/work/dna-delivery/README.md`；能力与新增首批入口 `/nas/nas8/users/dzh/work/dna-scope-delivery-20261118/`；阶段总览 `/nas/nas8/users/dzh/work/stage1-delivery/HANDOFF.md` |
| 分类SFT原始messages | `/nas/nas6/users/wzc/datasets/sft-dna-four-batches-t45-03-20261116-r1/manifest.json`；同目录下 `promoter-nt/sft.jsonl`、`gue/sft.jsonl`、`finedna/sft.jsonl`、`chatnt/sft.jsonl`，以manifest实际路径为准 |
| 已接分类数量 | promoter/NT 117097、GUE 737502、FineDNA 16396、ChatNT 1190948，共2061943条L3。旧L4为扩词表版本，本次从messages重编码，不能直接复用旧ID |
| 计算与格式遵从 | 本人 `dna-delivery/data/dna_computation/manifest.json` 和 `data/instruction_following/manifest.json`，各200条，实际来源为 `/nas/nas8/users/dzh/work/finedna-stage2-20261118/versions/native-prefix-200-v1/{dna_computation,instruction_following}`；对应原生来源总44925和5904条，不与已取400条相加。先复用首批做工程验证，再扩原生train；400条混入206万分类约0.0194%，不足以据此下能力增益结论 |
| 当前共享原生编码产物 | `/nas/nas6/users/wzc/datasets/l4-original-qwen-1117-nine-lane-20261118-r1` 为正在构建的九lane候选，并非本次DNA全量已验收。DATA交最终snapshot后可只消费DNA lane，不能把整个九lane当DNA专属 |
| 个人产物 | 新建 `/nas/nas8/users/dzh/work/dna-sft/`，按实验名放配置、编码manifest、模型和结果；H池实际路径由节点交接单给出。NAS与H池同名路径不是同一文件，禁止只替换路径前缀假装搬运完成 |

先在dzh本人账号验证这些固定入口可读。其他账号过去读本人目录曾有EACCES；请交项目可读的固定快照或由DATA按既有方式接收，不要求开放整个个人目录，不复制私人凭据。

#### 什么是离散编码，怎样加速

离散编码是把messages文本转换为原版tokenizer的整数ID，保存 `input_ids`、`labels` 和offset；不是重新训练tokenizer，也不增加DNA碱基专用词表。DNA序列原文保留，原始A/C/G/T/N和提示模板均由原版tokenizer编码。现阶段纯DNA SFT无需3D encoder；今后有实际3D输入时经独立特征接口接入，不新增LM token ID。

使用与**所选原始9B权重匹配**的官方tokenizer和模板。当前原生Qwen参考合同：命名词表248077、最大命名ID248076，模型矩阵248320行属官方padding，不是新增token；EOS `<|im_end|>`=248046、PAD `<|endoftext|>`=248044。这些数值须由实际9B输入确认，不能只按27B目录推定。`enable_thinking=false`；prompt/system/历史labels=-100，仅完整末轮assistant及原生EOS/末换行监督；输入与labels等长，labels为-100或对应input ID。保留源kwargs，尤其 `auto_dna_tags=false` 不可被全局模板静默改写。长序列不得为吞吐静默截断；长度上限与超长处理写进本次配方。

复用入口（供复制/参数化，**禁止直接对共享生产目录执行或修改**）：
- 代码正本 `/nas/nas8/users/wzc/code/scinetics/src/scinetics/common.py` 的 `native_codec`；二进制reader为该仓库训练数据模块，实际消费版本由TRAIN打包。
- 现有并行实现 `/nas/nas8/users/wzc/docs/maps/T51-sft-eval-l4-delivery-20261117/tickets/10-original-qwen-reencode/encode_all.py` 与 `build_portable_index.py`；编码示例Python `/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/bin/python`。该脚本绑定共享配置/九lane/旧截止，**不是可直接给DNA运行的通用CLI**；DATA需交个人目录下的DNA限定配置及入口。
- 现实现每节点16逻辑CPU，15个持久进程加父协调，OMP/BLAS/Arrow线程计入总预算；tokenizer每进程初始化一次，按互斥源文件/行范围分工，批量读写，完成分片可接续，不启动重叠任务。资源充足时两节点CPU并行，不能只在主进程单核循环；未获额外CPU分配不扩核。
- 衡量 `records/s`、input/监督token/s、CPU累计秒/墙秒、RSS和I/O等待。配16CPU不等于用了16核；NFS受限时先减少重复读取/合并批写，不盲目堆worker。
- 索引保留声明的NAS别名与目标池可读路径；曾因 `Path.resolve()` 得到仅单节点存在的 `/data/...` 路径，导致编码已成功但交付索引失败，现复用portable index避免重犯。

小样只需实际读取/组批/目标EOS和不扩词表的必要CPU验证，之后直接全量并行；不新增去重、split创建、全量hash、来源内容审计等前置门。交实际总量/失败与超长分母。不能只交空目录、claimed或CPU配额。

#### 训练代码、环境和启动

原始9B Base参考路径：H池 `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/9b-native-base`，来源N池 `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/models/Qwen3.5-9B-Base`；这是既有复制记录，不是本轮dzh权限或GPU加载验收。tokenizer必须读同一9B目录。

代码正本 `/nas/nas8/users/wzc/code/scinetics`，本次读取HEAD `8fcc863`。统一入口 `train.py validate|train`，文档 `configs/README.md`。**仓库已有 `configs/sft/qwen35_9b_full.yaml` 与 `configs/runtime/sft_9b_2nodes.yaml` 是旧扩词表配方，不可原样运行**：它还指向yjx历史CPT权重/旧数据/输出，含FA3和旧环境依赖，也不能拿其CPU配置通过当新原生9B GPU通过。

TRAIN交接的新配置必须绑定：原始9B权重＋匹配原生tokenizer、本轮DNA manifest、独立output、固定代码及依赖版本、可用Python/overlay、两节点数量、ZeRO2、micro/GA/global batch、长度、LR/warmup、保存/恢复和停止时限。不使用旧扩词表9B CPT/SFT checkpoint冒充原始原生模型。近期H池BF16工程环境为 `/mnt/h100t-30t/users/wzc/envs/adt-rl/bin/python`（torch2.8.0+cu128、Transformers5.6.0、DeepSpeed0.17.6），kernel/Liger overlay参考 `/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps`；这是历史可参考环境，**不保证dzh/新节点可直接使用**。NAS的CPU编码环境也不是H池GPU环境的替代。

在TRAIN交付新DNA recipe/runtime且节点明确后，以下是统一入口的调用形式；所有变量须来自本次交接单，不照抄共享旧YAML：

```bash
REPO=/nas/nas8/users/wzc/code/scinetics
# PY、DNA_RECIPE、DNA_RUNTIME为TRAIN交付的实际可读绝对路径
"$PY" "$REPO/train.py" validate "$DNA_RECIPE" --runtime "$DNA_RUNTIME"
# 两节点共同训练时，每节点分别运行；NODE_RANK为0/1，地址端口来自实际分配
"$PY" -m torch.distributed.run --nnodes=2 --nproc_per_node=8 \
  --node_rank="$NODE_RANK" --master_addr="$MASTER_ADDR" --master_port="$MASTER_PORT" \
  "$REPO/train.py" train "$DNA_RECIPE" --runtime "$DNA_RUNTIME"
```

上述16卡示例仅适用两节点各8卡实际获配时。两节点也可一训一评先迭代，先由单节点烟雾实测选择：比较ZeRO2 BF16、micro/GA和有效tokens/s，显存保余量；FP8仅在现引擎真实支持且数值/保存验证通过后采用，首次不为FP8无限等待。正式训练前完成真实前向/反向/optimizer step、完整保存及同配置恢复，并观察loss/裁剪前梯度范数和非有限值；启动不等于数值正常。固定通过配置并提交个人代码分支，本任务不授权push或改共享环境。

#### 目标benchmark和评测办法

| 目标 | 固定范围与方法 | 解释边界 |
| --- | --- | --- |
| 首要：GUE | 28端点、固定test共81156题，逐端点保留原标签词表；复用现评分器，报告官方端点指标、有效解析数/总题数、无效输出/API失败；accuracy/MCC/F1等具体指标按端点scorer固定，不猜统一accuracy | 四类数据中GUE训练737502条可直接提供相关监督；训练端点数不等于评测得分已齐 |
| 主要泛化：GenomeQA | 固定revision `f504767e8eba9d46b1390a642b207519828d1468`，六端点2600题：enhancer/promoter、splice、eukaryote、histone、TFBS各500，motif100；question/options→A–D，按subtask accuracy，采用与此数据匹配的历史官方choice scorer | 代码基线 `d7b8648ede77f9bd0833e7f53d7469a08fd89c76`；新版DNAIntelligenceIndex不同，不能混成同一套件。名为 `mcq_carbon/train` 的内容仍只供评测 |
| 数据迭代专项 | 计算任务按操作参数/参考答案比对，格式任务按可执行约束检查；交规则及有效覆盖数 | 这400条训练数据不能自测冒充独立泛化结果；现有未固定专用评测集则先明确未评估，不新建split当已授权 |
| 回归观察 | 资源许可时跑既有固定IFEval及通用子集，以同模型同解码比较前后 | 不能把通用总分替代DNA计算/格式能力；新增大范围评测预算先与wzc约定 |

现有推理/评分代码正本导航：`/nas/nas8/users/wzc/docs/maps/T50-sglang-model-benchmarks/tickets/04-pro5000-resume/clients/` 及 `07-h08-scientific-completion/`；固定端点合同 `07-h08-scientific-completion/endpoint-contract.json`、`model-contract.json`、`protocol.py`。这些是wzc运行包，现有 `launch.py` 写死旧模型/run/deadline，**不能让dzh直接执行**。TRAIN须交DNA限定的服务启动/客户端/scorer命令，使用本次模型名、tokenizer、端口、测试路径和独立输出，包含一条真实小样成功记录。具体GUE已核客户端为 `07-h08-scientific-completion/clients/standard.py`，冻结N数据 `/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/GUE`，H可读桥 `/mnt/n/wzc/shared/nas7/AI4AI/benchmarks/scientific-v1/prepared/GUE`；实际挂载和权限仍需交接确认。该包 `scorer-assets/standard-code/score-standard.py`、`metric-sources/` 和 `scorer-assets/cases-prepared.json` 固定评分及端点。以下只为已核参数形状，服务与可搬运runtime由TRAIN给齐后执行：

```bash
python3 "$CLIENTS/standard.py" --run "$NEW_EVAL_RUN" --model "$SERVED_MODEL_ID" --list
python3 "$CLIENTS/standard.py" --run "$NEW_EVAL_RUN" --model "$SERVED_MODEL_ID" \
  --endpoint GUE/mouse/0 --ports "$GATEWAY_PORT" --concurrency 16 --fresh-protocol
```

**新模型必须带 `--fresh-protocol`**，否则历史wrapper可能继承旧C0预测。上例只跑一个端点；完整GUE按固定清单循环28端点，各自独立结果，不能调用旧全模态supervise脚本。main SFT入口读prepared HF dataset，不能直接传入新binary index；TRAIN必须把reader适配与配置一并交付，不能只给git HEAD。完整技术交接证据见[训练交接说明](../../scratch/desk/dzh-native9b-sft-handoff-20261118.md)。

SGLang旧参考0.5.22与H CUDA overlay不代表其他GPU可复用。评测固定temperature=0、seed42、thinking关闭、EOS和max_new_tokens；新原生9B与其训练前基线必须一致。模型加载、请求成功和官方评分分别验收；无效解析不能被过滤出分母。

**基线与迭代顺序：**B0为同一原始9B未SFT；D1为分类SFT；D2为D1配方加入扩量后的计算/格式SFT。D1/D2保持同总输入token预算，并分列监督token、各任务配比和训练步数，避免把训练更久当数据更好；不因看到test结果调参。不同epoch、tokenizer、global batch、解码或模型起点必须标注，不能作严格因果比较。CPT、变异及续写本轮不做实验，原能力清单保留后续。

#### 开始GPU前必须由共享方交清的三项

1. TRAIN：原生9B起点、可读代码快照、新recipe/runtime、GPU Python/overlay、通过的小样与保存恢复证据，以及DNA服务/客户端/scorer可执行命令；目前仅发现旧示例，不能声称这包已经齐备。
2. DATA：DNA限定原生编码配置/入口及实际manifest，dzh或其运行账号可读；共享九lane正在生产不等于该交付已验收。
3. wzc/RESOURCE：两节点具体名称/型号、CPU/RAM、GPU时长/上限、存储域/输出目录/端口和不抢占现有任务的分配。未提供不擅自猜h01/h02或复用当前业务lease。

缺其中一项，由对应共享方补，不要求dzh自行猜测历史脚本；dzh可并行做原数据准备与首批代码熟悉。

## 交付与验收

本轮新增独立实验交付：B0/D1/D2对照表（模型/数据版本、输入与监督token、global batch、步数、GPUh、逐端点指标/有效解析分母），可读配置与代码版本、实际训练checkpoint、评测预测和正式scorer结果；附一条从编码到组批再到训练/评测的复现命令。首次可先完成B0＋D1，D2待数据扩量；不能把准备或提交请求算训练完成。以下保留原数据五阶段交付目标，本轮训练只聚焦SFT。

总体目标按Carbon-X/FineDNA八域和现有DNA benchmark的实际输入→目标补齐能力，不能由条数或源卡覆盖判定完成。续写保留在完整能力清单、实施时间另排；RL只列后续接口。通用回放由共享配方负责，不在DNA方向重复建设。各阶段独立交付、分别验收，外部接口待接不阻塞已有来源和目标的下一小批。

### 一、先把当前状态和本批范围写清楚

更新现有HANDOFF及一张能力表即可，不另建状态系统。每行写：**能力/阶段、输入→目标、来源版本、实际批次及数量单位、L1/L3路径、构造方式、L4/消费状态、具体缺项**。现有记录可直接引用；没有payload/原生目标的写待接，不按源卡计数算完成。

| 阶段 | 当前行动与交付条件 |
|---|---|
| 一：分类交接 | 复用已完成四批及GenomeQA覆盖表，补端点/标签/scorer或具体依赖；不重复构造、编码或等待训练跑完 |
| 二：计算与格式遵从，当前优先 | 优先接FineDNA原生sft_dna_computation和sft_instruction_following；首批选一个明确原生train分片或有界记录范围，交实际messages/目标与规则侧表、覆盖操作及缺项。计算与格式两类分别列状态 |
| 三：问答、多轮、序列分析 | 分别接sft_biology_qa、sft_chat、sft_sequence_analysis，保留原上下文与回答；不能用分类标签编造分析。可以按单域逐批交，不要求三域同时完成 |
| 四：变异效应与机制 | 先原生SNV效应监督，再分列Coding/Non-SNV等精确目标；保留窗口、变异、参考/替代等位与已有解释，缺字段如实记，不新造因果真值 |
| 五：序列续写 | 在总能力清单中保留，实施时间由wzc排定；输入上下文→后续序列与目标区间单列，不能用一般CPT或reasoning代替 |

FineDNA八域是参考清单，不是仅凭下载整个sft_mix就认定能力已齐。分类域16,396条已在四批中；原生computation/格式遵从及其他域的实际原件优先定位，未接收的保留缺口。mix和分域配置是替代接收路径，不相加为新增来源。

先补14个原生来源文件的来源表与信息缺项，并把已有CPT、SFT、L4路径对应起来；可直接扩现有manifest/HANDOFF，不另建平台、不搬动旧数据。L1原始来源、L3用途视图与L4模型编码分开登记，不能把筛选切窗后的CPT直接当L1。物种/组装等先用原生字段及现成来源说明，查不到的保留未知；新增映射注明依据。

### 二、后续怎样合理收窄单批范围

允许按**一个能力/操作、一个来源版本或文件、一段明确原生train记录范围、可用时间与资源**收窄批次。先交可读小批，再扩已选来源；本批成功不写成整个阶段或完整能力已完成。

每批在HANDOFF写清四件事：**本批做什么、暂缓什么及原因、这样会少覆盖什么、何时或满足什么条件接回**。例如本批可先处理计数/GC，翻译或Tm因参数缺失另列；但不能把总DNA计算目标改成只剩计数/GC。QA、多轮、分析、变异与续写即使暂缓，也保留具体输入/目标与下一依赖。

不自行把数据质量选择变成全局准入门。新加ACGT比例、长度、物种/任务子集等条件时，写明配方、适用范围和已有排除量，交wzc决定是否扩大应用。现有ACGT90产物保留为候选；是否另补更宽口径由wzc决定，不要求立即重做已有批次。

不能靠缩短/改写科学输入、把真实碱基窗口静默丢弃、把缺失答案当负类、用CPT冒充SFT或改掉指标来缩小问题。保留既有原标签、参考版本、输入/目标边界；原报告保留历史事实。

### 三、实际首批的最小交付

交可读JSONL/Parquet或已有固定引用、一个构建/接收入口及实际命令、一页阶段结果。每条保留来源ID/logical_id、任务、原生输入/答案及原划分；另存construction_method、recipe_id/version、target_origin、rewrite_status=not_requested。原生SFT保持messages/domain/chat_template_kwargs，rewriting的auto_dna_tags差异不统一覆盖。

规则补充只用确定的操作与参数计算答案：阅读框、遗传密码表、坐标基准/链或Tm条件不明时列缺项，不猜。来源自带解释原样保留并标明来源属性，不要求新增长CoT。

完成条件是“所选范围有实际可读产物、输入/目标明确、同遍构建计数与失败项、边界和未闭合项清楚”；只交计划、目录或源卡总数不算首批。列出阻塞可以完成阶段汇报，但不能替代缺失能力的实际构造。各阶段由wzc分别验收，不把任何一批报告当全局完成。

## 范围与边界

负责人账号dzh；已有数据、源文件和报告只读，新增产物写 `/nas/nas8/users/dzh/work/` 下新版本目录。历史报告在独立归档快照保留，新结果另写版本或更新当前HANDOFF并保留后继关系。不得覆盖旧数据、删除原件、切换共享catalog或改运行中的下载、编码与训练。

dzh本轮负责DNA L3迭代、原版tokenizer L4编码、独立9B SFT及评测；DATA提供编码模板和输入，TRAIN提供模型、训练/服务/评分配置与技术支持。loader或scorer待接不妨碍其他已具备原生输入/目标的批次，也不构成重新构造已完成L4的理由。

流式L1已有本地回放结果直接引用；真实网络试验放在后续确实需要的下载中，用小样测量，不阻塞阶段二，也不要求所有原生Parquet重写。记录级Parquet＋ZSTD、稳定记录身份、索引与manifest等格式及方法见本任务[统一技术附件](B-20261117-06/technical-reference.md)。

本轮允许在明确分配的两节点和时长预算内开展独立9B SFT训练及评测；不做CPT、RL，不用benchmark测试题/答案/rubric及其改写构造训练；本地BioReason测试集保留测试用途，独立train线索另落实。原有下载/CPU权限沿既有约定，大下载或额外GPU/API预算不因任务更新自动扩大。新增工作不要求去重、split、来源内容审计、哈希扫描或独立对账。

## 协作与时间

接单先交更新后的五阶段能力表与阶段二本批范围，和wzc约定首批时间；随后交计算/格式遵从的可读批次，不等待旧分类验收或训练结束。后续按三、四、五阶段接续，允许已具备条件的小批先交，暂缓项保留回接条件。

每批回报阶段/操作、实际数据与代码路径、数量与单位、完成状态和下一依赖。任何全局范围缩减或新增全局过滤规则由wzc确认；dzh可在已定目标内选择有界首批，无需把普通批次选择变成新的审批流程。

## 变更记录

- 2026-11-17：按用户要求新建任务书，明确HANDOFF沿用旧两阶段、遗漏中间能力、串行验收等待及额外CPT筛选的偏差；保留已完成产物，当前聚焦计算/格式遵从，按批次而非改目标收窄。
- 2026-11-17：按用户追加要求，归档本次DNA工作中可找到的历史提交文档、报告与相关回执，保留项目路径、版本和源时间；报告存档不计训练数据备份。

- 2026-11-17：按用户要求补充来源信息反馈与CPT/SFT组织：L1按来源/版本，L3同一条目体系区分用途，L4按模型/配方；直接复用原生元数据和现成定位，未知物种/组装/坐标单列，不搬迁或重构已有数据。

- 2026-11-17：用户同意合并任务书；本页成为dzh DNA任务唯一当前正文，吸收原1116-01的目标、起点、格式与技术附件，原任务书及附件完整归档。归档表示执行安排被替代，不代表所有能力已完成或验收。

- 2026-11-18：用户新增两节点独立9B SFT＋评测任务；补原版Qwen不扩词表、并行离散编码、训练与环境交接、GUE/GenomeQA评测和对照协议，覆盖旧“只交L3、不训练”的范围。两节点名称/用时及原生9B可执行配置包仍由共享方明确，不冒称已获配或已完成GPU验证。

- 2026-11-18：独立审查发现两个技术附件仍含旧264472/仅交L3合同，已加明确历史范围覆盖；补齐异步评分owner启动属于交接包必要内容。
