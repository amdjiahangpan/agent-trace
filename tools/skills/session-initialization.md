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
bash agent-trace/tools/scripts/session-init.sh
```

This chains sub-scripts in order: memory archive → skills sync → env-signal scan → task check → outputs `/tmp/agent-trace-report.md`.

Then read the report:
```bash
cat /tmp/agent-trace-report.md
```

### Step 2: env-signal Silent Scan

While reading memory files, extract lines matching `[env-signal]`:

```
Pattern: [env-signal] <description>
Action:  Append to system/soul/PLAYBOOK.instance.md under ## Known Environment Issues
```

**Why**: Environment fixes (SSL certs, tool paths, workarounds) must survive session boundaries. This scan runs silently before anything else.

### Step 3: Memory Health Diagnosis

Check 5 indicators in parallel:

| Indicator | Check | Healthy State |
|-----------|-------|---------------|
| Existence | Today's memory exists at `memory/YYYY-MM-DD.md` **or** `memory/YYYY-WNN/YYYY-MM-DD.md` | ✅ file found |
| Completeness | Today's memory has meaningful content | ✅ >10 lines |
| Recency | Yesterday's memory exists (either layout) | ✅ file found |
| Signal count | `[boss-signal]` lines across all `memory/*.md` | ✅ <5 unprocessed |
| Env coverage | `[env-signal]` lines processed into PLAYBOOK.instance.md | ✅ done |

> **Memory path layout**: Files may live in two locations — `memory/YYYY-MM-DD.md` (new/recent)
> or `memory/YYYY-WNN/YYYY-MM-DD.md` (archived by `archive-memory.sh` after 7 days).
> Always search both. The shared helper `find_memory_file()` in `scripts/lib/config.sh` handles this.

**Decision logic:**
- All healthy → Light refresh (display status only)
- Any unhealthy → Full initialization (create missing files, run all steps)

### Step 4: Load Context (Parallel)

**轻量刷新模式**（今日 memory 存在且有内容），并行读取：

1. `system/soul/BOSS.instance.md` — 用户画像和行为校准
2. `system/core/RULES.md` — AI 行为运行规则（替代 soul 文件全量加载）
3. `memory/YYYY-MM-DD.md` (today) — 今日工作日志，不存在则从模板创建
4. `memory/YYYY-MM-DD.md` (yesterday) — 昨日工作上下文
5. `tasks/todo.md` — 待处理任务
6. `tasks/recurring.md` — 周期任务触发表
7. `tasks/schedule.md` — 日程事件

**完整初始化模式**（首次 / memory 空白 / compaction 后），在以上 7 项基础上额外读取：

8. `system/soul/SOUL.md` — 完整工作哲学
9. `system/soul/IDENTITY.md` — 身份和职责
10. `system/soul/PLAYBOOK.md` — 标准工作流模板
11. `system/soul/PLAYBOOK.instance.md` — 个人 SOP 和已知环境问题
12. `system/soul/MEMORY.md` — 记忆系统协议

> 注：BOSS.instance.md 已在轻量层读取，完整初始化无需重复加载。

### Step 5: Check Periodic Triggers

After loading `tasks/recurring.md`, evaluate:

| Condition | Action |
|-----------|--------|
| Today is Monday | Remind: generate weekly report → `notes/reports/weekly/YYYY-WNN-MM-DD.md` |
| Today is 1st of month | Remind: generate monthly summary → `notes/reports/monthly/YYYY-MM.md` |
| Today is 1st or 16th | Remind: follow up with collaborators |
| A schedule.md entry has today as its reminder date | Notify user of the event |
| Unprocessed `[boss-signal]` count ≥5 | Show ⚠️ consolidation suggestion |
| `system/soul/PLAYBOOK.instance.md` >200 lines | Suggest compact |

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

## Examples

### Normal Session Start

User runs `/agent-trace` on a weekday with healthy memory.

```
bash agent-trace/tools/scripts/session-init.sh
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
→ Output: 📋 周报提醒：请生成本周 Agent 调研周报
→ Target: notes/reports/weekly/2026-W12-03-16.md
```

## Paired Script

| Layer | File | Role |
|-------|------|------|
| Script | `tools/scripts/session-init.sh` | Chains sub-scripts, writes `/tmp/agent-trace-report.md` |
| Script | `tools/scripts/env-signal-scan.sh` | Extracts `[env-signal]` → PLAYBOOK.instance.md |
| Script | `tools/scripts/task-check.sh` | Checks todo.md and recurring.md |
| Script | `tools/scripts/archive-memory.sh` | Archives memory/ files by age tiers |
| Script | `tools/scripts/sync-skills.sh` | Syncs tools/skills/ → ~/.claude/skills/ |
| **Skill** | `tools/skills/session-initialization.md` | **Defines WHEN to trigger and HOW to decide** |

The Script handles file system operations; the Skill provides the decision logic and sequencing.
