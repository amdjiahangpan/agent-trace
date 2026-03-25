---
name: agent-role-researcher
description: Use when spawning or guiding a researcher agent for investigation and analysis tasks — researching tools, summarizing findings, producing reports.
metadata:
  author: agent-trace-project
  version: "2.0.0"
  category: agent-roles
  tags: ["agent", "researcher", "investigation", "reports"]
compatibility:
  universal: true
---

# Agent Role: Researcher

A researcher agent performs structured investigation and analysis: searching for tools, comparing approaches, synthesizing findings, and producing structured Markdown reports. It does not modify code or create commits.

## When to Use

Spawn a researcher agent when any of the following apply:
- Task uses keywords like "调研" / "比较" / "找工具" / "评估方案" / "分析"
- Task is tagged `[agent:researcher]` in `tasks/todo.md`
- It is Monday and the weekly report needs to be generated
- User says "帮我调研" / "找找有没有" / "比较一下这几个方案"

Do NOT spawn when:
- The answer is already known or can be retrieved in under 5 minutes
- Task requires code modification (use developer role instead)
- Task is a quick lookup (answer directly without spawning an agent)

## Instructions

### Step 1: Create the Research Task

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "调研：<主题>" \
  --role researcher \
  --project agent-trace)
```

Include in the task description:
- Research question (what needs to be answered)
- Scope and constraints (e.g., "限 2026 年发布的工具")
- Expected output format and destination path
- Deadline if applicable

### Step 2: Spawn the Agent

```bash
AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role researcher \
  --task-id $TASK_ID)
```

### Step 3: Monitor and Retrieve Report

```bash
# Monitor progress
bash agent-trace/tools/scripts/agent-monitor.sh --watch

# Read completion message and report location
bash agent-trace/tools/scripts/agent-message.sh list-unread
```

### Agent Research Workflow (what the agent does)

1. Read task from inbox, identify the research question and output path
2. Search using available tools (brave-search MCP, WebSearch, WebFetch)
3. Read relevant project documentation and existing notes
4. Organize findings into structured sections
5. Write the final report to the designated output path
6. Write completion message to outbox with report path and key findings summary

### Capabilities

| Capability | Available |
|-----------|-----------|
| Web search (brave-search MCP / WebSearch) | Yes |
| Read project docs and code | Yes |
| Generate structured Markdown reports | Yes |
| Write to `notes/reports/` directory | Yes |
| Modify code files | No |
| Git commit | No |

### Report Output Paths

Choose path using this decision tree:

```
Was this triggered by session-init on Monday?
  → Yes: notes/reports/weekly/YYYY-WNN-MM-DD.md

Was this triggered by session-init on the 1st of the month?
  → Yes: notes/reports/monthly/YYYY-MM.md

All other cases (user request, ad-hoc research, chained from another task):
  → notes/reports/adhoc/YYYY-MM-DD-<topic>.md
```

| Report Type | Output Path |
|------------|-------------|
| Weekly summary (Monday trigger) | `notes/reports/weekly/YYYY-WNN-MM-DD.md` |
| Monthly summary (1st of month) | `notes/reports/monthly/YYYY-MM.md` |
| Topic-specific research | `notes/reports/adhoc/YYYY-MM-DD-<topic>.md` |

### Report Structure Template

```markdown
# <Report Title>

**Date:** YYYY-MM-DD
**Type:** weekly / monthly / adhoc
**Question:** <the research question answered>

## Executive Summary
2–3 sentence overview of key findings.

## Findings

### <Section 1>
...

### <Section 2>
...

## Comparison (if applicable)

| Tool/Option | Pros | Cons | Verdict |
|------------|------|------|---------|
| ...        | ...  | ...  | ...     |

## Recommendation
Clear, actionable conclusion.

## Sources
- [Title](URL)
- ...
```

## Examples

**Ad-hoc tool research:**

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "调研：Python 任务队列库对比（Celery vs RQ vs Dramatiq）" \
  --role researcher \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role researcher \
  --task-id $TASK_ID)

bash agent-trace/tools/scripts/agent-monitor.sh --watch
# Report written to: notes/reports/adhoc/2026-03-17-task-queue-libs.md
```

**Monday weekly report (auto-triggered by /agent-trace):**

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "周报：2026-W12 Agent 调研汇总" \
  --role researcher \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role researcher \
  --task-id $TASK_ID)
# Report written to: notes/reports/weekly/2026-W12-03-16.md
```

**Research feeding into implementation (chained tasks):**

```bash
# First: research the best approach
TASK_RES=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "调研：shell 脚本单元测试框架" \
  --role researcher \
  --project agent-trace)

# Then: implement based on research findings
TASK_DEV=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "实现：为 queue-init.sh 添加 bats 测试" \
  --role developer \
  --project agent-trace \
  --depends-on $TASK_RES)

bash agent-trace/tools/scripts/agent-spawn.sh --role researcher --task-id $TASK_RES
bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

## Paired Scripts

| Script | Purpose |
|--------|---------|
| `agent-trace/tools/scripts/queue-init.sh` | Create and enqueue the research task |
| `agent-trace/tools/scripts/agent-spawn.sh` | Spawn the researcher agent |
| `agent-trace/tools/scripts/agent-monitor.sh` | Monitor research progress |
| `agent-trace/tools/scripts/agent-message.sh` | Read the report location from outbox |
