# PPU、H100 与 Pro5000 单节点训练、推理及数据处理评测方案与结果

状态：首轮PPU×16／Pro5000×8执行与归档已完成；用户于2026-11-09 01:59 UTC授权**再运行12小时，第二轮测量及进程收尾已完成，原截止13:59:16 UTC**。首轮进程曾在01:51全部退出，第二轮采用独立phase2目录与新截止，首轮结果保留；**部分质量门槛未完成，部分明确失败，不能整体宣称全部通过**。首轮执行窗口2026-11-08 14:03:32至2026-11-09 02:03:32 UTC，协议v1.7。H100仅保留方案，本轮未执行。第1–46节保留首轮方案与过程证据；当前状态以本页开头及第47节为准。

最终核验：PPU已测最优4B／2K、4B／8K、27B／2K、27B／8K优化profile均具备完整短质量、独立双计时、同检查点全新进程恢复和在线供数证据；27B／2K保留A20末快照超时恢复及原保存SHA缺失例外。Pro4B／2K和8K优化profile补齐四项短门槛；Pro27B／2K标准最快配置的双计时／恢复通过，online empty-cache变体另列，不能借配对缓存参考；27B／8K分块CE质量失败保留。标准与优化、不同GB、不同恢复状态分别报告，不把恢复失败直接等同于训练计时无效。

最终状态（12:08 UTC）：PPU与Pro5000新4B／8K ZeRO3优化配置均已补齐短质量、正式双重复、同检查点全新进程恢复与在线供数。PPU 27B／8K标准双次均值2,171.63 target/s；新的27B／8K ZeRO3私有FLA已通过028完整A20／B20及共同plain短质量审计，正式双次均值7,349.10 target/s已核验，原检查点全新进程恢复和在线供数也已通过，供数7,330.56 target/s、相对配对缓存均值99.75%；ZeRO2分块CE多步OOM已停止。Pro5000每卡1及2在途的两组六点开放负载均已核验；max2改善TTFT但160／329请求TPOT超门槛，不继续并发扫描。新增4B／2K ZeRO3优化形状的完整20步短质量通过，但两次正式计时均在训练前被遗留8K形状断言拦住，按预设停止条件不再修复：吞吐未测得，恢复／供数HOLD，不能写成质量失败或零吞吐。测量已结束，自有进程及四个控制代理已关闭。PPU额外MB2几何候选错过预登记启动窗，未进行GPU测试；该项保留为未测，不能声称达到理论或更大微批容量极限。

用户要求的“尽可能拉满”，落实为**搜索整机最高有效吞吐**：增加microbatch／调整累积、必要时改变全局batch；推理扫描并发与负载；同步采集逐卡显存、busy、频率及功率。PPU27B／2K优化正式窗口物理显存94467–94971MiB／卡（96.5–97.0%），Pro27B／2K已测窗口约98.9–99.2%；这两项各卡busy第10百分位均100%。busy100%不代表达到Tensor Core理论峰值；也不为填满显存而增加无效工作。**这是两轮评测预算内已测最好配置，不是已证明的硬件理论极限**，未搜索完的路径明确保留。

下表均为整机非padding训练目标出现次数/s，包含真实FP32 AdamW更新。4B标准行是两次独立重复均值；GB为全局batch。不同GB不得当作同批量对照。

| 训练配置 | PPU，16卡 | Pro5000，8卡 |
|---|---:|---:|
| 4B／2K／ZeRO2 标准BF16 | 17,835.93（GB160） | 27,166.71（GB128） |
| 4B／2K／ZeRO3 标准BF16 | 17,567.20（GB192） | 27,235.48（GB128） |
| 4B／8K／ZeRO2 标准BF16 | 7,984.29（GB32） | 26,009.90（GB32） |
| 4B／8K／ZeRO3 标准BF16 | 8,227.18（GB48） | 26,177.55（GB32） |
| 4B／2K／ZeRO2 优化FLA | **43,199.76**（GB160，n=2，私有FLA，短程质量／恢复／供数通过） | **29,674.64**（GB128，n=2，FLA＋split-conv；短质量／恢复／供数通过） |
| 4B／8K／ZeRO2 优化FLA | 014统一NLL短筛失败，排除该候选 | **28,382.01**（GB32，n=2，FLA＋split-conv；短质量／恢复／供数通过） |
| 4B／8K／ZeRO3 优化FLA | **38,492.50**（GB48，n=2，短质量／恢复／供数通过） | **28,556.64**（GB32，n=2，短质量／恢复／供数通过） |
| 27B／2K／ZeRO2 标准BF16 | 3,585.52（GB128，n=1） | 无标准无offload／TP1可行分片容量，非零分 |
| 27B／2K／ZeRO3 标准BF16 | 4,453.25（MB8，GB128，n=1） | **3,156.24**（MB2，GB128，n=2） |
| 27B／2K／ZeRO3 私有FLA | **7,890.38**（MB8，GB128，n=2；短质量／恢复／供数通过，含A20超时快照恢复例外） | — |
| 27B／8K／ZeRO2 | 标准CE与固定256分块CE均多步OOM；后者仅完成1更新 | 标准容量下界超卡 |
| 27B／8K／ZeRO3 | 2,171.63（GB32，n=2；该profile恢复／供数通过） | 分块CE观察4,326.04（GB32，n=1），**质量HOLD，排除合格最快成绩** |
| 27B／8K／ZeRO3 私有FLA | **7,349.10**（MB1，GB32，n=2；完整短质量／恢复／供数通过） | — |

PPU4B共同GB128的ZeRO2标准对照为17,573.16。PPU4B私有FLA相对同batch标准提升2.422倍，精确profile的20步／全新进程恢复通过，在线供数43,196.75 target/s、feed efficiency 99.993%；第二轮新增统一plain完整20步短筛通过（最大NLL劣化0.010998）。PPU27B FLA当前双重复均值相对同MB8标准单窗口的观察比为1.772倍，精确profile恢复已通过；第二轮新A20/B20已用同一plain BF16 evaluator通过短筛，首步loss最大差0.000646815，五检查点NLL均未劣于基线。A20在20步后超时，末快照以事后完整性检查恢复使用，原保存SHA缺失仍保留，详见第47节。

共同全局batch的4B标准BF16对照如下，均为两次独立重复均值；每节点使用各自可运行的标准内核路径，反映整机与软件栈的共同效率，不是纯芯片理论比较。峰值表中的GB192／GB48结果不替代这里的GB128／GB32。

| 同模型／长度／stage／全局batch | PPU，16卡，target/s | Pro5000，8卡，target/s |
|---|---:|---:|
| 4B／2K／ZeRO2／GB128 | 17,573.16 | 27,166.71 |
| 4B／2K／ZeRO3／GB128 | 17,112.82 | 27,235.48 |
| 4B／8K／ZeRO2／GB32 | 7,984.29 | 26,009.90 |
| 4B／8K／ZeRO3／GB32 | 7,843.36 | 26,177.55 |

| 其他结果 | PPU，16卡 | Pro5000，8卡 |
|---|---|---|
| 推理 | HF静态容量点8窗口／8299请求；4B低并发满足SLO，高并发容量点均不满足。HTTP框架未取得可运行实现 | 8×TP1 SGLang真实HTTP。4B／512闭环18,270.39与开放13,983.96输出token/s均全SLO通过；27B／512闭环653.64全通过，较高开放点只有78.3%通过。27B／8K新idle-router闭环149.30全通过；最终低负载开放点27/27通过，goodput68.68，**仅证明该点，不是最大SLO容量** |
| 极限推理容量 | HF静态与HTTP分开，不跨引擎混排 | 4B／512 C4096为31,735.61输出token/s，SLO0，低于此前C2048观察32,050.96，显示该扫描范围已进入平台；不能当作服务有效吞吐 |
| CPU C6同运行时 | 184可见逻辑CPU：2K 61.868M、8K 61.972M target/s | 128物理核绑定：83.687M／83.675M；256逻辑SMT：101.207M／101.665M，约254.5／254.6逻辑CPU当量 |
| CPU单输入管线 | 与独立stream容量分列；在线winner供数见上 | C4单管线约4.13M target/s；4B BF16 winner在线feed efficiency99.9756%；27B MB2旧在线OOM；新逐forward回收显存变体供数2,761.79，未借旧恢复准入 |
| FP8 | 本机已安装TE／TorchAO候选受能力保护拒绝，未形成可运行整模型成绩；不推断PPU硬件永久不支持 | 4B MLP96的MB8两stage通过20步短筛，正式吞吐21,668／22,277，慢于BF16；27B匹配50M显存配置MLP192连续4更新有限、候选约2,560，未晋级。不能说Pro不支持FP8，也不能把短候选当正式成绩 |

恢复按具体profile覆盖：PPU4B／8K ZeRO2及3的MB1／GA2／GB32全部16卡通过，第二轮另补齐标准ZeRO2峰值MB2／GA1／GB32恢复；ZeRO3峰值MB3仍待核；PPU27B／2K ZeRO2 MB1、ZeRO3 MB4及FLA MB8通过。Pro27B／2K实际最快MB2全部8卡通过。保留失败：PPU4B／2K ZeRO3 MB1采样参数误差超门槛；Pro4B标准ZeRO2／8K winner恢复NLL误差超门槛，新FLA＋split-conv配置独立恢复通过；第二轮Pro4B ZeRO3／2K MB8恢复NLL及采样参数超门槛，8K MB2全部8卡新增通过；Pro27B／8K分块CE相对原CE的NLL劣化0.02365>0.02。旧Pro ZeRO2 GA>1丢梯度成绩全部失效，本表仅使用进程内修复后的重测。

**边界：**冻结英文语料约0.7MiB、173406 token，训练／CPU跨epoch重复。CPU C6是独立完整stream容量，不是共享去重单管线，也不是2GiB冷盘吞吐。PPU184可见CPU不证明宿主物理核数。推理使用同一重复prefix、禁prefix cache、固定256输出；HF静态与HTTP分别报告。没有长期收敛、广泛任务质量、跨节点训练、H100结果或加权硬件总排名。

机器可读入口：[核验CSV](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/control/verified-results.csv)、[核验JSON](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/control/verified-results.json)、[结果图](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/overview.png)。[复测技术栈与入口](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/REPRODUCE.md)。最终99行记录、91份来源审计SHA（47份首轮继承＋44份新增），并附16单元训练覆盖矩阵、质量／恢复／优化失败状态。两节点原始rank日志、请求和遥测留存；`CURRENT-RESULTS.json`指向主代理核验副本，原生`results.json`／`report.md`为过程快照，可能含旧无效行，不作自动排名依据。

## 1. 必须先明确的硬件与模型事实

| 对象 | 本方案采用的事实与核验边界 |
|---|---|
| PPU 1.1 | 现场为16×PPU-ZW810E，每卡97,920MiB，Driver1.3.2-d7f5a2；4B BF16训练已有实际更新。厂商名称“PPU1.1”不自动等于SDK或芯片代次；FP8与高效混合注意力训练路径待验。 |
| H100 | 8卡；必须确认 SXM / PCIe、显存、NVLink / NVSwitch、功率限制。现有文档同时存在原 H100 池与独立 h100-test，不能擅自选择其中之一。 |
| Pro5000 | 现场为8×RTX PRO 5000 72GB Blackwell，每卡73,415MiB，CC12.0。不能与RTX 5000 Ada或旧Quadro RTX 5000混用支持结论。 |
| Qwen3.5 | 官方4B配置为32层，其中24层线性注意力、8层全注意力；27B为64层，其中48层线性注意力、16层全注意力。主测文本分支，视觉分支冻结且不执行；记录实际训练参数量，不用营销参数量代替。 |

模型结构依据官方 [4B config](https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json) 与 [27B config](https://huggingface.co/Qwen/Qwen3.5-27B/raw/main/config.json)。执行时冻结模型 revision、权重清单、tokenizer 和 config 的哈希；同一模型在三台机器必须相同。默认使用这两个官方 checkpoint 做文本续训吞吐测试；如果改用 Base 或本地 init，三平台同步变更并登记协议修订。关闭额外 MTP 训练目标。

**Pro5000 不应预先排除 FP8。** NVIDIA 将 RTX PRO 5000 Blackwell 列为 CC12.0；TE 当前支持矩阵列出 CC12.0 的 per-tensor FP8，但 MXFP8 尚不支持12.x，NVFP4支持也有条件。该矩阵是开发版文档，实际安装版本还要验证前向、反向与更新路径。这里的结论是“应纳入候选”，不是“本机已经支持”。见 [CUDA GPU 列表](https://developer.nvidia.com/cuda/gpus) 与 [TE 支持矩阵](https://nvidia.github.io/TransformerEngine/support_matrix.html)。

**FA3 与 FP8 是两条不同优化轴。** FA3 官方 Hopper 路径提供 BF16/FP16前后向和FP8前向，不能据此声称存在完整FP8注意力训练。FA3只加速全注意力部分；DeltaNet、短卷积、MLP、输出头、优化器和通信仍需分别考虑。当前官方仓库还列出 FA4，可以作为版本和设备兼容性验证后的候选，不把对B200的支持直接外推至SM120。见 [FlashAttention 官方说明](https://github.com/Dao-AILab/flash-attention)。

Qwen3.5 的 FLA / causal-conv1d 或等价厂商实现是重点：安装包存在不等于实际调用，必须记录 dispatch、fallback 和前后向。NVIDIA 也单独提醒其 Qwen3.5 路径可能静默回退。见 [NeMo Qwen3.5 指南](https://github.com/NVIDIA-NeMo/RL/blob/main/docs/guides/models/qwen/qwen3-5.md)。PPU公开的新版训练镜像包含其他代次与其他Qwen3.5型号，不能据此证明本次PPU1.1的4B/27B可训练，见 [PPU镜像说明](https://help.aliyun.com/en/document_detail/3172892.html)。

## 2. 比较包含共同配方、同batch优化和整机吞吐寻优

| 主线 | 固定什么 | 允许什么 | 回答什么 |
|---|---|---|---|
| A：共同配方 BF16 | 模型、数据、损失、全局batch、序列长度、优化器、重计算范围、精度、分片语义 | 各平台功能等价的原生算子；不强迫PPU运行CUDA代码 | 在同等训练工作量下，整机交付速度如何 |
| B：平台优化 | 保持模型、训练目标、数据顺序、全局batch和数值准入门槛 | FP8、融合算子、FA3/其他适配后端、编译、microbatch/累积调整、合适并行策略 | 今天在限定调优预算内，平台最好能做到什么 |
| C：整机最大有效吞吐（v1.4主结果） | 模型、序列长度、训练/推理语义与数值准入 | 允许增加训练global batch，搜索microbatch/GA；推理增加全节点副本/TP/并发，直至资源边界或吞吐平台 | 本次预算内整台机器实际能发挥到多少 |

A也不是纯芯片因果比较，框架、内存与通信实现仍可能不同；B是硬件与软件整体能力。A中若分片或重计算语义无法对齐，记录偏差，移至补充比较，不伪装为严格对照。不能人为给H100关闭所有成熟算子而给另一平台保留厂商优化，也不能为了对齐最差fallback而放弃报告可用的高效路径。

每项报告整机吞吐、实际使用卡数、每卡吞吐、峰值显存与状态。主排名以整机为单位，PPU16卡对8卡符合本次问题；每卡数据仅供解释，不据此推导芯片性价比。

### 2.1 各项评测的指定技术栈

v1.1指定了逐项技术栈；v1.2在执行前按用户要求加入ZeRO-2，与ZeRO-3形成独立评测维度并同步调整矩阵、容量准入和预算。表内“首选”表示实现目标，不表示已在目标服务器验收；实际运行偏差、能力与失败以顶部快照及第15–17节为准。基准执行与汇总复用共同Python逻辑并适配设备、算子、通信和启动差异，不在docs内维护可执行程序。

| 评测内容 / 单元 | H100 ×8 | Pro5000 ×8 | PPU 1.1 ×16 | 统一测量与产物 |
|---|---|---|---|---|
| 设备、CPU与拓扑发现 | Linux `/proc`、`lscpu`、`numactl`、`nvidia-smi`、NVML | 同H100，额外核验SM与P2P | 同一Linux采集器 + `ppu-smi`及厂商拓扑工具 | Python + `psutil`，生成inventory/capabilities；读取cgroup配额 |
| 全参数BF16训练 T1–T4 / A | **PyTorch + HF Transformers原生Qwen3.5 + DeepSpeed ZeRO-2 / ZeRO-3 + torchrun + NCCL** | **与H100相同的训练harness、模型代码和双stage配方**，CUDA构建须覆盖实际SM | **厂商PyTorch/CUDA兼容运行时 + 适配Transformers + 厂商DeepSpeed ZeRO-2 / ZeRO-3 + PCCL**；模型及两种stage的前后向/更新分别待验 | scinetics中的有界训练harness；计入完整optimizer update；不使用推理引擎测训练 |
| 平台优化训练 T1–T4 / B | 上述训练栈 + **Transformer Engine FP8、FA3、FLA、causal-conv1d、Liger**；逐项验证 | 同一基础训练栈 + **TE per-tensor FP8候选、适配SM的注意力、FLA/卷积、Liger** | 同一厂商训练栈 + 厂商GEMM、融合注意力、DeltaNet/卷积与loss；低精度训练按实际支持准入 | 相同harness计数；额外记录recipe、转换范围、dispatch和fallback |
| 推理 I1/I2、单请求延迟 | **vLLM OpenAI-compatible server**，原生Qwen3.5模型实现 | **与H100相同版本/commit的vLLM**，设备内核按SM选择 | **厂商适配vLLM服务**，Qwen3.5-4B/27B支持待验 | 公共压测客户端，固定prompt token_ids、输出长度、请求级时间戳 |
| 整机推理吞吐与SLO | vLLM多实例，每实例明确TP组 | 同左 | 厂商vLLM多实例，明确TP与副本数 | 同一个Python `asyncio + aiohttp` SSE客户端，预先固定路由表、轮询分流至各实例；实际同时施压全部实例 |
| 推理开放负载确认 | 同一vLLM服务 | 同左 | 同一厂商vLLM服务 | 同一客户端按固定seed的Poisson到达计划发送，记录计划/实际发送时间与客户端延迟；客户端排队也进入用户SLO |
| 推理低精度候选 | vLLM支持的FP8；需要离线转换时用NVIDIA Model Optimizer适配路径 | 同左，按SM验证量化GEMM和cache路径 | 厂商vLLM + **QLean**量化候选，具体模型/精度待验 | 共用校准/留出数据与BF16 NLL评分器；转换工具不进入吞吐计时 |
| CPU解压/解析/过滤/去重 C1 | 统一CPU环境，详见2.2 | **与H100相同代码、依赖和参数** | **独立于PPU厂商训练镜像的相同CPU环境** | stage计时、原始字节/记录数、参考输出ID和digest |
| CPU分词 C2 | **HF Tokenizers Rust后端**，经`AutoTokenizer(use_fast=True)`加载并核验 | 同左 | 同左 | 同一tokenizer文件、批大小与special-token语义；禁用结果缓存 |
| packing / collate C3 | **NumPy + 统一CPT packer + PyTorch CPU tensor转换** | 同左 | 同左 | 相同EOS、block边界、loss_mask和尾部规则；无GPU计算 |
| CPU完整流水线 C4 / C5 | **CPython + multiprocessing + PyArrow / orjson + Tokenizers + NumPy** | 同左 | 同左 | RAM版本与本地盘版本使用同一流水线；输出校验后统计DPT |
| CPU独立完整流容量 C6，补充 | **CPython + multiprocessing(spawn) + 标准库gzip/json/unicodedata/hashlib + Tokenizers Rust + NumPy** | 同一脚本 | 同一脚本，实际环境版本另列 | 每条流独立完整遍历并全包去重；总有效目标出现次数/最大完整窗口，实际CPU核心等效利用率；不替代C4/C5 |
| 在线供数与H2D | 统一CPU流水线 + **PyTorch IterableDataset / DataLoader + pinned memory + 异步H2D** | 同左 | 相同CPU逻辑 + 厂商PyTorch DataLoader及可用的pin/copy接口 | 有界队列、生产/消费与等待计数；同一训练harness消费；pin/copy回退显式记录 |
| 数值与质量准入 | **Transformers + PyTorch**统一BF16 NLL评估器；FP32 loss累积 | 同左 | 相同模型/损失逻辑，在厂商PyTorch上运行 | NumPy/PyTorch计算loss差、梯度误差、余弦、更新与验证NLL；同一参考样本 |
| 保存/恢复 | **DeepSpeed `save_checkpoint` / `load_checkpoint`** + sampler/RNG/TE状态 | 同左 | 厂商DeepSpeed同等接口 + 厂商精度状态 | 所有rank保存；新建engine再恢复；验证下一步loss/更新，导出safetensors不替代完整训练状态 |
| 训练性能剖析 | **torch.profiler + NVTX**；仅必要时Nsight Systems | 同左 | **厂商适配torch.profiler / SDK profiler**，保留原始报告 | 独立3–5步窗口；公共层将事件归入计算、通信、数据等待，不改主计时 |
| CPU/IO/内存监控 | **psutil + pidstat / iostat / vmstat**；诊断时`perf stat` | 同左 | 同左 | 1秒采样；perf权限不可用则记缺项，不影响主吞吐 |
| 卡功耗、时钟与显存 | **NVML（nvidia-ml-py）+ nvidia-smi** | 同左 | **ppu-smi可用query/dmon接口或厂商API** | 统一单位和时间戳；整机能耗另用BMC/PDU，缺失则只报卡功耗 |
| 单节点/后续多节点通信诊断 | **NCCL + nccl-tests** | 同左，检查PCIe/P2P实际通路 | **PCCL + pccl-tests** | AllReduce/AllGather/ReduceScatter相同消息尺寸；统一以应用有效GB/s报告，原始busbw另存 |
| 分布式训练扩展 | **同一DeepSpeed/torchrun训练栈 + NCCL** | 同左 | **同一厂商DeepSpeed/launcher + PCCL** | 同型两节点，强/弱扩展分表；启动器只负责rank编排 |
| 汇总、比较与成本 | **Python + pandas + NumPy** | 同左 | 同左 | 公共分析脚本生成results.json、CSV和中文report.md；静态图用Matplotlib |

首日不另外加入Megatron、TensorRT-LLM等完整框架赛道，以免框架移植与调优吞掉短测预算。SGLang仅作为PPU厂商vLLM确实无法承载模型时的已标识备选；切换后属于平台优化线或补充结果，不能继续称为相同推理引擎对照。若必须更换A线训练框架，先登记偏差并停止该单元的严格A线比较。

### 2.2 CPU技术栈与线程规则

CPU基准单独建立三平台一致的 **CPython 3.12 CPU环境**，冻结patch版本与所有依赖；不得直接继承三个训练镜像中不同版本的数据处理库。若节点无法安装同一环境，记录为环境差异，并保留共同可运行的软件子集结果。

| 流水线阶段 | 指定实现 | 必须固定的参数 |
|---|---|---|
| gzip / zstd解压 | Python `gzip` / `zlib`；`zstandard`流式读取 | 相同压缩原件、分片、读块大小与库版本 |
| JSONL / Parquet读取 | `orjson.loads`；`pyarrow.parquet.ParquetFile.iter_batches` | 相同字段、schema、batch大小；显式限制Arrow线程池 |
| 清洗和过滤 | Python `unicodedata.normalize('NFC', ...)` + 编译后的`re`规则 | 规则版本、顺序与拒绝原因；不能不同平台换规则 |
| 全包精确去重 | `hashlib.sha256`内容键 + 确定性hash分区；分区内完整文本相等核验 | 相同分区数和最低record_id保留策略；全包范围，不只worker内去重 |
| 分词 | HF `tokenizers` Rust后端，经Transformers fast tokenizer调用 | 相同tokenizer.json/配置、`add_special_tokens`、batch大小及线程预算 |
| packing与输出 | NumPy连续数组；token_ids写`uint32` `.bin`，offset写`uint64` `.idx`，mask与元数据另存 | 相同CPT连接与切块规则；参考哈希包含mask和尾部余量 |
| worker / IPC | `multiprocessing`固定start method、确定性分片与有界队列；大数组用shared memory | 明确worker数、RUST/Rayon/Arrow/OMP线程数；不得把每个worker都设为全核 |
| RAM测量 | 内存驻留输入 + 有界RAM输出 + 完整校验消费者 | 相同计时边界；包含输出序列化与校验，不包含预加载 |
| 本地盘测量 | 同一reader/writer访问本地临时运行目录；窗口结束执行flush/fsync | 预热缓存读取为主；包含输出持久化等待，不声称测得冷盘吞吐 |
| 供数与训练接入 | PyTorch `IterableDataset` / `DataLoader`，固定采样顺序 | 生产端输出uint32，入模转换为所需整型；pin/copy及其耗时登记 |

首个共同配置使用相同worker与线程分配规则，再增加一次整机并行候选。为识别单核能力，单核测试将所有内部线程池限制为1并绑定一个物理核。不能让Arrow、Tokenizers和worker各自隐式启满整机。

可直接使用Rust后端的前提是与冻结tokenizer的完整语义一致；通过 `encode_batch` 加速时须先核验special tokens与参考输出。实现依据见 [HF Tokenizers批处理说明](https://huggingface.co/docs/tokenizers/python/latest/quicktour.html)；Parquet读取采用 [PyArrow分批API](https://arrow.apache.org/docs/python/generated/pyarrow.parquet.ParquetFile.html)。

### 2.3 训练算子、框架与现有代码的接法

**共同训练框架选DeepSpeed，同时评测ZeRO-2与ZeRO-3，不在首日同时比较FSDP。** FSDP2只作为DeepSpeed适配失败后的后续独立方案；不能把一个平台的FSDP成绩直接填入“同框架A线”。A线优化器指定PyTorch AdamW数学定义，由DeepSpeed管理FP32主权重/状态和分片；厂商替换实现须核对eps位置、weight decay、loss归一化、梯度裁剪与状态精度。B线可启用等价fused Adam，但改变optimizer数值定义则另列。

H100训练侧全注意力以已验收FA3为首选，DeltaNet使用FLA、短卷积使用causal-conv1d，输出头使用Liger fused linear cross entropy；Pro5000选择支持实际SM的SDPA融合路径，FLA、卷积和Liger逐项验证后启用。这样A线仍是共同数学配方，内核可以不同；每个内核与依赖版本都记录。若大词表CE需要改为等价chunked CE，先通过loss/梯度核验，再将其作为有标识的替代实现，不能因OOM直接丢弃输出头工作量。

FP8只先转换通过检查的Linear/MLP等区域，保留规定的敏感FP32状态；不默认将DeltaNet recurrent state或所有注意力计算改为FP8。H100与Pro5000均通过TE入口显式指定recipe、转换模块与amax策略，A与B使用同一数据/计时harness；TE BF16消融用于区分替换算子与低精度收益。ZeRO-2与ZeRO-3对TE参数与量化状态的兼容分别验证，不能由单卡FP8 Linear成功推断整机训练成功。

现有源码已核对：`scinetics/src/scinetics/train/pt/fp8_native_benchmark.py` 使用Transformers、DeepSpeed和Liger显式训练循环；`staged_benchmark.py`使用现有训练loop作有界测量；`model/fp8_te_native.py`、`model/fa3_qwen35_dispatch.py`提供相关接入线索。**旧native benchmark存在固定node7、4卡和历史依赖约束，不能原样发到三台机器运行。** 后续在scinetics中复用计数、数值检查与适配逻辑，建立参数化入口，补本次16/8卡、4B/27B、ZeRO-2/ZeRO-3和计时边界。当前仅核对源码，尚未完成这些修改。保存/恢复接口约束参见 [DeepSpeed checkpoint说明](https://deepspeed.readthedocs.io/en/latest/model-checkpointing.html)。

生产式SFT/LoRA附加单元指定 **scinetics / LLaMA-Factory + Transformers + PEFT + DeepSpeed**；PPU使用相同语义的厂商LLaMA-Factory适配。固定LoRA rank、alpha、dropout和target_modules；它是独立单元，不改变T1–T4全参数任务。

PPU使用厂商匹配的SDK/驱动/镜像、PyTorch、Transformers、DeepSpeed、PCCL与加速算子作为一个整体，不向其中混装普通CUDA wheel。官方镜像确有厂商DeepSpeed与LLaMA-Factory适配，但公开配方的其他芯片代次、其他模型规模不能证明本次目标可用，见 [厂商训练镜像说明](https://help.aliyun.com/en/document_detail/3172892.html)。PPU卡监控与通信诊断分别以 [PPU-SMI](https://help.aliyun.com/en/document_detail/3012069.html) 和 [包含pccl-tests示例的SDK工具说明](https://help.aliyun.com/en/document_detail/3030031.html)为入口，实际CLI须读取本机help。

### 2.4 推理工具、版本锁和实施状态

推理优先vLLM原生Qwen3.5实现，模型支持的官方线索见 [vLLM Qwen3.5实现](https://docs.vllm.ai/en/latest/api/vllm/models/qwen3_5/)。H100/Pro5000冻结同一vLLM版本与模型实现，算子后端随设备变化；PPU冻结厂商fork版本及其上游基点。训练进程与推理服务使用独立环境，避免vLLM依赖反向升级训练栈。

**公共客户端是正式计分入口。** 它直接把同一token ID序列提交给支持该输入的服务接口，确认服务端实际计数和新增special token一致；PPU接口若只接受文本，先round-trip校验服务端tokenization，再按实际token数准入。客户端保存每个请求的SSE接收时间及实际输出token数，计算TTFT、TPOT与goodput；`vllm bench serve`只用于单实例交叉检查，不将不同厂商CLI的汇总数字直接拼表。客户端Poisson计划包含发送截止与排空规则，记录客户端自身队列，避免将延迟负载悄悄推后。保留从实际发送计算的网络TTFT/TPOT供闭环对照；开放负载SLO另按计划到达至首token的总等待判定，名称与计时起点分别标注。

版本策略：CPU环境三台一致；H100/Pro5000训练栈尽量一致；PPU保留厂商兼容组合。历史H100记录的PyTorch2.8.0+cu128、Transformers5.9.0、DeepSpeed0.17.6、TE2.8.0、FLA0.4.1、Liger0.8.5只作为环境候选线索，不能直接宣称已支持4B/27B或Pro5000。首次准入确定满足两种GPU与目标模型的共同组合，随后冻结完整lockfile、wheel来源、镜像digest和编译架构；有必要升级时成组验证，不在不同repeat之间漂移版本。

后续至少维护五份环境锁：`cpu-common`、`train-cuda-common`、`train-ppu-vendor`、`infer-cuda-common`、`infer-ppu-vendor`；公共harness/分析脚本另以同一commit绑定。CPU环境独立容器或venv均可，CPU主成绩不需要厂商GPU库。模型转换/量化工具的环境与校准身份额外记录。

实施分为已核对的现有代码、拟复用组件和待实现适配三类：本节已完成技术选择及源码/官方资料核对；参数化harness、公共SSE客户端、CPU管线和PPU能力探针尚未实现或运行。本次交付仍是可实施方案，不能把选型写成部署成功。


## 3. 运行前发现与准入

后续Codex执行时先生成 `inventory.json` 与 `capabilities.json`：

- 主机/池身份、UTC、CPU型号/物理核/SMT/NUMA、cgroup CPU与内存额度、RAM、挂载、可用本地盘空间。
- 完整卡名、卡数、显存、设备标识、互联拓扑、P2P、功率上限、时钟与温度；记录实际可用设备，不把16张可见卡等同于16张空闲卡。
- 驱动、运行时、编译器、PyTorch及厂商fork、训练/推理框架、通信库、TE/FLA/注意力与卷积包版本、镜像digest、代码commit与补丁哈希。
- BF16、低精度GEMM、全注意力、DeltaNet、短卷积、loss、优化器、collective 的实际前后向小样本能力；ZeRO-2与ZeRO-3分别检查，训练要求真实optimizer update。记录 unsupported / fallback / error，不能仅检查import。
- 输入以 `storage_domain + absolute_path + hash` 绑定。现有H100池、Pro5000池、h100-test互不共享数据；PPU按独立域处理。模型/语料传输和环境安装单独计时，不混入稳定吞吐。

资源检查与运行沿用[资源执行器说明](../../../server/tools/resource-executor.md)，但现有八节点配置没有自动覆盖PPU和h100-test。未纳管节点须补明确节点适配与锁，不能拿旧plan启动。只使用本次明确选定、空闲且获得授权的资源；有其他任务则等待或记录受干扰结果，不杀现有进程。

### 3.1 两种stage分别做显存准入

ZeRO-2分片optimizer状态与梯度，但每个DP rank保留完整模型参数；ZeRO-3额外分片参数，并在计算时收集所需参数。因此不能只用整机总显存判定ZeRO-2能否运行。

先用实际唯一参数量P、最大计算单元参数量L、DP数N，以及真实buffer/梯度精度，调用本机DeepSpeed的 `estimate_zero2_model_states_mem_needs_all_cold` 与 `estimate_zero3_model_states_mem_needs_all_cold`，厂商fork则核对对应API。估算结果不代替微批次前后向和optimizer更新实测。

作为前置检查，在BF16参数/梯度、FP32主权重与Adam双状态的理想分片布局下，每卡状态下界约为：ZeRO-2 `2P + 14P/N` 字节；ZeRO-3 `16P/N` 字节。实际DeepSpeed还有FP32梯度、参数收集、通信buffer与临时副本；官方无offload估算口径给出ZeRO-2 `4P + 16P/N`、ZeRO-3 `18P/N + 4L`，因此不得拿理想下界当实际显存需求。具体实现以其版本与状态布局为准，见 [DeepSpeed显存估算说明](https://deepspeed.readthedocs.io/en/latest/memory.html)。

| 名义模型 / DP数 | ZeRO-2理想状态下界，每卡 | ZeRO-3理想状态下界，每卡 |
|---|---:|---:|
| 4B / 8 | 15 GB | 8 GB |
| 4B / 16 | 11.5 GB | 4 GB |
| 27B / 8 | 101.25 GB | 54 GB |
| 27B / 16 | 77.625 GB | 27 GB |

表中GB为十进制，仅为按名义参数量推算的下界，未含激活、收集、临时buffer和冻结视觉参数；首次执行必须替换为实际模型布局。由此推断：27B、8卡、标准FP32 Adam状态、TP=1且无offload的ZeRO-2，在每卡80GB设备上也不能仅凭640GB整机显存视为可行；16卡PPU则须检查单卡显存和厂商实现。FP8 GEMM不会自动解除这一状态容量限制。

下界与已核实状态布局已证明超过可用显存时标记 `capacity_infeasible`，保存估算依据，不强行触发OOM；估算不确定但可能可行时只做一次受控容量试跑，失败标记 `oom_observed`。两种状态区分预测与观测。ZeRO-2容量失败不阻断ZeRO-3；不通过CPU offload、8bit optimizer或LoRA偷偷补齐主矩阵，这些只能是单独命名的附加方案。

## 4. 统一输入和训练工作量

主测全参数文本续训（CPT式 next-token loss），覆盖完整前向、反向、梯度通信和optimizer update。它能避免SFT答案占比不同造成分母歧义。若日常工作以SFT/LoRA为主，附加一个独立的固定SFT配方；不与全参数成绩混合。

训练语料采用同一冻结自然文本token流，不用纯随机token作为主成绩。三平台直接读取同一预编码结果的本地副本，输入覆盖中文、英文、代码/数学、科学文本，默认按参考token数量30%/30%/20%/20%抽样；抽样清单在执行前一次冻结。不要为了速度改变过滤规则或缩减难处理样本。

主配方将文档以EOS连接为连续CPT流，再切等长block；允许跨文档上下文是本协议的明确语义。所有平台相同，block间重置状态。独立样本SFT packing必须额外验证全注意力、DeltaNet与短卷积均正确隔离样本，不能只重置position_ids；不支持时另列未打包SFT测试。

| 单元 | 模型 | block长度 | 全局序列数/update | 名义输入token/update |
|---|---|---:|---:|---:|
| T1 | 4B | 2,048 | 128 | 262,144 |
| T2 | 4B | 8,192 | 32 | 262,144 |
| T3 | 27B | 2,048 | 128 | 262,144 |
| T4 | 27B | 8,192 | 32 | 262,144 |

2K/8K覆盖常见训练与较长上下文，32K为后续扩展，不放入首日核心矩阵。A、B各跑四个单元，再分别覆盖ZeRO-2与ZeRO-3，最多16个计划单元/平台（见4.1节）；B若未找到有效优化，重用同stage且有标识的A结果，不凭空再称提速。

共同优化器拟定AdamW：lr=1e-5、betas=(0.9,0.95)、eps=1e-8、weight_decay=0.1、grad_clip=1，固定lr、dropout=0，loss按全局有效预测目标归一化，FP32 loss累积/归约，固定seed42。此处lr用于短程数值检查，不构成生产学习率建议。视觉分支冻结；文本参数全更新；FP32 Adam状态；关闭CPU/NVMe offload。

A分别使用DeepSpeed ZeRO-2与ZeRO-3、TP=1（见2.3/4.1节）；全Transformer block重计算，并保证A线三平台一致；B线的重计算变更显式记录。每卡microbatch从1开始，梯度累积满足 `global_batch = DP × microbatch × accumulation`。若训练器结构不同但数学等价，单列实际实现。不能仅依据world_size计算DP，TP/PP组不是额外数据副本。rank间同步与loss缩放须核验。

B在各自ZeRO stage内调microbatch、重计算和TP，但保持全局batch；stage切换作为独立维度，不能混入同stage优化收益。候选TP须检查Q/K/V头、线性注意力头与隐藏维度切分：27B的24个Q头不能直接均分至TP16，KV头复制也需后端支持；不盲设“16卡就TP16”。候选限TP1/2/4/8中已通过检查的配置。

### 4.1 ZeRO-2与ZeRO-3的独立评测矩阵

v1.2将 `zero_stage ∈ {2, 3}` 提升为独立实验维度。两种stage共用 **scinetics有界harness + Transformers + DeepSpeed**；NVIDIA使用NCCL，PPU使用厂商DeepSpeed/PCCL，分别核验两种stage，不能由ZeRO-3通过推断ZeRO-2通过。分片定义依据 [DeepSpeed ZeRO说明](https://deepspeed.readthedocs.io/en/stable/zero3.html)。

| 基础单元 | 模型 / 长度 | A：共同BF16配方 | B：该stage内的平台优化 |
|---|---|---|---|
| T1 | 4B / 2K | T1-A-Z2、T1-A-Z3 | T1-B-Z2、T1-B-Z3 |
| T2 | 4B / 8K | T2-A-Z2、T2-A-Z3 | T2-B-Z2、T2-B-Z3 |
| T3 | 27B / 2K | T3-A-Z2、T3-A-Z3 | T3-B-Z2、T3-B-Z3 |
| T4 | 27B / 8K | T4-A-Z2、T4-A-Z3 | T4-B-Z2、T4-B-Z3 |

每平台最多16个计划单元，各有效单元正式重复2次；显存下界已证实不可行、unsupported、OOM或预算未完成的单元仍占矩阵位置并注明状态。4B的2K/8K双stage对照优先完成；27B先做两个stage各自的容量准入，可行者进入正式测量。不能因预计ZeRO-2较快或ZeRO-3省显存而省略另一项的准入或可行测试。

**A线同节点stage对照只改变分片策略及其必需参数。** 固定TP=1、DP组、初始权重、BF16/梯度及optimizer状态精度、数据顺序、global batch、microbatch、accumulation、重计算范围、算子后端与优化器。默认microbatch=1；若后续做更大microbatch的受控对照，两stage使用共同可行值。两者均关闭offload；通信公共选项显式冻结，例如 `reduce_scatter=true`、`contiguous_gradients=true`、`overlap_comm=false`、`reduce_bucket_size=25_000_000`（元素数）。

ZeRO-2的参数更新后all-gather bucket和ZeRO-3的prefetch、参数持久化/重用配置单独记录。A线ZeRO-2 `allgather_bucket_size=25_000_000`；ZeRO-3 `stage3_prefetch_bucket_size=25_000_000`、`stage3_param_persistence_threshold=0`作为共同起点，其余stage特有值在首跑前显式锁定。厂商不支持的参数记录实际语义，不静默忽略。上述值是受控起点，B线可在原有有限预算内调节并开启通信重叠。

ZeRO-3初始化使用分片感知加载路径，避免先在每卡完整加载27B导致虚假的运行期OOM。记录初始化、首个update与稳定窗口各自峰值；ZeRO-2首步optimizer state惰性分配同样必须覆盖。没有完整optimizer update不算容量通过。

**B线在每个stage内部优化，不自动切换stage。** ZeRO-2与ZeRO-3可分别选择microbatch、累积、重计算、融合算子与FP8配置，保持global batch和训练目标；得到B-Z2、B-Z3两组结果。若B另使用TP>1，记录为部署配置，不能将其与TP=1的stage差异全部归因于ZeRO。FP8收益必须比较同一stage、同一实现的BF16/FP8；stage收益必须比较同一精度和配方。

每个可行成对单元报告：

- `stage_speed_ratio = T_Z2 / T_Z3`，按相同T1–T4与A/B类型配对；A解释分片策略，B解释各stage调优后部署表现。
- 各stage整机有效token/s、均值/p95 update时间、峰值allocated/reserved和整卡显存、显存余量、通信关键路径与重计算开销。
- `memory_saved_fraction = (peak_Z2 - peak_Z3) / peak_Z2`，两者使用相同类型峰值与测量范围；不能混用allocated和整卡占用。
- 各stage通过数值准入的最佳microbatch、首次有效update时间、保存/恢复状态；速度差低于重复噪声则标记未分辨。

缺一stage的有效吞吐时不计算速度比；容量不可行不能填0 token/s。先展示完整双stage表，再给“本节点建议stage”和原因：同配方性能、可承载长度、实际优化后性能与显存余量共同决定，不预设ZeRO-2一定快或ZeRO-3一定慢。


## 5. 主指标、计时与重复

**训练主指标：整机有效输入token/s。**

`T_train = 测量窗口实际消费的非padding输入token总数 / 窗口wall-clock秒数`

同时报告 `T_target = loss_mask有效预测目标总数 / 同一窗口秒数`，以及输入/目标token/update、序列/s、平均与p50/p95 update耗时。纯CPT通常每block少一个预测目标，以训练器实际shift与边界处理为准。不得把padding、重计算、TP副本或重复rank计入新增有效token；吞吐按总token/总耗时，不能简单平均逐步token/s。

计时窗口包含取预编码batch、H2D、全部梯度累积的前后向、通信、裁剪、optimizer与必要同步。采用所有rank就绪后开始、最后一个rank完成后结束的墙钟窗口，窗口边界同步；逐步诊断用rank最大耗时。不要在每层或每microbatch插入不必要的同步改变通信重叠。主窗口不开profiler，不保存checkpoint、不做验证；日志缓冲并在窗口外刷盘。数据预处理端到端测试另见第8节。

每单元先预热至少5个完整update，直到编译完成、形状稳定。预热最多5分钟，不能把未稳定结果标成稳定成绩。正式窗口目标60秒且至少10个完整update，最长180秒；到完整update边界收尾。达不到最小步数则标记样本不足，不能挑最好三步。各配置正式重复2次，独立恢复同一初始权重和优化器状态，数据前缀相同。模型/精度改动后的量化历史与编译状态也按协议初始化。

同stage比较顺序采用A→B、B→A；同精度ZeRO-2/3比较第一轮Z2→Z3、第二轮Z3→Z2。可在单元内交错次序，消融采用倒序第二轮，尽量抵消温度/频率漂移。两次运行各自是重复单位，步不是独立重复样本。报告两次原值、中位数、范围；只有两次不声称统计显著。跨重复差异>5%可增加一次，增加预算上限5分钟，保留所有有效结果。收益小于噪声时结论为未分辨。

另记录加载耗时、首次编译耗时、到第一个有效update时间，以及固定小任务的启动到完成wall-clock；短任务可能由这些开销主导。由稳定吞吐推算10亿token耗时仅为外推，不代替真实长训时间。

## 6. 优化候选及公平归因

每模型两个stage合计最多筛选3个额外候选，每个最多30秒测量/3分钟总时长；每平台候选筛选总预算12分钟。先通过正确性再以速度选择，保留失败。确认重复使用未用于挑选最快窗口的后续测量。

| 优化轴 | H100 | Pro5000 | PPU |
|---|---|---|---|
| GEMM低精度 | TE BF16→TE FP8；冻结recipe与转换范围 | 若为CC12.0，尝试已安装版本支持的FP8；不默认MXFP8可用 | 厂商明确支持且完成训练验证后尝试，INT8推理不是FP8训练证据 |
| 全注意力 | 已验证FA2/FA3/其他可用后端 | 适配具体SM的SDPA/FA/其他后端 | 厂商融合注意力 |
| DeltaNet与短卷积 | FLA/causal-conv1d或等价高效路径 | 验证SM支持及有无静默fallback | 厂商实现或明确标识的回退 |
| 其他 | fused CE/linear CE、RMSNorm、MLP、AdamW、compile、预取、通信重叠 | 同左，尤其注意显存与PCIe通信 | 选厂商成熟路径，记录融合范围和通信实现 |

大词表输出头应重点检查是否物化巨大logits。融合CE必须保留相同的loss、label shift与mask语义。优化器状态精度改变、8bit optimizer、CPU offload属于独立配方，不混入当前A/B精度收益。

H100若要解释FP8收益，至少对T1增加或复用同实现的四角比较：BF16+基础注意力、BF16+优化注意力、FP8+基础注意力、FP8+优化注意力。比较精度时TE BF16与TE FP8共用转换范围和注意力后端；native BF16→TE BF16→TE FP8可分开融合实现与精度。预算只够组合配置时，明确只能报告组合收益。

现有[0.8B单节点FP8记录](20261026-qwen08-fp8-speed.md)已经显示，组合收益和FP8自身收益明显不同；其具体速度不能外推至4B/27B。

每个最终配置另采3–5个update的短profiler，区分MLP/GEMM、全注意力、DeltaNet/卷积、CE、通信、数据等待；重叠区间不能直接相加为100%。记录实际FP8模块/参数覆盖、amax/scale与饱和情况，确认没有自动回退。profile窗口不进入主成绩。

## 7. 数值门槛：短测能证明什么

先在固定小batch上使用可靠BF16路径作参考，跨平台核验loss、logits子集、梯度范数与若干固定参数的梯度/更新。A平台间BF16差异先于优化筛选检查；loss偏差>0.01 nats/目标token先判HOLD并定位，不能带偏差直接排名。该阈值是工程筛查起点，非数学等价保证。

B须满足：loss/梯度/参数均finite，无跳过optimizer update、异常重试或隐式减少工作。固定输入的单步loss相对参考绝对差≤0.02 nats/目标token，作为初筛；同时保存相对梯度误差、余弦、裁剪比例和参数更新，不能只看loss通过。

每模型、每个可行stage的BF16与最终B额外做同seed、相同数据顺序、相同训练token预算的短轨迹检查：默认20个update；已有确认运行若正好满足可复用。优化器step后对冻结验证token流计算统一BF16评估NLL。B相对A劣化不超过0.02 nats/目标token且无持续扩大趋势，标记 `short_numeric_pass`。失败则B只保留为失败候选，采用通过的次优配置。

0.01/0.02是本方案预先提出的短程筛查门槛；如BF16自身误差或重复噪声使其不适用，先修订协议再重跑，不能看过候选成绩后单独放宽。短测不能证明长期收敛、复杂任务质量或生产训练等价；正式采用新精度前再做更长的等token质量实验。

## 8. CPU：量化训练数据处理能力

### 8.1 主指标：数据准备有效token/s

定义 `DPT_cpu`：固定混合原始语料经过**解压/解析→固定清洗与精确去重→同版tokenizer→2K/8K packing与mask/索引生成**后，每秒交付的、经参考输出核验一致的非padding token数。单位token/s，可除以1,000展示k token/s。不能用原始字符数、读取字节或被丢弃文本冒充交付token。

CPU隔离版输入预先驻留RAM，输出到有界RAM缓冲，由固定消费者完整读取并校验；排除磁盘速度，保留内存分配、IPC、序列化和处理成本。它测CPU+内存子系统与同一软件管线，不声称只测CPU芯片。端到端本地NVMe版另外测相同流程，包含实际读写，单列 `DPT_local`；NAS版仅作存储路径补充。

准备一个统一语料包，建议解压后约2GiB且不超过最小节点可用RAM的10%；包含短/长文档、Unicode、代码、重复与固定可过滤项。JSONL+zstd/gzip与Parquet的输入份额固定在manifest；建议按参考输出token量各占50%，同一数据表示份额不重复计数。语言/文本类型沿用第4节。分词tokenizer身份相同才可复用两模型结果，否则分别跑。

校验参考包括保留/丢弃ID、规范化文本、去重结果、token_ids、mask、block边界与尾部余量；多进程通过固定ID和确定性分片合并保持结果一致。精确去重按整个语料包统一处理，不能改为worker内去重；不把不同worker的重复输出累计为吞吐。重复遍历时每遍重新执行管线、重置去重状态，不缓存tokenization结果来提高CPU成绩。

### 8.2 最小测试矩阵

| 单元 | 测什么 | 并发与测量 |
|---|---|---|
| C1 | 解压、JSON/Parquet解析与过滤/去重 | 单物理核及整机，各30秒 |
| C2 | tokenizer | 同上，固定输入及batch，独立记录token/s |
| C3 | 预分词输入的packing、mask、索引和collate | 同上；2K/8K各测 |
| C4 | 完整CPU管线 `DPT_cpu` | 1、约1/4可用物理核、全部可用物理核；各预热10秒+60秒，最终整机配置重复2次 |
| C5 | 本地盘完整管线 `DPT_local` | 最终配置，60秒×2；注明页缓存条件与写入持久性 |
| C6，18:55 UTC执行前补充 | 多条独立完整预处理流的CPU容量 | NUMA平衡、每物理核最多一进程；1/8/32/64/全部物理核的可用点各20秒，已测最佳的2K/8K各60秒；完整一遍预热，独立双进程运行时自检不计分 |

核心预算不足时先C4/C5，C1–C3用于瓶颈诊断。每项至少覆盖一个完整语料包，超时仍不完整则用固定完成分片计数并标记有限窗口，不做不完整包的去重总量推断。记录单核和整机吞吐、CPU秒/百万token、RSS峰值、page fault、iowait、内存带宽诊断与NUMA放置。CPU运行时不同时做GPU训练，以免抢内存带宽。

按有效cpuset和quota分配核，记录被系统与其他任务占用的资源。限制OMP/MKL/Rayon嵌套线程，避免进程×线程过量；可用多进程与tokenizer批处理，但软件参数与变化必须保存。默认整机测试使用可分配物理核，SMT与NUMA优化仅做一个有限候选，不无限扫参。

`DPT_cpu`为单个真实流水线指标，不把各阶段独立峰值相加，也不把它们几何平均后声称是可交付吞吐。

C6作为独立补充问题：多份完整预处理作业同时运行时，CPU能交付多少真实工作。每进程的一遍都读取整个冻结包、重新解压／解析／NFC／全包去重／分词／生成int64输入及shifted labels、mask并核验hash；不同进程是独立遍历，不是将同一遍的重复worker输出累计。统计明确为重复遍历的目标出现次数，不能声称更大独特语料、同一全局数据流或更强在线供数能力，**不并入C4/C5主分**。该执行前补充不改变原C4/C5去重与计数门槛。C6选择直接Rust tokenizer接口，原C4经AutoTokenizer并包含分片IPC，因此两者差异也含管线实现，不归因为纯CPU芯片收益。当前源码准备及编号修正均在运行前完成，尚无C6成绩。

### 8.3 CPU能否供满训练

对4B和27B的2K最佳可用stage最终配置，各增加一个90秒原始文本在线供数窗口，与同配置预编码数据基准比较；启动时预取队列限制为最多2个全局update，记录队列起止深度和消费/生产计数，避免靠预存大量batch掩盖CPU不足。

- `supply_ratio = DPT_online / T_train_cached`，两者统一为本次模型的非padding输入token/s；DPT_online为与训练并发时实测生产能力。单独CPU成绩只能提供预估，不能替代它。
- `feed_efficiency = T_train_online / T_train_cached`，反映在线管线对训练吞吐的实际影响。
- `data_wait_fraction`记录训练关键路径等待数据的wall时间占比，不能用DataLoader函数耗时简单代替未重叠等待。

建议供数健康目标为supply_ratio≥1.2、feed_efficiency≥0.95且队列无持续耗尽；这是待验证工程目标。若已离线分词，CPU原始预处理能力不足不意味着稳定训练一定受限，离线容量与在线供数分别解释。

## 9. 推理：单请求体验与整机合格吞吐

两模型都测BF16共同线和平台优化线；冻结tokenizer、prompt token_ids、精度、缓存状态、输出长度、采样参数。默认temperature=0，形状压测禁EOS提前结束、输出256 token；额外自然停止样本用于正确性检查，不能用强制长度结果代表答案质量。关闭prefix cache、speculative decoding与MTP；需要测试这些特性时另列。

| 场景 | 输入/输出token | 核心并发 |
|---|---|---|
| I1 交互/生成 | 512 / 256 | 1、8、32 |
| I2 长文读取 | 8,192 / 256 | 1、8、32 |

并发64为已有32无饱和且预算允许时的扩展，每模型最多额外一个点。每点预热后60秒、完整排空请求，计时包含排空，不丢弃窗口末尾慢请求；采集至少30条完成请求，否则标记延迟分位数证据不足。选择的生产点独立重复2次，低样本p95不声称稳定尾延迟。并发1指整机只有一个在途请求，不是每副本一个。

报告TTFT p50/p95、逐请求TPOT p50/p95、输出token/s、成功请求/s、错误率、峰值显存、排队和抢占/重计算。输入与输出吞吐分开，避免8K prompt使总token/s掩盖decode。客户端放本机并限制CPU占用，记录其CPU与服务CPU；若客户端成为瓶颈则本轮无效。

**主推理指标为满足SLO的整机输出goodput。** 拟定交互SLO：I1 TTFT≤1秒、TPOT≤50ms；I2 TTFT≤5秒、TPOT≤50ms，均按逐请求判定，并要求≥95%已提交请求成功且同时达标。报告达标请求输出token总数/完整wall时间；不达标输出不进入goodput，错误/超时请求仍进入达标率分母。该SLO是建议值，执行前可按真实业务一次修改并冻结。

固定并发扫描只能得到该负载下的表现。最终入选点额外以固定到达率的开放负载确认90秒，避免闭环并发因服务器变慢自动降压。报告最大已验证的合格到达率；未扫到极限时不称理论最大吞吐。工具度量与缓存陷阱参见 [vLLM benchmark说明](https://docs.vllm.ai/en/latest/benchmarking/cli/)。

拓扑分两类报告：最小可行TP组上的单请求延迟，以及全节点实际多副本/TP组合的总吞吐。小模型优先TP1多副本；27B先验证最小可行TP与cache余量，再试一个通信开销候选。必须同时启动全节点副本、由负载均衡实际施压；不能拿单卡吞吐乘8/16。TP改变后模型数学语义与精度不变，显式报告副本数×TP及实际占卡。

推理优化可含FP8/INT8/INT4等已支持量化，但每种精度独立列。固定校准集与留出验证集；按参考BF16 NLL劣化≤0.02 nats/目标token进行初筛，并跑固定小型正确性集检查严重退化。若量化不通过则不进入最佳合格配置；该初筛仍不等于业务质量验收。BF16 KV、FP8 KV、DeltaNet recurrent state的精度分别登记，不能统称“FP8模型”。

## 10. 总分、成本与如何决策

训练结果按平台×zero_stage分行，保留：T1–T4的A/B整机吞吐、4B/27B推理goodput与单请求延迟、DPT_cpu、DPT_local、在线供数效率、27B容量状态、启动/编译成本，以及可复现性状态。

可选总分以H100实测为100，全部比较使用相同协议的有效单元：

- 同stage训练分 `R_train,z = exp(mean(log(T_platform,j,z / T_H100,j,z)))`，j为T1–T4，z分别取2/3，A/B分别计算。缺必需单元时该stage不生成完整分数。
- 另列“最佳可用stage部署分”：每个j从通过准入且完成确认的Z2/Z3中取较快者，与H100按相同规则选出的较快者比较。该分允许平台选择不同stage，必须展示实际选择及完整双stage覆盖率，不称同stage硬件对照。
- 总分分别标注 `Score_Z2`、`Score_Z3` 或 `Score_best_stage`，R_train使用对应定义，不能混用同stage分母与最佳stage分子。
- `R_infer`按两模型×两场景的合格goodput相对值等权几何平均；单请求延迟另列，不被总分掩盖。
- `R_cpu = DPT_cpu,platform / DPT_cpu,H100`。
- 默认训练为主的可选分数：`Score = 100 × R_train^0.6 × R_infer^0.25 × R_cpu^0.15`。权重表示使用偏好，执行前冻结，不把它描述为硬件固有属性。

同stage分的必需单元缺失、unsupported、容量不可行、OOM、数值不合格时**不计算该stage完整总分**；显示覆盖率与原因。最佳stage部署分要求每个T1–T4至少有一个通过确认的stage，另一个stage须完成测量或有明确不可行/不支持结论；有pending单元时仅报告暂定已验证成绩，不称完整最佳stage分。可以计算明确命名的“共同可用子集分”，三平台必须使用完全相同子集，不能各自删除弱项。SLO未达标时goodput可为0，保留该结果，不加小常数美化几何平均。若H100参考值>0而某平台值为0，对应几何均值及总分取0；若H100参考值为0，则该比值未定义，停止计算这套相对总分，回到原始结果比较。

成本可得时另算百万有效训练token成本、百万合格输出token成本。整机计费除以整机吞吐；电费与购置摊销口径不能混用。能耗优先PDU/BMC整机功率积分，输出token/kWh；只有GPU功率时标记“GPU能耗”，不把CPU高负载的耗电漏掉后声称整机能效。型号标称功耗不代替实测功率。

决策优先顺序：能否承载目标任务→数值与正确性是否通过→满足业务延迟的吞吐→资源与成本。若27B全参不适配某平台，单列CPU offload与LoRA可选方案及其速度，不把它们判定为同一个训练任务。

## 11. 首日预算与停止条件

前提是模型、语料和基本环境已准备好。加入双stage后建议每平台核心测量约90–120分钟，单平台硬上限120分钟；首次下载、编译安装或模型适配单独登记，不能保证也在此时间内完成。

| 阶段 | 目标预算 | 优先级 |
|---|---:|---|
| 身份、资源、容量、训练/推理能力检查 | 5–10分钟 | 必须 |
| CPU C4/C5，必要诊断 | 8–12分钟 | 必须 |
| 四基础单元×双stage×A/B、有限筛选和确认 | 45–65分钟 | 必须，先4B双stage与27B容量，再完成其余可行单元 |
| 推理两模型两场景与候选点确认 | 15–25分钟 | 必须 |
| 在线供数、数值轨迹与短profile | 8–15分钟 | 必须；可复用满足条件的轨迹 |
| 保存/恢复小检查与结果汇总 | 3–8分钟 | 必须；大checkpoint时间单列 |

90–120分钟是目标而非所有最坏情况之和。双stage不增加单平台120分钟硬上限；优先完成两stage的BF16受控对照，再做各自优化配置确认，减少可选消融与大范围调优，不能悄悄删除ZeRO-2。控制器维护总预算，到120分钟立即在完整工作边界停止；未完成单元保留pending/timeout，不用不合格短窗口补齐。环境适配超过30分钟仍无法完成Qwen3.5前后向时，停止该模型的适配，保留阻塞证据并完成其他可运行测试；不把评测变成长时间移植。

出现外部资源冲突、非finite、错误loss/mask、全节点通信失败、OOM或持续热/功耗降频异常时停止当前attempt。容量调整最多一次有记录的microbatch降低；改变全局batch或offload则必须新配方。普通瞬时失败最多重试一次，失败日志都保留。仅终止本评测自己的进程。

每模型每平台每个可行stage的最终配置至少做一次短checkpoint保存/恢复验证，包括optimizer、数据位置及FP8量化状态（适用时）；恢复后下一步loss/更新与未中断路径按预设容差比较。保存/恢复成本与正确性独立报告；预算不足则记录未验证，吞吐可以存在但不能称生产就绪。

## 12. 后续分布式扩展，不进入首日主任务

单节点可行单元完成准入后，分别对ZeRO-2/ZeRO-3在同类型、同配置两节点上测8→16卡H100、8→16卡Pro5000、16→32卡PPU；现有异构三台不直接混成一个训练集群。

- 强扩展固定全局batch/token：`speedup = T_2node / T_1node`，`efficiency = speedup / 2`。若batch太小无法保持相同语义，另登记可比较配置。
- 弱扩展固定每卡microbatch与累积，使全局batch随卡数增加；报告吞吐扩展但不声称相同优化轨迹。
- 分别测AllReduce / AllGather / ReduceScatter代表性消息尺寸、实际通信库、RDMA与GPU Direct通路、NIC/NUMA映射；微基准解释训练结果，不代替训练。
- 固定权重、数据/存储域、网络传输与checkpoint路径；CPU预处理各节点本地分片，核验无重复样本。跨节点存储瓶颈与通信瓶颈分开。

## 13. Codex执行契约与产物

设计阶段只定义协议，不提供未经检查的训练CLI；本轮实际分平台入口、版本偏差与运行证据见第15–17节。后续迁移到新服务器仍先阅读本机AGENTS、核验资源与真实入口，再映射配置，不能把本轮专用脚本假称通用于PPU和CUDA的已验证命令。

每个平台在自己的运行存储建立唯一 `run_id`，原始产物不写进docs Git：

```text
run_id/
  protocol.json             # 冻结的v1.2、双stage、技术栈、矩阵、预算、数值门槛、SLO、权重
  inventory.json
  capabilities.json
  inputs.json               # storage_domain、路径、revision、hash、数据清单
  configs/                  # 每单元实际配置、命令argv、代码/环境身份
  attempts.jsonl            # 开始/结束、重试、OOM/unsupported及偏差
  training/                 # 逐rank与逐update计数/计时/loss/精度覆盖
  cpu/                      # worker配置、阶段吞吐、参考输出核验
  inference/                # 逐请求发送/首token/完成、token数、SLO判定
  numeric/                  # 固定输入参考、短轨迹、验证NLL与恢复核验
  profiles/                 # 独立profile，不混入主计时
  telemetry/                # 1秒粒度CPU/内存/GPU/功率/温度/IO
  results.json
  report.md
```

`results.json`每行至少包含：protocol_version、run_id、attempt_id、platform、actual_device_count、model/revision、task、track、zero_stage、zero_config_sha256、comparison_kind、seq_len、global_batch、microbatch、accumulation、DP/TP/PP、precision与recipe、attention/DeltaNet/conv/CE后端、trainable_parameters、offload、warmup/measurement秒数与update数、valid_input_tokens、valid_target_tokens、吞吐、repeat_id、memory、numeric_status、status、reason和证据路径。CPU/推理附本节对应计数与SLO字段；不适用字段为null，未知不填0。

最终报告必须区分planned、observed、derived，写明测量UTC、每项完成次数与缺项。A/B同配方比较、ZeRO-2/3受控对照和最佳stage部署比较分表；展示完整失败/排除原因与调优预算。回写本实验的attempt、观察、解释与决定，不另建竞争正本。

可直接交给服务器上Codex的任务文本：

> 阅读《PPU、H100与Pro5000单节点训练、推理及数据处理评测方案》v1.2和本机AGENTS。按第2.1–2.4节锁定每项技术栈，厂商支持不明确时先做能力探针。仅在本次明确指定的单节点和设备上执行评测，先冻结protocol/inventory/capabilities/inputs与实际命令，再按CPU、4B的2K/8K双stage、27B双stage容量准入及可行训练、推理、在线供数与数值核验顺序执行。整机空闲资源不足则记录并等待，不抢占。A/B保持全局batch与训练目标；分别保留ZeRO-2/3单元与容量状态，不把某stage失败当作另一个stage的成绩；unsupported/OOM不得偷换LoRA、模型或精度。最多120分钟核心评测，适配单模型最多30分钟，候选筛选总预算12分钟；保留全部attempt。产出原始JSONL、results.json与中文report.md，返回单节点吞吐、推理goodput、CPU DPT、容量限制、数值状态及可追溯证据。仅有吞吐短测时不要宣称长期训练质量或生产就绪。

## 14. 当前执行、结论与待核验

2026-11-08 14:10 UTC已进入执行阶段，见第15节。此前已完成协议设计、逐项技术栈指定及ZeRO-2/3独立对照设计；当前尚无经审计的性能排名或数值通过结果。

首次执行仍需绑定：PPU1.1具体型号/SDK/可用算子，目标H100主机，Pro5000完整型号/显存，模型在各存储域的实际可读副本，以及批准使用的资源。业务权重和SLO若无另外指示，沿用本方案默认值。完成判据是全部计划单元有有效结果或明确失败/缺项、计数与数值核验可追溯、预算与偏差完整，不能仅凭进程退出码验收。


## 15. PPU与Pro5000的12小时执行（v1.3）

用户明确授权两个平台各一个执行与一个监督角色，使用ponytail精简方式；2026-11-08 14:03:32 UTC开始计时，截止2026-11-09 02:03:32 UTC，可提前完成。H100不执行。启动时沿用v1.2的单问题30分钟/核心测量120分钟；后续v1.5在同一12小时授权内调整累计测量预算，见第17节。总12小时覆盖模型准备、必要环境适配、有限修复、重复测量与独立审计，框架修复每平台累计上限90分钟，失败转向其他可用单元。到截止停止本评测自己的进程并保存缺项，不抢占他人任务。

14:05–14:07 UTC只读核验：DSW为16×PPU-ZW810E，每卡97,920MiB，Driver1.3.2-d7f5a2、PPU-SMI1.19，初次采样无计算进程；系统torch2.8.0/transformers4.57.0/deepspeed0.14.4/vllm0.11.0+cu129，Qwen3.5与高效内核支持仍待探针。Pro5000-3为8×RTX PRO 5000 72GB Blackwell，每卡73,415MiB，初次采样全部空闲；启动计算前再次检查。

Pro5000用户NAS8仅余约611MiB，当前运行产物改放pro5000-3本地 `/data/wzc/node-efficiency-20261108`（约2.2TiB可用）；只读27B输入位于本池 `/nas/nas8/users/wzc/models/Qwen3.5-27B`，尚未声明完整哈希通过。PPU任务使用DSW `/tmp/node-efficiency-20261108`（rootfs约5TiB可用），不把28GiB工作卷或OSS挂载当作模型本地盘；重要结果回传Pro5000控制盘，结束前再回传文档维护端。以上为盘点时点，不是容量保留保证。

四个Codex控制循环已于14:10 UTC从Pro5000现有受保护入口启动，使用既有本人认证、未复制任何密钥；PPU没有现成Codex CLI，其执行与监督通过SSH控制DSW上的本地工作进程。物理工作进程与代理控制进程分开登记，不声称Codex本体运行在PPU上。

| 角色 | 控制循环PID（pro5000-3） | 实际工作目标 | 职责 |
|---|---:|---|---|
| ppu-executor | 2344536 | dsw | 环境适配、CPU/训练/推理实测、原始证据 |
| ppu-supervisor | 2344537 | dsw | 本地监督进程、卡住转向、输入与结果审计 |
| pro5000-executor | 2344538 | pro5000-3 | 共同语料、8卡CPU/训练/推理实测 |
| pro5000-supervisor | 2344539 | pro5000-3 | 本地监督进程、资源/满盘防护、独立审计 |

启动回执与配置在控制盘 `control/launch.json`、`control/campaign.json`；每角色 `agents/<role>/process.json`、逐cycle日志、progress与notes保存实际状态。PID只证明启动，须继续核验心跳与真正的工作进程。各平台结果写 `results.json`、`report.md`，监督者写audit；本节随后按真实回执更新，不用CLI退出成功代替完成。

执行补充：两平台尚无H100对照，报告原始指标与PPU/Pro5000共同可比子集，不计算H100=100总分。统一自然文本输入优先可快速获取并冻结的真实小型语料；若不能满足v1.2的2GiB与语种配比，则在开始计分前记录来源、规模、哈希和协议偏差，不能宣称代表完整混合语料。CPU独立环境版本若15分钟内无法对齐，保留实际软件差异，不修改PPU基础运行时以追求一致。

在线供数修正：有界队列下，按整段wall-clock统计的在线生产速率受训练消费反压，不能用它要求1.2倍余量。第8.3节在线feed_efficiency与关键路径等待仍是主观察；供数余量用独立DPT_cpu/T_train_cached作为预估并注明未包含训练争用，在线DPT只记录实际流量，不将未达1.2据此判失败。

14:20 UTC首批进展：共同自然文本包已冻结并传至PPU逐文件核验；为约0.7MiB英文公版小说，不能代表原2GiB混合语料。Pro5000初步C4的60秒窗口（2K packing、gzip输入、线程池管线）为1 worker 782,896 token/s、32 workers 3,424,731 token/s、128 workers两次3,104,636/2,980,135 token/s；仅为局部工作负载观察，尚无PPU对照和完整CPU/训练/推理审计，不能作整机综合排名。逐窗口token数/秒数与每遍172,032交付token的算术已由主代理复核，原始快照留在维护端 `/nas/nas8/users/wzc/experiments/node-efficiency-20261108/snapshots/`。

最初CPU尝试因EOS来源差异被完整包哈希assert拒绝（冻结tokenizer EOS248046，而text_config EOS248044）；修正调用后通过，不放宽校验。双方ModelScope直连已实测HTTP200，4B逐文件revision/Size/Sha256已冻结，Pro5000开始下载官方权重；不能把Codex隔离网络中DNS失败当作目标服务器无法下载。PPU仍在隔离Transformers适配阶段，单问题截止14:41:40 UTC。

14:23 UTC：PPU也已输出4个CPU窗口，Pro5000已有6个；主代理备份原始JSONL并核对全部已收窗口的token/时间分母。直接读取PPU原始语料与tokens.bin的SHA256，均与Pro5000冻结manifest相同；这一核验不覆盖模型权重。当前仍为小英文语料、2K/gzip线程管线的局部结果，后续补8K、阶段分解与最优worker重复；GPU训练/推理尚未验收。

14:41 UTC：PPU通过正确SDK环境加载后，4B/2K的ZeRO-2/3各16rank均留下首个有限loss的完整累积步记录；主代理逐rank复核每臂合计262,144输入token、262,016预测目标、每rank8个microbatch。仅为首步容量/有限性证据，尚无充分optimizer状态与稳态/长期数值验收，不能将首步时间填作正式训练吞吐。最早的NCCL广播失败属于SDK环境路径问题，修复后不再据此判不支持。Pro5000已有4B逐token直接推理记录，真实HTTP服务与整体SLO仍待审计。

14:47 UTC执行口径澄清：训练token/s分母为真实前后向与损失计算消费的非padding输入/目标**出现次数**，允许明确记录的epoch循环；语料/目标的去重覆盖量单列。小语料造成同一update内重复样本会限制代表性，但不使真实计算的loss_mask计数无效；不得因此把有效目标计数置空。仍排除padding、重复rank汇报、TP副本与重计算。当前世界8/GA16与世界16/GA8按相同全局128块流取数，可保留小语料循环条件下的比较；更大v2输入另冻结并与v1分开。

慢配置时长补充：PPU首个014探索测量采用5个预热、10个计时update，超出原180秒上限的实际窗口必须标注，不回写为事先固定协议。此后独立确认重复可预先冻结“5预热、至少10update且至少60秒、测量上限600秒”，保持模型/global batch/损失不变，单任务和总截止保护继续生效。连续窗口不当独立初始权重重复；数值、恢复与供数门槛仍待完成。

14:47 UTC控制成本调整：在上一cycle已完成时才替换了四角色控制循环，将空闲唤醒间隔调整为执行120秒/监督300秒；本地60秒普通监控与所有正在执行的评测进程不变，旧cycle日志和编号保留。当前控制PID以远端agents/<role>/process.json与loop.pid为准，control/loop-restarts.jsonl留存更换回执。主代理曾按固定deadline进行自检；未改系统代理、认证或其他用户进程。

15:02 UTC：主代理已备份并审阅PPU 4B/2K的两stage稳态原始记录：各16rank均完成5预热+10计时update，所有15步FP32 master均有限且有正更新、global_steps逐步递增、梯度范数有限。按最大rank窗口计，ZeRO-2为11,091.9输入token/s，ZeRO-3为9,345.9输入token/s；单个长窗口探索观察，尚无独立重复、跨平台数值及保存恢复/在线供数验收。计数包含已明确记录的真实epoch循环，去重覆盖单列。原始32份rank日志及审计汇总在维护端snapshots中。


## 16. 按用户要求尽可能发挥全部硬件（v1.4）

2026-11-08 15:04 UTC用户强调，重点是尽可能拉满显存、GPU利用率与硬件性能。此前的固定microbatch=1、固定global batch和包含C1延迟点的结果是基线，**不代表整机最佳性能**。本轮主交付改为“全节点真实有效吞吐的实测最优配置”，保留A/B以解释相同配方下差异。四个执行/监督角色已收到新的优先级与调参契约，总截止不变。

### 16.1 训练：明确搜索可用容量

对4B/27B、2K/8K、每个可行ZeRO-2/3，先在相同global batch内按microbatch 1、2、4、8……增长、相应减少GA；global batch已无法容纳更大的microbatch时，进入单独标注的C模式，允许global batch随microbatch增加，GA取1或有证据支持的最小有效值。两平台可以选择不同的最大batch，但模型、长度、优化器语义和数值门槛不变；C比较硬件/软件可交付吞吐，不据此宣称相同收敛效率。

候选接近OOM边界或连续两档有效吞吐提升不足约3%时停止倍增，最多再查两档邻近配置。每模型/stage的搜索目标上限约30分钟，2K/8K共享已学到的容量信息，减少无效组合；原3候选上限不再限制batch/负载扫描。候选用短窗口筛选，最优配置再做5预热、至少10update且至少60秒（窗口上限600秒）的独立确认，尽量完成两次从同一初始状态启动的重复。所有OOM、编译和失败候选保留但不纳入稳态成绩。

FP8、GDN/卷积、融合CE、通信重叠、编译与合适分片策略继续进入B/C候选，但每项要证明实际生效并通过数值检查。只调大batch但遗漏可用高效内核，也不能声称已找到实用最优。

### 16.2 推理：全部设备实际承载请求

单请求与小并发点用于延迟，不能贴“整机满载”标签。容量主测要求16张PPU或8张Pro5000同时处理真实请求：从至少等于副本数的整机并发开始，按2倍增长到2/4/8倍副本数及更高可行点，直到吞吐连续两档提升不足约3%、显存/错误边界或预算到限。27B可在支持时补一个TP2与TP1多副本对照，选择实际更优部署。

分别报告无交互延迟限制的最大输出token/s，以及满足原SLO的最大goodput；紧SLO失败不能掩盖离线容量，离线吞吐也不能冒充交互能力。prefix cache、输出长度、请求队列、token计数与质量门槛保持可追溯，整机成绩由所有实际实例同时施压产生。

### 16.3 如何证明充分负载

显存85–95%作为有吞吐收益时的软目标，保留运行余量；同时记录每卡峰值allocated、reserved与物理显存、GPU busy的中位数/低分位、可用内存活动指标、功耗/时钟，以及CPU、IO、通信等待。NVML或PPU-SMI的busy百分比只说明其采样定义下忙碌，不自动等于Tensor Core或SM峰值效率。

禁止用填充张量、无效padding、额外空算或allocator缓存占位制造“满载”。若显存未满但有效吞吐已到平台，应保留更快配置，给出内存带宽、通信、CPU发射、IO或算子瓶颈证据。CPU数据处理同样扫描进程/线程、batch与NUMA配置，选择真实DPT最高点，而非仅把worker数设成核数。

最终表并列“基线”和“best_measured”，逐项列实际卡数、microbatch/GA/global batch、ZeRO/精度/内核，以及推理副本×TP/并发；附吞吐提升、资源利用率和未解决瓶颈。未经负载扫描与原始telemetry核验，不把配置标为已充分发挥硬件；结果称本次预算内已测最优，不保证所有可能软件配置下的理论极限。

### 16.4 已核验的负载搜索与慢模型时限修正

15:48 UTC主代理独立备份、复核Pro5000的4B/2K/ZeRO-3候选：microbatch8、GA2、global batch128，8rank均完成3个计时update，按最大rank窗口得到27,404.59目标出现次数/s。对齐计时窗口的25次逐秒采样中，各卡物理显存峰值64,743/73,415MiB（88.19%），GPU busy中位数均100%，p10为98–100%。这证明该候选负载较充分，不证明算子已达硬件理论峰值；仍待更长确认、独立重复及数值准入。8rank原始日志、遥测与主代理审计在维护端snapshots/20261108T154829Z。

PPU的4B/2K/ZeRO-2容量候选microbatch10、GA1、global batch160，主代理备份并复核16rank的2个计时update，得17,844.48目标出现次数/s；对齐计时区间的逐卡物理显存峰值88,224–88,728/97,920MiB（90.10–90.61%），各卡busy中位数100%，逐卡p10的最小值96%。microbatch12/16的OOM保留。此点改变了global batch，不能与global128结果合并成同配方收敛比较。原始16rank与逐秒遥测在snapshots/20261108T154854Z；仍为短窗口候选，非已确认最佳。

18:35 UTC主代理补核该PPU配置的**两次独立初始权重确认**：各16rank、5预热+10计时update，分别17,817.90／17,853.97目标出现次数/s，均值17,835.93、相对差0.202%。480个逐rank/update采样均有有限FP32 master正更新和递增global step；记录了实际checkpoint调用，非仅开启配置。各自计时区间内共2,944／2,928次卡采样，逐卡busy中位数与p10均100%，逐卡物理显存峰值88,224–88,728MiB；存在零busy的个别采样，不能声称全程无空隙或达到理论计算峰值。原始32份rank日志、逐秒遥测、worker和独立审计归档`snapshots/20261108T183432Z`。当前通过的是重复稳态计时和真实更新检查；winner匹配的完整NLL／恢复／在线供数准入仍pending，C模式global160不冒充global128同收敛对照。

15:48 UTC发出后续慢27B确认的时限修正（消息标签15:50 UTC）：已观察到约133.6秒/update的配置，原820秒子任务预算无法覆盖5预热与10计时update。仅对尚未启动的慢27B确认，保留5预热、至少10计时update且至少60秒，允许测量窗口上限1800秒、每序列本地任务预算至3600秒，并同步提高外层任务预算；总12小时截止不变，4B的600秒窗口不变。以实际步时与剩余预算安排，优先完成可核验确认。若仅留下不足10update的窗口，必须标为partial/exploratory，不通过确认门槛；不能把健康长步触发的timeout误判为OOM或硬件边界。旧配置与失败回执保留，不改正在运行的worker。

## 17. 12小时内的预算与恢复验证修正（v1.5）

2026-11-08 15:55 UTC前，主代理检查发现旧监督请求仍将16:33 UTC视为全部核心测量的截止，这与本轮明确授权的12小时、追加整机负载搜索和慢27B确认不相容。本轮废止累计核心120分钟的提前停止条件，在原12小时内完成可行覆盖；总截止2026-11-09 02:03:32 UTC不延长。每问题30分钟与每平台累计90分钟框架修复上限继续有效，搜索按各阶段预算执行；健康训练、计时和保存恢复的实际执行不计作框架修复。最后30分钟预留归档、审计与本评测进程收尾。先前协议和运行记录保留，不追溯改变已收窗口含义。

恢复验证的待执行脚本也需修正：现场DeepSpeed `runtime/engine.py`的`load_checkpoint`说明明确要求ZeRO-3重新初始化pristine模型／引擎；原待运行脚本在保存并继续训练后直接向同一引擎reload，不足以证明实际重启恢复。已要求新独立resume进程优先，或完整重建引擎，恢复模型、optimizer、global step与数据游标，再与未中断路径的同一步loss、FP32 master及留出NLL比较；逐rank核验。运行成功前恢复状态继续为pending，不能以保存文件存在或同一引擎reload代替完成。PPU复用相同验证逻辑并适配16rank、SDK和私有Transformers；不新增完整训练框架。

15:55 UTC主代理补核27B/2K/ZeRO-3共同global128的初始前向：Pro8rank/GA16与PPU16rank/GA8按128个全局块出现次数对齐，平均loss分别0.378242668与0.378510597，逐块最大绝对差0.00377414。24份原始rank文件与计算回执在snapshots/20261108T155521Z。该结果只支持初始前向的有限一致性，不代替梯度、更新状态、多步轨迹或低精度数值准入。

Pro5000新增可选B线入口：独立目录`python-target-torchao013`安装TorchAO0.13.0，未改基础环境；实际在torch2.8.0+cu128下导入tensorwise Float8训练接口通过。官方[版本兼容表](https://github.com/pytorch/ao/issues/2919)与[0.13.0训练实现](https://github.com/pytorch/ao/blob/v0.13.0/torchao/float8/float8_linear.py)支持该版本选择；这仍不证明SM120实际FP8前后向或DeepSpeed兼容。后续先排队实际Linear前后向／更新与dispatch检查，通过后才尝试MLP局部转换的8rank ZeRO-2/3候选，标明TorchAO替代TE的技术栈偏差，保留BF16敏感算子和FP32优化器状态。单卡算子成功不得升级为模型训练成功。

15:59 UTC前新增失败证据：Pro5000任务052的27B ZeRO-3在2K完成两个update后，于后续backward申请1.89GiB时OOM（该rank已allocated59.73GiB，reserved未用9.29GiB，空闲1.49GiB）；8K在HF loss的`logits.float()`申请7.58GiB时OOM。因此既有单步容量通过不能填作稳态成绩。后续新候选将有限尝试进程级allocator、ZeRO-3参数缓存策略或数值等价的完整目标loss优化，保留原失败，不减少预测目标来制造可运行结果。

任务053的8rank基线／卷积与FLA overlay配对检查实际有dispatch，24个逐rank／update比较中最大loss差0.0028224，但所采样梯度相对L2差0.26727、FP32 master绝对差0.00002444，超过原门槛，结果为parity_failed；当前不采纳为通过数值准入的优化成绩。后续诊断与新的精度参考不能追溯抹去本次失败或事后放宽该次门槛。

16:04 UTC前，主代理从现场SGLang源码定位054服务就绪失败：`/health`会先等待至少1秒，而harness逐次HTTP超时仅0.5秒，导致健康实例也无法通过。独立055b改用原生`/ready`接口和2秒超时，再对各副本执行真实生成预热；不修改SGLang安装，不把就绪返回等同质量或吞吐通过。054失败与所有实例日志保留。

修正后的4B八副本SGLang服务在输入512、输出固定256条件下，C8/C16已分别完成240/416请求，吞吐1,019.93/1,744.81输出token/s，成功率与本窗口SLO通过率均100%。主代理逐请求复核输入hash、文本hash、单调chunk计数、每请求256token、各副本30/52请求及吞吐分母；所有请求首个有效chunk计数均1。原始请求／摘要与审计在snapshots/20261108T161243Z。仅是单个闭环窗口观察，模型质量仍pending。

C256后续窗口已报告17,883.39输出token/s，客户端CPU/wall约0.989，8卡busy中位数均100%；C128→256仍提升约68%，因此256的硬编码上限不是峰值边界。已要求独立多客户端进程控制及更高并发候选，保留原曲线和实现差异；不能仅凭客户端CPU接近1断言它是唯一瓶颈。NVML时间戳为该机本地CST（UTC+08），对齐UTC窗口时显式转换；cache预留容量与活跃KV使用分开，当前活跃KV尚未仪器化。

27B CE显存候选已准备为`shared/chunked_causal_loss.py`，完整shift、ignore_index与归一化不变，按token分块计算FP32 CE，并checkpoint重算CE中间量；仍计算完整logits和全部预测目标。与现场HF原loss的8个CPU小形状对照（FP32/BF16、显式／隐式shift、mean／指定分母、含ignore标签）最大loss差4.77e-7、梯度relative L2均0；GPU与全模型准入尚未执行。该准备不等同于实际显存降低或吞吐成绩，后续以独立优化profile实测。

PPU新分组Adam尝试024在真正训练前出现测量同步停滞：16份分组大小回执一致，但仅rank6写loaded；主代理对本评测PID读取Python栈，rank0停在FP32 master快照后的finite检查，rank6已进入首步barrier，其余设备高busy、低功耗且没有更新记录。这一段不作为吞吐，也不据此判断27B训练容量。两栈、16份分组回执、worker与日志、SMI样本共20文件归档snapshots/20261108T162450Z。已交接有限止损与新测量实现：按每rank实际FP32 optimizer partition固定索引采样，保留有限性、正更新、global step和梯度门槛，避免该全参数快照collective；CPU布局／更新自检通过，GPU实际更新尚未证明。局部分区样本必须明确标记，不能冒充同一完整命名参数的跨平台梯度对照。

16:28:47 UTC执行者按PID归属终止024停滞候选，主代理复核旧worker已退出，正常转入025 ZeRO-3；新024a留待其后执行，不同时占卡。该仪器问题已累计643秒坏任务等待，PPU总修复累计2323秒。修复预算按实际活跃修复计：诊断、代码调整与坏任务等待计入且重叠不重复；坏任务已停、另一既定健康任务正常运行时，未执行修复任务的GPU排队时间不计。每问题30分钟、每平台90分钟与总截止均不增加，不按attempt重置修复额度；仍运行的坏任务不能假称暂停计时。实际修复通过前保留unresolved。

16:40 UTC复核原第7节与共享冻结协议后，明确区分B质量与恢复一致性：053额外采用的单参数梯度相对误差1%、master逐元素1e-6严格配对失败原样保留，但不能取代原B协议的真实20步、相同训练token预算、统一BF16验证NLL劣化不超过0.02且无持续扩大趋势的检查。B仍要求有限梯度／参数／loss、真实更新、保存梯度误差／余弦与裁剪信息；异常梯度须诊断。后续使用独立NEW轨迹运行，不追溯改053门槛或结果，不因单步loss接近而自动准入。同一checkpoint／同一实现恢复的loss/NLL0.01与master1e-6门槛继续严格，不能推广为不同精度实现的逐元素等价要求。

16:42:42–43 UTC，Pro5000独立算子探针实际通过：RTX PRO 5000 SM120上TorchAO0.13 tensorwise、emulate=False，取4B config的2560→9216→2560随机MLP尺寸、256输入位置，截获3次FP8前向与6次FP8反向`_scaled_mm`调用（e4m3/e5m2），完成FP32 master AdamW更新与FP32双状态核验。参考／候选合成loss差1.84e-6、全MLP梯度relative L2为0.09813、余弦0.99518，采样master更新9.98e-6；这些合成指标不等于语言模型NLL或训练质量。状态明确为算子能力通过、model_training_admitted=false；尚未证明Qwen整模型、ZeRO-2/3兼容或FP8收益。5份原始收据／源码／配置／日志在snapshots/20261108T164409Z，主代理逐项复核实际调用与状态字段。不能再笼统称该Pro5000不支持FP8训练算子，也不能据此称模型FP8训练已通过。

17:01 UTC主代理备份并逐rank核验Pro5000 4B四个BF16配置的repeat0长窗口：各8rank均有5预热+10计时update、至少60秒，逐步FP32 master有限且正更新、global step增加；按最大rank窗口得到下表。源配置分别为2K microbatch8/GA2/global128，8K microbatch2/GA2/global32；第二独立重复和完整数值门槛仍pending，不作最终排名或统计显著声明。

| 长度 | ZeRO-2旧观察，目标出现次数/s，训练语义无效 | ZeRO-3，目标出现次数/s |
|---|---:|---:|
| 2048 | 27,202.21 | 27,228.51 |
| 8192 | 26,014.96 | 26,148.39 |

18:33 UTC追记：上述Pro5000 ZeRO-2均为GA2，使用第19节有缺陷的本地累积实现，不能作为合格训练成绩；确认窗口长度合格不等于梯度语义正确。ZeRO-3仍须完成自身数值／恢复验收。

同一快照也备份PPU分组／局部master实现2K的16rank首个真实FP32更新，仪器问题已resolved；后续backward申请8.17GiB连续梯度副本时OOM（allocated81.69GiB、reserved未用5.42GiB、free6.01GiB），仍无稳态窗口。此为不同于原Adam临时缓冲的瓶颈，已安排一次独立布局／allocator候选，保留原失败并限制修复预算。上述48份rank文件及主代理审计在snapshots/20261108T170113Z。

后端元数据补核：现场Pro HF5.6的`self.chunk_gated_delta_rule`即使缺causal-conv1d，也可选已安装FLA；`is_fast_path_available`提示不代表所有组件统一回退。实际callable／dispatch须逐项记录，Pro基线不能笼统称整个DeltaNet为Torch fallback。FP8候选验证也不能仅调用`eval()`就称统一BF16，需临时禁用量化并证明验证窗口无FP8调用，保留ZeRO hooks，结束后恢复训练配置。两者都影响平台栈归因，不能将原始跨平台差异全归因硬件芯片。

17:19 UTC另行保存当前可读源码与配置快照：snapshots/20261108T171909Z，含PPU793、Pro5000 241份文件及逐文件SHA256。此为该时点状态，不追溯证明旧attempt实际采用的源码版本；后续启动前冻结独立argv／源码hash／配置，旧运行引用自身日志、当时备份和参数，不能把被下一microbatch覆盖的generic actual配置当成旧配置。旧失败与原始证据继续保留。

18:28 UTC主代理独立归档并核验Pro5000 4B ZeRO-3的2K／8K恢复：两配置各8rank均从独立torchrun进程恢复第19步checkpoint，核验optimizer/global step、数据游标／语料hash及逐rank Python、NumPy、CPU和GPU RNG，完成下一步与未中断路径比较。16份记录最大micro loss差0、留出NLL差0.00481534、**所选小参数FP32 master**差2.38419e-7，均在原预设0.01／0.01／1e-6内。此为采样状态和下一步行为的恢复通过，不是全checkpoint逐位一致或全部训练数值准入；原JSON序列化失败回执保留，后续仅修复日志并独立resume。22份原始文件、源码和逐rank审计在snapshots/20261108T182807Z。

## 18. 静态推理输入纠错与匹配复核（v1.6）

17:49–17:50 UTC核验：冻结语料有329个合法token 0，解码为`!`；旧HF静态推理传`pad_token_id=0`且未给attention mask，现场HF5.3会将这些真实输入遮掉。实际CPU调用证明`[7,0,9]`得到mask`[1,0,1]`，修正为全有效`[1,1,1]`。冻结tokenizer真实pad为248044、EOS为248046；回执在snapshots/20261108T175008Z。首512 token无0，首8192有2个；偏差按实际prompt判断，不把全部旧请求无差别抹除或称合格。旧raw不改写。

旧静态选择`rank*4+i`还使8卡和16卡同并发时取得不同prompt集合。新v1.6静态共同比较和峰值复核统一每长度的`tokens[:seq]`，所有request独立重复同一真实prefix，prefix cache关闭，与既有SGLang输入严格一致；显式`attention_mask=ones`，使用真实pad ID，保持固定输出256、原采样／SLO／数值门槛。按当前测量问题，这保留完整真实计算，也限制为每长度一个prompt的短测，不能代表多样业务分布。旧varied静态曲线另列，不能混池。

后续新harness、输出namespace、输入/mask hash、源码与argv在执行前冻结；不修改正在运行的旧worker，不追溯改分数。优先完成两模型、两长度的有效整机高负载复核，不为填齐所有旧低负载点浪费时间。完整256-token预热与输出hash仍需执行，长序列在某并发触发的backend索引限制与OOM区别保留；未触边界或平台时只称预算内已测点。

维护端只读采集入口`/nas/nas8/users/wzc/experiments/node-efficiency-20261108/control/collect_results.py`已实际运行，两平台摘要文件连同SHA256保存在snapshots/20261108T160239.074346Z；manifest只证明摘要采集，不代替逐rank审计。该快照暴露PPU的`measurements`仅发布CPU行、GPU证据仍散在原始文件和cycle字段；16:06 UTC执行者修正发布器并保留旧报告，训练／候选／失败／静态推理与容量现已进入结果表，原始证据仍保留。第二份快照snapshots/20261108T160706.379529Z收集PPU45行、Pro5000 67行，行数不是通过单元数。

Pro5000任务055完成四个独立60秒CPU分解窗口：固定单核心、warm page cache、小英文包条件下，C1 gzip与Parquet分别161,642.9与274,853.9去重记录/s；预编码C3的2K/8K为43,152,057与43,486,140有效shifted target/s。两种读取格式输出hash相同，packing保留各自参考hash；这不含tokenization，不代表整机DPT或冷盘IO。原始`cpu/reader-pack-results.json`与passes日志、affinity和CPU时间由目标节点保留，当前为observed/audit pending。

### 18.1 修正后PPU静态推理的独立原始审计

18:25 UTC主代理归档并复核64份逐rank原始文件、harness与已装算子探针，共72文件。重新从冻结`tokens.bin`核验SHA256及各长度输入／全1mask hash，检查16rank覆盖、完整256-token预热、输出长度、文本hash、唯一请求ID、逐token单调计时、SLO判定及最大rank窗口分母。以下是实测容量点，**不是HTTP服务、不是质量已通过或已达到峰值**：

| 模型 | 输入长度 | 整机并发 | 输出token/s | 满足SLO的请求比例 |
|---|---:|---:|---:|---:|
| 4B | 512 | 1024 / 2048 | 15,194.49 / 16,428.09 | 均0% |
| 4B | 8192 | 128 / 256 | 1,868.46 / 2,377.41 | 均0% |
| 27B | 512 | 512 / 1024 | 3,504.76 / 4,185.84 | 均0% |
| 27B | 8192 | 16 / 32 | 189.79 / 299.31 | 均0% |

高并发原始吞吐与合格goodput分开；尚未测试的低并发不能推断为0，也不能用这些仍有上升空间的曲线声称已触及硬件极限。新增低并发复核已交接，优先不打断训练长确认。完整归档及独立审计在维护端`snapshots/20261108T182520Z`。

### 18.2 PPU已安装优化后端的实际边界

18:02 UTC已安装TE2.5和TorchAO0.11的非模拟FP8探针均未通过：前者原生能力检查拒绝现场报告的CC8.0，后者在实际调用`_scaled_mm`时被后端拒绝；不能把尝试调用计作成功FP8内核，也不能外推为其他PPU软件版本均不可能支持。

18:20 UTC短注意力算子探针实际完成SDPA默认Flash Attention和FA2的前向、反向；与显式SDPA math参考的输出relative L2约0.00187，梯度约0.00216–0.00328，均有限，并记录了实际算子dispatch。它只证明该形状下的算子可用，尚不证明Qwen整模型已切换、训练数值通过或有吞吐收益。原始JSON、源码与日志也在上述72文件归档内。

20:00 UTC，隔离FLA0.4.1的最小GDN探针实际通过：T128合成模型尺寸，记录12类成功返回的FLA命名JIT前／后向kernel并同步GPU；输出和q/k/v/g/beta五梯度均有限，最大relative L2为0.008624，最小余弦0.999963。此前冷编译加Kineto结果解析触发480秒超时，以及一次残留prof变量的NameError均保留，不归因为FLA硬件不支持；同问题预算继续累计。当前整模型新A/B已启动，20步、同MB10/GA1/GB160、同seed和IDs，只有B启用私有FLA；最终权重由独立无FLA的BF16参考评估。在实际模型数值／计时验收前，不声称此算子结果已经带来模型收益。

### 18.3 CPU完整管线原始计数复核与补充容量测试

18:51 UTC主代理独立复核Pro5000任务065的10个CPU进程管线窗口及全部逐遍日志：每遍2,509原始记录、173,406编码token、2K／8K分别171,948／172,011有效shifted目标；输出digest、逐遍计数、总token/实际墙钟和父／worker CPU时间均一致。32worker、batch64的两个60秒确认窗口分别为4,132,930.57与4,125,678.18目标/s，消耗6.5434／6.5636核心等效算力。单父进程负责全包清洗／去重、子进程分词及IPC、父进程packing，不能据此称128物理核均已充分利用。实际使用标准库json、gzip、unicodedata、hashlib，AutoTokenizer Rust与NumPy；并非原计划orjson/Arrow混合2GiB管线。预热为完整一遍，不满足原矩阵预热10秒的全部要求；单次60秒确认也不代替两次独立重复。6份源码／配置／原始记录及独立审计在`snapshots/20261108T185057Z`。

已在执行前补充第8.2节C6，源代码分别冻结至两节点隔离路径，SHA256为`5e39baa46cde6b34607102d577c0d3f46470252805b2246c3a178707b11941d7`；尚未执行，不声称运行通过。最初暂用C5标签与原本地盘C5冲突，已在运行前纠正为C6，新路径使用`cpu_independent_streams_c6.py`，旧准备记录保留、不计成绩。原C5持久化本地盘完整流程尚未验收，不能把当前warm文件读取加RAM校验输出补称为`DPT_local`。

19:52 UTC追记：Pro5000 C6已实际完成并由主代理独立复核8个窗口、491份worker日志的全部逐遍计数／packing hash／CPU时间／统一起止分母，运行时自检不计分。每遍输出hash与C4相同，所有有效工作均重新经过完整处理流程。物理核模式结果如下：

| worker | 2K有效目标出现次数/s | 实际CPU核心等效时间/秒 | 窗口 |
|---:|---:|---:|---|
| 1 | 809,793 | 1.000 | 20秒候选 |
| 8 | 6,085,543 | 7.971 | 20秒候选 |
| 32 | 21,476,888 | 31.791 | 20秒候选 |
| 64 | 42,449,969 | 63.617 | 20秒候选 |
| 128 | 83,614,357 | 126.971 | 20秒候选 |
| 128 | 84,326,575 | 127.689 | 60秒确认 |

128worker的8K独立60秒窗口为84,527,835目标出现次数/s、127.712核心等效算力。按客户机拓扑每个物理核选一个逻辑CPU，NUMA平衡并绑定；实际Python3.11.16／NumPy2.4.6／Tokenizers0.22.2，warm page cache；未测SMT上界，不称所有配置下绝对峰值。quota文件未读到值，不能把null解释为不限配额。每长度只有一次60秒确认且预热一整遍，不能冒充原C4双重复／10秒预热。该84M是**多条独立完整作业的总容量**，不是把C4单条管线从4.13M优化到了84M，也不证明在线训练供数达到该数值。完整源码／配置／491份worker原始记录与审计在`snapshots/20261108T195147Z`。

## 19. Pro5000本地ZeRO-2累积缺陷的因果验证

18:31–18:33 UTC完成实际8rank引擎诊断。现场DeepSpeed标记版本0.17.6，但`stage_1_and_2.py`含本地Muon相关改写；本结论针对该安装文件，**不归因为所有官方0.17.6均有同样问题**。原文件SHA256为`b446f62e84e1cc6344434134cb2dd874efcbe477811ddece2357be732ec67e9a`。其无CPU offload累积分支检查`averaged_gradients[i]`是否存在，却在非边界microbatch只写入`all_grad_tensors[i]`；因前者直到累积边界才赋值，前面的梯度被后一次覆盖。

诊断使用冻结真实token构成的128个小特征样本、BF16 Linear、FP32 AdamW状态，global batch128、8rank、GA16；全batch参考以FP32参数、BF16 autocast和FP32梯度累积计算。首步梯度范数小于裁剪阈值，直接从**实际优化器更新后的`exp_avg / (1-beta1)`**恢复Adam使用的梯度，避免仅凭step前梯度缓冲作结论。

| 实现 | 相对完整128样本梯度的L2误差 | 相对末8样本／128梯度的L2误差 | 与完整参考余弦 |
|---|---:|---:|---:|
| 原本地ZeRO-2 | 0.978121 | 0.004340 | 0.573886 |
| 进程内条件修复ZeRO-2 | 0.006579 | 24.936390 | 0.999980 |
| 原ZeRO-3 | 0.006579 | 24.936390 | 0.999980 |

三个变体各8rank梯度内部一致；修复ZeRO-2与原ZeRO-3实际Adam梯度逐元素完全相同。修复仅将判空条件改为当前`all_grad_tensors`槽是否为空，核对原函数结构并保存原／新函数hash，**不写入基础环境**。24份原始结果、探针／修复源码、已安装源码和真实任务回执由主代理独立归档复核，位置`snapshots/20261108T183257Z`。

旧本地ZeRO-2且GA>1的吞吐、20步数值、卷积B对照和在线供数结果保留为无效训练观察，不通过除以GA“修正分数”，也不作为新优化的A参考。GA1不受这一特定累积缺陷影响，但应记录具体实现版本。已要求后续新namespace、独立worker重新执行修复后的Qwen确认／数值／恢复／供数，不能用小算子因果验证替代整模型验收。原ZeRO-3更快过拟合小语料的现象，不能因为与有缺陷ZeRO-2不同而判其错误。

### 19.1 修复后Qwen整模型首次长确认

19:15 UTC主代理独立归档复核新命名的Pro5000 4B ZeRO-2 repeat0：2K microbatch8／GA2／global128为27,205.06目标出现次数/s；8K microbatch2／GA2／global32为26,038.58。两配置各8rank、5预热+10计时update，全部记录进程内修复函数hash、有限梯度、递增global step和所采样FP32 master正更新。首步全局梯度范数分别为11.2487／11.6691，各8rank一致；不再是旧丢失累积梯度的轨迹。

各自计时窗口内逐卡物理显存峰值均70,973/73,415MiB（96.67%），GPU busy的逐卡中位数及p10均100%。物理值包含allocator保留，不等于全部字节都是活跃张量；allocated／reserved仍由逐rank原始文件另列。该窗口只通过计时、补丁身份和真实更新检查；完整20步NLL／独立恢复正在执行，第二独立重复仍pending。当前记录仅有checkpoint启用标志，未包含实际调用计数；已排独立、排除计分的真实模型后端／重计算检查，不借PPU计数或单算子探针替代。原始数据、遥测、源码／配置与独立审计在`snapshots/20261108T191545Z`，旧无效成绩继续独立保留。

### 19.2 20步训练及最高吞吐配置的恢复边界

19:58 UTC主代理逐项复核两配置各8rank的20步参考轨迹、原恢复失败、新命名缓存重试，以及同一checkpoint的reference JSON与逐rank RNG文件hash。20步均有有限loss和采样FP32 master正更新；最终统一BF16留出NLL分别3.4891095／3.5020676。这是极小语料反复训练的过拟合轨迹，不声称下游质量改善。

原独立恢复完成加载和RNG恢复后，下一次backward申请15.16GiB时OOM。日志显示allocated约48.6GiB、reserved未用约16.5GiB，碎片化是合理候选原因，尚不据此断言唯一根因。只做了一次新命名、进程级`expandable_segments=True`加缓存清理的resume-only重试，未重跑参考或改变数据／阈值：

| 长度 | 下一步loss最大差 | 所选小参数FP32 master最大差 | 留出NLL最大差 | 全8rank恢复门槛 |
|---|---:|---:|---:|---|
| 2K | 0 | 4.76837e-7 | 0.000602722 | 通过 |
| 8K | 0 | 2.38419e-7 | **0.010345697** | **失败，超过0.01** |

两重试都实际完成下一次更新，输入记录和已保存RNG身份一致；主代理从原始loss／master／NLL重新计算上述差值，未仅信脚本passed字段。8K不再为“重跑到通过”追加尝试，保留数值失败，不放宽门槛。2K是所采样状态及下一步行为通过，不是整个checkpoint逐位相同；重启时的allocator策略与原性能窗口不同，显式单列。完整32份rank轨迹、参考小文件、RNG身份、源码／配置和失败日志在`snapshots/20261108T195849Z`。

## 20. 固定长度推理显式统一生成策略（v1.7）

19:04–19:06 UTC检查本地实际文件：两平台4B均无`generation_config.json`，PPU27B也无，而Pro27B只读权重目录含该文件；后者EOS集合为[248046,248044]、pad248044，与官方[27B generation config](https://huggingface.co/Qwen/Qwen3.5-27B/raw/main/generation_config.json)一致。模型text config的EOS是248044，tokenizer EOS是248046。此差异不改变已经冻结的权重／tokenizer或NLL前向，却改变HF默认生成策略；不能只冻结模型权重而忽略有效generation config。

现场HF5.3的实际CPU logits processor验证：`min_new_tokens=256`配EOS248044时屏蔽一个token，配上述双EOS时屏蔽两个；显式EOS=None则没有该processor，两token均可生成。实际SG源码中`ignore_eos=True`使停止检查返回False，`min_new_tokens`默认为0时不启用对应penalizer。CPU验证没有初始化GPU，严格JSON回执在PPU`control/eos-fixedlength-cpu-check.json`，原始非有限数表示另存，不作评分文件。

新固定长度共同策略明确为：greedy、`max_new_tokens=256`、无EOS停止、无EOS logit屏蔽。HF显式`eos_token_id=None`、`min_new_tokens=0`、真实pad248044、全1 attention mask；SG沿用`ignore_eos=True`、`min_new_tokens=0`。输入prefix、256-token完整预热、全部设备、计数与SLO门槛不变。HF／SG文本解码的special-token显示仍可不同，输出文本hash用于自身追溯，不冒充跨引擎token序列等价证明。

19:12 UTC共同策略JSON已分别保存至PPU `control/generation-policy-v17.json`与Pro `shared/generation-policy-v17.json`；CPU原始验证及策略维护端副本在`snapshots/20261108T191214Z`。此为执行前配置冻结，不是新性能点已通过。

20:18 UTC另发现质量记录的取样位置差异：旧PPU独立`heldout_quality_ppu.py`取最后1024（offset172382），Pro质量与两平台numeric worker取完整训练block之后的第一1024（offset172032）。两者均未进入训练block，但不是相同输入，不能将旧PPU NLL2.367925／0.355166与Pro值直接比较或据此判断数值失败。既有numeric 4B初始值2.4026525已经对应共同输入，可复用；原旧cohort记录保留标签。共同1024个ID与uint32 hash已保存至两节点`control/heldout-common-1024.json`／`shared/heldout-common-1024.json`；hash为`a024dd5feb55f47b0642e17127bbd03a25311b7955f7ff95e2581d9abeb2b0e2`。不改已测数据或门槛，只对齐后续共同参考。

v1.6静态记录仍是有效输入下的实测容量，保留其EOS屏蔽策略标签；不混池新v1.7，不追溯改分数，也不重跑整套历史矩阵。后续低并发点改为新namespace／源码，并在预算内补各模型／长度的少量高负载复核；尚未执行的点继续pending。现有SG固定长度曲线已符合新EOS策略，不因此重跑。自然停止检查独立使用显式benchmark停止集合[248044,248046]，记录有效参数，不能靠默认配置推断；不向正在执行的模型目录补下载generation config。训练、CPU与留出NLL协议均不改变。

## 21. Pro5000整机高负载HTTP与实际缓存占用

19:10 UTC主代理完成27B多客户端的六窗口独立审计：8个副本均承载请求；输入hash、文本hash、stream累计token与单调计时、成功／失败数、吞吐分母、p50/p95均由原始请求重算。所有失败请求返回0token，因此本次没有部分失败输出计入吞吐；以后不能据此假定所有失败均为0。仍属闭环、单窗口容量候选，模型NLL和形状专项完整预热确认未完成。

| 输入长度 | 并发 | 成功／提交请求 | 输出token/s | SLO通过比例 |
|---|---:|---:|---:|---:|
| 512 | 256 | 928 / 928 | 2,844.23 | 0% |
| 512 | 512 | 1,184 / 1,184 | 2,966.25 | 0% |
| 512 | 1024 | 1,696 / 1,696 | 3,111.87 | 0% |
| 512 | 2048 | 2,720 / 2,720 | 3,086.00 | 0% |
| 8192 | 256 | 328 / 328 | 507.25 | 0% |
| 8192 | 512 | 433 / 584 | 480.53 | 0% |

8K并发512有151次请求超时，作为失败边界，不准入可用服务点。上述高负载goodput均为0，不覆盖之前低并发合格点；不能推断27B所有负载都无可用服务能力。更高并发不保证吞吐上升，512长度当前最佳点不等于理论峰值。

现有服务日志已经包含`full token usage`与`mamba usage`，并非只能观察预分配显存。主代理将原始server和NVML的UTC+08时间转换为UTC，与每窗口对齐后，所有8卡计时窗口busy p10均100%；短输入各卡full-KV峰值仅0.28、线性状态池峰值1.00，长输入则full-KV峰值0.98、状态池0.32。物理显存高占用不能替代活跃缓存证据，两个输入长度的限制不同。原始6窗口／请求／客户端CPU／服务日志／逐秒遥测和源码在`snapshots/20261108T185854Z`，独立审计保存逐卡数值。已提出在核心数值／质量完成后有限测试缓存比例配置；尚无优化后成绩，不作收益承诺。

### 21.1 代表实例BF16质量检查已通过

19:29 UTC主代理从4份HF／SG原始数据独立重算：冻结尾部1024输入ID逐项对齐，首token无logprob，评分1023个目标；两个模型均通过原0.01绝对NLL差门槛。

| 模型 | HF BF16参考NLL | SGLang NLL | 绝对差 |
|---|---:|---:|---:|
| 4B | 2.40366721 | 2.40204073 | 0.00162648 |
| 27B | 0.36622110 | 0.36663534 | 0.00041424 |

每模型另有128／512输入的两次非强制EOS生成，文本非空且hash一致：27B的512输入在14个输出后因token248046停止，另外三个请求到128输出长度上限。此项验证一个TP1代表实例、一个1024尾部样本及基本生成行为，不代表任务准确率、所有副本／所有8K负载或严格显式自然停止参数均已验收。旧缺`__main__`的失败保留，新guarded入口及原始质量／审计在`snapshots/20261108T192940Z`。已安排新独立服务60秒闭环确认与90秒固定seed Poisson开放负载，排队中不算完成。

## 22. 20:44 UTC独立复核：FLA整模型、第二次吞吐与恢复

主代理已归档并逐rank复算`snapshots/20261108T204140.553049Z`的两平台原始JSONL；检查脚本为`control/audit_204140_core.py`，结果为该快照下`independent-core-audit.json`。以下通过范围按配置区分。

PPU 4B／2K／ZeRO2／MB10、GA1、GB160的A/B两组，各16rank、20次真实更新，逐次输入block/hash完全一致，所有被采样FP32 master均有限且发生更新。首步loss最大绝对差0.00103498，全部20步训练loss最大差0.00995934；B的每个rank实际成功调用14类FLA前后向JIT kernel，含GDN、L2Norm、fused gated norm。统一使用新进程、无FLA的HF BF16 evaluator严格加载最终模型权重，canonical1024输入NLL：初始2.40143681、A3.56536889、B3.52945399，B−A为−0.03591490，满足初始loss／最终20步NLL门槛。中间留出NLL趋势未采样；模型权重快照也不包含optimizer恢复验证。本次窗口含快照I/O，仅作质量证据；独立干净吞吐确认已排队，尚无可准入的FLA加速倍数。

PPU基线4B／2K／ZeRO2／MB1、GB128原20步后的恢复，经过只修改client元数据日志序列化的NEW resume-only入口，16rank均完成同一checkpoint下一步。主代理重算：loss误差0、采样FP32 master误差0、最大NLL误差0.00670099，逐rank RNG保存／恢复事件齐全，满足原门槛。旧失败原始记录保留。此恢复对应MB1基线，不能自动扩展到MB10／GB160或FLA优化配置。

Pro5000四个4B配置的第二个独立初始权重重复已完成，各8rank、5次预热后10次计时更新且超过60秒；每次loss有限、被采样FP32 master正更新，整机目标出现次数除以最慢rank窗口重算如下。第一重复见前节；数值轨迹／恢复的配置覆盖另行判定。

| 模型／长度 | 配置 | 第二次整机target token/s |
|---|---|---:|
| 4B／2K | patched ZeRO2，MB8 GA2 GB128 | 27,128.35 |
| 4B／8K | patched ZeRO2，MB2 GA2 GB32 | 25,981.22 |
| 4B／2K | ZeRO3，MB8 GA2 GB128 | 27,242.45 |
| 4B／8K | ZeRO3，MB2 GA2 GB32 | 26,206.70 |

Pro5000 27B／2K／ZeRO3／MB2 GB128的winner-matched在线供数仅完成第一次更新，随后cross-entropy申请3.79GiB时OOM，没有完整计时窗口，不准入feed efficiency。缓存输入的3160.79 target/s仍保留原适用范围。4B对应MB8 GB128在线窗口已完成，待逐项重算。

两平台原生C6使用不同Python／NumPy版本。20:39 UTC主代理已在两平台独立目录部署相同字节的既有公共解释器与CPU包：CPython3.12.14、NumPy1.26.0、Tokenizers0.22.2；实际import／数组计算均通过，未修改基础环境。已准备复用原C6计算函数的最小driver，仅补全物理核2K／8K各60秒与排除计分的预检，安排在GPU计分任务之间。环境包SHA及preflight均保存至两节点`common-cpu-runtime-stage`；实际计时尚未完成。原生栈C6结果继续保留，并与同软件栈补测分列；操作系统／libc差异仍须披露。

20:47 UTC补充：主代理完成4B在线供数独立审计。全部8rank、15次更新的block顺序与cached repeat0相同；将cached整批uint32 hash与online逐block uint32 hash分别从冻结tokens.bin重建，均一致。在线27,198.42 target/s，相同配置缓存27,205.06，feed efficiency=99.9756%；计时10步中各rank等待总计0.000432–0.000970秒，窗口96.335秒，结束ready queue均为2。仅准入该小语料热缓存的matched在线供数诊断；数值准入仍按对应配置单独覆盖。证据为同快照`online-independent-audit.json`。

## 23. 20:51 UTC独立新服务确认与Poisson负载

两模型均重新启动8个TP1 BF16 SGLang副本，512输入、固定256输出、禁prefix cache；按选定并发执行全部256输出的完整预热，随后60秒闭环和90秒Poisson到达，实际墙钟包括末尾排空。主代理使用独立标准库检查器，从逐请求原始记录重算ID唯一性、输入／文本hash、stream计数、时序、分位数、成功率、吞吐和SLO；并按各rank seed42+rank重新生成完整Poisson时间表，与全部planned arrivals和结果一一对应，覆盖未提交到日志的潜在漏请求。两模型均通过计数审计，SLO结果按实际值判定。

| 模型 | 负载 | 成功／提交 | SLO通过比例 | 输出token/s | SLO goodput | TTFT p95 | TPOT p95 |
|---|---|---:|---:|---:|---:|---:|---:|
| 4B | 闭环C256，60s | 4352 / 4352 | 100% | 18,270.39 | 18,270.39 | 0.68657s | 0.012594s |
| 4B | Poisson λ56.4717 req/s，90s | 5060 / 5060 | 100% | 13,983.96 | 13,983.96 | 0.06975s | 0.014906s |
| 27B | 闭环C32，60s | 160 / 160 | 100% | 653.64 | 653.64 | 0.56230s | 0.048475s |
| 27B | Poisson λ2.04260 req/s，90s | 212 / 212 | 78.3019% | 534.87 | 418.82 | 0.26157s | 0.052025s |

4B开放窗口含排空92.632秒，27B为101.467秒；表中输出吞吐与goodput均使用这一实际分母。λ是到达率，不是完成吞吐；随机实际到达数并不强制等于λ×90。TTFT／总延迟从planned arrival计算，包含客户端排队；TPOT从首输出至结束除以255。全部成功请求确为256输出，无EOS屏蔽策略变化。主SLO仍是TTFT≤1秒、TPOT≤50ms、至少95%全部提交请求满足。

27B开放流量未通过95%准入，失败原因集中在TPOT；即使闭环全部合格，也不能称λ2.04260 req/s是可用开放服务容量。4B该开放流量通过，但尚未对开放到达率做峰值搜索；这两个窗口都不代表8K输入或真实业务prompt分布。27B新闭环计时各卡GPU busy中位数／p10均100%，每卡物理显存约65,973–65,991MiB；开放窗口有卡出现空闲间隔，与高并发容量窗口分开解释。

27B原始请求／server日志／NVML／源码在`snapshots/20261108T204726.951252Z`，4B在`snapshots/20261108T205047.615000Z`，各有`independent-service-audit.json`。检查器为`control/audit_service_independent.py`；27B另有独立遥测对齐结果。质量沿用已通过的同软件栈代表实例BF16 NLL检查，覆盖范围仍为一个canonical尾部样本，不扩展为每副本或任务准确率。

## 24. 20:54 UTC同软件栈CPU补测与PPU静态推理审计

公共CPU运行环境已实际完成：两平台相同字节的CPython3.12.14／NumPy1.26.0／Tokenizers0.22.2，复用原C6脚本。主代理检查两边相同组件manifest SHA、driver SHA、全部628份worker原始日志、每一遍输入／输出hash和目标计数、唯一PID、共同开始时间、实际结束墙钟及CPU时间，3个窗口／平台均通过；2worker 1秒预检排除计分。

| 节点 | 报告物理核worker数 | 2K目标出现次数/s | 8K目标出现次数/s | 测得CPU核当量（2K／8K） |
|---|---:|---:|---:|---:|
| Pro5000 | 128 | 83,687,301 | 83,674,712 | 127.725／127.678 |
| PPU | 184 | 61,868,077 | 61,971,982 | 182.880／182.927 |

同软件栈下Pro整机为PPU的1.353倍（2K）／1.350倍（8K）。仅适用于冻结小英文语料、热页缓存、各独立流完整gzip／JSON／NFC／去重／tokenizer／int64 packing／labels／mask／hash容量；worker按客体系统报告的物理核固定绑定，不据此断言裸机核心数。C4单管线DPT与在线供数效率保持独立；本次操作系统／libc仍可能不同。原生软件栈结果不覆盖删改，保留为部署现状参考。证据位于`snapshots/20261108T205419.937575Z`，包含两平台独立全部passes审计与cross-node component证明。

PPU v1.7静态推理的4个模型／长度组合、64份rank日志、8个窗口及8299个请求也已由主代理独立核对：全256预热排除计分，真实prefix／全1 mask／合法token0个数／文本hash／256个单调token时间戳／SLO／整机分母全部重算一致。4B短输入C16为543.37、C2048为17,227.38 output token/s；4B长输入C16为442.10、C256为2370.48。两项C16 SLO全通过，高C两项均为0 goodput。27B短C16为259.61、C1024为4179.93；长C16为185.82、C32为298.67，四项均不通过既定SLO。此为HF静态批次引擎，不扩展为HTTP／开放负载性能，也不把仅两并发点叫完整SLO峰值。输出token ID本身未落盘，token hash无法从原始ID重建；文本hash与计数已验。证据为`snapshots/20261108T205237.806729Z/independent-static-audit.json`。

## 25. 21:00 UTCFLA干净计时与两项恢复结论

主代理完成`snapshots/20261108T205831.697335Z`逐rank原始记录审计，源码与检查结果均归档。PPU 4B／2K／ZeRO2／MB10 GA1 GB160在私有FLA启用后的第一轮干净确认：16rank各5次预热、10次计时，3275200个整机目标出现次数除以最慢rank75.815146秒，得到**43,199.81 target token/s**。真实checkpoint调用及每次有限loss／正采样FP32 master更新均验，计时逐卡physical peak为87499–88003MiB，busy p10最低100.0%。相同MB／GB基线两次均值17,835.93，当前单轮比值2.422；第二轮尚未执行。endpoint20步共同BF16 NLL通过的证据见§22；中途留出趋势、FLA恢复／在线供数与新的容量搜索仍待测，不能将其称为全部质量门槛已满足的硬件峰值。

PPU基线4B／2K／ZeRO3／MB1 GB128完成20次更新及独立恢复，但16／16rank的采样FP32 master误差超出既定1e-6，最大1.90734863281e-06；下一步loss误差0、最大NLL误差0.00404692。整项恢复判定失败，保留原阈值与记录，不以重复重跑挑选通过结果。此前此配置的正更新和吞吐证据仍按各自范围记录。

Pro5000 27B／2K／ZeRO3／MB1 GB128的20步基线及NEW logging-only修正后的fresh resume，主代理已独立复算全部8rank：同一下一步输入、loss误差0、采样FP32 master误差0、最大NLL误差0.00415534，8个原始RNG文件hash与实际restored事件一致，均通过原恢复门槛。初次Tensor JSON日志失败保留；原始20步参考在补充archive中完整收集，未重跑训练。该恢复覆盖MB1数值基线，不能扩展为MB2吞吐winner已经恢复通过。

## 26. 21:20 UTCPPU 27B ZeRO2首个长窗口

27B／2K／ZeRO2／MB1 GA8 GB128，16rank各5次预热、10次计时；2620160个整机目标出现次数除以最慢rank730.762352秒，得到3585.515854 target/s。主代理重建了15次更新全部输入block hash，检查实际checkpoint调用、有限loss和每次正本地FP32 master样本更新；7个优化器参数组的顺序保持、总参数26895998464、组大小上界均逐rank验证。计时各卡物理显存峰值87626–93210MiB，busy p10最低25.8%。

使用厂商DeepSpeed ZeRO2、非连续梯度、expandable allocator与有界参数组，采样器读取本地FP32分区，避免先前已证失败的全组master收集。此为一次长窗口；20步数值／独立恢复／在线供数及第二次重复仍待测。源码、全部16rank输入与更新、配置、参数组、遥测及审计在`snapshots/20261108T211927.808285Z`。当前已转入27B／2K／ZeRO3，8K ZeRO3随后执行。

## 27. 21:34 UTCPro整模型FP8：小microbatch配方HOLD

4B／2K／MB1 GA16 GB128，ZeRO2（带累积缺陷修复）与ZeRO3各自完成8rank的A/B两臂20次更新。B仅将96个可训练文本MLP Linear转换为TorchAO0.13 tensorwise FP8、emulate=False，参数对象保持，其他计算维持BF16；模型整体正常前后向及FP32 Adam更新，并非所有参数／优化器状态压为FP8。每rank B实际累计122880次`_scaled_mm`；0／5／10／15／20步的统一BF16验证均记录FP8调用增量0，禁用／恢复recipe的独立自检通过。

主代理重建所有输入hash，确认相同MB／GA／GB、逐rank每步输入一致、有限loss／梯度／采样FP32更新。两stage首个更新中，部分固定输入microbatch的loss绝对差最大0.04243338，超过预设0.02，均保留为HOLD，不进入合格加速成绩。不能只用rank0的0.01546代替全rank检查，也不能因下表留出NLL较好而覆盖首步失败。

| stage | BF16 A第20步NLL | FP8 B第20步统一BF16 NLL | B−A（rank0） |
|---|---:|---:|---:|
| ZeRO2 | 3.56659913 | 3.24334168 | −0.32325745 |
| ZeRO3 | 3.56472468 | 3.21873951 | −0.34598517 |

全部rank在5／10／15／20检查点未见正NLL劣化；该小语料已明显过拟合，数值较低不能声称提高真实任务准确率或长期训练效率。首步四个梯度向量来自首个GDN的dt_bias、A_log、conv和norm，不覆盖全部MLP；相对误差／余弦、全局grad norm和clip factor、采样参数更新方向均保留。ZeRO2这四个rank0梯度relative L2约0.0216–0.2106、cos约0.9870–0.9998；没有用另设的1%阈值代替原loss／NLL门槛。

20步诊断中仅训练段秒数合计：ZeRO2 A329.75／B437.82，ZeRO3 A375.04／B475.77；包含梯度采样等诊断，且不含中途验证，不作稳态吞吐排名。MB1不能代表实际高吞吐MB8的FP8性能。已安排NEW MB8 GA2 GB128、A/B精确匹配输入与原门槛的有界候选；旧MB1失败不改分。证据分别在`snapshots/20261108T212447.289539Z`与`snapshots/20261108T212953.642029Z`的`independent-fp8-model-numeric-audit.json`。

## 28. 21:34 UTCCPU全部逻辑线程确认

Pro5000每物理核一个worker的128线程同软件栈成绩仍保留。增加到全部256个可见逻辑线程后，20秒候选提升20.23%，超过预定3%晋级门槛；随后独立2K／8K各60秒确认。主代理审核全部770份worker文件、每一遍token／packing hash、记录／去重／目标计数、PID／CPU绑定、共同开始时间及最大实际结束时间；原始C6计算函数SHA与此前一致，SMT driver及晋级决定亦独立复算。

| worker布局 | 2K target出现次数/s | 8K target出现次数/s | 测得OS逻辑CPU时间当量 |
|---|---:|---:|---:|
| Pro：128物理核各1worker | 83,687,301 | 83,674,712 | 127.725／127.678 |
| Pro：128物理核、256逻辑线程各1worker | 101,207,435 | 101,665,376 | 254.473／254.607 |
| PPU：全部184个可见逻辑核各1worker | 61,868,077 | 61,971,982 | 182.880／182.927 |

SMT对Pro的两个长度分别提升20.94%／21.50%；当前最大实测容量为PPU的约1.64倍。SMT下254个逻辑CPU时间当量不表示254个物理核。PPU系统报告可见184逻辑核与184核心身份，已覆盖全部可见线程，不推断底层裸机拓扑。C6仍为多条独立完整预处理流、重复热缓存英文语料，C4单管线与在线供数指标保持独立；本轮有限线程搜索也不称理论峰值。SMT与GPU计分任务由同一原生流程顺序执行，未并发争抢CPU。原始770文件／源码／晋级回执及独立审计在`snapshots/20261108T213400.555129Z`。

## 29. 21:44 UTCPPU 27B ZeRO3首个2K长窗口

27B／2K／ZeRO3／MB4 GA2 GB128，16rank各5次预热、10次计时，全部输入block hash重建一致，真实checkpoint调用及有限loss／正采样FP32更新通过；2620160个目标出现次数除以最慢rank620.961983秒，得到4219.517575 target/s。计时逐卡physical peak为68076–68580MiB，busy p10最低100.0%。

该窗口满足第17节15:48 UTC已经预先允许的慢27B≤1800秒计时上限；4B的600秒上限不适用于此处。监督记录中误用600秒的cap deviation已请求更正当前解释，原始计时不改写。此为一次确认，数值轨迹／恢复／在线与第二次重复尚未完成。

当前MB4 peak allocated约57.62GiB、reserved约64.36GiB，低于每卡可见95.625GiB；早先搜索未测到MB8，不是已证明的容量边界。已请求在当前8K健康任务结束后，保持GB128探测MB8 GA1，并让后续NEW数值／恢复入口匹配实际选中的MB。只对新任务调整，旧baseline和失败保留。全部16rank／配置／遥测／源码及独立审计在`snapshots/20261108T214316.704564Z`。

## 30. 22:58 UTC两平台27B／8K长确认与loss内存优化

PPU 27B／8K／ZeRO3／MB1 GA2 GB32的16rank各5次预热、10次计时完整结束；全部实际输入block hash、有限loss／正采样FP32更新及runtime checkpoint调用已核。2621120个整机目标出现次数除以最慢rank1199.488383秒，为2185.198321 target/s，满足预先允许的1800秒慢27B计时上限。20步、恢复与在线供数仍按具体profile单列。证据为`snapshots/20261108T224658.663082Z`，同时保留默认分配器MB8／2K第二次更新OOM的原始日志：有19.23GiB reserved未用，不能据此断言绝对物理容量边界；后续独立分配器／参数缓存优化与原失败分列。

Pro5000 27B／8K／ZeRO3／MB1 GA4 GB32采用checkpointed token-chunk FP32 CE，**仍计算完整BF16 GPU logits、全部目标和原HF标签shift／归一化**。它减少FP32 CE临时量，并没有按词表采样或省略目标，也没有分块LM head矩阵乘。全部8rank的CUDA小形状FP32／BF16与安装版HF原损失前后向检查通过：最大loss误差4.768e-7，梯度relative L2为0；这是算子小形状证明，不能替代整模型20步对照。

新优化长确认有8rank各5warm＋10timed，真实loss调用每update4次，全部输入批次hash从冻结tokens重建，实际FP32样本每次更新。2621120目标／最大605.893508秒为4326.040743 target/s；计时逐卡physical peak均69,853MiB（约95.15%），busy中位数／p10均100%。仅一次独立确认。原full-CE多步OOM及旧harness目录错误均保留，NEW配置不覆盖旧结论。原始rank／源码／遥测在`snapshots/20261108T220155.557732Z`，CUDA candidate及confirm共16份收据另存同目录supplement，独立审计附完整数值。

后续在同profile做20步与恢复，并尝试原始CE质量参考。若GPU原损失无法持续放下，仅**质量A参考**可以用原BF16 GPU logits复制到CPU后，由安装版原始`ForCausalLMLoss`执行FP32 CE，再将标量传回GPU保持梯度链；模型参数、梯度与FP32 Adam仍在GPU。这一实现差异必须显式标注，CPU-loss参考的秒数不计硬件训练吞吐、CPU预处理指标或共同GPU基线。原loss／NLL门槛不变，需CUDA跨设备loss／grad小检查及相同20步输入预算验证；不能只靠同实现自比宣称优化质量通过。23:00前已准备纯函数helper并通过FP32／BF16 CPU loss／梯度逐元素自检，CUDA未初始化；实际参考轨迹尚未执行时保持pending。

## 31. Pro5000 FP8实际高吞吐batch：数值通过但本配方未提速

NEW 4B／2K／MB8 GA2 GB128与旧MB1是不同实际配置，使用新的输入批次、A/B及源文件；旧MB1固定输入loss门槛失败不改写。ZeRO2／3各自8rank的A/B20步输入批次／hash完全一致，全部梯度／loss／采样FP32状态有限且实际更新，首个更新固定batch loss最大差0.01737678，低于原0.02。统一BF16 NLL0／5／10／15／20的FP8调用增量均0，各检查点均未劣化；两个stage通过短程筛查，仍不代表长期任务质量或FP8恢复已经通过。

| stage | BF16 A第20步NLL | FP8 B统一BF16 NLL | B−A（rank0） | FP8独立长窗口target/s | 相同profile BF16双重复均值 |
|---|---:|---:|---:|---:|---:|
| ZeRO2 | 3.49714637 | 3.33015037 | −0.16699600 | 21,668.19 | 27,166.71 |
| ZeRO3 | 3.53042340 | 3.30798912 | −0.22243428 | 22,276.53 | 27,235.48 |

独立计时各5warm／10timed：Z2最慢120.921938秒，Z3最慢117.619760秒，每窗口2620160目标；预热实际记录每rank3840次FP8 `_scaled_mm`，之后恢复原函数再计时。96个可训练文本MLP Linear采用TorchAO0.13 tensorwise、emulate=False，其他部分及通信／参数精度按原配方，FP32 Adam不压缩。两项吞吐分别比BF16低约20.2%／18.2%，因此当前Pro最佳配置继续采用BF16；不能把“FP8路径能运行”当作“本模型一定更快”。小语料过拟合下较低NLL也不解释为真实任务准确率提升。证据为`snapshots/20261108T225010.996624Z`的两份numeric-z2/z3及steady独立审计。

## 32. Pro推理高负载与8K候选逐请求审计

主代理已检查12个闭环窗口、34498条实际请求记录，重算输入／文本hash、stream计数与单调时序、请求分位数、SLO和全部成功／失败／目标计数。多进程目录同时保存8份client日志及合并requests副本；已逐字节核对合并副本等于8client拼接，只计其中一份，避免重复计算吞吐。

| 模型／输入 | 并发 | 输出token/s | 满足SLO比例 | goodput token/s |
|---|---:|---:|---:|---:|
| 4B／512 | 256 | 18,070.94 | 100% | 18,070.94 |
| 4B／512 | 512 | 24,652.90 | 53.73% | 13,245.31 |
| 4B／512 | 1024 | 27,492.71 | 30.54% | 8,395.75 |
| 4B／512 | 2048 | 32,050.96 | 0% | 0 |
| 4B／8192 | 64 | 2,796.16 | 100% | 2,796.16 |
| 4B／8192 | 128 | 3,449.06 | 82.14% | 2,833.15 |
| 4B／8192 | 256 | 3,939.79 | 11.62% | 457.85 |
| 4B／8192 | 512 | 4,213.28 | 0% | 0 |
| 4B／8192 | 1024 | 4,254.65 | 0% | 0 |
| 4B／8192 | 2048 | 4,290.12 | 0% | 0 |
| 27B／8192 | 8 | 149.33 | 100% | 149.33 |
| 27B／8192 | 16 | 242.76 | 50% | 121.38 |

容量数字与SLO准入分别解释：例如4B／8K C128虽goodput2833高于C64，合格比例不足95%，不能作为合格服务点。4B短C2048仍比C1024明显增长，未证明绝对峰值；长输入最后两个点增益均小于3%，达到本轮有限并发搜索的平台条件。资源日志显示短C2048各卡busy p10为98–100%、KV full峰值0.22／mamba state峰值0.51；长C2048各卡busy p10为98%、KV峰值0.99／state峰值0.21，活跃缓存限制不同，预分配物理显存不等于活跃KV。

这些旧窗口只有起始512 warm得到证明，8K各形状完整warm未证；没有独立request ID或parent monotonic origin，主代理用文件／序号作为计数身份，按记录parent wall重算速率，逐请求UTC边界交叉检查，并不声称精确重建所有dispatcher时钟。8K候选另安排NEW服务实际8K全256warm及闭环／Poisson确认，完成后分列，不把排队当完成。记录的最大stream chunk间隔也保留，TPOT是平均每输出token时间，不能据此当成逐token尾部延迟保证。原始约1GiB日志的冻结archive与独立审计在`snapshots/20261108T215407.609399Z`。


## 33. 23:13 UTC：8K真实HTTP新窗口与27B分块loss恢复复核

维护端冻结`snapshots/20261108T231116.501787Z/pro-latest-proof.tgz`，主代理从全部逐请求文件重新生成seed42+rank的完整Poisson时刻，核对唯一request ID、8192输入token及hash、实际256输出、文本hash、stream计数、计划到达／发送／首chunk／结束monotonic、drain分母、延迟分位及SLO。各模型新启动8个TP1服务，实际8K各形状全256 warm后再计时；不是借用512 warm。下表输出均为整机token/s；8K门槛为TTFT≤5s、TPOT≤50ms、至少95%请求满足。

| 模型／负载 | 实际请求／成功 | 满足SLO | 输出token/s | goodput token/s | 本窗口准入 |
|---|---:|---:|---:|---:|---|
| 4B／闭环C64，60s加drain | 704／704 | 704，100% | 2801.27 | 2801.27 | 是 |
| 4B／开放90s，8.7380 req/s | 814／814 | 814，100% | 2239.69 | 2239.69 | 是 |
| 27B／闭环C8，60s加drain | 40／40 | 40，100% | 149.40 | 149.40 | 是 |
| 27B／开放90s，0.46664 req/s | 62／62 | 19，30.65% | 160.37 | 49.15 | 否 |

62次随机到达是固定种子实际样本，保留全部请求与drain，不用名义速率×90替换分母或剔除排队请求；闭环通过不能推出该开放负载通过。各模型审计在同快照`4b/independent-service-audit.json`及`27b/independent-service-audit.json`。共同重复prefix及短窗仍限制生产外推，未进行更多开放速率搜索。

同快照`independent-pro27b-chunked-numeric-audit.json`已逐8rank核验27B8K Z3 MB1／GA4／GB32的20次真实更新、80个microbatch输入块的冻结hash、有限梯度／loss和正的采样FP32更新。step19后全新torchrun恢复，next-step IDs、step20、保存RNG文件SHA一致；loss误差最大0，NLL最大0.002206564≤0.01，采样master最大2.3842e-7≤1e-6，恢复检查通过。该结论不代替分块CE与原始HF CE的20步轨迹对照：CPU logits的原始CE仅作为质量参考A，当前运行中，其速度不进入GPU或CPU性能成绩。

补充容量负结果：Pro27B8K分块CE MB2／GA2／GB32尝试完成各rank一个真实更新，后续OOM，未生成稳态窗口；原始`training/chunked-v2-mb2-peak-search-27b-z3.jsonl`记录returncode1／failure_kind oom。外层job exit0不能覆盖子进程失败。MB1分块CE长窗口4326.04继续是本轮已核验的该单元配置；不声称理论最优。


## 34. 23:17 UTC：PPU27B2K winner恢复与RNG状态核验

主代理从`snapshots/20261108T231315.152981Z/ppu27b-quality.tgz`逐16rank重建ZeRO3 MB4／GA2／GB128的20次更新及全部输入块hash，验证有限梯度／loss、正采样FP32更新、step19检查点恢复后的相同step20输入与更新。loss和采样master最大误差均0，NLL最大0.001576364≤0.01，全部16rank通过恢复门槛。0／5／10／15／20更新的NLL已留存，尚未据此推断与其他stage或不同batch语义相同。

PPU worker的`rng_saved`／`rng_restored.sha256`定义为Python／NumPy／CPU torch／device状态规范元组的pickle hash，与`.pt`序列化文件hash不同。主代理首次错用文件hash作比较的审计失败保留；未改原始日志或重跑训练。改按冻结源码定义，在PPU原NumPy1.26环境仅CPU重算状态hash，另用文件SHA绑定维护端归档字节，16rank全部一致。维护端NumPy2.4重新pickle会改变表示，因此不直接用跨NumPy版本的pickle字节作状态差异依据。独立回执`rng-semantic-independent.json`和最终`independent-ppu27b-mb4-restore-audit.json`保存在同快照，原始RNG文件继续保留。

PPU27B ZeRO2／2K在此快照已完成20次更新，抓取时全新进程恢复尚未写完，暂不借用ZeRO3恢复结论；后续须补取最终日志。PPU队列现已推进至MB8／GA1／GB128新内存策略的正式吞吐确认，容量探针结果不提前充当正式得分。


## 35. 23:21 UTC：Pro共同HF引擎静态窗口核验与后端边界

主代理从`20261108T231116.501787Z`冻结的全部rank文件、worker源码与attempt回执，逐请求重建输入／全1 mask hash、256个token时间、请求数、逐rank最长wall及SLO。源码显式`eos_token_id=None`／`min_new_tokens=0`／pad248044，与PPU v1.7策略对齐；每形状完整256 warm。输出token IDs未保存，输出hash不声称独立重算；HF静态不是HTTP服务，保留引擎标签。

| 模型／输入 | 总并发 | 输出token/s | 成功请求 | SLO比例 |
|---|---:|---:|---:|---:|
| 4B／512 | 16 | 820.28 | 204 | 100% |
| 4B／512 | 2048 | 19669.85 | 6144 | 0% |
| 4B／8192 | 16 | 700.83 | 176 | 100% |
| 27B／512 | 16 | 268.27 | 64 | 0% |
| 27B／8192 | 16 | 199.06 | 48 | 0% |
| 27B／8192 | 32 | 307.66 | 96 | 0% |

旧4B tokenizer pad属性为None的assert失败由NEW v17v2查词表固定pad后解决，不修改冻结输入。NEW4B8K／C256失败是`canUse32BitIndexMath`后端索引限制，不是显存OOM；有4个rank文件但无8卡窗口，不能给吞吐。Pro27B512／C1024实际OOM，保留该分配策略下失败，不推出绝对物理容量边界（日志含约4.8–5.5GiB reserved未用）。这两项都不能被外层job exit0覆盖。独立结果在同快照`independent-pro-static-audit.json`；4B8K／C128一次有界补探安排为可选项，仍以SGLang原生整机吞吐作为各平台最佳软件路径的独立结果。


## 36. 23:23 UTC：PPU27B2K ZeRO2恢复独立通过

主代理从`snapshots/20261108T232217.329444Z/ppu27b-z2-quality.tgz`逐16rank重建MB1／GA8／GB128、七组Adam及noncontiguous布局的20次更新；2560个训练块hash全部一致，loss、poststep真实梯度范数及采样FP32分区有限，更新为正。记录的`gradient`是全局范数标量，不是完整梯度向量，不据此声称逐参数梯度对齐。检查点后全新进程next-step20输入与step一致，loss最大误差0、NLL最大0.000582337、1799点／rank本地FP32分区采样最大误差6.5193e-8，均在原门槛内，16rank全部通过恢复。RNG采用第34节相同的规范状态hash复核，并绑定冻结`.pt`文件SHA，全部一致。

独立结果`independent-ppu27b-z2-restore-audit.json`、原始worker及队列源码一并保存。该profile的长窗口3585.52 target/s由前序独立计时证明，数值与恢复20步不作为吞吐窗口，后续匹配参考轨迹和在线供数仍单列；未把不同stage／不同microbatch训练轨迹直接当作同输入参考。


## 37. 23:27 UTC：运行功率与时钟边界只读快照

为回应“是否尽可能发挥全部硬件”，额外只读核对功率上限、温度、时钟与throttle reason，未修改BIOS、功率限制或时钟设置。`snapshots/20261108T232656.375027Z`保存两平台原始query及起止UTC。Pro8卡当前／默认／允许最大功率上限均350W，温度59–65°C、SM时钟2542–2640MHz（报告最大3090MHz）；PPU16卡当前／默认／允许最大功率上限均400W，温度43–52°C、SM时钟1700MHz（报告最大1700MHz）。本快照各卡active throttle mask均0。

这些是当时的运行状态，Pro正执行CPU CE质量参考、PPU正执行MB8吞吐确认；不能用单点mask0宣称所有历史计时窗口全程无降频，也不能把最大时钟或功率上限当作实际持续功耗。正式吞吐窗口仍以各自1秒busy／显存／功率／时钟遥测为准。软件寻优和真实吞吐决定已测最佳，不以人为填满显存、功耗或利用率作为独立成功条件。


## 38. 23:32 UTC：两平台完整模型身份回执交叉复核

维护端`snapshots/20261108T233023.058747Z/independent-model-identity-audit.json`已对比PPU下载完成回执、Pro4B `all_sha256_verified`回执与Pro27B初始化逐文件SHA／官方来源匹配记录。4B的2个权重分片（9,319,828,096字节）、27B的11个分片（55,563,022,432字节），其逐分片SHA与大小在两存储域完全相同；现场各分片大小及config／tokenizer／index等小文件新算SHA也全部匹配。大小含冻结且不执行的视觉等分支，不能用磁盘字节推算本次训练参数量。

以上充分记录已下载输入身份，但不是在本时点重新读取全部65GB权重做checksum。正式GPU计时期间避免重扫大文件；完整权重收尾复算留到GPU任务结束后，工具`control/audit_model_identity.py --full-weights`在两个目标节点各自读取实际本地输入，不跨池传输权重、不改模型。原始回执、实际路径、现场stat和本次small-file hash在同快照两份`*-model-receipts.json`保留。执行环境、优化后端及kernel调用仍另按具体窗口解释，不因权重相同就把两个软件栈当作完全相同。


## 39. 23:34 UTC：PPU27B MB8内存策略正式确认

主代理从`snapshots/20261108T233345.517058Z/ppu27b-mb8-steady.tgz`复核16rank全部5warm+10timed更新、有限loss／正采样FP32更新、每个输入块hash、运行checkpoint调用、相同GB128及最长rank计时。ZeRO3 MB8／GA1／GB128配合expandable allocator与50M live／reuse得到2620160目标出现次数／588.370838秒＝**4453.245864 target/s**，比MB4双累积4219.517575提高5.54%；仅一次独立确认，不充当两个重复。

逐卡正式窗口物理显存峰值94370–94874MiB（约96.4–96.9%），busy p10均100%。旧默认allocator的MB8 OOM保留，这次成功说明旧失败不是物理不可行的充分证据。该MB8自身20步数值／恢复／在线供数仍未完成，不借用第34节MB4的通过；私有FLA新路径正在进行有界候选验证，正式计时前仍须全rank和真实前后向kernel证据。独立审计`independent-ppu27b-mb8-steady-audit.json`保存在同快照。


## 40. 23:49 UTC：Pro27B8K分块CE短程质量门槛失败，保留HOLD

主代理从`snapshots/20261108T234442.195042Z/pro27b-ce-quality.tgz`逐8rank审计原始HF CE质量参考A与分块CE候选B，各20次真实更新、相同MB1／GA4／GB32和全部输入hash／训练token预算；有限loss／梯度／正采样FP32更新全部确认。A使用GPU模型与优化器、仅把原BF16 logits复制CPU后调用安装版原始`ForCausalLMLoss`，其时间不计性能；实际worker内联原函数调用，未导入预备的standalone helper，源码与原始label已验证。模型加载前8rank CUDA↔CPU loss／grad微型检查全部通过：FP32 loss误差9.5367e-7、梯度relative L2约8.37e-9，BF16两项均0。

首个固定输入loss最大差3.6597e-5通过0.02初筛，但统一BF16留出NLL在后半段持续拉开；各rank记录一致：

| update | 原始CE参考A NLL | 分块CE候选B NLL | B−A |
|---|---:|---:|---:|
| 0 | 0.36844113 | 0.36844113 | 0 |
| 5 | 0.24036701 | 0.23862596 | −0.00174105 |
| 10 | 0.30207577 | 0.30460140 | +0.00252563 |
| 15 | 0.38564631 | 0.39691478 | +0.01126847 |
| 20 | 0.47665581 | 0.50030655 | **+0.02365074** |

**按原0.02门槛判HOLD，且10／15／20的正差持续扩大。** 4326.04 target/s只是已核验的计时观察，不进入合格最快训练成绩；此前8rank恢复通过仍单列，不覆盖质量失败。不放宽门槛、不换chunk大小重跑以寻求通过。CPU reference的算术实现位置差异及小英文语料多遍过拟合限制因果解释，这一短测不证明所有分块CE实现会退化或模型长期质量下降，也不支持直接把候选当作原始GPU CE完全等价。

第一步四个GDN梯度向量与FP32采样更新的relative L2／cos已保存，未另加1%门槛。原始轨迹、两实现源码、跨设备检查与`independent-pro27b-ce-trajectory-audit.json`均在同快照。机器可读结果明确`quality_admitted=false`、HOLD原因及failed状态；训练覆盖矩阵保留此单元已测但尚无合格候选。Pro后续转向27B2K已测最快MB2／GA8／GB128的20步及全新恢复，不让此失败占用剩余时间。


## 41. 2026-11-09 00:02 UTC：PPU27B FLA整模型正式窗口7897.52 target/s

主代理从`snapshots/20261108T235754.448494Z/ppu27b-fla-candidates-and-steady.tgz`核验16rank、MB8／GA1／GB128、5warm+10timed、全部输入块hash／有限loss／正FP32采样更新／运行checkpoint调用。私有FLA0.4.1在所有rank有实际GDN前向与反向kernel调用，计数器在首个排除更新后恢复，计时窗口不带计数开销；正式五步预热合计均不超过300秒。整机2620160目标出现次数／最慢rank331.770074秒＝**7897.517612 target/s**，同MB8／GB128标准Torch GDN窗口4453.245864的**1.7734倍**；只有一次独立正式重复。

候选阶段MB4首个带计数的冷预热更新391.84秒，随后3步约33.8秒；MB8对应首更新244.06秒，随后3步约33.2秒。冷预热包括编译、自动调优、执行及计数，不能把这两个数字直接当作纯编译耗时；候选窗口也不是正式成绩。两项均在原600／480秒时限内完成，未延长。正式MB8窗口使用已完成预热的kernel缓存，并重新从同一初始模型独立启动。

原selector辅助遥测因datetime使用错误产生两个空文件；监督角色23:45:44启动受控1秒sidecar，原错误与候选初期缺口保留。主代理使用恢复文件`telemetry/selector27b-fla-cycle167-recovery-1s.jsonl`，按正式窗口UTC裁切并核对起止覆盖，内部最大间隔1.009秒，**完整覆盖正式计时窗口**。各卡物理显存峰值94467–94971MiB（约96.5–97.0%）、busy p10均100%、窗口SM最低1700MHz；GPU板卡合计采样平均约5136.9W，对应约1.537目标出现次数／GPU板卡焦耳的近似值。该功率与能量口径不包括CPU、主板及墙插损耗，不称整机能效。

**这仍是计时通过，优化质量尚未准入。** NEW选中FLA MB8正在20步及全新恢复；标准Torch MB8需同profile的A20对照，不能借用MB4的A20或恢复通过。为避免无价值的第二份大检查点，匹配A20仅做质量轨迹、不另保存／恢复，B自身仍保留完整恢复验证。实际scope、资源恢复来源与数值缺项记录在`independent-ppu27b-fla-steady-audit.json`和JSON／CSV对应行；不得把7897.52直接当作全部质量门槛已通过的生产训练推荐。


## 42. 2026-11-09 00:06 UTC：归档PPU已执行的FP8路径负结果

维护端`snapshots/20261109T000539.627304Z/independent-ppu-fp8-capability-audit.json`补取并核验PPU于11月8日18:02执行的两项已安装后端探针，原始JSON、脚本与队列源码均归档。TE的availability检查返回false并要求兼容compute capability≥8.9；TorchAO尝试float8 E4M3输入的`_scaled_mm`后，被当前Torch的设备兼容门槛拒绝，错误要求SM≥8.9／9.0等支持设备。两者都没有成功的FP8前向、反向、优化器更新证据，`model_training_admitted=false`。

这里只说明**当前安装的PPU SDK兼容层及TE／TorchAO路径未取得FP8执行能力**。PPU报告的SM8.0是兼容接口身份，不由该数字外推芯片全部指令能力；也不据此断言其他厂商实现或未来软件栈不支持。一次合计约15秒的探针后转向已证实可用的BF16／FLA，不在本轮剩余时间移植FP8后端。Pro5000的实际FP8 MLP训练、数值门槛与比BF16更慢的结果仍按第28／31节独立解释，不能从PPU负结果推断Pro不支持。


## 43. 2026-11-09 00:19 UTC：PPU27B FLA选中配置20步及恢复逐16卡通过

维护端`snapshots/20261109T001618.664115Z/independent-ppu27b-fla-restore-audit.json`已逐16rank核验FLA MB8／GA1／GB128的20次真实更新、2560个冻结输入块hash、有限loss／梯度及正的采样FP32更新。checkpoint19全新进程恢复后，next-step20数据／global step一致；loss最大误差0、NLL最大0.000866532≤0.01、采样master最大误差0≤1e-6，16rank全部通过。RNG规范状态hash在原NumPy1.26环境独立重算，并与归档文件SHA绑定，全部一致。原始日志、worker、队列、checkpoint小型元数据与RNG已归档，不复制大型optimizer权重至维护端。

B的canonical1024 BF16 NLL在0／5／10／15／20更新分别为0.36554584／0.22886105／0.30148467／0.39625156／0.51495934。此处使用B自身的私有FLA BF16前向；A20将使用标准Torch GDN，二者precision、指标／目标流一致，但算子后端尚未统一为同一个plain evaluator。因此在匹配A20与解释评价后端差异前，**不把恢复通过或7897.52吞吐直接当作全部优化质量已验收**。4B的plain evaluator快照质量路径继续独立执行。


## 44. 2026-11-09 00:38 UTC：Pro27B2K最快BF16配置恢复与两项新探针

主代理从`snapshots/20261109T002627.452085Z/pro-mb2-restore-fp8v1-hf128.tgz`逐8rank复核27B／2K ZeRO3 MB2／GA8／GB128的20次真实更新、全部2560个输入块hash、有限loss／梯度／正采样FP32更新。相同计时winner配置的新进程恢复，next-step20／输入／保存RNG文件SHA一致，loss及采样master最大误差均0、NLL最大0.000639737≤0.01，**8rank全部通过恢复**。此前MB1恢复证据不再被借作本MB2的验收；独立`independent-pro27b-mb2winner-restore-audit.json`已生成，第二独立吞吐重复正在执行。

同快照核验Pro4B／8K共同HF引擎的新C128点：8TP1、实际形状完整256 warm、560个成功请求，最慢rank74.879492秒，143360输出token／wall＝**1914.542895输出token/s**；无请求达到本轮SLO，goodput为0。逐请求输入／全1 mask hash、256个token时刻、计数和源码EOS策略均已核验。C256仍为32位索引后端限制，C128成功不等于找到全局峰值，也不与原生SGLang服务吞吐混用。独立`independent-pro-hf128-audit.json`保存在同快照。

Pro27B FP8 MLP192 v1在8rank各完成一次真实optimizer更新，排除预热阶段每rank6144次scaled-mm调用；转换几何为128个17408×5120与64个5120×17408矩阵，参数对象／FP32 master路径保持，证明该实际模型可执行FP8前后向。随后第二步申请3.79GiB时OOM，未产生稳态成绩。根因边界必须收紧：主代理核对8份实际配置，发现v1漏用了已验证BF16 profile要求的50M live／reuse上限，allocator设置也未在v1记录中冻结，因此**这不是按预定相同内存配置完成的FP8容量比较**。不能据此断言FP8多步不可行或硬件不支持。

v1源码、几何、实际配置、OOM日志和`independent-pro-fp8-27b-v1-audit.json`全部保留；另准备唯一NEW v2，显式50M live／reuse、Torch导入前expandable allocator并逐rank对照BF16配置，其600秒时限及其他精度／数据／优化器门槛不变。新候选未完成时不预判通过；若失败或不快于BF16，停止该路径，不继续调整recipe寻找有利结果。该修正与4B FP8较慢的已测结果分别记录。


## 45. 2026-11-09 00:56 UTC：PPU4B FLA双重复、优化配置恢复与在线供数通过

主代理对`snapshots/20261109T003727.820539Z/ppu4b-fla-core-completed.tgz`逐16rank核验MB10／GA1／GB160。第二次独立计时为3275200目标出现次数／75.815321秒＝43199.711658 target/s，与第一次43199.811062的均值为**43199.761360 target/s**。两次各从原始模型和新优化器启动，5warm+10timed、全部输入hash／有限loss／正采样FP32更新及运行checkpoint调用均已核；外层重复ID分别0／1，worker内部窗口repeat字段均0，不据内部字段误判同一次。逐步时间数组、UTC与启动源证明是两个独立运行，不是重命名旧日志。

优化配置本人的20步与全新恢复已逐16rank核验，loss最大误差0、NLL最大0.008310556≤0.01、采样master最大4.7684e-7≤1e-6，RNG规范状态hash及归档文件绑定全部通过。这里只验采样FP32状态，不宣称所有权重逐bit等价。

相同FLA配置的在线窗口为5warm+12timed、最慢rank90.984628秒，3930240目标出现次数，得到**43196.747501 target/s**；相对两次缓存输入均值的`feed_efficiency`为**0.999930234，即99.993%**。逐rank在计时窗口累计取数等待约0.000276–0.000494秒。每个已交付update重新执行完整小语料gzip／JSON／NFC／全包去重／AutoTokenizer，173406编码token的全包hash一致，交付块逐个与冻结输入及缓存顺序对齐；重复编码不当作GPU工作或全局唯一DPT。队列2之外还有生产者／消费者在途及完整token数组工作内存，均明确记载，不能外推冷盘大语料能力。

第二重复、恢复、在线的独立审计分别为同快照`independent-ppu4b-fla-repeat1-audit.json`、`independent-ppu4b-fla-restore-audit.json`及`independent-ppu4b-fla-online-audit.json`；实际共用在线worker和confirm worker源码作为`source-supplement/`补归档，未改目标节点原文件。新的统一plain evaluator中途对照A20已执行，B阶段在首个更新前停滞并触发原750秒超时，未取得新的中途质量证据；不能用这些恢复／供数通过代替质量门槛。已知旧20步共同plain endpoint对照通过的证据继续保留。

## 46. 最终归档：正式重复、负面证据与未完成门槛

最后新增的Pro27B／2K ZeRO3 MB2／GA8／GB128独立正式重复为3151.684548 target/s，5warm＋10timed、最慢rank831.352237秒；与第一次3160.791308均值**3156.237928**。两窗口分别从同初始权重启动；不是挑选较快单次。全部8rank输入块hash、有限loss与正FP32采样更新已核。该精确profile的20步及恢复另已通过；在线供数OOM保留。

Pro27B FP8 MLP192第一候选遗漏stage3 live／reuse50M导致第二步OOM，属于显存配置不匹配的失败，未当作硬件能力结论。唯一匹配配置v2全部8rank完成4次真实更新，显存配置50M已核、预热实际scaled_mm调用6144／rank；剔除首步后三步候选约2560.43 target/s，慢于BF16，没有继续晋级正式20步质量／恢复。此数不作为5warm＋10timed正式训练成绩。4B FP8两stage的MB8短筛与正式计时独立保留，均未击败BF16。

PPU27B FLA精确MB8 A20/B20逐16rank重建同样输入：首更新loss最大差0.000646815；第0／5／10／15／20次更新后NLL差分别约+0.000050、−0.005189、−0.006014、−0.009201、−0.005271，native BF16短筛通过。但A使用Torch GDN、B使用私有FLA evaluator，**统一plain evaluator未验证**，不自动把`quality_admitted=null`改为true。

PPU4B FLA新的统一plain evaluator轨迹：A20已完整执行，B首尝试在首步前停滞并原750秒超时；一次只改初始采样的v2取得16次更新及5／10／15步权重快照，原245秒超时，未取得第20步同一连续运行快照。在冻结新增任务后不再启动推理读出，也不拼接旧独立终点伪造完整轨迹。旧20步统一终点通过、B自身恢复与在线供数通过均保留，但不能替代完整统一中途对照。

PPU4B／8K ZeRO2和ZeRO3最后的MB1／GA2／GB32基线，逐16rank的20次有限更新、正FP32采样变化、输入块hash及fresh-process step19→20恢复均经主代理重算。最大恢复NLL误差分别0.000954151、0.007847071，loss／采样参数均在预定门槛内；RNG采用原PPU运行时pickle语义状态hash，并绑定归档文件SHA。**不把这些MB1通过移植给计时峰值MB2／MB3**，不把同cohort恢复当作跨平台质量对照。

Pro最后新增真实HTTP记录：4B／512 C4096正式闭环8136请求，原始吞吐31735.611849输出token/s，SLO通过0；相对C2048观察32050.962没有继续增长。27B／8K idle-instance router限制每张卡最多1个inflight，完整256输出预热后，闭环40／40满足SLO、goodput149.296228；两个开放点62请求11满足、55请求20满足，均不准入。最后独立新服务低负载点offered rate0.186656504请求/s、90秒到达窗口，seed42–49实际产生27请求，全部完成并满足SLO，包含drain的goodput**68.676550**。主代理从全部请求重建随机到达计划、排队／token流时间、输入／输出hash及每个实例不重叠约束；没有换seed追求通过。这个点只能证明低负载可交付，不证明最大满足SLO容量，样本量也有限。

源证据主要位于维护端运行目录的`snapshots/20261109T013449.348656Z/`（Pro最后正式重复、FP8、服务原始证据及审计）、`20261109T013311.013519Z/`（PPU匹配A/B和失败中途轨迹）、`20261109-final-8k/`（PPU最后恢复及源码）、`20261109T014316.301865Z/`（两节点全部4B／27B原始权重分片实时SHA复核）。后者不是只比较历史下载清单：两节点所有2＋11个实际权重分片均重新读取并与官方来源回执一致，config／tokenizer／index也一致。checkpoint本身是采样参数／RNG／下一步恢复验证，不声称所有checkpoint张量逐字节相同。

可复用技术栈及命令保存在各attempt源码、queue `.done`回执、实际配置和源码SHA中。CPU C6固定CPython3.12.14／NumPy1.26／Tokenizers0.22.2；Pro训练采用现场PyTorch／CUDA／DeepSpeed0.17.6及进程内ZeRO2累积修复，FP8为TorchAO0.13 tensorwise MLP；PPU采用SDK配套PyTorch／厂商DeepSpeed，FLA仅私有0.4.1 GDN／norm适配；推理分别标识Transformers HF static与SGLang 8×TP1 HTTP。不可只复制一条“最佳数字”而省略实际profile、安装版本与本地修复。

最终缺项：H100、跨节点分布式、PPU HTTP、长程收敛、广泛语料质量、PPU优化线统一evaluator完整中途质量、若干精确峰值profile的恢复／在线供数及更多独立重复。标准27B ZeRO2容量下界、PPU8K标准CE OOM、Pro8K质量失败、编译／不支持／超时和原始失败日志均保留；缺项不赋零分，不捏造完成，不作全平台综合冠军结论。


结束核验（2026-11-09 01:51 UTC）：四个CLI执行／监督循环均已退出；两节点按工作路径、cwd及子孙关系扫描，没有遗留本次评测进程。原生controller／timeout／monitor／guard按PID出生时间验证后关闭。PPU16卡均0%利用率、约2MiB驱动基线显存、无计算进程；Pro8卡均0MiB／0%、无计算进程。主代理关停回执与原始设备状态保存在`snapshots/20261109-final-closure/`，机器可读结果包含shutdown字段。两节点现场`CURRENT-RESULTS.json`已同步最终核验版本；本轮在授权12小时截止前完成收尾，未启动H100或新增实验。


## 47. 追加12小时：v1.8延续验证，首轮证据保持冻结

用户于2026-11-09 01:59 UTC在得知存在未完成门槛后，明确要求继续跑12小时。本轮窗口01:59:16–13:59:16 UTC，13:29:16停止新增任务，最后30分钟归档。协议v1.8只追加预算、独立attempt与补测顺序，v1.7的模型／数据／损失／数值／恢复／SLO门槛不变。首轮结束不等于所有验证通过；第二轮将缺项补齐或给出有界失败证据，不靠延长时间更改门槛。对已使用heldout的追加分析属于延续／探索性验证，不称全新盲测。

执行继续使用ponytail lite、每平台执行与监督两个角色。模型工作在PPU原生16卡与Pro5000原生8卡节点；受保护Codex控制角色沿用Pro控制机经SSH管理PPU，不复制认证。模型／缓存和已验证源码复用，原始输出必须使用phase2目录或唯一前缀，禁止重启旧队列中带过期截止的任务。启动前02:00左右实查两节点GPU空闲；PPU本地约4TB、Pro本地/data约1TB可用，Pro NAS8仅约28MiB，一切新日志／缓存／checkpoint只写/data。

| 平台 | 优先补测 | 已知失败如何保留 |
|---|---|---|
| PPU | 4B FLA MB10完整统一plain evaluator的0/5/10/15/20轨迹；27B FLA MB8统一后端质量；27B独立正式重复与在线供数；4B精确峰值profile恢复／供数 | 旧B超时和未完成快照仍保留；新B从相同初始权重独立编号，合理固定timeout；不同连续run的终点不拼接。旧FP8保护拒绝不原样反复重试 |
| Pro5000 | 4B实际峰值MB的20步／恢复／供数；27B2K在线OOM机制修复；27B8K至多一个有机制与算术依据的新loss候选；推理SLO区间和独立重复 | ZeRO2／8K恢复超门槛与27B／8K分块CE质量HOLD不覆盖。新loss须先预注册机制并重新严格验证，不扫seed／chunk挑通过；旧Z2梯度累积错误行继续无效 |

本轮单问题修复30分钟、框架修复总90分钟单独记账，正常27B正式计时上限1800秒／外层3600秒为原授权慢任务例外。每个任务有独立进程组、PID出生身份与节点本地截止守护；未知GPU占用不抢占。CPU已完成C6不为占满而重复，只补真实在线供数缺项。不运行H100、跨节点或超出本次问题的长程训练。

本轮维护端控制与证据：`/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/`；Pro控制根`/data/wzc/node-efficiency-20261108/phase2/`。冻结首轮66行核验JSON及SHA在phase2/control，四角色任务和新截止在同目录campaign.json。02:02 UTC四个角色循环已启动；仅进程启动不代表测量已健康或结果已通过，后续以原生controller、实际rank日志和监督回执核验。

02:05 UTC实际启动核验：PPU原生controller2611990／guard2612003已执行`001-readout`，读取既有A/B快照做统一plain质量读出；Pro原生controller95331已启动4B／2K／ZeRO3 MB8／GA2／GB128的20步与freshprocess恢复任务95333。两平台监督进程均有新截止与本轮回执。此为运行状态，不提前宣称质量／恢复通过；后续以各rank实际结果核验。

02:16 UTC主代理增量核验：完整保存Pro4B2K Z3 MB8／GA2／GB128 p2a的全部8rank原始20步及全新进程step19→20恢复、实际配置、两入口源码、终局退出码、RNG文件；逐输入块SHA与FP32采样更新重算。全部8rank输入及采样master_before一致；第0卡两microbatch前向loss完全相同，全部8卡最大loss差0.000377仍通过loss门槛，仍有master_after最大2.622604e-6与NLL0.0162456超门槛，结果FAILED。反向梯度先发生分歧，根因未证；执行角色的30分钟问题窗口02:10:57–02:40:57，不通过换seed重试。完整证据与独立审计路径在phase2/control/latest-pro-z3-p2a-proof-path.txt，增量机器可读核验在phase2/control/verified-followups.json；恢复失败不等于已证明原始训练loss或计时语义错误。

PPU先用同一原生HF BF16／无私有FLA evaluator读既有A20与Bv2快照，同共同heldout：第5／10／15步B−A为−0.00094056、+0.00945568、+0.01334953。仅有B16，缺第20步，且存在扩大正差，保持未准入；主代理独立重算差值并归档源码／读出／cohort预检，不把agent预检替代完整rank审计。新的独立Bv3已从相同起点启动完整20步（1800秒固定时限），其结果另记，不拼接旧终点。

02:38 UTC增量结论：主代理完整核验PPU4B FLA MB10／GA1／GB160的A20和独立Bv3全部16rank、32份实际配置及完整同plain后端轨迹。首步loss最大差0.001034975；0／5／10／15／20步NLL差0、+0.000805378、+0.010998249、+0.001056671、−0.007261992，原短程门槛通过。8个完整BF16质量快照已在同一串行队列中重新读完SHA，与原保存日志逐一匹配；源码只有输出／语料路径和首次诊断采样的已核对差异，训练配方不变。结合首轮同profile双重复计时、恢复及在线供数，43,199.76 target/s已补齐本轮要求的短程质量证据；仍不代表长期收敛／全新盲测。独立审计在phase2/snapshots/20261109T022602.021669Z/independent-ppu4b-fullquality-audit.json，旧Bv1超时、Bv2不完整记录保留。

Pro4B／8K ZeRO3实际峰值MB2／GA2／GB32 p2c：全部8rank完成20步及全新进程step19→20恢复，主代理重新核对所有输入块、RNG文件SHA与门槛；最大loss差0、NLL差0.002638817、采样FP32参数差9.536743e-7，均在原门槛内。仅覆盖该profile，不覆盖2K／MB8。小MLP机制探针的8卡loss／所检梯度和参数完全一致，但不含Qwen GDN或activation checkpoint，不能用它证明Qwen整模型恢复正确，也不能据此认定通用ZeRO3累积故障。第二轮核验JSON／CSV将短程质量、恢复、诊断与吞吐分开，首轮冻结66行原文件不改；当前为66行吞吐指标＋5项新增核验、52份来源审计SHA。

03:12 UTC启动前操作性修订：依据首轮PPU27B／8K标准ZeRO3的2185.20 target/s，GB32每步262112 targets，20步约2400秒。主代理为后续该精确profile完整20步及恢复预注册reference3300秒／resume900秒／组合outer4500秒上限，以容纳模型加载和大检查点I/O；正式吞吐timedcap1800秒、20步与数值门槛不变。13:29:16停止新增和13:59:16硬截止仍优先，预估整项放不进剩余窗口就不启动。此修订在任务启动前记录，不能把正常40分钟计算当成同故障卡住，也不能靠缩短为10步凑通过。


04:37 UTC主代理增量核验：PPU27B FLA MB8／GA1／GB128、stage3 live／reuse50M的新匹配A20/B20全部16rank完成20次真实更新，同输入块SHA与正FP32采样更新。两组初始完整state逐tensor SHA一致，同一全新plain HF BF16 evaluator读出0／5／10／15／20步NLL差为0、−0.002906635、−0.006188035、−0.010894120、−0.003588259；首步loss最大差0.000646815，原短筛门槛通过。质量轨迹本身无实际FLA kernel计数器，不冒充单独dispatch复核；算子计数证据来自另行正式同profile运行。

此项包含显式异常：A任务20步完成后exit124，A20末快照没有原保存SHA日志；其唯一路径、修改时间位于第20更新后及超时前，全部1190个ZIP member CRC、事后全文件SHA和plain模型严格完整state加载均通过。其他9份快照SHA与原保存日志一致。由于串行队列入队竞态，006读出实际先于005zz根代理CRC任务启动，不能称先CRC后读出或盲法恢复；规则未改变，不拼接其他run终点。证据与独立审计在phase2/snapshots/20261109T042025.503999Z/independent-ppu27b-uniform-audit.json。后续正式重复2及在线供数已完成执行，尚待主代理核验，不提前更改正式均值。

Pro4B在线供数p2d／e／f／g已逐全部8rank、生产者记录、真实输入SHA、实际DS配置及1秒遥测核验。p2f ZeRO2／2K为27044.49 target/s，相对旧双缓存均值99.550%；它是首轮已有效供数的独立确认，非新增单元。p2g ZeRO2／8K为25857.04、比值99.412%，恢复旧失败仍保留。p2d ZeRO3／8K及p2e ZeRO3／2K分别25391.56／26420.28，但用了4B标准缓存profile没有显式设置的50M live／reuse，必须单列内存变体，feed efficiency留空。所有在线诊断均含FP32采样开销，不作为新的正式最快计时；比值是相对早先均值的观察，不是配对CPU因果开销。Pro遥测本地时区为Asia/Shanghai UTC+8，已据节点时区回执校正窗口。修正profile的p2j／k及27B回收分配器p2i待独立核验；旧运行allocator继承状态未知，需明确匹配缓存参考才能把供数比值标为严格配对。


04:40 UTC Pro5000新p2p候选的主代理短质量审计通过：4B／2K ZeRO2 MB8／GA2／GB128，原始Torch卷积／GDN对照与FLA＋split causal-conv候选，各8rank完整20步；两个GA microbatch合计首更新loss最大差0.000855684（执行者只查第一micro曾报0.000431418，现更正）。共同evaluator把两边卷积／GDN改回Torch，但保留两边相同的现场fused gated norm，不能称完全无FLA的整模型后端。NLL差0、+0.005409479、+0.007528782、+0.013946295、−0.023927689，完整曲线保留：早期5→15正差扩大，20步反转；沿首轮独立审计既定“最后三个检查点都为正且严格递增”的持续扩大规则，通过短筛。不能据此证明长期质量。两臂均加载同一ZeRO2累积修复，显式相同allocator、模型／seed／输入／配置与有限梯度／正FP32更新已核，原053额外梯度门槛失败、p2o OOM原样保留。源码计数为成功卷积／GDN forward API（含checkpoint重算），无独立backward kernel计数，不能夸大为后向kernel单独核验。正式双重复计时、精确profile恢复与供数尚未完成，不列作合格最快成绩；实际旧缓存基线的算子选择也需核验再谈加速比。独立审计在phase2/snapshots/20261109T043744.302340Z/independent-pro4b-p2p-audit.json。


04:46 UTC主代理完成Pro修正在线供数与匹配缓存对照审计：p2j／2K与p2k／8K均为标准4B ZeRO3实际DS配置，在线分别26921.142302／25782.220686 target/s；各自唯一新缓存参考p2q／p2r分别27259.276185／26030.129668，显式allocator、模型构造、AdamW／checkpoint／GPU更新与诊断采样核心一致，全部8rank输入SHA与15步真实FP32更新已核。在线／匹配缓存比为**98.7596%／99.0476%**，是非随机顺序下各单窗口的观察比值，含诊断开销，不能宣称纯CPU因果损失或混入旧正式双重复均值。旧缓存父进程的allocator继承值未知，因此新配对单列，不回填伪造历史环境。

Pro27B／2K p2i通过每次完整CE forward前`torch.cuda.empty_cache()`释放未用分配块，全部8rank达到5warm＋10timed、最慢948.718639秒，**2761.788263 target/s**；这是新运行时变体的有效供数观察，未做相同回收策略缓存参考，feed efficiency为空；不能借旧无回收profile的20步／恢复通过当作该变体通过。旧在线OOM仍保留。

供数另有可量化的局部指标：`input_readiness_fraction = 1 − Σ每update各rank最大queue.get等待 / 最慢rank计时墙时`。本次Pro27B p2i、4B p2j、p2k分别99.9996%、99.9970%、99.9973%；它包含队列调用开销并采用逐update跨rank最大值，不是全CPU利用率，也不是整体性能比。与独立stream C6 target/s和配对吞吐比一起报告，避免只用CPU占用百分比评判供数能力。全部源、生产者记录、1秒遥测及配对原始文件在phase2/snapshots/20261109T044105.650231Z/，独立审计`independent-pro-online-ijk-audit.json`；机器可读结果现在73行／56份来源审计SHA。


04:54 UTC Pro新优化配置的正式独立双重复核验完成：4B／2K／ZeRO2 MB8／GA2／GB128，FLA GDN＋split BF16／SiLU causal-conv，p2s／p2t各自重新加载相同checkpoint与新AdamW。5预热＋20计时更新，全部8rank持续计时包含H2D、全部GA前后向、通信、clip与optimizer；输入hash预计算、FP32采样、loss转CPU及dispatch计数均在计时窗口外，20步globalstep与末端正有限采样FP32变化已核，不冒充逐步FP32采样。两次29660.178534／29689.104860，均值**29674.641697 target/s**；全部逐rank输入块及source/preregister／实际配置／HF源码SHA一致，预热forward与autograd输出backward hook均实际触发，hook计数并非独立GPU kernel profiler。逐卡1秒遥测覆盖完整窗口，各卡busy第10百分位100%，峰值69715MiB（现场总量73415MiB，约94.96%）。

此值高于旧标准观察，但旧运行实际导入的算子选择未完整冻结，不能拿p2p特意关闭FLA GDN的Torch对照冒充旧缓存基线、给出因果加速比。短质量门槛使用独立p2p证据；相同profile恢复及在线供数尚待完成，先标待核，不宣布完整准入。证据在phase2/snapshots/20261109T045327.262896Z/independent-pro4b-split-formal-audit.json，旧66行冻结结果未改，新滚动结果74行／57份来源审计。


05:09 UTC主代理核验PPU27B／2K FLA独立第二次正式重复及在线供数：全部16rank输入SHA、正有限采样FP32更新、实际私有GDN forward／backward kernel调用、50M实际配置及allocator一致。第二次7883.250773，与首轮7897.517612均值**7890.384193 target/s**（n=2）；在线5warm＋10timed、最慢335.209182秒、2620160 targets，**7816.492334 target/s**，相对双缓存均值**99.0635%**。GPU各卡峰值94971MiB、busy第10百分位100%；现场console遥测实际最大采样间隔约1.123秒，完整覆盖计时窗口。主窗口仍包含逐更新之间的诊断／日志开销，不能称完全无仪器开销，重复生产者编码不计GPU或全局唯一工作。结合统一plain短质量（A20超时恢复例外明确保留）及原精确profile全16卡freshrestore，该2K优化配置本轮短门槛补齐，长期质量仍未测。独立审计在phase2/snapshots/20261109T050348.996946Z/independent-ppu27b-repeat-online-audit.json。

Pro新4B／2K ZeRO2 FLA＋split-conv MB8／GA2／GB128的p2u完成全部8rank20步。其原freshresume因诊断头用排他方式创建已存在日志文件而失败，发生在模型恢复前，原失败保留；唯一p2v只改该诊断文件名为phase专属，源码完整字节替换对比证明训练数学代码不变，预先绑定相同checkpoint的expected／RNG文件SHA，无20步重跑。主代理从原始21条更新／rank重算，同输入及fresh PID，loss最大误差0、NLL0.002158642、采样FP32 master2.384186e-7，**全部8卡通过原0.01／0.01／1e-6门槛**。四个梯度采样向量与20次正FP32更新有限；不声称完整checkpoint逐bit相等或GPU确定性。恢复审计在phase2/snapshots/20261109T050659.925000Z/independent-pro4b-split-restore-audit.json，正式29674.64 target/s现为短质量／双计时／恢复通过，精确配置在线供数仍待核。

PPU27B／8K标准profile的010a已完整20步退出0；010b在DeepSpeed加载自己保存的optimizer checkpoint时受PyTorch默认weights_only策略拒绝ZeroStageEnum，尚未产生恢复后的更新，因此不称数值恢复失败，也不称通过。唯一同检查点、resume-only的显式可信本地checkpoint读取兼容任务已预注册排队，不改活动worker、不重跑20步、不改数值容差；若再有加载／数值失败则停止该路径。此前009的梯度范数诊断位置错误及010b加载失败均保留。4B共同batch正式重复继续串行运行。


05:12 UTC剩余窗口的新增形状验证顺序已在启动前交给执行／监督角色：PPU先完成共同batch011／012及同检查点011r恢复兼容任务，再将同一已验证私有FLA0.4.1扩展到4B／8K ZeRO2 MB2／GA1／GB32，随后视时间测试4B／2K ZeRO3 MB12／GA1／GB192与4B／8K ZeRO3 MB3／GA1／GB48。每个新形状只做一次有界兼容／真实更新预检（最长10分钟）；有收益且稳定才进入同profile A20/B20统一plain轨迹、双正式重复、freshrestore和供数。尚未启动的标准峰值恢复可预先加入完整质量快照并复用为A20，避免重复基线训练；不能修改活动worker或拼接旧终点。27B／8K私有FLA仅在能为完整新A/B质量轨迹与后续门槛预留至少约2小时时考虑，010仅有检查点，不能当作完整中途权重轨迹。此为原优化矩阵中的新attempt，短质量／恢复／截止与修复预算不变；新形状失败不抹去已合格配置，未完成项继续标注。


05:19 UTC主代理补齐两项独立审计：Pro4B／2K Z2 FLA＋split-conv p2w全部8rank完成5warm＋11timed、最慢98.447935秒、2882176目标出现次数，**29276.144725 target/s**，相对清洁正式双重复均值**98.6571%**。DS／allocator／模型源码SHA／优化器和算子源码一致、逐输入及生产者冻结全包SHA、正有限FP32样本与1秒遥测均已核；在线窗口含诊断开销，不能将1.34%差额全部归因于CPU。该精确配置短质量／双重复／恢复／供数本轮全部通过。审计在phase2/snapshots/20261109T051420.987276Z/independent-pro4b-split-online-audit.json。

PPU27B／8K ZeRO3 MB1／GA2／GB32的原010a完整20步与唯一011r同检查点resume-only通过全部16rank复核：loss最大差0、NLL0.002196252、采样FP32参数5.960464e-8。主代理另用节点原NumPy1.26／Torch2.8 CPU路径重新加载全部16份小RNG文件，规范状态hash与文件SHA均对齐保存／恢复记录。011r只改输出前缀与自身可信checkpoint路径限定的读取兼容包装，作用域退出恢复原`torch.load`；不更改训练数学、不重复20步，010b默认weights_only拒绝ZeroStageEnum的失败保留。原始`sample_scope`泛称局部FP32，但stage3实际源码使用完整命名参数的48元素FP32采样；`gradient`字段是有限的全局范数标量，不冒充参数梯度向量／余弦或全参数逐bit检查。原2185.20 target/s计时不变，新增的是精确profile恢复准入。证据在phase2/snapshots/20261109T051455.091144Z/independent-ppu27b8k-restore-audit.json。当前滚动结果76行／61份来源审计SHA，首轮冻结文件不改。

05:20 UTC启动前子协议**v1.8-C2：Pro8K短卷积单变量对照**：下一可行4B／8K ZeRO2 MB2／GA2／GB32候选使用同一已验证FLA＋split-conv路径。为隔离短卷积变更，并避免将与此问题无关的慢Torch GDN训练控制混入，新的A明确为现场HF默认FLA GDN＋Torch卷积，B为相同FLA GDN＋split-conv，两边记录实际module／dispatch、同模型起点／seed／DS／allocator／FP32 AdamW；统一验证仍切回相同Torch conv／GDN并保持共同fused gated norm。它是预先声明的新比较器，不能追溯替换旧p2p的Torch GDN控制或053失败，也不把旧缓存运行未知导入状态冒充已冻结对照。新8K必须重新完成原0/5/10/15/20短质量、两正式重复、freshrestore及供数门槛后才准入；首个新形状兼容预检最长10分钟，失败有界停止。随后才考虑ZeRO3外部参数注册兼容候选或已固定的27B／8K推理六点实验；截止和修复总预算不变。


05:35 UTC主代理核验PPU两个真正缺失的4B ZeRO3共同batch配置：2K MB8／GA1／GB128四舍五入均值**17112.823581 target/s**，两次17105.957007／17119.690154；8K MB2／GA1／GB32均值**7843.361821**，两次7850.738483／7835.985158。011a/b与012a/b各自从相同原始模型、新FP32 AdamW启动，5warm＋10timed，全部64份rank日志的输入SHA／每更新正有限FP32采样／实际checkpoint调用、64份DS配置、启动源码SHA和逐卡遥测完整覆盖均经重算。连续主窗口包含逐更新间hash、采样及日志开销，不能称无仪器开销。新profile本人的完整20步／恢复／在线供数未由其他MB／GB证据代替；本轮只补齐正式共同batch计时。原峰值GB192／48保留为单列。证据在phase2/snapshots/20261109T053146.425719Z/independent-ppu4b-common-audit.json。

Pro新的v1.8-C2 4B／8K ZeRO2 MB2／GA2／GB32对照p2x全部8rank完成20步，主代理核验首更新两microbatch的最大loss差0；统一共同evaluator NLL差0、−0.001786709、+0.005199194、+0.002391577、−0.061807632，原短门槛通过。两臂训练期实际FLA GDN调用均有记录，候选另有成功split-conv调用；本轨迹仍无独立backward kernel计数，不作相应宣称。A明确是新注册的HF默认FLA GDN＋Torch conv对照，与旧p2p Torch GDN对照保持分离；旧8K标准Z2恢复失败也不自动转移为本新配置失败或通过。正式双计时、freshrestore及在线供数尚待核验，未列入合格最快新成绩。审计在phase2/snapshots/20261109T053146.425706Z/independent-pro4b8k-C2-audit.json。当前滚动结果78行／63份来源审计SHA。


05:48 UTC Pro v1.8-C2 4B／8K Z2 MB2／GA2／GB32的独立正式重复p2y／p2z已完整核验：28394.331862与28369.696860，均值**28382.014361 target/s**。原通用formal worker以新shape实参执行，重新加载模型／优化器，各5warm＋20timed；全部8rank的25个预备输入批次哈希、20实际globalstep增量、40个有限loss与正有限末端FP32采样、源码／preregister／实际DS配置／HF源码SHA、预热autograd输出backward hook及1秒遥测均通过复核。计时不含输入hash、FP32采样、loss scalarization或dispatch counters，包含真实H2D／GA前后向／通信／clip／optimizer／同步。独立质量来自新C2比较器，原历史cache导入状态未补造；不能给出与旧标准行的纯算子因果加速比。该profile恢复与在线供数尚待完成；旧标准8K ZeRO2恢复NLL超门槛记录保留，不能套给新优化配置。证据在phase2/snapshots/20261109T054506.833265Z/independent-pro4b8k-formal-audit.json。滚动结果79行／64份来源审计SHA。


05:52 UTC Pro资源冲突实查：当前GPU进程属其他用户yjx，最早观察到的该批worker出生时间05:47:23.74，启动前占用门槛在05:48:56触发；已完成新8K正式窗口结束于05:44:14.875，均早于当前外部进程。主代理另存只读PID／UID／出生时间回执phase2/control/pro-contention-20261109T0552.json；它证明这些已观察外部进程不与前述窗口重叠，不冒充对所有未知活动的排除证明。原生deadline monitor仅能关闭本次显式登记、出生时间及进程组匹配的自有进程，不把GPU查询所得外部PID加入关闭清单，已复查源码。Pro新8K恢复／供数、后续ZeRO3候选及六点推理暂缓，CPU侧可准备脚本／配置／preregister但不放入会自动启动的job队列，待全部8卡再空闲。PPU任务继续，未改截止、门槛或节点范围。


06:08 UTC PPU新4B／8K ZeRO2 MB2／GA1／GB32私有FLA候选014已严格判为**FAILED，不晋级正式最优计时**。全部16rank各A20/B20真实正FP32更新、首更新loss最大差0.000778913<0.02、实际B GDN forward／backward kernel调用、32份实际配置及原始输入SHA已核；10份全状态快照的原保存SHA与统一读出后新算SHA一致，初始A0/B0全tensor逐值相等的原生断言通过。共同plain NLL的B−A为0、−0.001166105、+0.004168510、−0.002960920、**+0.032207012**，末点超过原0.02门槛；不缩短轨迹、不挑seed或调容差。原014c读出完成后保持源码和结果不变，主代理另用相同offline PYTHONPATH做CPU侧模块／构造器检查，确认FLA GDN、causal-conv、fused gated norm可选符号均为None、GDN走原生Transformers Torch函数，绑定了模块源码SHA；没有为新增assert重新跑GPU读出或篡改原注册。该证据范围区别于GPU读出直接逐模块记录，已在独立审计说明。

失败候选全部快照／checkpoint／日志保留；只继续014A标准基线同检查点freshrestore以补原峰值profile门槛，不为失败014B再消耗正式吞吐或在线供数窗口。其余事先列明的2K ZeRO3／8K ZeRO3不同profile仍独立评估，不能拿它们的通过覆盖014失败。私有内核更强精度路径至多先做20分钟只读源码机制检查，缺少明确依据就停止，不盲扫flags。证据在phase2/snapshots/20261109T060228.574896Z/independent-ppu4b8k-quality-audit.json；原预检3次更新成功不替代完整质量结论。滚动结果仍79条计量记录，新增为第65份来源审计与明确失败状态，覆盖矩阵附该候选失败，未伪造新的吞吐数字。


06:17 UTC PPU4B／8K ZeRO2实际标准峰值MB2／GA1／GB32的014A→015a同检查点全新进程恢复，主代理逐16rank复核通过：loss差0、NLL最大差0.002583504、采样FP32参数2.384186e-7，保持原0.01／0.01／1e-6容差。015a没有重跑20步或新保存checkpoint；新恢复配置与014A相同，expected／RNG文件字节与原014归档一致，另以节点原NumPy1.26 CPU路径重算全部16份RNG规范状态hash并绑定文件SHA。输入块、全新PID、step19→20、正有限FP32更新及实际checkpoint调用均已核。原014A未记录step19前的master向量，因此不宣称before逐值比较；梯度证据为有限全局范数，不冒充参数梯度向量。此通过只属于标准baseline，不改变014B私有FLA的NLL失败。原标准7984.29 target/s双重复值不变，新增精确峰值恢复门槛通过，online仍单列未完成。证据在phase2/snapshots/20261109T061435.640395Z/independent-ppu4b8k-Arestore-audit.json。

PPU已启动下一预先列明的016：4B／2K ZeRO3 MB12／GA1／GB192私有FLA三次真实更新新形状预检，600秒固定上限；它不是对失败8K／Z2结果的重试，不提前宣称新profile质量或吞吐通过。Pro仍因外部占用暂缓，exact8K恢复p2aa与供数p2ab的源码、AST、配置引用及preregister已在CPU侧准备好，pending job放在`phase2/staged/`，未放入会自动启动的`configs/job-*`队列；必须重新确认全部8卡空闲与源码／PID出生时间后才原子移入。未改变节点范围或截止。当时79条记录／66份来源审计SHA。


06:25 UTC新2K／ZeRO3预检017完成3次真实更新退出0；此前016在执行更新前使用了partitioned tensor的本地numel计数断言，不能代表逻辑训练参数量而退出1。唯一017只改为已验证的`ds_numel`逻辑计数，训练参数4205751296、模型／输入／MB12／GA1／GB192／stage3及优化实现不变；两attempt源码、失败日志和新源码SHA保留，修复增加300秒，PPU累计900／5400秒。预检成功不代表完整20步质量、正式吞吐或恢复通过。

监督者对失败014的只读数值路径检查发现KKT局部FP32运算、三角求解输出及递归更新中的BF16 operand转换，但未确认已调用路径有可支持的精度开关，也未证明它们造成该失败；达到本次诊断界限后停止，不进行无机制flags扫描。已测2K通过不能推广8K，失败8K也不推广为硬件永久不支持。后续新profile继续按既定单独门槛评估。

实际技术栈只读回执`phase2/control/environment-versions-20261109T0620.json`与复测入口明确：PPU默认训练Python3.12.3／Torch2.8.0 SDK／Transformers5.3.0／DeepSpeed0.14.4／Triton3.4.0+git70b4432e，Pro训练Python3.11.16／Torch runtime2.8.0+cu128／Transformers5.6.0／DeepSpeed0.17.6／Triton3.4.0／FLA0.4.1。训练软件版本未强行统一，整机结果包含各平台软件栈影响；CPU C6才使用相同CPython3.12.14／NumPy1.26／Tokenizers0.22.2控制。Pro TorchAO0.13与causal-conv是对应attempt的独立目标目录／overlay，不能把默认env metadata未安装当作候选实际未调用。版本号不替代实际执行源码SHA、配置和dispatch证据。


06:57 UTC主代理逐8rank核验Pro4B／8K ZeRO2 FLA＋split-conv p2aa：MB2／GA2／GB32，20次真实更新后相同checkpoint全新torchrun恢复step19→20，原始输入SHA、FP32正更新、实际配置、ZeRO2补丁、allocator、RNG文件SHA、expected终点及不同PID均核验。最大loss差0、统一NLL差0.005650759、采样master差1.192093e-7，全部通过原0.01／0.01／1e-6恢复门槛；不声称全checkpoint逐bit相同。独立证据为phase2/snapshots/20261109T065359.943868Z/independent-pro4b8k-split-restore-audit.json。双计时28,382.014361 target/s不变，仅附加该精确profile恢复通过；p2ab参数断言失败保留，p2ac在线供数仍待核。当时滚动79条记录／67份来源审计，首轮66条冻结结果未改。

07:00 UTC Pro4B／8K ZeRO2 FLA＋split-conv p2ac在线供数主代理核验通过：5warm＋10timed，最慢rank 92.9569467秒、2621120全局非padding目标出现次数，28,197.119975 target/s，相对同seq／MB／GA／GB双缓存均值28,382.014361的观察比99.34855%。全部8rank实际配置、allocator、原累积修复、输入SHA、正有限FP32样本、gzip／JSON／NFC／去重／tokenizer生产者、queue2及1秒逐卡遥测已核。原p2ab失败不隐藏；新源码相对旧文件严格只替换profile断言及attempt输出名，无训练数学变更。最大累计consumer wait 0.002055秒；99.35%比值仍包含在线诊断与日志差异，不能归因为纯CPU开销。原正式均值不变，该精确profile短门槛现补齐，长期收敛与大语料冷盘未验证。证据在phase2/snapshots/20261109T065918.955534Z/independent-pro4b8k-split-online-audit.json。

07:10 UTC PPU原2K ZeRO3完整质量018／019均在真实更新前因记录器的分片采样／全state键覆盖断言失败，已停止该profile的同类修复；它们没有产生优化质量结论。主代理只用官方4B配置在META／CPU上确认共享词嵌入使默认去重的named_parameters遗漏lm_head.weight；CPU证明在phase2/control/ppu4b-tied-state-CPU-proof.json。新8K ZeRO3预检020逐16卡3次真实更新通过后，于06:51单独注册021：MB3／GA1／GB48，A20／B20／共同plain读出串行，质量保存器保留别名键、optimizer仍去重；源码SHA6abe4050db6dbfb98c80726ca25f9d20fa146ab7b83140d44a6ca820c8e39114。当前A仍执行，不提前宣称质量、正式计时或恢复通过，也不覆盖原8K ZeRO2数值失败。

Pro于07:02注册并启动p2ad固定六点27B／8K开放请求：整机到达率0.2333206303／0.2799847565／0.3266488827 req/s，各seedbase42与50、180秒，逐卡seed为base＋rank；共享一次8×TP1服务启动，每点完整256-token预热，禁prefix cache、整机idle FIFO每卡最多1个在途。这是到达重复，不冒充独立模型启动。预注册2700秒上限，全部计划请求含排队／错误／排空进入SLO分母；主代理将独立重算至少180秒的goodput分母，保留原脚本摘要。尚无本组六点成绩，不能提前认定最大SLO容量。

07:21 UTC主代理已独立核验021短质量通过：全部16rank A20／B20逐输入SHA、有限梯度范数、正FP32采样、实际GDN前／后向调用及32份相同DS配置通过；10份全state快照原保存SHA等于新读出SHA，初始全tensor逐值相同，state keys／dtype／shape严格加载通过。共同plain BF16 NLL差为0、+0.001852751、+0.008035898、+0.007380009、−0.013206005，首更新loss最大差0.000311613，均满足原短门槛。原生reader记录Transformers GDN类与SDPA；主代理另在相同offline环境做CPU-only模块绑定检查，确认可选FLA／causal-conv／fused-gated-norm符号均None，绑定模块SHA，证据范围不冒充GPU逐kernel profiler。原8K ZeRO2数值失败不变；新8K ZeRO3正式吞吐／恢复／在线供数仍待独立核验，不复用2K或ZeRO2门槛。证据在phase2/snapshots/20261109T071925.011292Z/independent-ppu4b8k-z3-quality-audit.json。当前80条记录／69份来源审计SHA。


07:38 UTC主代理完成Pro27B／8K max1路由p2ad六点独立审核，服务已退出：329／329请求成功，18次TTFT超过5秒，TPOT超50ms为0。输入／输出SHA、每点完整256-token warm、全部计划Poisson到达、队列起点、stream计数、排空、每卡最大1在途、源码／预注册与全部8卡1秒遥测已核。主吞吐分母为max(180秒,last completion−start)，六点均实际排空超过180秒；原摘要保留。

| 标称整机req/s | seed42：通过／计划、SLO goodput | seed50：通过／计划、SLO goodput | 两组均≥95% |
|---|---|---|---|
| 0.2333206303 | 58／62，81.32输出token/s | 33／33，44.15输出token/s | 否 |
| 0.2799847565 | 66／70，91.16输出token/s | 37／37，52.45输出token/s | 否 |
| 0.3266488827 | 72／82，96.69输出token/s | 45／45，60.15输出token/s | 否 |

实际计划到达率为计划请求数／180；例如同标称0.2333，两组实际为0.3444与0.1833 req/s。每点SLO均含客户端排队；共享一次模型服务启动，属于到达重复。Wilson区间仅为描述性诊断，队列相关性不满足独立二项假设，不改变准入规则。三个标称负载均不能据此宣布稳定通过或达到最大硬件容量；原低负载单点27／27仍只证明其点。证据在phase2/snapshots/20261109T072700.132011Z/independent-router-p2ad-audit.json，原始包SHA为0edd48acaee17b6bebda030103c1569d8261e311178a3783cfa7fb343462fa40。新增六行记录保留每点SLO与两组负载率状态，当前86条记录／70份来源审计。


07:47 UTC PPU新4B／8K ZeRO3私有FLA MB3／GA1／GB48正式双重复已由主代理逐16rank核验：38,489.571803与38,495.426905，均值**38,492.499354 target/s**。各5warm＋10timed，窗口最慢rank连续墙时、3931680全局目标出现次数、输入SHA、15个真实globalstep、有限梯度范数及正FP32采样、相同实际DS配置／allocator、私有GDN前／后向调用及逐卡遥测通过。首个排除更新计数器已移除，计时仍包含逐更新间的采样／哈希／日志，不能称完全无仪器开销。配置与021短质量完全相同；新恢复023虽已执行，仍待主代理独立核验，在线未完成，不借原2K或ZeRO2通过状态。

两次窗口每卡物理显存峰值范围均86,387–97,779MiB，约88.22–99.86%；所有卡busy第10百分位100%，实际最大采样间隔1.133秒。最高卡限制继续增加相同microbatch的空间，不能把其他卡也写成99.86%，更不能据busy推断理论Tensor Core利用率。该单元相对同MB3／GA1／GB48标准BF16的性能观察显著提高，仍是所测实际软件栈与有限形状的结果。证据在phase2/snapshots/20261109T074240.357322Z/independent-ppu4b8k-z3-formal-audit.json。

Pro新p2ae外部参数注册可行性也已逐8卡独立核验：每个父GDN显式注册conv权重，共24份／rank，在DeepSpeed初始化前完成；3次真实更新的完整逻辑训练参数量4205751296、原BF16／FP32 AdamW与checkpoint设置、输入SHA、有限梯度样本、正FP32更新以及成功GDN／卷积forward API均通过。计数含checkpoint重算，不冒充独立backward kernel profiler。这只是可行性，不是正式吞吐或完整质量，p2af同配置A20/B20正在执行，原失败记录保留；兼容修复截止07:54:12不重置。证据在phase2/snapshots/20261109T073839.457329Z/independent-pro4b8k-z3-p2ae-audit.json。当前87条指标／72份来源审计。


PPU新4B／8K ZeRO3恢复023主代理逐16卡核验通过：同021B step19 checkpoint全新进程完成step20，loss差0、NLL最大差0.001046181、采样FP32 master差0，原0.01／0.01／1e-6门槛不变。原保存RNG文件SHA及规范状态hash与恢复值、节点原NumPy1.26 CPU-only重算一致；输入、配置、optimizer／globalstep／训练参数、正有限FP32更新和新PID已核。expected终点文件的root SHA是在恢复后补录，原源代码／唯一路径／mtime位于B20执行窗口且早于恢复启动，不能冒充早先质量归档已有expected文件副本；原before-master向量未记录，不声称逐值before对照或完整checkpoint bitwise相等。证据在phase2/snapshots/20261109T074833.416116Z/independent-ppu4b8k-z3-restore-audit.json。

同配置024在线供数也逐16卡核验通过：5warm＋10timed，3931680全局目标出现次数，最慢102.650896秒，**38,301.208732 target/s**；与相同DS／allocator／算子配置的双缓存均值38,492.499354相比，feed efficiency **99.50304%**。全部生产者／消费输入SHA、正有限FP32更新、GDN前后向实际调用、队列容量2、计时与每卡遥测已核；两边窗口均含已说明的逐更新诊断开销，该比值是观察，不是纯CPU因果开销。重复生产者编码不计GPU工作量，语料仍约0.7MiB暖数据；证据在phase2/snapshots/20261109T075847.182031Z/independent-ppu4b8k-z3-online-audit.json。该优化profile本轮短门槛补齐，长期质量／长时间近满显存可靠性未测。

Pro新4B／8K ZeRO3 p2af完整C2短筛主代理核验通过：全部8卡A20／B20、相同MB2／GA2／GB32、双臂各24份外部conv权重注册、输入SHA、实际DS配置、有限梯度与正FP32采样、相同plain Torchconv／GDN验证及共同现场fused norm通过。首更新loss最大差0，五点NLL差0、−0.001186371、−0.001527071、−0.023078442、+0.010018587，原0.02正劣化门槛及最后三点规则通过。loaded中的stage1/2累积补丁是代码无条件安装的回执，不意味着ZeRO3需要该补丁；源码、旧失败和原始float64范数格式保留，审计按实解析有限值。仍只是短质量，无完整跨臂tensor SHA或长期收敛证明。证据在phase2/snapshots/20261109T075340.732157Z/independent-pro4b8k-z3-p2af-audit.json。正式计时／恢复／在线必须分别核验，不借ZeRO2或旧ZeRO3门槛。当前88条指标／75份来源审计。


Pro新4B／8K ZeRO3 MB2／GA2／GB32 FLA＋split-conv＋父GDN外部参数注册的正式双重复已由主代理核验：28,577.724957与28,535.556327，均值**28,556.640642 target/s**。全部8rank各5warm＋20timed，20真实globalstep增量、40有限loss、25批输入SHA、正有限末端FP32采样、24份外部conv权重、同p2af实际配置、allocator／模型源码／预注册及1秒遥测通过。预热forward／autograd backward输出hook已移除，窗口不含哈希、采样、loss标量化或计数器，包含真实H2D／GA前后向／通信／裁剪／AdamW／同步。它验证了整体20次更新与末端样本，不宣称每个计时步都额外采样全部FP32参数。证据在phase2/snapshots/20261109T081326.852596Z/independent-pro4b8k-z3-formal-audit.json，短质量／恢复／在线分别判定，不据旧标准内核运行状态不明给出纯算子因果加速比。当前89条记录／76份来源审计。

新恢复p2ai在训练前因诊断日志先以append创建、随后以exclusive创建同一路径而失败，0个真实更新，原exit1及执行者对自有任务的终止保留，不作数值恢复失败结论。root于08:20准备唯一p2aj，只把相同registration日志写入移到exclusive block内，另换attempt／输出／checkpoint名；AST与完整逆变换字节断言通过，尚需执行者核对空闲与source SHA后派发。原ZeRO3卷积兼容修复07:54:12截止不重开；独立日志问题限5分钟至08:23:45，整体90分钟保守计量上界为先前70＋当前20分钟窗口−其中健康C2计算450.658545秒＋本次5分钟，约87.489分钟。健康C2区间来自job032实际起止，所有其他兼容窗口时间均保守计入；若新问题再次失败则停止，不换seed／容差继续。该调整涉及记录器，不修改训练数学或科学判定门槛。


PPU 27B／8K ZeRO3标准MB1／GA2／GB32的025独立第二次计时，主代理逐16rank核验通过：第二次2,158.070792 target/s，与首轮2,185.198321的双次均值**2,171.634556 target/s**。所有实际DS配置与首次逐卡相同；5warm＋10timed，15批输入SHA／真实step／正有限FP32／checkpoint调用／连续rank最大墙时与逐卡遥测通过。025主窗口1214.566152秒，2621120全局非padding目标出现次数；2700秒全任务上限与1800秒计时上限为执行前声明，未把合法的慢预热裁掉。source I/O wrapper版本有保留，不声称所有wrapper字节相同；相同profile的20步／恢复来自独立证据。

该标准路径的卡间最低busy第10百分位为32%，新窗口物理显存峰值70,858MiB，因此不能把本页其他配置的100% busy推广到所有单元。它是标准软件路径的实测成绩，尚未证明该单元的硬件上限；下一步在一次已计划的ZeRO2分块CE容量预检后，优先验证同MB1／GA2／GB32、相同标准DS配置的27B／8K私有FLA，以检验线性注意力路径瓶颈；新候选必须重新完整质量／恢复／计时／供数，不借2K或4B结果。证据在phase2/snapshots/20261109T082912.718513Z/independent-ppu27b8k-repeat2-audit.json。当前89条指标／77份来源审计。


Pro新4B／8K ZeRO3 p2aj恢复完整证据已由主代理逐8rank核验通过：20次真实参考更新、同checkpoint全新torchrun恢复step19→20，loss差0、NLL最大差0.004988194、采样FP32 master差0，原0.01／0.01／1e-6门槛不变。输入SHA、实际DS／24外部conv注册／optimizer／expected终点／RNG文件SHA／新PID均核；p2ai所有旧日志均只有registration、0更新，原FileExistsError保留。p2ai→p2aj完整源码与wrapper的逆变换比较证明只有相同日志写入的移位及attempt／输出名变化；预注册与源码SHA、08:22:50派发早于08:23:45均核验。此通过不冒充全checkpoint逐bit相等，不覆盖旧2K标准ZeRO3恢复失败。证据在phase2/snapshots/20261109T083710.104394Z/independent-pro4b8k-z3-restore-audit.json。

同profile的p2ak在线供数也完整核验通过：**28,184.823623 target/s**，相对相同实际DS／allocator／operator profile双缓存均值28,556.640642的feed efficiency **98.69797%**。全部8rank的5warm＋10timed／至少90秒、生产者gzip／JSON／NFC／去重／tokenizer、queue2、输入SHA、正FP32样本、24外部参数注册、窗口及1秒遥测通过。在线没有直接另加GPU kernel profiler；同冻结源码／HF模块／配置与已独立验证算子相符，不能把额外采样／日志开销归因于纯CPU。证据在phase2/snapshots/20261109T084837.800058Z/independent-pro4b8k-z3-online-audit.json。该ZeRO3优化profile四项短门槛现补齐，长期质量仍未测。

PPU新27B／8K容量预检026／027也已主代理核验，未增加正式吞吐成绩。026固定256 checkpointed CE保留完整BF16 logits，仅限制FP32 CE临时量；全部16卡的4个FP32／BF16小形状原HF-loss前后向对照通过（loss差≤1.192093e-7、梯度relative L2=0），完整27B各完成1次真实正FP32更新，随后第二次更新OOM，原exit1及内存错误日志保留。不搜索chunk／seed，不能由小形状正确推断整模型多步可行或完整20步质量。027同MB1／GA2／GB32、标准25M DS的私有FLA各16卡完成3次真实更新及实际GDN forward／backward调用，输入／FP32／checkpoint路径通过，只是可行性；其后新028全质量对照独立评估。证据在phase2/snapshots/20261109T085416.434746Z/independent-ppu27b8k-preflights-audit.json。当前90条指标／80份来源审计。


Pro27B／8K每卡2在途p2al六点已完整核验，329请求全部成功但160次TPOT>50ms、0次TTFT>5s；169次同时满足两项SLO，全部六点都低于95%门槛。相同固定到达计划下，它减少了首token排队，却恶化了逐token延迟，不以更高并发冒充更高有效吞吐。

| 标称整机req/s | seed42：SLO通过／计划、goodput | seed50：SLO通过／计划、goodput | 两组均≥95% |
|---|---|---|---|
| 0.2333206303 | 31／62，43.32输出token/s | 19／33，25.42输出token/s | 否 |
| 0.2799847565 | 35／70，47.72输出token/s | 19／37，26.94输出token/s | 否 |
| 0.3266488827 | 41／82，54.66输出token/s | 24／45，32.08输出token/s | 否 |

主代理重建全部seeded到达、排队／stream／输出SHA／SLO／排空及逐卡遥测；逐卡请求区间事件扫描证明最多2在途，每点warm16请求且每卡2条HTTP请求实际重叠、各完整256输出。这里没有把HTTP在途数直接当作GPU kernel实际batch形状，也没有把warm纳入正式SLO分母；主墙时至少覆盖预定180秒。每组共享一次服务启动，两个路由profile为顺序探索性比较，不是未触碰的确认集。原max1六点与低负载单点全部保留，不继续搜索并发4／8或挑seed。证据在phase2/snapshots/20261109T091530.468804Z/independent-router-p2al-audit.json，173成员原始包SHA为4b110a0f7f539c7937661a34b8ec8edac972f3ebb14575116b0213c9c72f49db。新增六行含逐点与两组到达率准入状态，当前96条指标／81份来源审计。

09:13实查推理解释器包元数据、09:29无CUDA上下文CPU import交叉检查：Pro推理Python3.11.16、SGLang0.5.22、Torch runtime2.14.1+cu130／CUDA13.0、Transformers5.19.0、Triton3.8.0、FlashInfer0.7.1、Tokenizers0.23.2。它与Pro训练Torch2.8.0+cu128／HF5.6.0及PPU SDK栈不同。安装FlashInfer不证明所有注意力层实际使用它，具体launch manifest／backend日志仍优先；此次元数据不冒充全部此前启动时刻的进程内采样。回执在phase2/control/inference-environment-versions-20261109T0913.json，复测入口已同步。

后续Pro仅增加一个尚缺的优化形状：4B／2K ZeRO3 MB8／GA2／GB128，复用已通过的外部参数注册／split-conv源码与正确日志顺序，不增加kernel／软件库；先3真实更新可行性，再独立完整C2质量／双计时／新进程恢复／供数，不能借8K、ZeRO2或旧2K标准恢复状态。属于新operator-profile形状，不重试旧标准2K恢复失败；总有用资格验证预算约60分钟，新失败不作兼容／metadata重试，原修复上界87.489／90分钟不重置。PPU028 A20／B20继续，不提前给新27B8K优化正式成绩，仍保留13:29归档预留和13:59截止。


Pro新4B／2K ZeRO3 MB8／GA2／GB128的p2am三次真实更新已逐8卡独立核验通过；之后p2an同配置A20／B20 C2短质量也已核验通过，未借用8K或旧标准2K恢复状态。首更新loss最大差0，共同plain Torchconv／GDN验证NLL差为0、+0.000762939、+0.002437353、−0.005978346、−0.014472961；原正劣化≤0.02与最后三点规则通过。每rank的20次实际更新、输入SHA、有限梯度、正FP32采样、双臂24外部conv权重、相同配置／seed／evaluator均核；相同现场fused norm保留，不声称跨臂全state tensor逐位相同或长期收敛。证据在phase2/snapshots/20261109T094212.649955Z/independent-pro4b2k-z3-p2am-audit.json及phase2/snapshots/20261109T095005.623559Z/independent-pro4b2k-z3-p2an-audit.json。正式双重复、恢复和供数仍独立待核。当前96条指标／83份来源审计。

10:08 UTC主代理独立核验Pro新增2K ZeRO3正式计时失败：p2ao与p2ap均完成模型／optimizer构建，但在DeepSpeed初始化及任何更新前被沿用8K的形状断言拦住；两次逐8rank原始异常、实际2K／MB8／GA2／GB128配置、事前注册源码SHA与非零退出已核。按不再修复的预设停止条件结束该配置，完整20步短质量PASS保留；正式吞吐未测得，恢复／在线HOLD，不记零分或数值质量失败。证据在phase2/snapshots/20261109T100721.705340Z/independent-pro4b2k-z3-formal-failure-audit.json；原始包SHA1a24502ab3e25a543fd299b87dedd9cc5e798f96b3fc1f248e32878a9b62f39e。计量记录仍96条，来源审计84份。

10:17 UTC主代理完成PPU 028新27B／8K ZeRO3私有FLA同配置完整短质量审计，MB1／GA2／GB32、标准25M buckets、无offload。逐16卡A20／B20的输入SHA、真实正有限FP32更新、重计算与实际GDN前后向均核；10份快照保存SHA等于共同plain读出SHA，初始完整tensor相等断言与统一后端均核。首更新两micro最大loss差0.000875831；NLL的B−A为0、−0.001847878、−0.010831207、−0.029238850、−0.051472515，原0.02与最后三点规则通过。质量运行含完整state保存与checkpoint，不用其速度当正式吞吐，也不外推长期质量。证据在phase2/snapshots/20261109T101601.034224Z/independent-ppu27b8k-z3-quality-audit.json；154文件原包SHAa2aafdb4d012c62cda78c0df019ab1bbc740796c887298d3124af9d0cabbd8f9。随后授权该精确profile双次干净正式计时、原028B step19全新进程恢复及匹配在线供数，各自仍待核。

Pro侧任务已结束：10:13 UTC主代理独立检查198条登记进程、待执行队列和评测目录相关进程，原生controller／monitor已退出且无相关进程或GPU compute残留；两个Pro CLI角色随后以COMPLETE退出，10:17复查实际PID均不存在。证据为phase2/control/pro-native-root-closure.json及pro-cli-root-closure.json。中央PPU执行／监督角色仍保留；这不是全轮完成回执。当前96条指标、85份来源审计。

10:43 UTC PPU新27B／8K ZeRO3私有FLA双次正式窗口逐16卡核验通过：5次预热＋10次计时，MB1／GA2／GB32，目标出现次数均为2,621,120，分别7,346.735402及7,351.457635 target/s，均值**7,349.096519 target/s**。两次均为重新加载原模型及新optimizer；完整DS与此前标准25M配置相等，优化组相对标准双次均值的观察比为3.384倍，不视为单一内核的纯因果归因。窗口包含已说明的逐更新输入哈希／FP32采样／日志开销，排除了完整质量快照保存；真实GDN前后向计数仅在排除的首更新启用。逐卡原始输入、15次正有限FP32更新、连续最慢rank窗口、重计算和1秒遥测均核。

该窗口各卡busy第10百分位均100%，显存峰值范围70,275–70,779MiB／卡（约71.8–72.3%）；显存仍有空间，**不能据此认定MB1为容量极限或全部计算单元已到理论峰值**。同profile完整短质量已通过，030原始028B step19的全新进程恢复运行中，供数独立待核。证据在phase2/snapshots/20261109T104228.014994Z/independent-ppu27b8k-z3-formal-audit.json；80文件原包SHAb0de107f20980cd8d86a093344cad5b86a32eaf614184fdd3958e71feedaba30。当前97条指标、86份来源审计。

10:47 UTC 030的原始028B step19→20全新进程恢复已逐16卡独立核验通过：loss误差0，NLL最大0.000704139471，采样FP32 master最大1.1920928955e-7；输入、正有限实际更新、逻辑参数量、相同完整DS、原生RNG文件与语义SHA、client state及不同PID均核。expected与RNG小文件逐字节等于**恢复前已经采集**的028完整质量包，原生NumPy1.26.0重算也与最初保存记录相等；没有重训20步参考。原始before-master未记录，不声称before逐位对齐、全checkpoint逐位相同或梯度向量等价。证据在phase2/snapshots/20261109T104615.769620Z/independent-ppu27b8k-z3-restore-audit.json；74文件包SHAea5fef73e13428b5de3b5e0f41f6c92b0ac832c642a7005a99d2b29eac80be9c。优化profile的在线供数接续；在时间允许下，之后只补已测标准27B8K同配置在线供数。当前97条指标、87份来源审计。

11:03 UTC 031同profile在线供数已逐16卡独立核验通过：5次预热＋10次计时，2,621,120个整机目标出现次数，最慢连续墙时357.560540秒，**7,330.562823 target/s**；同完整DS／allocator／算子配置的缓存双次均值7,349.096519，feed efficiency **99.74781%**。每rank完整gzip／JSON／NFC／去重／tokenizer生产记录、21块数据顺序及输入SHA、真实正有限FP32更新、实际GDN前后向、容量2队列、计时与逐卡遥测均核；重复全语料编码不计GPU目标，仍是约0.7MiB英文暖数据。该比值含已说明的诊断开销，是观察比而非纯CPU因果开销。原包42文件SHA062c2546ace63bdee8a6ddf18d720ed05a08a853d63b5091c2c7c10936e842a5；证据在phase2/snapshots/20261109T110213.667236Z/independent-ppu27b8k-z3-online-audit.json。该优化profile四项短门槛补齐；接下来只补原标准27B8K同配置供数，之后关闭剩余自有进程并归档。当前98条指标、88份来源审计。

11:12 UTC追加**事前登记的v1.9几何探索分支，仅CPU审查，尚未授权GPU启动**：鉴于新27B8K私有FLA窗口显存约72%，在原截止内审查一个MB2／GA1／GB32候选。当前标准供数032继续，旧MB1四项通过结论保留；不改旧失败结果、seed、精度或数值容差。新候选以原028A20标准MB1／GA2／GB32为完整比较基线，必须核对每次更新32个样本的全局出现次数多重集相同，并重新完成新B20、同一plain evaluator十次快照读出、初始完整tensor相等、双计时、自己step19检查点恢复及在线供数。因rank分组改变，首更新loss采用固定32样本**全局均值**差≤0.02，明确属于新比较协议，不能冒充028同几何配对；五点NLL≤0.02与最后三点规则、恢复0.01／0.01／1e-6保持。CPU审查已从原A逐卡日志证明20次更新的全局输入多重集相同，尚待目标源码、容量与时间审查。

该分支仅允许一次600秒、三真实更新MB2容量预检，任何新失败停止，无修复／参数扫描；只有032正常结束且完整固定6400秒预算能在13:29:16前容纳，才由主代理明确授权启动，最晚11:42:36 UTC。只新增B五份权重及自己的checkpoint，预留800GB并保留旧A全部证据；不重跑A20、不借旧B质量门槛、不重启Pro／H100。若审查或时间不满足则不运行。事前计划与CPU证明在phase2/control/geometry-mb2-prospective-plan.json和geometry-mb2-root-CPU-review.json，GPU尚未授权；原13:59:16最终截止不变。

11:48 UTC标准27B／8K ZeRO3的032在线供数也已逐16卡独立核验通过：5次预热＋10次计时，2,621,120个整机目标出现次数，**2,157.917083 target/s**，与相同完整DS／allocator／标准offline路径缓存双次均值2,171.634556配对，供数效率**99.36833%**。CPU生产／输入SHA／正有限FP32更新／队列／连续最慢rank墙时／逐卡遥测均核；标准dispatch依据冻结offline模块、CPU绑定及实际SDPA／GDN类与更新记录，不声称有独立GPU内核计数。证据在phase2/snapshots/20261109T114420.237924Z/independent-ppu27b8k-standard-online-audit.json；42文件包SHA889e96c5d17f4c05a4730dfc7efbb0d92c7b0c36c978760c39248f6f4d4d99cf。标准reference的完整20步／恢复已另核，不把优化比较的quality flag借给标准行。

**v1.9 MB2分支最终未运行。**源代码与CPU比较审查完成，但启动前校验未能在预登记11:42:36 UTC最晚启动前完成；固定6400秒完整验证预算此后已无法容纳到13:29归档预留点。主代理按规则停止，未延长窗口或缩短完整质量验证。节点attempts／队列及033注册检查均无新GPU执行，不能记成OOM、质量失败或零吞吐；该遗留项属于调度／时间预算不足，**更大MB容量及吞吐仍未测得**，旧MB1的7,349.10是本轮已测合格值。证据在phase2/snapshots/20261109T114744.243288Z/independent-ppu-mb2-notrun-audit.json。当前GPU测量已结束，99条指标、90份来源审计；正在关闭剩余PPU自有进程并做最终模型权重、原始包和交付核验，尚不宣称全轮收尾完成。

最终执行收尾：第二轮授权窗口为2026-11-09 01:59:16–13:59:16 UTC，最后GPU任务于2026-11-09 11:35:40 UTC结束；主代理于2026-11-09T11:55:13.765593+00:00确认本轮自有原生进程与四个CLI角色均已退出，后续复查首轮及第二轮整个实验目录也未发现相关常驻进程。源码、旧失败、checkpoint和质量快照均保留，未终止未知或其他用户进程。四个CLI控制角色实际由Pro5000控制端托管，PPU原生执行／守护位于dsw，通过SSH控制；不是四个CLI均本地分置于两个GPU节点。

关闭后于2026-11-09T11:56:12.523512+00:00完成两节点基础权重全量SHA复核：4B每节点2分片、9,319,828,096字节；27B每节点11分片、55,563,022,432字节，实际文件与原官方来源清单及跨存储域副本均相同；所列config／tokenizer／index小文件也重新核对。最终核验JSON／CSV含99条计量记录、91份来源审计及16单元训练覆盖矩阵；102个留存原始包已重新计算SHA，82处整包引用全部匹配。未测、更大微批和失败项均未赋伪造零分；长期收敛、广泛语料、H100和跨节点训练未测，PPU静态HF与Pro HTTP推理不作直接硬件排名。

交付入口：[最终核验JSON](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/control/verified-results.json)、[CSV](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/control/verified-results.csv)、[结果图](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/overview.png)、[复测技术栈与边界](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/REPRODUCE.md)、[轻量复核包](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/final-review-bundle.tgz)、[完整性清单](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/final-evidence-manifest.json)、[包SHA收据](/nas/nas8/users/wzc/experiments/node-efficiency-20261108/phase2/results/final-archive-receipt.json)。复核包含审计JSON、审计／汇总脚本、固定token输入、图表、关闭回执和本页冻结副本；大型原始包及模型／optimizer张量按留存路径另取，重执行需原始包与对应环境及路径重定位，不是可直接安装的完整环境。
