# 原版27B消费合同（A路）

用户2504/2513/2516：A仅h03–h06，32H100，原版权重和原tokenizer，ZeRO2优先；原18:07:04.797836Z截止和累计480GPUh不重置。DATA是重编码唯一owner。详见[native-contract.json](native-contract.json)。目前CPU合同就绪，未GPU-ready。

模型及tokenizer真实H目录：`/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica`。原README声明Qwen/Qwen3.5-27B post-trained，非Base。模型embedding/head原有248320行。tokenizer.json有248044个BPE及26个特殊项，但原tokenizer_config另含原有7audio，共33项，不能单凭JSON的248070计数冻结；实际同H目录运行时已有B路回执`T17-14/cpu-ready.json`：len248077，最高原ID248076，原模型另外243个padding行；A本票模板/encoder fixture仍待CPU lease。官方assets保持原样，不手删audio、不add_tokens、不resize；原有ID低于248320仍属于模型原词表行。metadata EOS `<|im_end|>`=248046，pad `<|endoftext|>`=248044，待同一CPU回执复核。

DATA从原L3 instruction/input/output/history重编码，保持DNA/RNA/蛋白1D/分子文本及其余lane科学语义。使用现有`scinetics.common.native_codec(原目录)`，其Qwen3.5 no-think模板不扩词表、prompt及history不监督，仅当前assistant完整答案和原生结束符监督。旧264472-ID九lane二进制不能只换config消费：原科学新增IDs在原tokenizer中没有同一映射，部分超出原248320行。请交独立原生v1 input-u32/label-i32/offset-u64、snapshot、metadata_index和实际counts，沿BinarySFT读取；长度32768超限须报具体缺项，不截答案、不静默删模态。

3D保留独立sidecar和现框架encoder路线：ADT输出512维（1–27重原子，Å坐标/原子序数/mask/atom_rows），SaProt输出1280维（独立SaProt IDs、residue_mask/residue_rows，≤1022残基），均经可训练投影到LM hidden5120后按明确positions加入原embedding。`*_batch_rows`路由与sample_id/row_index对齐；位置必须attended、label=-100、在答案之前，且两头不重叠。Qwen词表/embedding行数不变；不新增占位token。现JointCollator支持不钉私有placeholder ID，positions/route ledger是权威；存储载体只能用已有原生ID，mask须区分活结构位置和batch padding。

现有CPU tiny fixtures覆盖off/on、投影梯度和冻结encoder边界，尚待本票重跑；其PASS也不等于真实ADT/SaProt权重/sidecar已就绪。旧joint生产入口先将27B FP32整模移入单GPU再FSDP，估计参数本身约103GiB，当前不是可直接启动的27B路线；需将现接口接到32rank ZeRO2/BF16并验证完整保存。3D缺项保留待办，不从数据里删掉，不冒称可训。

更正：旧N目录tokenizer_config由DATA实读为33added（另7audio），与H合同26special不同，禁止直接作为编码目录。DATA按2533将H准确tokenizer复制到独立N新目录，其回执路径才是编码正本；不修改旧N资产。先前2534指N旧目录的说法已撤回。

运行时词表更正：tokenizer.json的26项不能代替AutoTokenizer.get_vocab；DATA已发现H精确assets的tokenizer_config也含33项（包含原有7audio，最高248076）。原文件必须保持，不能手工删audio。同H目录B路实际AutoTokenizer回执len248077/max248076；只要沿原assets且ID小于原模型248320行，就仍未扩模型词表。此前248070/26special硬冻结论撤回。EOS/PAD待同一CPU回执复核。
