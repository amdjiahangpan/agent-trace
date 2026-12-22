## Step 0: 调用 session-initialization skill

skill 位于：`agent-trace/tools/skills/session-initialization/skill/SKILL.md`

执行的真实入口链路：

- bash 初始化（`session-init.sh`）
- memory / skills / task 检查
- 记忆健康诊断
- 轻量状态加载（`system/INDEX.md`、`BOSS.instance.md`、`tasks/todo.md`）
- `schedule.md` / `recurring.md` shell 摘要
- 本地来源（报告「🔌 本地来源」列出的 skill → 待办候选；没有则跳过）
- 状态报告 + skill 菜单输出
- 待办候选确认 → 写入 `todo.md` → 来源 skill 的收尾命令

---

# /agent-trace — 助手上下文加载与状态刷新入口

## 它负责什么

`/agent-trace` 是当前会话入口，不是泛化工作流说明页。

它描述的真实路径应理解为：

```text
/agent-trace
-> session initialization
-> local source skills (todo candidates)
-> state report
-> todo confirmation
-> task/context usage
-> feedback/writeback/selection
-> observability metadata
```

当前文档只负责入口与最小验证，不重复解释所有底层实现。

---

## Step 1: 记忆健康诊断（不加载 memory 全文）

用 shell 检查：

- 今日 memory 是否存在
- 今日 memory 是否有实质内容
- `[boss-signal]` 总数是否达到整理阈值

说明：memory 文件是工作日志来源，不作为 session 主动 Read 的上下文文件。

---

## Step 2: 加载上下文（只 Read 必要文件）

**必须 Read：**

- `agent-trace/system/INDEX.md`
- `agent-trace/system/soul/BOSS.instance.md`
- `agent-trace/tasks/todo.md`

**只做 shell 摘要：**

- `agent-trace/tasks/schedule.md`
- `agent-trace/tasks/recurring.md`

**不主动加载：**

- 其他 soul 文件
- memory 全文
- PLAYBOOK.instance.md（由 env-signal 处理链单独负责）

---

## Step 3: 输出状态报告

无论是新会话还是刷新上下文，统一输出：

```text
📝 AgentTrace 初始化完成 [YYYY-MM-DD]

记忆状态：✅ 正常 | ⚠️ <具体问题>
待办事项：N 项（含 M 项 Agent 任务；🗓️ 今日计划 K 项）
<本地来源的摘要行，没有则省略；失败时标 ⚠️ 并附修复命令>
今日日程：<reminders or 无>
周期任务：<triggered tasks or 无>
BOSS 信号：N 条 [⚠️ 建议整理]

📅 最近日程：<报告中「📅 最近日程」表格，原样输出>

🤝 Follow-up 合作对象 [⚠️ 今日为半月跟进日]
<recurring.md Follow-up 表格>

📥 待办候选（来自本地来源，非中文已翻译为中文要点；没有则省略）
| # | 来源 | 时间 | 谁 | 中文要点 | 建议待办 | 建议 |
```

状态报告的作用是把今天的工作入口暴露出来，而不是替代后续任务执行。

状态报告之后，让用户一次性决定：每条候选加 / 不加、可选的计划日期（什么时候干）、以及「还有要加的待办吗」。待办行格式见 `task-management` skill：必带 📅 收录日期，可跨天，不因日期过去而删除。

---

## Step 4: 最小验证路径

初始化后，至少应能确认这条链是通的：

```text
/agent-trace
-> 看到状态报告
-> 能识别 todo / schedule / recurring
-> 继续今天的任务
```

如果要验证当前 runtime 选择语义是否与文档对齐，再检查最小可观测字段：

```text
priority_bucket
bucket_count
original_index
```

这些字段来自当前选择策略与 attach 边界，表示：

- `priority_bucket`：记录当前所属优先级桶
- `bucket_count`：该桶计数
- `original_index`：原始顺序位置

---

## Step 5: 触发判断规则

读完 task 相关文件后，继续按当前规则触发提醒：

- 周一 → 提醒使用 `weekly-report`
- 每月 1 日 → 提醒使用 `monthly-report`
- 每天 → 打印 `recurring.md` 中的 Follow-up 合作对象清单
- 每月 1 日或 16 日 → 在 Follow-up 清单上标注半月跟进日
- `schedule.md` 中提醒日 = 今日 → 主动提醒事件
- `[boss-signal]` ≥ 5 → 给出整理建议

---

## 输出规则（强制）

- `tasks/todo.md` 是当前待办真相来源
- `tasks/schedule.md` / `tasks/recurring.md` 只做摘要读取
- `system/INDEX.md` 负责指路，不负责解释所有运行语义
- `/agent-trace` 负责入口、状态报告、最小验证，不承担完整架构说明

---

## 相关文件

| 文件 | 作用 |
|------|------|
| `tools/skills/session-initialization/skill/SKILL.md` | 初始化 skill 真正规则 |
| `system/INDEX.md` | 当前 session 按需加载地图 |
| `tasks/todo.md` | 今日待办入口 |
| `tasks/schedule.md` | 今日日程摘要来源 |
| `tasks/recurring.md` | 周期任务摘要来源 |
| 声明 `hook: session-init` 的 skill | 待办候选来源（可选，写法见 `tools/skills/README.md`） |
| `tools/scripts/lib/task_selection.py` | 当前选择策略输出位置 |
| `tools/scripts/lib/task_runtime.py` | attach 边界，保留选择元数据 |