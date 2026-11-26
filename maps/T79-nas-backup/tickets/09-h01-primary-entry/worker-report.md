# 主入口有界只读调查

新NAS已在h01–h08全部挂载。初查普通训练账号被/root权限阻塞；父driver随后部署h01只读入口，本worker已用wzc无sudo读取manifest、sidecar首行及raw CIF前128 bytes通过。验收范围是raw候选资产，非L4训练发布。证据[新入口reader](../../../../scratch/infra/t79-primary-entry/h01-reader-acceptance.json)。8台SSH默认身份实测均为wzc（UID2100，lab GID2000），正确挂载均为`10.212.106.5:/nfs/2026-11-20-10T`，挂载点`/root/nfsdata`；`/root`均0700，使wzc读取新NAS manifest失败。仅验证主机账号，未验收容器挂载或其他账号。原训练launch脚本使用相同SSH别名和wzc HOME；历史readiness登记PID本次已不在ps列表，不能据该旧PID推断当前训练进程。

## 覆盖

[coverage-map.json](../../../../scratch/infra/t79-primary-entry/coverage-map.json)以50项逐项队列、26份raw结构分片、1份历史H L4复制回执建立77项精确源→目的映射，并对77个精确目的目录在h01作root只读存在性检查。没有重传。另收集DATA r5机器登记和L1–L4 CSV的808个路径引用；这些是含重复及父目录的引用，**不是808个独立资产**。只有1个引用可直接被既有精确复制根覆盖；其他引用缺少冻结团队发布映射，不等于其数据物理不存在。私人rolling可能有副本，但未作为冻结训练发布证据。85个全用户入口包含非训练文件，不能作为训练全集分母。P域完整清单不在当前登记内，仍需DATA绑定；当前H正式/候选L4与sidecar需要独立映射。nas5/6按hold未访问。

## 实际reader与依赖

wzc在h01主机Python实读已登记旧H structure-to-aa batch manifest、offsets前16 bytes、row0 input_ids/labels各3028 bytes、index首行：757 tokens。证据[reader-sample.json](../../../../scratch/infra/t79-primary-entry/reader-sample.json)。这是旧H小样本读取，不能算新NAS消费验收；manifest training_ready=false且tokenizer vocab260376，不可自行宣布当前原版tokenizer训练默认。该行h_raw_coordinate_ref与target_blind_sa_ref绝对指向旧H另外两份资产；coordinate_ref和source_refs还保留N域其他用户原始路径。本次只读引用字符串，未访问其他用户目录。

新NAS shard01 manifest与sidecar首行由root读取：raw_dir和sidecar字段为相对路径，但h_native_path、h_cif_path仍指向旧H；full_l4_first100/followon仍指向N nas3。manifest明确CANDIDATE、training_ready=false、source_r5_not_encoded=true。详见[shard01-manifest-sidecar.json](../../../../scratch/infra/t79-primary-entry/shard01-manifest-sidecar.json)。首raw文件相对路径为`raw/AF-Q02887-F1-model_v4.cif`，适合作为父driver发布后的wzc读取头部验收目标。原manifest/sidecar不应原地重写，应在版本化发布层绑定路径映射。

## 可用的最小后续入口

新NAS `teams/scinetics/datasets/n-pool`为0755 root:root，shard01根0775 wzc:wzc；父driver可将此明确团队子树只读bind到`/mnt/scinetics-primary/data`，外层按wzc限定访问，保留`/root`及共享父权限，不暴露private rolling或其他用户。父driver已部署h01，本worker已验收h01入口（未修改原sidecar）；父driver随后部署其余7台，同一wzc主机reader在h01–h08全部通过（8/8），证据[h01–h08验收](../../../../scratch/infra/t79-primary-entry/h01-h08-reader-acceptance.json)。容器尚未实读。历史p2的l4父0750、release根0700 root:root，单bind仍不可读，不必为了首入口扩大其权限。旧`/mnt/scinetics-nfs-trial`为Stale file handle，不建议复用。

权限、挂载、存在性原证据位于`scratch/infra/t79-primary-entry/`。本worker未改挂载、权限、训练配置或运行服务；未启动复制writer。父driver继续负责主入口发布、DATA/TRAIN消费交接和原服务监督。

## DATA/TRAIN最小交接合同

DATA：返回一个可训练、冻结、版本化的正式L4发布清单，覆盖实际模型tokenizer合同、L4 manifest/index和对应raw/SA/坐标依赖；区分已迁移77根与当前候选r5缺项，不能把raw分片记成L4。sidecar可生成发布层相对路径或明确prefix映射，保留旧冻结资产原文；先处理本报告首样本old h_cif_path→raw相对路径，其他N/H绝对依赖逐项绑定。返回当前N/H/P实际发布范围，不用85私人备份入口代替。

TRAIN：未来入口为h01–h08主机`/mnt/scinetics-primary/data`，只读、wzc UID2100可读；容器若使用应显式只读bind同路径并使用UID2100（外层0700限定wzc），随后按正式L4发布清单完成真实loader与sidecar消费回执。当前8/8只验raw候选读取，未验容器、L4整链或官方tokenizer兼容，不能更改活训练冻结路径，也不应设为新训练默认，直到DATA正式发布与TRAIN实读交接完成。
