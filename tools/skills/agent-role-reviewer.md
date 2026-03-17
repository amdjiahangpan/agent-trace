---
name: agent-role-reviewer
description: Use when spawning or guiding a reviewer agent for code review tasks. Includes trigger conditions, review checklist, and spawn commands.
metadata:
  author: agent-trace-project
  version: "1.0.0"
  category: agents
  tags: ["agent", "reviewer", "code-review"]
compatibility:
  universal: true
---

# skill: agent-role-reviewer

## 角色定位

Reviewer agent 负责代码审查：检查实现质量、安全性、可维护性。
适合 developer agent 完成实现后的审查阶段。

## 触发条件（满足任一则建议启动）

- Developer agent 完成实现并发送完成消息
- 任务在 todo.md 中标记为 `[agent:reviewer]`
- 用户说「帮我审查代码」「检查这个实现」

## 审查清单

- [ ] 功能是否符合需求描述
- [ ] 有无安全漏洞（注入、路径穿越等）
- [ ] 错误处理是否完善
- [ ] 测试是否充分（≥80% 覆盖关键路径）
- [ ] 代码风格是否符合 CRAFT.md 规范
- [ ] 有无过度设计（YAGNI 原则）

## 启动命令

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh \
  --title "审查：[被审查任务名]" \
  --role reviewer \
  --project agent-trace \
  --depends-on $PREV_TASK_ID)

AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh \
  --role reviewer \
  --task-id $TASK_ID)
```

## 输出格式

```
## 审查结果

### ✅ 通过项
- ...

### ⚠️ 建议改进
- ...

### ❌ 必须修复
- ...
```
