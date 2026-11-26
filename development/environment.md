# H100 环境与运行依赖

本文件登记环境及其使用边界，开发流程见 [开发入口](README.md)。
训练代码见 [scinetics](projects.md#scinetics)，历史模型见 [models](../models/README.md)。
不把历史生产工作目录称为当前项目根。

## 可引用环境

| 位置 | 身份与边界 |
|---|---|
| `/nas/nas8/users/wzc/envs/scinetics-data` | 数据构造与 CPU 测试；锁文件及安装说明以 scinetics-data README 为准 |
| `/nas/nas8/users/wzc/envs/wandb-v14-monitor` | 现有训练监控仍有本机进程引用；不随旧实验目录清理 |
| `/nas/nas8/users/wzc/envs/scinetics-curriculum-test-deps` | 课程测试的依赖目录，不是具有 bin/python 的完整环境 |
| `/nas/nas8/users/wzc/envs/mermaid-cli`、`npm-global`、`tools`、`bin` | CLI/Node 等工具目录；缺少 Python 不表示环境损坏 |
| `/nas/nas8/users/wzc/envs/biomatrix` | 本地环境目录存在；具体 Python、包与用途需由运行 manifest 核验 |
| `/nas/nas8/users/wzc/envs/llamafactory` | 2026-10-19 检查：Python 链接目标 `/data/env/py/bin/python` 不存在，当前不可直接运行 |
| `/nas/nas8/users/wzc/envs/scinetics-cpt-tf590` | 2026-10-19 新建：Python 3.11.16、Transformers 5.9.0、Torch 2.8.0+cu128、本地 LF 兼容分支；CPU 检查通过，GPU 待验 |
| `/nas/nas8/users/wzc/envs/sglang-d2-b4822bae-20261013` | 本地专用环境目录；推理协议和适配范围按对应实验核验 |
| `/nas/nas8/users/yjx/envs/biomatrix-qwen35-lf095-v1/bin/python` | 原 step11688 规范登记的推理 Python；允许只读引用，不在其中随意安装或升级 |

此前目录盘点不代表运行验证。2026-10-19 对新 `scinetics-cpt-tf590` 环境完成依赖检查、训练入口导入和微型 CPU Trainer 接口测试；未执行 GPU 训练。新环境范围、兼容分支、候选配置及完整证据统一见 [训练工程决策 TR-001～003](../models/milestone/1205/training.md)。

新 Qwen3.5 训练采用 Transformers ≥5.9.0 的已检查精确版本；候选为 5.9.0。旧配置的 Python 与补丁不会自动切换，必须在新运行中重新绑定。

## 新运行须绑定

Python 可执行文件、Python/torch/transformers/CUDA 版本、驱动、GPU 型号与数量。
训练引擎 commit、实际 import 路径、未提交补丁、runtime patch、tokenizer 和模板。
数据 manifest、训练配置、seed、精度、分布式后端与输出位置。
使用他人环境时仍核验加载的是哪份源码。

本地引擎与历史锁版本的区别见下方代码依赖说明。
运行环境可共享，开发代码以 wzc 维护项目为准。

## 资源与权限

H100 节点、GPU 数、单轮及总预算由具体任务授权固定。
本索引不授予训练、资源占用或新预测权限。
集群入口见 [服务器使用文档](../reference/server/README.md)。
本地 docs 保持 700。共享实验产物按其发布规则核验可读权限。
历史 step11688 权限回执见 [历史模型记录](../models/milestone/v0/README.md#step11688-历史资料)，不冒充当前复查。

## 代码依赖与版本核验

- [BioMatrix](/nas/nas8/users/wzc/code/biomatrix)提供 molstructok / gcp_vqvae 等科学模态组件，其上游结果不代表当前 Scinetics 模型效果。
- [LlamaFactory](/nas/nas8/users/wzc/code/llama-factory)是本地训练引擎入口；实际采用的分支、补丁和导入路径由运行配置及回执固定。
- [训练依赖锁](/nas/nas8/users/wzc/code/scinetics/dependencies.lock.json)与历史运行各有版本身份。历史锁与新候选环境不能自动互换，现行版本要求及候选验证见 [训练工程决策](../models/milestone/1205/training.md)。
- [2026-10-16 身份快照](../archive/project-inventory-20261016.json)保留当时本地仓库提交与工作树状态；不作为当前安装版本。来源用户环境中的代码路径是否已迁移，需要按新运行实际配置核验。
- 数据构造环境为 `/nas/nas8/users/wzc/envs/scinetics-data`，依赖见 [requirements.lock](/nas/nas8/users/wzc/code/scinetics-data/requirements.lock)。它与训练环境分开维护；本次未重新验证依赖安装。

## 尚未迁入 envs 的既有环境

AI4AI/.venv-distilabel 有现存控制器引用；code/.tools/biomatrix-format-v1 用于 Black 格式身份测试；TechRound/verl/.venv 与推理网页 runtime/visualizer-venv 按各项目原路径使用。它们登记在 [工作区总表](workspace.md)，本轮不通过搬目录改变运行解释器。

`.local/share/uv/python` 和 envs/python 是部分环境的解释器依赖，uv-cache 是包缓存；删除前须核验软链接与硬链接关系。envs/llamafactory 的失效结论仅针对本机看到的 `/data/env/py/bin/python`，不据此推断其他节点同名路径也失效。

## 数据处理的外部工具资源

2026-10-19 同事位置台账中的 BERN2 不归 raw 科学数据：模型/词典位于 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bern2-resources/resources_v1.1.b`；服务部署工作根位于 `/nas/nas4/jiaxianyan/RSI-BioMatrix-bern2`，包含 deployment-v1 和 corpus-v1。该混合根不作为语料入口，若使用 corpus 须另行确认数据对象、来源和处理阶段。此处仅登记工具位置，未启动服务或验收环境。来源阅读版本见 [整合记录](../archive/data/README.md#2026-10-19-同事数据索引整合)。
