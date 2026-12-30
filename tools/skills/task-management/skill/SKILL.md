---
name: task-management
description: Use when managing tasks or schedule in agent-trace — adding, editing, completing or deleting items in tasks/todo.md or tasks/schedule.md (each change must also refresh the dashboard page), or checking current tasks.
metadata:
  author: agent-trace-project
  version: "3.1.0"
  category: workflow
  tags: ["tasks", "todo", "workflow"]
compatibility:
  universal: true
---

# Task Management

Manage work items in `tasks/todo.md` and related task files.

## When to Use

Trigger this skill when:
- User says "添加任务" / "记一下" / "帮我加个 todo"
- User says "标记完成" / "done" / "这个做完了"
- User says "查看待办" / "今天要做什么" / "现在还有哪些任务"
- You need to move work between `todo.md` / `in-progress.md` / `done.md`

## Core Principles

- `tasks/todo.md` 是当前待办入口
- `tasks/in-progress.md` 记录跨会话仍在推进的事项
- `tasks/done.md` 记录已经完成的事项
- 优先保持内容简洁，不把任务文件写成项目设计文档

## Instructions

### 查看任务

优先读取：
- `tasks/todo.md`
- 需要时再看 `tasks/in-progress.md` 或 `tasks/done.md`

### 添加任务

- 直接编辑 `todo.md`，插到对应优先级节（默认 `## 中优先级`；用户说急/今天必须 → `## 高优先级`）
- 任务描述尽量短，写成可执行动作
- `task.sh add` 只会追加到文件末尾且不带日期，不用于新增待办

#### 待办行格式

```markdown
- [ ] <动作> · <来源> · 📅 收录 YYYY-MM-DD[ · 🗓️ 计划 YYYY-MM-DD][ · ⏰ 截止 YYYY-MM-DD]
```

| 字段 | 规则 |
|------|------|
| 来源 | `🗣️ 口头`（用户主动提出）/ `📧 <发件人>《主题》`（邮件）/ `💬 <人或群/频道>`（聊天）/ `🐛 <项目>#<编号>`（issue） |
| 📅 收录 | 必填，加入待办的日期 |
| 🗓️ 计划 | 用户说了"哪天干"才写 |
| ⏰ 截止 | 用户或原消息给出明确截止时才写 |

待办可以跨天：日期只是记录，不因日期过去而删除、降级或改写；计划/截止 ≤ 今天的条目在列出时标 ⚠️，直到用户标记完成。

示例：

```markdown
- [ ] 提交 Q1 课程计划给 John · 📧 Smith, John《FW: Q1 curriculum》 · 📅 收录 2026-12-20 · ⏰ 截止 2026-12-25
- [ ] 周三前订去北京的机票 · 🗣️ 口头 · 📅 收录 2026-12-20 · 🗓️ 计划 2026-12-22
```

### 标记完成

用 `task.sh` 完成，它会把那一行移到 `done.md` 的当月一节。序号用 `task.sh list` 看：

```bash
bash agent-trace/tools/scripts/task.sh done <task-number>
```

`done.md` 的行格式如下，手动归档时也照这个写，看板靠它列出最近完成的事并支持撤销：

```markdown
- [x] <todo.md 里的原文> · ✅ 完成 YYYY-MM-DD · <高|中|低>优先级
```

### 撤销完成

把那一行从 `done.md` 移回 `todo.md` 对应的优先级节，改回 `- [ ]`，去掉「✅ 完成」和优先级两个字段。用户也可以在看板上点「撤销」。

### 调整任务状态

常见整理方式：

- 近期要做的内容保留在 `todo.md`
- 做到一半、下次还要继续的内容移到 `in-progress.md`
- 已完成事项移到 `done.md`
- 暂不执行但值得保留的想法放到 `backlog.md`

### 同步看板（强制钩子）

看板 `agent-trace/dashboard/index.html` 展示未完成待办、最近 7 天完成的待办、日程（带倒计时，到提醒日高亮，过期没改状态的标红），以及本地 skill 提供的栏目。用户可以在上面点「完成」「撤销」。以下任一信息变动后，**同一轮回复内**必须执行，不需要用户确认：

| 变动 | 例子 |
|------|------|
| `tasks/todo.md` 增、改、完成、删除（含 `task.sh`） | 新增待办、改计划日期、调优先级 |
| `tasks/schedule.md` 增、改、状态变更 | 新增活动、改期、标 `⏭ 已过` |
| 本地 skill 栏目里的信息 | 会议改期或取消、实验出了结果 |

```bash
python3 agent-trace/tools/scripts/dashboard.py
```

- 输出 `dashboard 已更新：…` 才算同步完成；带 ⚠️ 或报错时告诉用户原因。
- 不要手改该 HTML，内容只来自上述数据源。要展示新的信息种类时，给对应 skill 加 `script/dashboard_panel.py`（接口见 `dashboard.py` 的 `load_panels`）。
- 兜底：看板服务在页面刷新（每分钟）时检测 `todo.md` / `done.md` / `schedule.md` 变动并自动重新生成，本地 skill 的栏目每 15 分钟重读一次，因此用户手改文件也会同步。服务没在跑时用 `--ensure-server` 启动。

### 本地同步（强制钩子）

每次对 `todo.md` 增、改、标记完成、撤销完成、删除时，列出声明了 `hook: todo-change` 的 skill：

```bash
grep -lE '^ +hook: *todo-change' agent-trace/tools/skills/*/skill/SKILL.md
```

逐个 Read 并按其规则判断要不要同步到外部系统；没有输出则跳过。外部系统的 ID、链接、合作方名称只写在那个 skill 里，不写进本文件。

用户在看板上点「完成」「撤销」时没有 agent 在场，改动先记在 `tasks/todo-changes.md`，每行一条。该文件存在时（初始化报告会列出，平时改 `todo.md` 也顺便看一眼），把每一行当作一次变动走上面的流程。已同步、判断为无关或用户说不用同步的，删掉那一行；同步失败的留着。全部处理完就删掉文件。

## Examples

### 添加待办

```text
用户：帮我记一下，后面要检查 session-init 的输出

→ 添加到 tasks/todo.md
```

### 查看当前任务

```text
用户：现在还有哪些任务？

→ 读取 tasks/todo.md，必要时补充 in-progress.md
```

### 归档完成事项

```text
用户：这个任务做完了

→ 从 todo.md 移出，并归档到 done.md
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/scripts/task.sh` | 维护 todo 列表的简单 CLI |
| **Skill** | `tools/skills/task-management/skill/SKILL.md` | 定义何时查看、添加、整理任务 |
| Script | `tools/scripts/dashboard.py` | 改完待办/日程后重新生成看板页面 |
