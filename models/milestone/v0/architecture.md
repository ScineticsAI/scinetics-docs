# Qwen3.5-9B step11688 技术说明

核验日期：2026-10-16（UTC）。模型 revision：`gue-beacon-continuation-v2-step11688`。
本页描述当前已登记的 H100 9B 基线，不代表所有 Scinetics 模型都使用相同配置。
依据模型实际导出的 config、tokenizer、generation config、safetensors 文件头和训练回执。
[机器可读配置与证据哈希](evidence/step11688-20261016/profile.json)保存本次核对结果。

## 1. 模型定位与来源

Scinetics 在 Qwen3.5-9B 基础上扩展科学模态词表。
文本、分子、蛋白、DNA、RNA 及跨实体样本通过序列化 token 进入语言模型。
分子/蛋白 3D 使用离散结构表示，不直接把坐标矩阵当作普通文本输入。
结构编码器与重建工具属于外部组件；不把这些外部工具计入本 checkpoint 的参数。

历史链路：原始 Base → 科学词表 init → 五模态 CPT → SFT v5 → GUE/BEACON＋旧数据回放 → step11688。
[Init](../../init.md)、[CPT](README.md#cpt-训练状态)和 [step11688 路径证据](README.md#step11688-历史资料)分别登记。
初始化回执记录源 revision `68c46c4b3498877f3ef123c856ecfde50c39f404`。
新增 embedding/lm_head 行采用 seed 42、均值0、标准差0.02初始化，保留原始行。
本轮复用历史回执，没有重新初始化。

当前最终权重位置：
`/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-sft-step11688`。2026-10-16 证据快照记录的是迁移前的 NAS8 路径；迁移与内容校验见 [存储回执](storage-migration-20261022.json)。
该位置是模型资产，不是当前训练代码开发入口。
当前代码见 [wzc scinetics](../../../development/projects.md#scinetics)。

## 2. 架构与关键配置

| 项目 | 当前导出值 |
|---|---|
| 加载架构 | `Qwen3_5ForConditionalGeneration` |
| model_type / text model_type | `qwen3_5` / `qwen3_5_text` |
| 文本层数 | 32 |
| 注意力分布 | 24层 `linear_attention`，8层 `full_attention` |
| 排列 | 每组三层 linear，第四层 full；full 位于第4、8、…、32层 |
| hidden_size | 4096 |
| MLP intermediate_size / 激活 | 12288 / SiLU |
| full attention | 16 query heads、4 KV heads、head_dim 256；输出 gate 开启 |
| linear attention | 16 key heads、32 value heads；key/value head_dim 均128；卷积核宽4 |
| RMSNorm epsilon | 1e-6 |
| attention dropout / bias | 0 / false |
| embedding 与输出头共享 | false；`lm_head` 独立保存 |
| 保存权重 dtype | BF16 |
| 配置中的 SSM dtype | float32；不等同全部保存权重为FP32 |
| RoPE | theta 10,000,000；partial_rotary_factor 0.25；mrope_section [11,11,10] |
| max_position_embeddings | 262,144；配置上限，不是本项目验证长度 |
| 导出 transformers_version | 5.6.0；不是所有运行环境的完整版本锁 |

这不是32层全部使用标准全注意力的结构。
linear 与 full attention 的状态和计算方式不同。
实际内核与 attention backend 由运行环境和补丁选择，不能从该配置推断本轮一定使用某内核。

### 视觉与 MTP 的边界

导出配置保留视觉子模型：27层、hidden_size1152、16 heads、MLP4304，输出维度4096。
patch_size16，spatial_merge_size2，temporal_patch_size2。
权重文件中也存在 `model.visual.*`。
这不能证明本轮训练了图像任务，或验证过图片/视频能力。
科学分子/蛋白结构 token 不等于该视觉塔的图像 patch。

text_config 声明 `mtp_num_hidden_layers=1`。
当前最终权重的文件头未发现独立 `mtp.*` 张量；初始化回执则记录曾保留 MTP。
因此不据配置字段声称最终模型已启用或训练 MTP，也不推断删除原因。

## 3. 实际保存参数量

读取 safetensors 的 JSON 文件头，对各张量 shape 乘积求和。
没有读取权重正文、实例化模型或加载 GPU。

| 保存模块 | 参数元素数 | 约 B |
|---|---:|---:|
| `model.language_model.*`，含输入 embedding | 8,002,814,464 | 8.003 |
| `lm_head.*` | 1,083,248,640 | 1.083 |
| `model.visual.*` | 456,010,480 | 0.456 |
| 合计 | **9,542,073,584** | **9.542** |

共760个张量，保存 dtype 均为BF16。
语言部分加输出头共9,086,063,104个参数元素。
“9B”是系列名称，不是扩词表后精确保存量。
这些是文件中保存的张量元素，不是本轮可训练参数数量。
冻结模块、optimizer 参数组和实际梯度覆盖需要训练实现及回执另行核验。

## 4. Tokenizer 与词表

| 项目 | 当前文件事实 |
|---|---|
| 序列化算法 | BPE；ByteLevel 预处理/解码，NFC normalization |
| tokenizer_config 类 | `TokenizersBackend`，backend=`tokenizers` |
| tokenizer.json 基础 BPE 条目 | 248,044 |
| added_tokens 条目 | 16,421；其中 special=true 为68 |
| 总唯一 token ID | **264,465**，范围0–264,464 |
| 模型词表行数 | 264,465 |
| padding_side | right |
| BOS / UNK | 配置均为 null |
| model_max_length | 262,144；同样不代表已验证长上下文 |

added_tokens 不全是 special token。
16,421 也不等于新增权重行数：初始化由原248,320行扩到264,465行，新增16,145行。
科学 token 以实际 tokenizer.json 为准，不能只统计 tokenizer_config 的 added_tokens_decoder。
该配置文件没有内嵌完整 added_tokens_decoder，但 tokenizer.json 确有 added_tokens。

tokenizer_config 中的 pretokenize_regex 与 tokenizer.json 中序列化的正则文字并不完全一致。
本次未实例化运行时 tokenizer，不能仅凭配置声明断言二者产生相同切词。
部署应固定加载后端并做真实样例编码/解码核验，不用通用 Qwen tokenizer 替换。

### 模态表示

| 模态 | 表示 | 边界 |
|---|---|---|
| 文本 | BPE 普通文本 | CPT原文、SFT对话模板分别处理 |
| 分子1D | SMILES 或 SELFIES，专用边界包装 | 字符数不等于 token 数 |
| 分子3D | joint SELFIES/VQ结构符号 | 结构码由对应外部编码器和版本生成 |
| 蛋白1D | `<A X>` 残基符号；本词表26个该类条目 | 不是把FASTA当普通英文BPE |
| 蛋白3D | `<S 0>` 到 `<S 4095>`，4096类离散码 | 需对应结构编码器与有效残基映射 |
| DNA/RNA | 各自边界和专用碱基符号，含歧义碱基 | RNA训练表示T→U，原序列保留溯源 |
| 跨实体 | 组合上述实体块及可选文本 | 独立3D编码不保证保留复合物相对姿态 |

GUE/BEACON续训采用明文核苷酸输入与任务JSON答案。
模型支持专用核酸token，不意味着所有核酸任务都用专用表示。
具体格式见 [CPT模板](cpt-preprocessing.md#正文模板与样例)和 [SFT预处理](sft-preprocessing.md)。

### 常用 token ID

| token | ID |
|---|---:|
| `<|endoftext|>` | 248044 |
| `<|im_start|>` | 248045 |
| `<|im_end|>` | 248046 |
| `<|biomatrix_pad|>` | 264430 |
| `<|mol_smi_start|>` | 264418 |
| `<|mol_smi_end|>` | 264419 |
| `<|mol_sfi_start|>` | 264420 |
| `<|mol_sfi_end|>` | 264421 |
| `<|mol_sfi_h_start|>` | 264422 |
| `<|mol_sfi_h_end|>` | 264423 |
| `<|mol_3d_start|>` | 264424 |
| `<|mol_3d_end|>` | 264425 |
| `<|prot_aa_start|>` | 264426 |
| `<|prot_aa_end|>` | 264427 |
| `<|prot_3d_start|>` | 264428 |
| `<|prot_3d_end|>` | 264429 |
| `<|dna_seq_start|>` | 264431 |
| `<|dna_seq_end|>` | 264432 |
| `<|rna_seq_start|>` | 264448 |
| `<|rna_seq_end|>` | 264449 |
| `<|dna_A|>` | 264433 |
| `<|rna_U|>` | 264453 |
| `<A A>` | 260296 |
| `<S 0>` | 260322 |
| `<S 4095>` | 264417 |

## 4A. 各模态 tokenizer、表示签名与来源绑定

本节补充于2026-10-16。之前只列统一词表和部分token ID，未清楚区分模态编码器与语言tokenizer。

### 两层编码

```text
原始文本/分子/序列/坐标
  → 模态预处理、序列化或结构VQ编码器
  → 带模态边界的符号序列
  → 当前模型统一 tokenizer.json
  → token IDs → 模型 embedding
```

各模态不是各自拥有独立的语言模型词表。
它们先按各自表示转换，再映射到同一264,465行词表。
分子/蛋白3D另依赖有权重和码本的结构tokenizer。
DNA/RNA和蛋白1D则使用专用符号映射，不需要额外的神经VQ编码器。

### 模态签名对照

下列边界是样本中真实存在的类型标记，也是用户所说的模态“签名”。
起止标记的ID已从当前tokenizer.json读取。

| 模态 | tokenizer/转换方法 | 开始签名 → 结束签名（ID） | 块内表示与来源 |
|---|---|---|---|
| 文本 | 当前Qwen3.5兼容BPE/ByteLevel | 无单独text开始签名；CPT尾部 `<|endoftext|>`（248044） | 普通文本；SFT另有角色标记 |
| 分子1D SMILES | 严格isomeric SMILES序列化，再用统一tokenizer | `<|mol_smi_start|>`（264418）→ `<|mol_smi_end|>`（264419） | 化学字符串；不能认为每个原子固定对应一个语言token |
| 分子1D SELFIES | SELFIES图表示，再映射统一词表 | `<|mol_sfi_start|>`（264420）→ `<|mol_sfi_end|>`（264421） | SELFIES符号，如 `[C]`、`[Branch1]`；不是3D坐标 |
| 分子3D | MolStructTok VQ-VAE，参考实现512码本 | `<|mol_3d_start|>`（264424）→ `<|mol_3d_end|>`（264425） | joint SELFIES/VQ，如 `[C 42]`、`[=C 166]`；结构占位符可有 `-1`，不当成普通码本索引 |
| 蛋白1D | 氨基酸专用符号映射 | `<|prot_aa_start|>`（264426）→ `<|prot_aa_end|>`（264427） | `<A X>`；当前26个词表条目 |
| 蛋白3D | GCP-VQVAE Large，4096码本 | `<|prot_3d_start|>`（264428）→ `<|prot_3d_end|>`（264429） | `<S 0>`…`<S 4095>`；ID260322…264417 |
| DNA | 专用碱基符号映射 | `<|dna_seq_start|>`（264431）→ `<|dna_seq_end|>`（264432） | `<|dna_A|>` 等；独立于RNA命名空间 |
| RNA | T→U后专用碱基符号映射 | `<|rna_seq_start|>`（264448）→ `<|rna_seq_end|>`（264449） | `<|rna_U|>` 等；保留歧义碱基和来源 |
| 跨实体 | 组合以上编码器和序列化器 | 使用各组成实体的边界，无本次已确认的统一cross起止签名 | 实体顺序、关系和文本由任务模板定义 |

边界只是表示类型标记，不包含“MolStructTok哪个checkpoint”这类版本信息。
同一种边界下换了码本，符号外观可能相同，但语义可能不同。
此外，GUE/BEACON的明文核酸输入可不使用专用DNA/RNA边界；应按具体训练视图判定。
词表还包含mol_sfi_h边界，但仅有词表条目不证明它在当前训练中的实际曝光范围。

### 编码器来源与版本指纹

| 对象 | 已核对来源 | 本轮结论 |
|---|---|---|
| 统一语言tokenizer | 当前step11688导出目录的tokenizer.json/config/template | 绑定实际文件SHA-256，见证据JSON |
| 科学符号迁移映射 | init目录的biomatrix-token-map.json | 保存old_id/new_id/content/biological；不能只按旧ID解释新模型 |
| 分子3D参考实现 | [wzc BioMatrix/molstructok](/nas/nas8/users/wzc/code/biomatrix/molstructok/pipeline.py)及其vqvae.py | 本地README与实现说明512码本，输入3D分子，输出joint SELFIES/VQ |
| 分子3D参考权重 | `/nas/nas8/users/wzc/code/biomatrix/molstructok/checkpoints/molstructok_vqvae.bin` | 已计算当前文件哈希；尚未逐分片证明所有历史训练数据均使用这份文件 |
| 蛋白3D包装器 | [wzc BioMatrix/gcp_vqvae](/nas/nas8/users/wzc/code/biomatrix/gcp_vqvae/encode.py) | 依赖外部vq_encoder_decoder实现、模型配置及best_valid.pth |
| 蛋白3D历史校验 | [wzc保存的codec校验脚本](/nas/nas8/users/wzc/code/AI4AI/evaluation/baselines/official/verify_gcp_codec.py) | 脚本固定checkpoint预期SHA，但本轮未运行GPU校验，也未重新哈希该checkpoint |

GCP历史校验脚本中的预期checkpoint SHA-256：
`7d1d43950a29834e7f702409bf957e9ffb75eb3cb3952074ba4c545bb4130eaf`。
这是脚本中的预期值，不是本轮权重校验成功回执。

本轮实际读取的文件哈希集中保存于
[modality-tokenizers.json](evidence/step11688-20261016/modality-tokenizers.json)。
这些签名固定本地参考身份，不自动证明历史生产编码器与当前参考代码等价。

### 完整生产绑定还需要什么

每个编码数据版本应关联：编码器名、代码commit/补丁、权重SHA、配置/码本身份、预处理与原子/残基映射、输出格式、语言tokenizer SHA和符号ID映射。
SMILES/SELFIES还需要实际RDKit/SELFIES版本和规范化规则；本轮未从生产manifest逐一核验，不能以当前环境版本回填历史。
蛋白结构需保留有效残基与序列的对应；分子结构需保留严格分子身份与原子顺序。
数据分片只保存模态标记，不能替代上述生产manifest。

## 5. 对话模板、结束符与推理设置

SFT准备使用冻结的 `qwen3_5_nothink` 约定，只监督最终回答。
导出目录同时带 chat_template.jinja，其 generation prompt 会根据 enable_thinking 分支输出。
非思考分支仍可包含空 `<think>…</think>` 前缀；“nothink”不等于手动删除所有模板标记。
推理应显式固定模板、enable_thinking和输入表示，并与冻结评测协议核对。
本轮没有验证所有推理引擎与训练模板完全等价。

结束符需要分层理解：

- CPT正文：`<|endoftext|>`，248044。
- SFT对话：`<|im_end|>`，248046；tokenizer_config和顶层config使用该值。
- text_config.eos_token_id仍为248044。
- generation_config.eos_token_id为 `[248046,248044,248044]`，包含重复条目，不能当成三个不同EOS。
- PAD为264430，不与EOS混用。

config 的 use_cache=false，而 generation_config 为 true。
训练和生成配置用途不同，最终行为取实际调用参数。
当前 generation_config 没有指定 temperature、top_p 等任务参数，不在本页补造统一推荐值。

## 6. 当前训练阶段的配置摘要

本节描述step11688历史绑定，不构成再次运行授权。

| 项目 | 绑定值或范围 |
|---|---|
| CPT | 五模态，完成step21985；训练配置cutoff8192，见[CPT登记](README.md#cpt-训练状态) |
| 上一阶段SFT父版本 | v5 checkpoint-87951 |
| 当前续训 | step11688；24个数据并行rank |
| 单卡micro-batch / 累积 / 全局batch | 16 / 1 / 384；训练样本单位，不是token数 |
| 学习率 / scheduler | 5e-6 / cosine |
| warmup | ratio0.05，计划585步 |
| max_length | 4096 |
| 数据 | 4,488,078条；1,117,538,347输入＋答案tokens |
| 监督 | 424,013,743答案tokens；计划mean_example_loss=true |
| 新:旧 | 输入＋答案token约1:2；新增数据一遍 |
| 恢复边界 | v2从本次continuation的step500恢复；不等于直接恢复v5旧optimizer |

max_position_embeddings=262144 与上述实际训练长度分开。
不能据配置上限宣称已完成262k长上下文训练或评测。
最终acceptance记录ready=true、accepted=true、global_step11688，同时model_promoted=false。
训练完成不等于自动发布采用，也不证明所有下游任务改善。

## 7. 核验范围与后续维护

本轮读取配置、tokenizer、模板、训练计划、验收和权重文件头。
没有加载模型、读取tensor正文、重新哈希完整权重或运行生成测试。
参数计数是保存文件的精确元素数；可训练参数数目保留未知。
来源文件哈希、配置字段、token ID和统计见 [profile.json](evidence/step11688-20261016/profile.json)。

模型或tokenizer改变时，新建版本说明并绑定新证据。
不要用新配置覆盖旧实验的模型身份。
实际加载、科学模态往返、模板一致性和长上下文能力分别验证。
