# wwPDB mmCIF 原始结构的确定性关系解析

截至 2026-10-23 08:58 UTC，wwPDB 259,351/259,351文件全量解析与独立coverage finalizer通过；32个确定性抽样文件再次从原始CIF复算SHA、大小、mtime、entry、entity、chain与sequence，全部一致。解析阶段闭合只表示原始结构文件及文件内关系已核验；跨条目身份、结构科学质量和训练准入仍未验收。该工作用Gemmi读取mmCIF内部结构关系，不使用LLM/VLM，也不推断跨结构的全局蛋白身份。

## 问题与范围

本任务检验能否把每个 wwPDB mmCIF 文件可复查地解析为 `source file → structure entry → polymer entity → asym chain → sequence`，并保留源文件哈希、修改时间、解析失败与复核状态。原始目录为 `h100-nas:/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb`。根据原始来源登记，此目录对应实验结构文件，不包括 AlphaFold 预测结构。Pro5000 存储域看不到这个 NAS5 路径，因此仅在 H100 存储域就近读取和写入结果。

坐标几何、链序列相似性、不同条目的实体同一性、实验可靠性、结构去重和训练准入均不在本次验收范围。这里的 `_entity` 是 mmCIF 文件内部的结构实体编号，不是全局分子实体 ID。坐标或链映射是结构化解析任务，通用 VLM 不适合作为主解析器。

## 方法与样本结果

使用 Gemmi 0.7.5 从 mmCIF 原生字段读取 entry ID、polymer entity 的编号/类别/描述/规范序列，以及 `_struct_asym` 的链到 entity 引用；每条结果保留相对来源路径、实际大小、SHA256、mtime、解析状态和错误。无法由源字段闭合的关系进入复核或失败账本，不通过语言模型补全。

冻结 inventory 包含 259,351 个 `.cif`，逻辑字节 388,422,808,614，清单 SHA256 为 `cc35e405f5135b331f1b22a74805950c4fa3e301d918ca636b5b1dcceb235e94`。在 node-3 对原始目录复核时，清单与当前文件成员关系为 expected=actual=259,351，missing=0，extra=0。

256 文件样本均可解析，20 个输出与原始 CIF 的 entry/entity/sequence/asym-chain 字段逐项独立核对，0 个 mismatch。2,048 个固定样本的托管线程试验中，1/4/8 线程分别达到 51.71 / 57.32 / 56.36 files/s，均 2,048 条解析完成、0 review、0 failed。4 线程作为生产设置；8 线程没有吞吐收益。另对最大文件 `6z/36za.cif`（1,197,920,385 B）做单文件内存探针，Gemmi 用时 20.18 s，峰值 RSS 9,966,312 KiB；生产预留 64 GiB，以覆盖多 worker 和解析波动。

实现过程中第一次运行暴露 Python 3.10 环境没有 `hashlib.file_digest`：256 条记录均失败。代码改为 1 MiB 分块 SHA256 后重跑通过；该失败尝试仍保留在原始实验目录。CIF 引号/多行文本的语义规范化也已修正，并通过后续独立字段核对。

## 全量运行状态

executor run `wwpdb-mmcif-full-v1` 在node-3 / `h100-nas`执行，4 CPU worker、64 GiB内存请求、CPU-only；于08:53 UTC COMPLETE、退出码0。node-16上的 `wwpdb-mmcif-full-finalizer-v1` 于08:58 UTC COMPLETE，回执 `full-source-finalizer-receipt-v1.json` 判定coverage closed、source_parse_quality pass：259,351/259,351文件、507分片、complete 259,351、needs_review/failed/unknown均0，source stat issues、大小错配、缺失hash、missing、extra均0；entity行1,300,301，chain行4,408,842，unresolved chain refs=0。独立核对脚本按冻结inventory哈希排序抽32个文件，从源mmCIF重算SHA/size/mtime并用Gemmi重解析entry/entity/chain/sequence，六类mismatch均0；结果在 `independent-full-sample-audit-v1.json`。此结果闭合的是来源文件解析阶段，不证明跨结构全球蛋白同一或结构质量。

来源解析阶段验收已完成。finalizer回执SHA256为`7dd34a211d62ff3fa06fbc22b430b99a72c2e4f2293206750c94c82a059a1bcd`；32文件独立抽样回执SHA256为`e557ea63f8e0fb47c28bf08a0df04ecb4c0635cf8e78776bf2a2508e50c9b7de`。后续工作应转向显式跨来源accession桥、内部链/残基对应及冲突账本，不把它们与本次来源解析finalizer混作同一门槛。

## 证据与复现位置

原始计划、冻结inventory、probe/plan、代码、finalizer收据、32文件独立核验、最大文件探针和托管任务状态留在 `/nas/nas7/AI4AI/experiments/20261023_wwpdb_nonllm_v1/`。全量任务状态文件为 `/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/wwpdb-mmcif-full-v1/status.json`；finalizer run `wwpdb-mmcif-full-finalizer-v1` 的回执也保存在该executor目录。原始日志、JSONL结果及大文件不复制进文档仓库。

## 验收边界

本阶段的正面结论只限于：文件级 mmCIF 解析与来源内 entity/chain/sequence 关系可确定性提取，并可以追溯到原始文件。它既不构建全局蛋白身份图，也不判断条目之间是否指向同一个生物分子，更不验证实验或结构的生物学质量。跨条目显式ID桥和结构科学质量仍是独立工作。
