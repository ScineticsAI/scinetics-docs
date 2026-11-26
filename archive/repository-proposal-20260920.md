# Scinetics 协作方案

这是 2026-09-20 的项目组织提案，保留讨论背景。实际代码职责请以[当前项目地图](../development/reference/projects.md)为准。

状态：方案文档，未初始化仓库，未实现业务代码。
日期：2026-09-20。
适用范围：3～4 名开发者用 GitHub 协作，本地工作副本在 NAS 家目录。
进度管理参考 [verl](https://github.com/verl-project/verl)：用带 `roadmap` 标签的 Issue 和勾选框，不使用 GitHub Project。

审阅方式：按条号打勾或提出「改第 N 条」。第 5、6 条待确认。全部认可后再说「按此实现」。

`docs/` 仓库在 `git push` 到 GitHub `main` 后会同步飞书。不希望本方案进入飞书时，不要提交或推送本文件。

---

## 已确认方向

- GitHub 为唯一协作源。NAS 只保存工作副本。
- 团队规模小，流程从简。
- 进度只认一份 Roadmap Issue，不建 Project，不在仓库维护 `ROADMAP.md` 作为进度源。
- PR 标题与 AI 贡献规则学 verl，模块白名单先做短表。

---

## A. 位置与账号

1. Linux 身份只用 `wzc`。仓库文件属主为 `wzc`，不用 root 往家目录写。
2. 本地路径固定为 `/nas/nas8/users/wzc/code/Scinetics`（即 `/data/wzc/code/Scinetics`）。
3. Python 环境放 `$HOME/envs/scinetics`（使用 `uv`），不进 git，不进 `code/`。
4. 不把该仓库放进 `/nas/nas1/shared`。
5. **待确认：** GitHub 仓库建在个人账号 `Zhicaiwww` 还是组织下。
6. **待确认：** 仓库是否私有（建议私有）。
7. GitHub 空仓库由仓库所有者创建（不要勾选自动 README）。本机为 `wzc` 单独配置 GitHub SSH 或 HTTPS 凭据，与集群互登密钥分开。
8. 远程名 `origin` 指向该 GitHub 仓库。默认分支为 `main`。

---

## B. 分支与合入

9. 禁止向 `main` 直推（保护分支）。
10. 合入方式固定为 squash。
11. 合入前至少 1 名非作者的人类 Approve。Bugbot 与 Agent 评论不算 Approve。
12. 分支名只用：`feature/<slug>`、`fix/<slug>`、`docs/<slug>`、`chore/<slug>`。
13. 分支名不强制带 Issue 号。PR 正文写清对应 Roadmap 项或 `#n`。
14. 一个 PR 只做一件事。

---

## C. 进度（学 verl，不用 Project）

15. 不建 GitHub Project。
16. 不在仓库里维护 `ROADMAP.md` 作为进度源。
17. 进度只认仓库里置顶的一份 Issue，标题形如 `[roadmap] Scinetics 当前`。
18. 正文按主题分节，每项一行 checkbox。完成后勾选，并贴 Issue 或 PR 链接。
19. 默认一直改同一篇 Roadmap Issue。需要按季度归档时，再新开一篇并关闭上一篇。
20. 飞书可以放对外说明。开发状态以该 Issue 为准。Agent 也只认这一页。

---

## D. Issue

21. 日常两种模板即可：`bug`、`RFC`。
22. 功能项优先写在 Roadmap Issue 里。需要讨论或拆任务时再开普通 Issue，并在 Roadmap 挂上。
23. 较大设计才开 `RFC` Issue。日常改动不强制 RFC。
24. 第一批不做 `good first issue`、优先级标签矩阵、CODEOWNERS。人变多再加 CODEOWNERS。

---

## E. PR 标题与正文（学 verl）

25. 标题格式：`[{modules}] {type}: {description}`。
26. 破坏性变更（API、CLI、配置字段）在最前加 `[BREAKING]`。
27. `type` 仅允许：`feat`、`fix`、`refactor`、`chore`、`test`。
28. 起步 `modules` 白名单：`core`、`ci`、`doc`、`misc`。产品模块定了再加，不预先抄 verl 长表。
29. 多模块写成 `[core, doc]`（逗号加空格）。
30. GitHub Actions 校验 PR 标题。不合规则则 CI 失败。
31. PR 模板只保留：做了什么（含 Roadmap 或 `#n`）、怎么测的、复杂改动的设计要点、提交前勾选（pre-commit、文档、是否使用 AI）。

示例：

```text
[doc] chore: 补充贡献说明
[ci] feat: 增加 PR 标题检查
[BREAKING][core] refactor: 调整配置字段名
```

---

## F. Agent Review 与 AI 贡献

32. 推送前：本地 Agent Review（相对 `main` 的 diff）。
33. 开 PR 前：可用 `/review-bugbot`、`/review-security`。
34. GitHub 安装 Cursor App，对该仓库打开 Bugbot。PR 更新时自动审。也可评论 `cursor review`。
35. 仓库放 `AGENTS.md`，硬规则与 verl 同类：开 PR 前搜重复；禁止无意义小 PR；禁止无人认领的纯 Agent 合入；提交人必须看完全部 diff，并写出测试命令与结果；写明使用了 AI。
36. commit 可用 `Co-authored-by:` 标明模型或工具。
37. Agent 机器人的评论可能过时或错误。对照当前代码后再改，不能照单全收。
38. Cloud Agent 只允许开 PR，不允许自行合入 `main`。

---

## G. 落地时写入仓库的文件

下列文件在确认「按此实现」后写入 `code/Scinetics`，现在不创建该仓库。

39. `README.md`：项目是什么、如何 clone、环境放哪。
40. `CONTRIBUTING.md`：分支、PR 标题、Roadmap Issue、pre-commit、Review 要求。
41. `AGENTS.md`：见第 35 条。
42. `.gitignore`：`.env`、虚拟环境、权重、数据、缓存。
43. `.pre-commit-config.yaml`：格式化，以及防止误提交密钥类文件。
44. `.github/PULL_REQUEST_TEMPLATE.md`
45. `.github/ISSUE_TEMPLATE/`：`bug`、`RFC`
46. `.github/workflows/`：PR 标题检查与 pre-commit。业务测试等有代码再加。空仓库不做假绿。
47. `.cursor/rules/`：路径约定、禁止提交密钥与大数据、环境用 uv 不用 conda。

---

## H. 第一批明确不做

48. GitHub Project、Dependabot、merge queue、OpenSpec、飞书同步开发进度。
49. 本方案不含业务功能代码。技术栈另开一轮再定。

---

## I. 确认后的落地顺序

50. 仓库所有者创建 GitHub 空私有仓库，并完成本机 `wzc` 凭据。
51. 以 `wzc` 初始化 `code/Scinetics`，写入第 G 节文件，推到 `origin`。
52. 打开 `main` 保护，加入 3～4 名协作者，打开 Bugbot，创建并置顶 Roadmap Issue。
53. 将 Cursor 工作区切到该目录后再写业务。

---

## 工作流（对照）

```text
一份 [roadmap] Issue（唯一进度表）
        |
        +-- 需要设计时：RFC Issue
        +-- 可执行项：普通 Issue（可选；小事可直接 PR，并在 Roadmap 勾选）
        |
        v
分支 --> PR（标题规范 + 模板）
        |
        +-- 本地 Agent Review / Bugbot
        +-- CI：标题 + pre-commit
        |
        v
另一名同事 Approve 后 squash 进 main
```
