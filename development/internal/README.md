# 文档维护与项目约定

| 需要查什么 | 类型 | 所属页 |
|---|---|---|
| 每个目录服务谁、放什么 | 参考 | [目录职责](layout.md) |
| 如何检查链接、生成状态与预览分发 | 操作指南 | [维护步骤](#检查与分发文档) |
| 写作与事实更新规则 | 参考 | [CONTRIBUTING](../../CONTRIBUTING.md) |
| 知识、档案、计划、记录、总结五类分别怎样写 | 参考 | [文件类型与写法](document-types.md) |
| 提交审查看什么、什么算 FAIL | 参考 | [提交审查标准](commit-review.md) |
| 代码、数据、词表、模型、环境、运行怎么命名 | 参考 | [命名规范](naming.md) |
| 跨研究图的用户决定 | 记录 | [decisions](decisions.md) |
| 在途契约与历史实验依据 | 记录 | [在途实验](../../experiments/README.md) · [实验归档](../../archive/experiments/records/README.md) |
| Agent 的范围、领域入口与协作规则 | 参考 | [scope](../agents/scope.md) · [domain](../agents/issue-tracker.md#domain-docs) · [delegation](../agents/delegation.md) · [issue-tracker](../agents/issue-tracker.md) |

服务器使用与管理员参考统一从[服务器参考](../../reference/server/README.md)进入；项目阶段计划在[根计划页](../../plan.md)。本目录维护内部规则、记录与参考，agent规则在agents子目录。

[文档路径迁移表](document-relocations.json)只记录已确认的旧正文路径与现位置，供受控站点输入定位使用；不迁移数据、不改变发布白名单或访问权限。

## 检查与分发文档

本操作指南用于修改或移动文档后的验证；目录归属见 [layout](layout.md)，事实与访问规范见 [CONTRIBUTING](../../CONTRIBUTING.md)。在仓库根目录运行。

1. 修改所属页；移动前列出原路径与目标路径，用普通 `mv` 或 `os.rename`（Git 按内容识别 rename），同步入链、出链、生成器和分发清单。
2. 运行 `python3 scripts/check_docs_links.py --json /tmp/docs-links.json`。仓库缺失文件或锚点会返回非零；外部 NAS 证据路径单列，不能把缺失证据称为已验证。
3. 运行 `research-status` 更新生成页，再运行 `research-status --check` 核验票与图。不要手改 STATUS.md，也不要为通过检查改写其他任务的事实。
4. 运行 `python3 scripts/check_l1_names.py`：live catalog 的每个单元必须出现在 `archive/maps/T2-l1-all-v3/L1-name-map.csv`，否则非零退出。
5. 运行 `python3 scripts/check_registry.py`（只读）：退出码 1 表示登记表结构有错；命名警告只提醒，加 `--strict` 才失败。
6. 运行 `git diff --check`，核对实际变更清单，记录未解决项。提交与推送需要用户授权。

旧生产管线回执仅作历史状态视图：`python3 scripts/update_data_pipeline_md.py`。缺源显示未知，输出在 `archive/data/data-lake-20261115/reports/legacy-pipeline-status.md`；它不证明当前 L1–L4 全链完成。

### 产物盘点、落盘与回收

1. **创建时登记。** 在原票或任务目录记负责人、票号、保存位置和预计清理日期。启动时记 run ID 与证据入口。大文件补存储域，跨池同名路径按各自资产记录。
2. **收口时发布。** 原负责人在所属主题页写结论、适用范围、实际代码入口和提交号、配置及数据或模型版本，链接必要证据。缺失版本标待确认。正式交付需由消费者实读确认。原票保留验收事实及产物去向，完整旧协议和仍有复核价值的失败记录进入归档。
3. **定期盘点。** 各部门负责人每周盘点本部门临时区，超过 7 天的产物列入候选。Infra/STORAGE 每月汇总大资产的实际占用、归属与当前依赖。每项用现有票或盘点表记录负责人、路径、大小、依赖与处置决定（保留、发布、归档、隔离）。
4. **隔离。** 原负责人确认已无活跃读写者、启动配置、恢复链和消费者依赖。Infra/STORAGE 核对[保护清单](../../reference/server/protected-data.md)和[机器规则](../../server/storage/protected-paths.json)，按精确路径移入 `scratch/quarantine/YYYYMMDD/<部门>/<票号>/`。大产物在同存储池隔离，避免为清理复制资产。清单记原路径、隔离位置、依据、隔离时间和恢复方式。归属或依赖未知时保留。
5. **删除与回执。** 普通临时产物隔离至少 7 天后，Infra/STORAGE 根据已批准的精确清单再核依赖和保护边界，然后删除。L1/L2、冻结交付、固定 checkpoint 和保护清单对象按原保护规则单独管理。回执写入 `archive/server/reports/` 或原有运维票，记录原路径、删除对象、时间、执行人和实测释放量。没有实测释放量时记未知。

目录与职责见 [layout](layout.md)。这套周期由各部门纳入现有工作节奏。
