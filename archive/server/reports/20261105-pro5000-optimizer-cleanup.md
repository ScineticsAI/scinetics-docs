# 2026-11-05 Pro5000 step 300 优化器状态清理

2026-11-05 03:03–03:04 UTC，按用户“继续删除”的指令，在 Pro5000 nas6 精确删除 `wzc/cpt-d2-v20` 八个 replay 臂的 `model/checkpoint-300/global_step300`，共 **72 个文件**。`df` 显示 nas6 可用空间净增 **219,778,383,872 B（204.68 GiB）**。这是 ZeRO 优化器状态，不是与最终模型相同的冗余权重；删除后不能从这八臂的 step 300 连同优化器状态精确续训。

| 时点 | nas6 可用字节 |
|---|---:|
| 删除前 | 2,153,965,944,832 |
| 删除后 | 2,373,744,328,704 |

[删除前逐文件清单](/nas/nas8/users/wzc/audits/pro5000-storage-cleanup-20261105/pre-manifest.json)记录八个精确目录、文件 inode、逻辑大小与分配空间，合计删除前分配空间 219,778,158,592 B。[删除回执](/nas/nas8/users/wzc/audits/pro5000-storage-cleanup-20261105/deleted.jsonl)逐臂记录 9 个文件及目录移除结果。[前置核验](/nas/nas8/users/wzc/audits/pro5000-storage-cleanup-20261105/preflight.json)与[后置核验](/nas/nas8/users/wzc/audits/pro5000-storage-cleanup-20261105/post.json)记录空间和保留项。上述回执保存在 H100 审计目录；原始回执仍在 Pro5000 存储域 `/nas/nas8/users/wzc/audits/storage-cleanup-20261105/`。两池同名 `/nas` 路径不是同一份数据。

删除前核对了 Pro5000 四节点的 wzc 进程命令、工作目录和可读文件描述符，未发现引用 `cpt-d2-v20` 的进程；项目代码和该实验文本配置未发现对 `global_step300` 的引用。`ARTIFACT_HASHES.json` 登记的 165 个文件均存在且大小符合记录，其中没有 `global_step300` 项。八臂各自的 `checkpoint-286/`、`checkpoint-300/model.safetensors` 和最终 `model.safetensors` 均存在；后两条模型路径仍指向同一 inode。已有 endpoint/future 运行配置引用的是 step 300 **父目录**，而非被删除的 `global_step300` 子目录。

删除后八个目标目录均不存在；上述较早检查点、父级 step 300 HF 模型与最终模型仍在。项目哈希清单的 165/165 个文件再次通过存在性和大小检查，另一个 Pro5000 节点也确认目标目录不可见、父级模型可读。本轮没有重新计算 165 个文件的大型权重哈希。nas6 可用空间的净变化可能受同期写入影响，不能直接等同于逐文件分配量。

此次仅处理八个精确目录。`pt-stability-20261019`、TechRound 试跑、冻结 source-tree、nas8 的 Qwen 权重与当前实验产物均未删除。前次相同项目两臂的优化器状态清理见[2026-10-25 记录](20261025-cleanup.md)；前一轮缓存与相同权重去重见[2026-11-04 记录](20261104-pro5000-cleanup.md)。
