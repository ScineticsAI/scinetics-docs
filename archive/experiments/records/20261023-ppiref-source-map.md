# PPIRef 原始结构文件与链对候选解析

截至 2026-10-23 08:31 UTC，PPIRef 2,359,337 个登记路径的托管 CPU 解析、finalizer与独立输出审计均PASS。覆盖无缺失/额外/重复，状态为2,095,549 complete、26,644 needs_review、237,144 no_pair_marker、failed=0。独立审计逐路径比对全部237,144个 marker，字段错误0；并按版本现场抽查96个源marker，零字节及mtime全部吻合。该阶段关闭的是原源文件解析，不是实体或界面关系的科学验收。

## 问题与范围

本任务检验能否将原始记录结构化为 `source file → PPIRef version → filename chain-pair candidate → coordinate-observed chains/residues`，并将 `.noppi` 文件作为来源明确给出的负标记保留。原始目录为 `h100-nas:/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref`。目录内三个来源版本分别为 `ppi_6A`、`ppi_10A` 和 `pdb_redo_ppi_10A`。

PDB 文件名提取出的 entry/链对仅是 PPIRef 文件命名提供的候选线索；Gemmi 从 ATOM 坐标中读出的链 ID、观测残基和序列是文件内部证据。每个版本的记录独立保留；相同 PDB/链名不自动合并为全局蛋白身份。本任务也不判断一对链是否为真实生物学相互作用、实验结合证据或训练质量。坐标结构解析用 Gemmi 与来源内规则完成，不调用 LLM/VLM。

## 冻结来源与分桶

executor run `ppiref-inventory-v1` 在 node-16 完成；inventory SHA256 为 `25ebd25ff94ee4299499f56015e8f6a5927a6320a606b2ab31449bc6800e0ec4`。共 2,359,337 个实际可见文件，逻辑大小合计 115,252,683,636 B：

| 来源版本 | `.pdb` | `.noppi` | PDB 逻辑大小 |
|---|---:|---:|---:|
| `ppi_6A` | 745,501 | 84,821 | 26,902,588,453 B |
| `ppi_10A` | 823,042 | 85,750 | 52,703,856,239 B |
| `pdb_redo_ppi_10A` | 553,650 | 66,573 | 35,646,238,944 B |
| 总计 | 2,122,193 | 237,144 | 115,252,683,636 B |

Inventory 中的 `.noppi` 文件长度均登记为 0；解析阶段仍会逐个读源并计算 SHA256、复查大小和 mtime，故只有最终回执才会确认标记完整性。上表是展开目录的逻辑大小，不能与来源登记中的压缩归档体积直接比较。

## 样本、发现与性能

256 条样本在版本×扩展名六个桶中等量分配，共 126 条 PDB complete、2 条 PDB `needs_review`、128 条 `.noppi` 标记、0 条 failed。对 20 条样本从原始 PDB 使用独立 Gemmi 读取，实际链 ID、观测序列、残基计数和原子计数与 parser 输出均一致。样本收据写为 `sample-receipt.json`，coverage closed 仅表示该 256 条样本闭合。

两条文件名链对与坐标实际链的大小写不同，被保留为复核而未自动合并：`pdb_redo_ppi_10A/tn/4tnk-final-tot_U_V.pdb` 声明 `U/V`，坐标读取为 `u/v`；`ppi_6A/w4/7w4m_j_m.pdb` 声明 `j/m`，坐标读取为 `J/M`。其来源命名约定是否允许大小写规范化尚未确认，后续全量计数会显示所有类似异常，不能把大小写差异擅自当成链身份一致。

固定的 20,480 PDB-only 样本在三个版本间均匀分层，文件总大小 1,127,484,864 B，manifest SHA256 `151a05a6ef2cad3350118e3249344cee46d5fac8daebfc9580cb17656bd4c2b5`。executor 对照的有效吞吐为 1 / 4 / 8 worker 分别 849 / 1,542 / 1,188 files/s；三组均 0 failed、247 `needs_review`。8 worker 比 4 worker 慢，生产配置选择 4 workers。该比较为短时共享 NAS 测量，存在缓存与并发负载影响；它支持 worker 候选选择，不是持久吞吐承诺。早先 2,048 条短样本耗时过短，未作为生产性能结论。

## 全量运行状态与下一步

executor run `ppiref-full-source-v1` 已在 node-16 / `h100-nas` 托管启动，CPU-only，4 workers、64 GiB memory request、8 小时上限；输出目录为 `/nas/nas7/AI4AI/experiments/20261023_ppiref_nonllm_v1/production-v1`。输入 manifest、解析器版本和 H100/NAS5 路径已绑定。启动参数要求对目录执行 exact-membership 检查并覆盖 inventory 的 2,359,337 个路径。全量执行收据显示 2,359,337/2,359,337 完成，`accepted` 2,332,693（包含237,144个marker），`needs_review` 26,644，`failed` 0，耗时1,599秒，吞吐1,475.38 files/s。marker是来源`.noppi`标记，不与结构解析成功混为一项。独立finalizer现已核验全量成员闭合。

解析应用已为每个PDB/marker读取源、记录SHA及文件内结构事实。独立finalizer `ppiref-full-finalizer-v1` 已COMPLETE，receipt位于 `/nas/nas7/AI4AI/experiments/20261023_ppiref_nonllm_v1/full-receipt-v1.json`，覆盖2,359,337条inventory记录、4,609个输出分片：missing/extra/size mismatch/missing SHA均为0。独立审计 `ppiref-independent-receipt-audit-v1` 对全部源路径与产物路径做集合核对，237,144个marker路径完全相等、字段错误0；每版本另抽32个源marker stat通过。审计receipt为 `/nas/nas7/AI4AI/experiments/20261023_ppiref_nonllm_v1/independent-audit-v1.json`。三个版本marker数为`ppi_6A` 84,821、`ppi_10A` 85,750、`pdb_redo_ppi_10A` 66,573。PDB链对与坐标不一致的26,644条仍需复核；`COMPLETE`不构成科学身份或相互作用验收。

## 证据与验收边界

原始方案、inventory、样本/receipt、性能任务、解析器及全量输出保留在 `/nas/nas7/AI4AI/experiments/20261023_ppiref_nonllm_v1/`。全量 executor 状态位于 `/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/ppiref-full-source-v1/`。不把大型日志或结构派生结果复制进 docs。

本阶段可验收的目标是：来源清单可闭合；版本和文件种类可追溯；PDB 结构的实际链/观测聚合物残基可解析；负标记单独保存；名称与坐标矛盾明确进入复核。它不证明 PPIRef pair 的全局蛋白身份，也不证明实验或生物作用真实。`needs_review` 不是丢弃，须作为后续实体审计输入单独处理。
