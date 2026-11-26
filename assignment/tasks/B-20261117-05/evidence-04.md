# 结构输入与结构输出接口盘点

观察时点：2026-11-17 06:20 UTC；只读现有 metadata、源码与保存回执。**已完成的结构消费证明了输入接口；本轮没有观察到这些回执覆盖结构生成监督。项目已有 MolStructTok 和 GCP 解码代码，缺口是逐任务、逐表示与当前模型输出的绑定，不能概括为“没有解码器”。** [逐方向接口表](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/09-structure-output-contracts/interface-matrix.csv)保留原生资产、表示、head/decoder/loss、消费证据和最小后继动作；它是接口导航，不是新增覆盖分母。

数量沿用[领域票](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/report.md)及其保存回执；不重计全库、不改其资产或覆盖表。`unknown`只表示下列观察范围内未绑定，不表示全局无代码、无数据或数量为零。来源、构造、编码与消费四轴仍指明确的原生任务，不能把精确 benchmark 兼容或当前输出接口塞进构造轴。

| 已有链路 | 保存的数量与任务 | 源码实际说明的边界 |
|---|---|---|
| SaProt1280/GCP4096 → 当前9B → EC标签 | 原 DeepFRI 当前配对prepared train 15,443 / valid 1,716（原valid 1,729中13未进入）；已完成配对训练与prepared-valid标签生成 | 结构槽插在答案之前且 `labels=-100`；SaProt投影或GCP输入embedding进入LM，输出为EC文本；损失是移位token交叉熵。[输入/模型/损失](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/protein-9b-r4/data.py)、[模型](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/protein-9b-r4/model.py)、[训练](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/protein-9b-r4/train.py)、[训练回执](/nas/nas8/users/wzc/docs/maps/T41-protein-encoder-comparison/tickets/04-paired-9b-pilot/ticket.md)、[valid EC生成回执](/nas/nas8/users/wzc/docs/maps/T41-protein-encoder-comparison/tickets/05-valid-generation/ticket.md) |
| ADT512/MolStructTok → 当前9B → QM9 μ | train 45,970、valid 16,325；已完成三seed配对训练 | `prepare.py`把原生μ格式化为六位小数，结构block只作输入且全mask；旧结构符号可分成多个当前token，不是原BioMatrix词表复刻。[配方](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/molecule-9b-paired-a2/prepare.py)、[mask](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/molecule-9b-paired-a2/data.py)、[消费回执](/nas/nas8/users/wzc/docs/maps/T42-dna-molecule-9b-execution/tickets/08-matched-repeats/ticket.md) |
| ADT预投影缓存 → 持续训练 | 1,723完成源分片；最终3,019步，44,741,488 input / 25,331,480 supervised tokens | 坐标/元素→FP32 `[atoms,512]`→在线投影；监督来源为MMFF94能量，不是坐标输出。[缓存合同](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/adt-compose-a1/README.md)、[最终回执](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/final-closure-probe.txt) |
| ligand+pocket geometry → typed pK | 1,356来源级SFT候选；另有18,013旧interaction_3d固定行引用 | 原生几何已在输入，答案为Kd/Ki对应pK；均不能作pose监督。旧18,013的细分任务分布未知。[构造代码](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/pdbbind/build.py)、[固定行交接](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/05-remaining-3d-intake/delivery.md) |

当前配对模型的base先冻结，LoRA仅绑q/v投影；独立结构embedding只替换输入行，未增加结构输出head。上述代码仍返回base LM logits，因此“有LM logits/有结构词表”并不证明结构符号进入过监督或已产生可解析结构。这里不要求另造专用head：若选择离散结构符号或坐标JSON，通用LM输出层可作为候选；须明确其目标token、label mask、参数训练策略及生成解析合同。参见[蛋白构建器](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/protein-9b-r4/build_model.py)与[分子构建器](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/molecule-9b-paired-a2/build_model.py)。

## 蛋白正向与逆向

**正向折叠已有30,646条序列→已观测CA坐标/缺失位置的原生监督候选。** [r2回执](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/structure-r2/published-receipt.json)及[配方](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/structure-r2/build.py)明确 `atoms=CA_only`、`units=angstrom`、原生train、位置及missing positions；这不是全骨架或全原子输出。原内容token计数不是当前264472 chat IDs，当前L4/生成消费仍unknown。保留CA JSON目标时最小后继是绑定现有LM的输出token/label mask与坐标解析；若选择GCP骨架目标，则还需同ID的N/CA/C/O来源与GCP codebook/序列位置，不能把CA-only候选直接宣称已编码成GCP目标。

**逆折叠的同30,646条候选已构造 observed CA＋positions→observed_residue_sequence＋positions。** 它只输出观测到的残基，不补完整canonical AA或缺失残基。最小后继是把同ID的结构输入/残基行映射与当前AA输出token、mask、长度对应接通；逆折叠本身不要求结构输出decoder。AAR/scTM的精确benchmark序列范围与外部重新折叠协议另列unknown，不能把候选30,646当449/447的评测分母。[稳定任务边界](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/coverage.csv)、[分母说明](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/01-benchmark-scope/report.md)。

独立结构生成、独立序列生成、结构优先联合生成、序列优先联合生成、序列前缀诊断、结构前缀诊断分别保留。[目录](/nas/nas8/users/wzc/docs/benchmark/tasks.csv)和[方向定义](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/01-benchmark-scope/report.md)没有为联合初始条件、前缀长度/实际生成部分补造协议。1,272,911条旧protein_3d是配置总量，六方向各自训练量unknown；正逆折叠候选不自动构成无条件或指定顺序联合实例。独立序列方向只需 `none→AA`，不依赖结构decoder。

## 已有解码器可复用到哪里

| 代码实际存在 | 可见输入→输出 | 尚未由本轮证实的绑定 |
|---|---|---|
| [MolStructTok.pipeline.decode](/nas/nas8/users/wzc/code/BioMatrix/molstructok/pipeline.py:217)；同目录有checkpoint文件 | `[SELFIES化学符号 VQ码]`，非原子符号用−1；默认512 codebook→几何描述符→RDKit Mol与3D坐标；默认启用MMFF优化 | 390,928旧分子3D行的符号/权重与此实现是否同版；当前9B生成的外层标记剥离、化学符号/原子顺序/目标code mask与decoder入口；MMFF开关作为输出处理必须固定。只读文件存在与源码，未加载checkpoint或运行decode |
| [GCP decode](/nas/nas8/users/wzc/code/BioMatrix/gcp_vqvae/decode.py:88)与[encode](/nas/nas8/users/wzc/code/BioMatrix/gcp_vqvae/encode.py:134) | `pid,indices,protein_sequence` CSV→decoder输出reshape `[L,3,3]`→N/CA/C骨架PDB；writer固定chain A、残基UNK；encoder以N/CA/C/O字段按链处理 | 当前输出token→4096索引、codebook/配置/权重、残基序列与mask、坐标单位及文件身份的端到端绑定；不是全原子、多链组装体或配体pose接口 |

另观察到[旧GCP codec检查脚本](/nas/nas8/users/wzc/code/AI4AI/evaluation/baselines/official/verify_gcp_codec.py)，但其硬编码`results/gcp-codec-smoke/summary.json`本次本机路径不可读，故不报告其执行成功或RMSD。代码存在与运行成功分开。当前蛋白desk的[结构输入合同](/nas/nas8/users/wzc/docs/maps/T31-pdb-verifiable-spatial-tasks/tickets/07-delivery-format/ticket.md)把GCP生产候选路线标为cancelled/superseded；这里只登记可见历史解码代码和后继EC比较消费，不把它变成恢复GCP生产的授权。

## 分子3D生成与复合体

**分子3D生成已有390,928条固定行监督引用，不缺一切生成来源。** manifest的final assistant来自原output，但task_detail仍unclassified、training_ready=false。无条件与μ/α/Cv/HOMO/LUMO/gap六个条件方向不能各领取390,928训练量，也不能把QM9 μ回归的45,970条反向算作条件生成。最小后继是复用现有生产metadata/构造器的方向侧表，绑定每方向条件字段/单位与旧struct_sfi输出、当前token labels及现成MolStructTok decoder；本轮不扫描正文来补分项、不实现生产。[保存manifest](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/05-remaining-3d-intake/manifest.json)、[交接](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/05-remaining-3d-intake/delivery.md)。

**复合体结构需要双方身份与共同坐标系的输出，不能以亲和/相互作用标量代替。** 已有wwPDB、PLINDER、PDBbind来源和结构C视图，但02保存的source记录/atom/table行总量没有提供逐类别可训练pose总量。1,356个ligand+pocket→pK候选虽然保留同框几何，现有配方把几何放在输入、pK放在答案；改成pose目标必须另写任务合同。把GCP单链骨架和MolStructTok单分子构象独立decode后拼接，也没有给出链间或配体相对旋转/平移。

接口表逐列保留FoldBench九类别。现有目标表登记量为抗体—抗原172、蛋白—蛋白279、蛋白—配体558、蛋白—肽51、蛋白单体334；暂缓的蛋白—DNA330、蛋白—RNA70、DNA单体14、RNA单体15，都是评测目标记录，不是训练量。最小后继是从已登记来源构造具名的assembly composition→target coordinates任务，保留链/残基/原子与配体身份、共框坐标、对称/多链实例及缺失mask，再绑定可输出该格式的decoder或坐标表示。完整全原子头、组装体loss、当前消费在此次观察范围内unknown；不指定必须采用新的架构或哪一种loss。

FoldBench现成[scorer入口](/nas/nas8/users/wzc/benchmarks/FoldBench/evaluate.py:36)读取`prediction_reference.csv`，按pdb_id连接目标；[OST接口](/nas/nas8/users/wzc/benchmarks/FoldBench/evaluation/eval_by_ost.py:138)读取prediction_path、参考CIF和链/配体键。因此交付至少还缺模型生成文件→prediction_path/目标链身份的适配回执。2026-10-29“完整参考未落盘/2B无入口”只作为[旧记录](../../../benchmark/foldbench.md)，本轮未复查全量参考库存，不把它升级为11月17日当前不存在。

## 最小后继与本轮增量

1. 优先接现成逆折叠候选的结构输入与AA监督；保留observed-residue范围。正向先明确CA JSON还是骨架/全原子目标，再绑定现成decoder/解析器，不先做新数据重编码。
2. 为旧分子3D固定行接输出表示合同和现成MolStructTok；为各条件方向取现有metadata细分数量。通用ADT输入缓存不能补这条输出链。
3. 为复合体单列assembly/pose任务与当前输出格式；亲和标量、FLAb/AIntibody assay locator及目标清单都不填pose训练分母。

建议领域表后继只补“decoder代码已定位但同版输出/监督/消费未绑定”的证据与具体边界；不因此提升编码或消费状态。02/04稳定表本轮未修改。只写本票报告、接口表及ticket；未运行模型、测试、数据生产、hash/去重/split或独立对账，没有读取坐标库或训练正文。观察覆盖当前scinetics输入模块、两套配对训练快照、BioMatrix两个codec实现、现有构造代码及所引回执；不覆盖全项目每个模型/分支。
