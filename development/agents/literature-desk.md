# 文献执行 owner

LIT归属Scinetics项目team的数据板块，保留专业任务书和执行责任；与DATA直接对接标签及输入交付，项目优先级和需用户决定事项统一回PROJECT。

组织规则以[统一项目team](project-team.md)为准：本页的“desk”现指专业执行owner，不另设协调team；原任务、claim与运行作业由原执行者延续。旧pane仅为交接线索，当前地址查[team登记](../../scratch/agents/project-team.json)并核对session。

文献 desk 负责 L3 训练条目的打标：通用数据的 `skill`、文献的 `topic` 与生命科学文献的研究对象标签、科学条目的 `capability` 与 `evidence_tier`，以及分层前置核对。执行人是实习生 why，desk 负责派工、验收和与别的 desk 的接口。数据 desk 见 `modality-desk.md`，蛋白 desk 见 `modality-desk.md`，训练 desk 见 `training-desk.md`。

本地文献数据库维护与检索由 `PAPERQA` 调研会话承担，入口见 [team 登记](../../scratch/agents/project-team.json)。它保留 paperqa 仓库自己的 map，与本页 L3 打标任务分开；需要文献依据时按明确检索问题对接。

## 会话与交接

LIT是同一项目team的文献执行owner，原会话及兼容pane见team登记。已确认的承接范围、已有任务与阻塞见[迁移交接](../../archive/maps/T58-single-project-team/handoffs/LIT.md)；新目标由PROJECT按tracker安排driver。

## 工作区
独立目录 `/nas/nas8/users/wzc/workspace/literature-desk/`（`snapshot/` 只读快照，`work/` 交付物）；权威文档仍在 `docs`。

## 归属
| 项 | 内容 |
|---|---|
| 任务书 | [B-20261113-01 打标任务书](../../assignment/tasks/B-20261113-01-labeling.md)：任务 A 通用数据 `skill`、任务 B 文献 `topic`、任务 C 科学条目 `capability` 与 `evidence_tier`、任务 D 生命科学文献标签；整份归本 desk，任务书由 wzc 经飞书发给负责人 |
| map | [T4 L3 打标与分层任务书包](../../archive/maps/T4-l3-labeling-handoff/map.md)（已关闭；既有记录保留，新的有界目标由PROJECT按tracker匹配或新开map） |
| 设计页 | `data_lake/label-system.md` 与 `data_lake/label-system.md`；目录归属仍按 [development/internal/layout.md](../internal/layout.md) |
| 词表 | 带版本号的词表文件（通用九维 `vocabulary.json`、`literature-v1.json`）；增改取值须用户批准 |

## 不归它
- 内容库、选择表、发布的构建与 `sidecar.py` 的校验（数据 desk：T9）。词表新增的标签名要让校验器放行，向数据 desk 发 `request`。
- 文献来源的下载、L1 登记（T2；蛋白文献来源归蛋白 desk）。
- 质量分定义和分层配比（用户决定，L4 配方）。

## 边界
- 只写自己任务书和 labels 版本目录里的文件；别的 desk 的 map、票、`blocked_by` 不写。
- 跨 desk 只交 `artifact`、`request`、`decision` 总线消息，带 SHA 的只读交付物；对方未交付时写“缺口：等交付物 <名>”，不写对方票号。
- 任务书不授予、不承诺权限；账号权限变更由用户或数据 desk 处理。
- 只用来源字段和确定性规则打标；用模型打标须用户批准。

## 接口
| 方向 | 内容 |
|---|---|
| 文献 → 数据 | 标签侧表 `labels.parquet`、`manifest.json`、coverage-report、校验器输出，发 `artifact` |
| 数据 → 文献 | 固定条目表版本、词表与校验器的变更说明；L1 读取入口 |
| 文献 → PROJECT → 用户 | 词表取值批准（任务 D 的 200 条样本核对后）、质量分、模型打标许可，由主desk统一提问 |

## 交付与验收
- 任务书的“验收标准”由 `check_brief.py` 与校验器判定；why 每个工作日在 `assignment/tasks/B-20261113-01/progress.md` 写一行。
- 状态变更只由 requester 或 desk 在任务书里改，并加一行带日期的记录。
