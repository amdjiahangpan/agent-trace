---
name: boss-signal-protocol
description: Use when observing user preferences, habits, or corrections during a session (record as boss-signal in daily memory), or when user says "整理 BOSS" or ≥5 unprocessed signals are detected (consolidate to BOSS.instance.md).
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: workflow
  tags: ["boss", "signal", "memory", "user-profile"]
compatibility:
  universal: true
---

# Boss Signal Protocol

Maintains a living user profile by silently tagging behavioral observations during sessions, then periodically consolidating them into `BOSS.instance.md`. The two-phase design (tag → consolidate) prevents noise from polluting the profile while ensuring real patterns are captured.

## When to Use

**Phase 1 — Tag (during any session):**
- Boss explicitly states a preference, habit, or background fact
- Boss corrects AI behavior and explains the reason
- Same behavior repeats across 2+ sessions (pattern confirmed)

**Phase 2 — Consolidate (batch trigger, any one suffices):**
- User says "整理 BOSS" / "更新 BOSS 画像" / "整理用户偏好"
- `/agent-trace` detects ≥5 unprocessed `[boss-signal]` entries
- More than 7 days since last consolidation

## Instructions

### Phase 1: Tagging a Signal

Append a single line to today's `memory/YYYY/YYYY-QN/YYYY-WNN/YYYY-MM-DD.md`:

```
[boss-signal] <type> | <observation>
```

**Signal type decision table:**

| Type | Criterion | Example |
|------|-----------|---------|
| `明确` | Boss directly states a preference or fact | "我以后都用 TypeScript" |
| `隐式` | Boss corrects AI and explains the reason | "太啰嗦了，直接给结论" |
| `模式` | Same behavior observed across 2+ separate sessions | Consistently works late at night |

**Do NOT tag:**
- Task execution details with no personal preference signal
- Single unexplained rejections (no reason given = no signal)
- Pure speculation with no observable evidence

### Phase 2: Consolidating Signals

Run when any consolidation trigger is met:

**Step 1 — Collect all signals:**
```bash
grep -r "\[boss-signal\]" agent-trace/memory/
```

**Step 2 — Extract cross-session patterns:**
- Single-session observations: note for future confirmation, do not elevate to profile
- Repeated observations (2+ sessions): eligible for profile update

**Step 3 — Update `system/soul/BOSS.instance.md`:**
- Match each signal to an existing dimension → append or revise
- No matching dimension found → add to the appropriate section
- Update the "上次整理" date at the top of the file

**Step 4 — Write consolidation record to today's memory:**
```
整理了 BOSS.instance.md，涉及 N 条信号，变更：[新增/更新/删除了哪些维度]
```

**Step 5 — Update `tasks/recurring.md`** system-maintenance execution log.

**Step 6 — Output change summary to user** (new / updated / removed dimensions).

### Signal Count Check

"Unprocessed" means `[boss-signal]` entries added **after the last consolidation date**.

```bash
# 1. Find the last consolidation date (recorded in BOSS.instance.md header)
grep "上次整理" agent-trace/system/soul/BOSS.instance.md

# 2. Count boss-signal entries in memory files dated AFTER that date
# (task-check.sh does this automatically and reports the count at session start)
grep -r "\[boss-signal\]" agent-trace/memory/ | wc -l
```

**How session-init.sh detects the threshold:**
`task-check.sh` counts all `[boss-signal]` lines across `memory/` and compares against the
last consolidation date in `BOSS.instance.md`. When count ≥5, it outputs the ⚠️ warning shown
in the status report. No manual counting needed — the count appears automatically at `/agent-trace`.

## Examples

**Tagging during a session:**

User says: "以后写代码先给我架构图，再给实现。"

Append to `memory/2026/2026-Q1/2026-W12/2026-03-17.md`:
```
[boss-signal] 明确 | 写代码前先给架构图，再给实现步骤
```

**Tagging a correction:**

User says: "你回复太长了，我只需要结论和关键步骤。"

Append to `memory/2026/2026-Q1/2026-W12/2026-03-17.md`:
```
[boss-signal] 隐式 | 回复风格：简洁，只给结论和关键步骤，去掉背景铺垫
```

**Consolidation output (shown to user):**

```
BOSS.instance.md 整理完成（2026-03-17）

涉及信号：7 条
变更摘要：
  新增：工作风格 > 代码交付顺序（先架构图后实现）
  更新：沟通风格 > 回复长度（简洁，结论优先）
  无删除
```

## Paired Script

No dedicated script. AI reads and writes files directly using Read and Edit tools.

**Key files:**
- Tag target: `agent-trace/memory/YYYY/YYYY-QN/YYYY-WNN/YYYY-MM-DD.md` (today's date)
- Consolidation target: `agent-trace/system/soul/BOSS.instance.md`
- Signal source: all files under `agent-trace/memory/`

**Critical constraint:** `BOSS.instance.md` must NOT be modified during Phase 1 (tagging). Only Phase 2 (consolidation) may write to it.
