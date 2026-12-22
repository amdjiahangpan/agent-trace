---
name: session-initialization
description: Use when running /agent-trace or starting a new session. Performs env-signal scan, memory health diagnosis and context loading, runs local source skills for todo candidates, and generates the status report for the agent-trace workspace.
metadata:
  author: agent-trace-project
  version: "2.2.0"
  category: workflow
  tags: ["session", "initialization", "memory", "assistant"]
compatibility:
  universal: true
---

# Session Initialization

Performs a structured initialization sequence when starting an agent-trace session: runs setup scripts, diagnoses memory health, loads context, and outputs a concise status report.

## When to Use

Trigger this skill when:
- User runs `/agent-trace` or says "初始化 agent-trace"
- A new agent session begins with no loaded context
- User says "重新加载" / "刷新上下文" / "你记得吗"
- Context compaction has occurred and memory seems incomplete
- Scheduled reminders haven't appeared as expected

## Instructions

### Step 1: Run session-init.sh

```bash
bash agent-trace/tools/skills/session-initialization/script/session-init.sh
```

This chains sub-scripts in order: memory archive → skills sync → env-signal scan → task check → outputs `/tmp/agent-trace-report.md`.

Then read the report:
```bash
cat /tmp/agent-trace-report.md
```

### Step 2: env-signal 子 agent 扫描

派生一个通用子 agent 执行下面的任务，主 AI 不读取 memory 文件或 PLAYBOOK.instance.md。当前 agent 不支持子 agent 时，由主 AI 按同样步骤直接执行：

```
子 agent 任务：
1. 获取最近3个日期的 memory/YYYY-MM-DD.md 文件路径（bash：date 命令）
2. grep 提取所有 <!-- [env-signal] ... --> 行
3. 读取 PLAYBOOK.instance.md，提取已有条目编号（### [WSL-NNN]）
4. 新条目 → append 到 PLAYBOOK.instance.md 的 "## ⚠️ 已知环境问题" 末尾
5. 返回：当前有效修复方案摘要（≤10 行）
```

子 agent 失败处理：
- 启动失败/返回空 → 状态报告显示"⚠️ env扫描不可用"，不中断初始化
- 最近3天无 memory 文件 → 返回"新写入：0条，无历史 env 记录"

### Step 3: Memory Health Diagnosis

Check 5 indicators in parallel:

| Indicator | Check | Healthy State |
|-----------|-------|---------------|
| Existence | Today's memory exists at `memory/YYYY-MM-DD.md` **or** `memory/YYYY-WNN/YYYY-MM-DD.md` | ✅ file found |
| Completeness | Today's memory has meaningful content | ✅ >10 lines |
| Signal count | `[boss-signal]` lines across all `memory/*.md` | ✅ <5 unprocessed |

> **Memory path layout**: Files may live in two locations — `memory/YYYY-MM-DD.md` (new/recent)
> or `memory/YYYY-WNN/YYYY-MM-DD.md` (archived by `archive-memory.sh` after 7 days).
> Always search both. The shared helper `find_memory_file()` in `scripts/lib/config.sh` handles this.

> 健康状态仅用于状态报告展示，不影响文件加载决策（加载路径已统一）。

### Step 4: Load Context

**只 Read 需要 AI 理解的文件，其余用 bash 提取关键信息：**

必须 Read（AI 需要理解内容）：
1. `system/INDEX.md` — 知识地图，指导本次 session 按需加载哪些文件（Level 1，新增）
2. `system/soul/BOSS.instance.md` — 用户画像和行为校准（若不存在则复制 BOSS.md 创建）
3. `tasks/todo.md` — 待处理任务（AI 需要列出所有未完成条目）

用 bash 提取（不 Read 全文）：
```bash
# 周期触发检查
TODAY=$(date +%Y-%m-%d)
DOW=$(date +%u)  # 1=Monday
DOM=$(date +%d)

# 日程提醒：只取今日提醒日的条目
grep "$TODAY" agent-trace/tasks/schedule.md 2>/dev/null || echo "无"

# 周期任务：只取上次执行日期行
grep -E "上次|last_run" agent-trace/tasks/recurring.md 2>/dev/null | head -20
```

> recurring.md / schedule.md 是人类可读数据，不 Read 全文加载进上下文。
> memory 文件不加载：daily memory 是人类可读工作日志，AI 仅用 bash grep 扫描信号计数。
> soul 文件（SOUL.md / IDENTITY.md / PLAYBOOK.md / MEMORY.md）按需加载，不主动加载。
> PLAYBOOK.instance.md 由 Step 2 子 agent 处理，主 AI 不直接读取。
> 若今日 memory 不存在 → Write 创建空白模板（不 Read）。

### Step 5: Check Periodic Triggers

用 bash 判断，**不依赖 Read recurring.md**：

| Condition | Check | Action |
|-----------|-------|--------|
| Today is Monday | `date +%u` = 1 | 提醒使用 `weekly-report` 生成周报 → `notes/reports/weekly/YYYY-WNN-MM-DD.md` |
| Today is 1st of month | `date +%d` = 01 | 提醒使用 `monthly-report` 生成月报 → `notes/reports/monthly/YYYY-MM.md` |
| Every day | `session-init.sh` 从 `recurring.md` 的「Follow-up 合作对象」节提取清单 | 状态报告中原样打印 Follow-up 清单 |
| Today is 1st or 16th | `date +%d` = 01 or 16 | 在 Follow-up 清单上方标注 ⚠️ 半月跟进日，提醒逐一确认进展并记录反馈 |
| schedule.md has today as reminder date | grep today's date | Notify user of the event |
| Unprocessed `[boss-signal]` ≥5 | grep count from Step 3 | Show ⚠️ consolidation suggestion |
| `system/soul/PLAYBOOK.instance.md` >200 lines | `wc -l` | Suggest compact |

### Step 6: 本地来源（钩子）

报告的「🔌 本地来源」节列出 frontmatter 里声明了 `hook: session-init` 的 skill。它们从仓库以外的地方收集今天的事，例如消息、issue、实验结果。**逐个 Read 列出的 SKILL.md 并照做**，全部跑完再进 Step 7。报告里没有这一节时跳过，状态报告也不提。

每个来源 skill 自己规定：状态报告里加哪几行、哪几张表，哪些算待办候选，用户确认后执行什么收尾命令。候选只列出，写入在 Step 8。

来源失败不中断初始化：对应的行标 ⚠️ 并附修复命令，其余来源照常。

看板由 `session-init.sh` 重新生成并确保服务在跑，结果在报告的「🖥️ 看板」节；有 ⚠️ 时在状态报告里写明。

### Step 7: Output Status Report

Present a concise summary:

```
📝 AgentTrace 初始化完成 [YYYY-MM-DD]

记忆状态：✅ 正常 | ⚠️ <具体问题>
待办事项：N 项（含 M 项 Agent 任务；🗓️ 今日计划 K 项）
今日日程：<reminders or 无>
周期任务：<triggered tasks or 无>
BOSS 信号：N 条 [⚠️ 建议整理] (if ≥5)

📋 全部未完成待办（todo.md 逐条打印，含往日收录的，不省略）
| 优先级 | 待办 | 来源 | 收录 | 计划/截止 |

📅 最近日程（今日-14 天起，含全部未来事件；今日事件 ⚠️ / 今日提醒 🔔）
<报告中「📅 最近日程」表格，原样输出>

🤝 Follow-up 合作对象 [⚠️ 今日为半月跟进日 (if 1st/16th)]
<recurring.md 中的 Follow-up 表格，原样输出>

📥 待办候选（来自 Step 6 的本地来源，没有则省略）
| # | 来源 | 时间 | 谁 | 中文要点 | 建议待办 | 建议 |
|---|------|------|----|---------|---------|------|
| 1 | 🐛 my-blog#12 | 10:12 | alex | 搜索结果页在手机上错位 | 修搜索页的移动端样式 | ✅ 加 |
| 2 | 💬 项目群 | 14:05 | sam | 问测试机器配置 | — | ⏭️ 已答复 |
```

来源 skill 规定的摘要行和表格按它写的位置插入。

`🗓️ 今日计划` = `todo.md` 中计划日期为今天的条目数；计划日期或截止日期 ≤ 今天的待办在列出时标 ⚠️。

### Step 8: 确认并写入待办

状态报告之后，一次性让用户决定：
1. 每条候选加 / 不加（有交互表单工具时用逐条是/否卡片，否则让用户回复编号）
2. 加的条目可选补一个计划日期（"我什么时候干"）
3. 「还有要加的待办吗？」——用户主动提出的事项一并加入

写入规则：
- 行格式、放哪个优先级节以 `task-management` skill 的「待办行格式」为准；每条必须带收录日期，计划/截止日期只在用户或原消息给出时写
- 待办可以跨天：不因日期过去而删除、降级或改写，直到用户标记完成
- 写完后执行各来源 skill 规定的收尾命令，让处理过的条目下次不再出现
- 写完 `todo.md` / `schedule.md` 后执行 `python3 agent-trace/tools/scripts/dashboard.py` 刷新看板
- 用户跳过或取消决定 → 不写入，也不执行收尾命令

> 💡 知识地图已加载（system/INDEX.md）。任务执行中需要额外上下文时，先查 INDEX.md 对应分类，再按需 Read 具体文件，不要全量加载。

## Examples

### Normal Session Start

User runs `/agent-trace` on a weekday with healthy memory.

```
bash agent-trace/tools/skills/session-initialization/script/session-init.sh
→ Read /tmp/agent-trace-report.md
→ Load all context files in parallel
→ Check triggers: not Monday, not 1st, no reminders today
→ 「🔌 本地来源」列出 1 个 skill → Read 并照做，得到 2 条候选

Output:
📝 AgentTrace 初始化完成 [2026-03-17]
记忆状态：✅ 正常
待办事项：3 项（🗓️ 今日计划 1 项）
今日日程：无
周期任务：无
BOSS 信号：2 条

📥 待办候选 … （表格）
→ 用户：1 加，计划 3/19；2 不加；另外加"周三前订去北京的机票"
→ 写入 todo.md 中优先级 2 条 → 执行来源 skill 的收尾命令
```

### After Compaction (Memory Incomplete)

Context history was compressed; today's memory may be stale or missing.

```
→ Memory health check: Existence ❌ (today's file missing)
→ Full initialization triggered
→ Create memory/2026-03-17.md from template
→ Report: ⚠️ 检测到 Compaction，已重建今日记忆
```

### env-signal Found in Memory

Yesterday's memory contains:
`[env-signal] WSL SSL error — fixed by NODE_EXTRA_CA_CERTS pointing to ~/.ca-certs/corp.pem`

```
→ env-signal scan extracts this line
→ Appends to PLAYBOOK.instance.md under ## Known Environment Issues
→ Silent (no user-visible output for this step)
```

### Monday Trigger

```
→ Today is Monday
→ Output: 📋 周报提醒：请使用 weekly-report 生成本周 Agent 调研周报
→ Target: notes/reports/weekly/2026-W11-03-16.md（WNN 取覆盖周）
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/skills/session-initialization/script/session-init.sh` | Chains sub-scripts, writes `/tmp/agent-trace-report.md` |
| Script | `tools/skills/session-initialization/script/env-signal-scan.sh` | Extracts `[env-signal]` → PLAYBOOK.instance.md |
| Script | `tools/scripts/dashboard.py` | 待办 + 日程 + 本地 skill 的栏目 → `dashboard/index.html`；`--ensure-server` 确保 127.0.0.1:8765 看板服务在跑（源文件变动时自动重新生成） |
| Script | `tools/scripts/task-check.sh` | Checks todo.md and recurring.md |
| Script | `tools/skills/session-initialization/script/archive-memory.sh` | Archives memory/ files by age tiers |
| Script | `tools/scripts/sync-skills.sh` | Syncs tools/skills/ → workspace `.agents/skills/` + `.claude/skills/` |
| **Skill** | `tools/skills/session-initialization/skill/SKILL.md` | **Defines WHEN to trigger and HOW to decide** |

The Script handles file system operations; the Skill provides the decision logic and sequencing.

### Step X: 输出 Skill 菜单

在状态报告末尾，遍历 tools/skills/ 目录，动态输出可用 skill 列表：

对每个 tools/skills/<name>/skill/SKILL.md：
- 读取 name 字段和 description 字段首行
- 格式化输出：`  <name> — <description前60字符>`

完整输出格式：
```
📋 今日可用 Skill（说名称即可启用）：
  core-behavior      — Use when starting a new session for the first time...
  boss-signal-protocol — Use when observing user preferences/habits...
  ...
💡 说 skill 名称直接激活；我也会在对话中识别任务类型主动建议。
```
