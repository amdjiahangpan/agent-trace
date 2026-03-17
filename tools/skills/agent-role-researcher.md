---
name: agent-role-researcher
description: Use when spawning or guiding a researcher agent for investigation and analysis tasks — researching tools, summarizing findings, producing reports.
metadata:
  author: agent-trace-project
  version: "1.0.0"
  category: agents
  tags: ["agent", "researcher", "analysis"]
compatibility:
  universal: true
---

# skill: agent-role-researcher

## 角色定位

Researcher agent 负责调研和分析：搜索工具、比较方案、生成报告。
适合需要收集外部信息、不需要改代码的探索性任务。

## 触发条件（满足任一则建议启动）

- 任务涉及「调研」「比较」「找工具」「评估方案」
- 任务在 todo.md 中标记为 `[agent:researcher]`
- 周一触发的周报生成任务

## 能力范围

- ✅ Web 搜索（需 brave-search MCP 或 WebSearch）
- ✅ 读取项目文档和代码
- ✅ 生成结构化报告（Markdown）
- ✅ 写入 notes/reports/ 目录
- ❌ 不修改代码文件
- ❌ 不做 git commit

## 启动命令

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "调研：[主题]" \
  --role researcher \
  --project agent-trace)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role researcher \
  --task-id $TASK_ID)
```

## 报告输出路径

- 周报：`notes/reports/weekly/YYYY-WNN-MM-DD.md`
- 月报：`notes/reports/monthly/YYYY-MM.md`
- 专题调研：`notes/reports/adhoc/YYYY-MM-DD-<主题>.md`
