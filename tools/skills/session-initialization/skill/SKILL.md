---
name: session-initialization
description: Use when running /agent-trace or starting a new session. Performs env-signal scan, memory health diagnosis, context loading, and status report generation for the agent-trace workspace.
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: workflow
  tags: ["session", "initialization", "memory", "assistant"]
compatibility:
  universal: true
---

# Session Initialization

Performs a structured initialization sequence when starting an agent-trace session: runs setup scripts, diagnoses memory health, loads context, and outputs a concise status report.

## When to Use

Trigger this skill when:
- User runs `/agent-trace`
- A new Claude Code session begins with no loaded context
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

spawn Claude 子 agent（`subagent_type: general-purpose`），主 AI 不读取 memory 文件或 PLAYBOOK.instance.md：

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
| Today is 1st or 16th | `date +%d` = 01 or 16 | 提醒 Follow-up 合作对象 |
| schedule.md has today as reminder date | grep today's date | Notify user of the event |
| Unprocessed `[boss-signal]` ≥5 | grep count from Step 3 | Show ⚠️ consolidation suggestion |
| `system/soul/PLAYBOOK.instance.md` >200 lines | `wc -l` | Suggest compact |

### Step 6: Output Status Report

Present a concise summary:

```
📝 AgentTrace 初始化完成 [YYYY-MM-DD]

记忆状态：✅ 正常 | ⚠️ <具体问题>
待办事项：N 项（含 M 项 Agent 任务）
今日日程：<reminders or 无>
周期任务：<triggered tasks or 无>
BOSS 信号：N 条 [⚠️ 建议整理] (if ≥5)
```

> 💡 知识地图已加载（system/INDEX.md）。任务执行中需要额外上下文时，先查 INDEX.md 对应分类，再按需 Read 具体文件，不要全量加载。

## Examples

### Normal Session Start

User runs `/agent-trace` on a weekday with healthy memory.

```
bash agent-trace/tools/skills/session-initialization/script/session-init.sh
→ Read /tmp/agent-trace-report.md
→ Load all context files in parallel
→ Check triggers: not Monday, not 1st, no reminders today

Output:
📝 AgentTrace 初始化完成 [2026-03-17]
记忆状态：✅ 正常
待办事项：3 项
今日日程：无
周期任务：无
BOSS 信号：2 条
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
→ Target: notes/reports/weekly/2026-W12-03-16.md
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/skills/session-initialization/script/session-init.sh` | Chains sub-scripts, writes `/tmp/agent-trace-report.md` |
| Script | `tools/skills/session-initialization/script/env-signal-scan.sh` | Extracts `[env-signal]` → PLAYBOOK.instance.md |
| Script | `tools/scripts/task-check.sh` | Checks todo.md and recurring.md |
| Script | `tools/skills/session-initialization/script/archive-memory.sh` | Archives memory/ files by age tiers |
| Script | `tools/scripts/sync-skills.sh` | Syncs tools/skills/ → ~/.claude/skills/ |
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
