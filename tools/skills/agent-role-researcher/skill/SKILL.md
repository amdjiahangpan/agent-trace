---
name: agent-role-researcher
description: Use when a research-oriented agent should investigate options, gather sources, or produce a structured report.
metadata:
  author: agent-trace-project
  version: "3.0.0"
  category: agent-roles
  tags: ["agent", "researcher", "investigation", "reports"]
compatibility:
  universal: true
---

# Agent Role: Researcher

A researcher-oriented agent performs investigation and synthesis work: searching for tools, comparing approaches, gathering references, and drafting structured findings.

## When to Use

Use or spawn a researcher-style agent when:
- The task is mainly 调研 / 比较 / 分析
- You need multiple sources gathered and summarized
- The result is better as a short report or recommendation
- The work is mostly read/search/summarize rather than edit code

Do not use it when:
- The answer is a quick lookup
- The task is mainly implementation
- The task requires continuous user decisions

## What to Provide

When delegating, provide:
- The research question
- Scope and constraints
- Preferred output format
- Expected destination path if a report should be written

## Expected Output

A researcher-style agent should usually return:
- Executive summary
- Key findings
- Recommendation or comparison
- Source list

## Common Output Paths

Depending on the scenario, research outputs may go to:
- `notes/reports/adhoc/`
- `notes/reports/weekly/`
- `notes/reports/monthly/`

## Notes

This skill describes when to use a researcher-oriented agent role. It does not assume a fixed background queue, inbox/outbox files, or tmux-based runtime.
