# EvalScope / xux NAS 交接入口

本目录集中现有资产入口；没有搬动正在被引用的目录，没有复制 benchmark、模型或环境。现有源码和大部分评测输入已经位于 NAS，可直接按 assets.json 使用。

## 使用位置

- N 池开发与 CPU 评测：本目录、代码、NAS7 general/scientific 数据及已验收环境。
- H 池 SGLang：使用 H 共享卷里的原环境和运行适配，通过 OpenAI 兼容 API 提供推理。不能把 H 的 /mnt 路径当作 N 的 /nas；共享 Python 环境也不保证跨两池的驱动和 ABI 兼容。
- xux 应使用本人账号的工作树、缓存和输出目录，不向这些基线目录写入。不在此放凭据或 API 密钥。本次未以 xux 账号验证读取权限。

## 环境现状

通用评分基线：`/nas/nas7/AI4AI/benchmarks/general-v1/environments/evalscope-1.13.0/bin/python`，Python 3.10.12；installed-environment.json 保存实际安装版本清单，不是已经验证可重建的 lockfile。

2026-11-23 本地无 GPU 导入检查：从 `/nas/nas8/users/wzc/code/evalscope-scinetics` 加载 fork 时，evalscope、evalscope.config、scinetics_gue_h3 adapter 均可导入；evalscope.service.app 因缺 Flask 失败。尚未安装新包、运行评分或启动服务。

完整服务环境应另建固定版本环境，保留此旧评分基线；补齐 service 依赖后验证 CLI、GUE H3、Web API 和同一固定预测的评分。H 推理环境独立锁定 SGLang、Torch、Transformers、CUDA、runtime overlay 与模型模板；本次没有重新验收 H 环境。

## 交接必须保留的边界

- EvalScope 接评测、在线测试和 demo；Scinetics 保留训练、encoder 与权重导出。
- 已有训练评测 adapter 依赖 curriculum-state.json；当前 packed SFT 需要单独的 checkpoint 交接适配。
- HF 语言模型导出不代表 encoders.pt 中 ADT/SaProt 功能已经部署到 SGLang。
- 历史 H3 adapter 与 T72 science.py 的 parser/无效回答评分口径不同，迁移时明确协议版本。
- Demo 请求不能携带独立保存的 gold；现有渲染依赖旧结构解码资产，不能当作当前模型已完成 3D 在线适配。

现有方案：`/nas/nas8/users/wzc/.hermes/workspace/evalscope-consolidation-proposal/方案与现有积累.md`。
