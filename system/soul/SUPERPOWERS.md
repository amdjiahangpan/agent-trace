# SUPERPOWERS.md - Superpowers × ECC 集成指南

> **按需加载**：处理开发任务、调用 Superpowers skills 时读取本文件。
> 安装方式：`/plugin install superpowers@superpowers-marketplace`

---

## 一句话定位

| 插件 | 角色 | 管什么 |
|------|------|-------|
| **Superpowers** | 流程守卫 | 7 阶段强制工作流，防止 AI 跳步走捷径 |
| **ECC** | 能力执行层 | 13 agents + 56+ skills，提供专业执行能力 |

两者**分层互补**，不冲突，不需要禁用任何一方。

---

## Superpowers Skills 完整列表

| Skill | 何时触发 |
|-------|---------|
| `superpowers:using-superpowers` | 任意会话开始，建立 skill 调用习惯 |
| `superpowers:brainstorming` | **任何**创意工作或功能需求开始前（必须） |
| `superpowers:writing-plans` | 有需求/规格时，动代码前 |
| `superpowers:using-git-worktrees` | 开始功能开发，需要隔离环境 |
| `superpowers:executing-plans` | 有写好的计划，进入执行阶段 |
| `superpowers:test-driven-development` | 写任何实现代码前 |
| `superpowers:subagent-driven-development` | 当前会话内并行执行多个独立任务 |
| `superpowers:dispatching-parallel-agents` | 2+ 独立任务，无共享状态 |
| `superpowers:systematic-debugging` | 遇到 bug / 测试失败 / 异常行为 |
| `superpowers:requesting-code-review` | 完成实现或主要功能后 |
| `superpowers:receiving-code-review` | 收到 review 反馈，准备实施建议时 |
| `superpowers:verification-before-completion` | 声称"完成"/"通过"/"修复"前 |
| `superpowers:finishing-a-development-branch` | 所有测试通过，准备合并/PR |
| `superpowers:writing-skills` | 创建/编辑/验证 skills |

---

## Superpowers vs ECC 功能映射

| 功能 | Superpowers | ECC 对应 |
|------|-------------|---------|
| 需求精化 | `brainstorming`（苏格拉底对话） | planner agent |
| 实现规划 | `writing-plans`（2-5min 粒度拆分） | `/plan` |
| 工作区隔离 | `using-git-worktrees` | bg-agents 的 `--worktree` 参数 |
| TDD | `test-driven-development`（强制 RED-GREEN） | `/tdd` + tdd-guide agent |
| 当前会话并行 | `subagent-driven-development` | ECC Task 工具（前台 agent） |
| 后台异步并行 | `dispatching-parallel-agents` | bg-agents via `agent-spawn.sh` |
| Debug | `systematic-debugging` | build-error-resolver agent |
| 代码审查 | `requesting-code-review` | code-reviewer agent |
| 安全审查 | — | security-reviewer agent + `/security-scan` |
| 验收 | `verification-before-completion`（必须运行命令取证） | `/e2e` + `/security-scan` |
| 收尾 | `finishing-a-development-branch` | `/update-docs` |

---

## 关键差异点

### 1. `using-superpowers` vs `/claude-assistant`

- `using-superpowers`：建立 Skill 工具调用习惯（meta 行为）
- `/claude-assistant`：加载 Boss 上下文、记忆、日程（业务初始化）
- **结论**：不冲突，`/claude-assistant` 已覆盖会话初始化，`using-superpowers` 的行为模式已内化到 SOUL.md

### 2. Superpowers `subagent-driven-development` vs bg-agents

| | Superpowers subagent | bg-agents (tmux) |
|---|---|---|
| **运行方式** | Task 工具，当前会话内同步 | claude --print，tmux 后台异步 |
| **适合** | < 30min，需实时结果 | > 30min，无需实时交互 |
| **通信** | 直接返回结果 | JSONL 消息队列 |

### 3. `verification-before-completion` 的核心约束

> **声称完成前必须运行验证命令并展示真实输出。** 禁止声称"测试通过"但不展示证据。

对应 ECC 的 `verification-loop` skill，两者叠加：先跑 Superpowers 验证门控，再用 ECC 工具做深度扫描。

---

## Boss 偏好适配

对 Superpowers 的适配策略：

| Superpowers 行为 | 适配方案 |
|-----------------|---------|
| `brainstorming`（苏格拉底对话可能很长） | 需求明确时可精简对话，但不跳过 |
| `writing-plans`（强制写计划文件） | 保留，计划文件即证据 |
| `verification-before-completion` | 强制保留，展示命令输出作为完成证据 |

---

## 集成后的完整开发流程

```
用户说"实现功能X"
    │
    ├─ 简单/需求清晰 → 直接走 ECC 快速路径
    │      /plan → /tdd → /code-review → /e2e → /update-docs
    │
    └─ 复杂/需求模糊 → Superpowers + ECC 完整路径
           superpowers:brainstorming
               ↓
           superpowers:writing-plans  +  planner agent
               ↓
           superpowers:using-git-worktrees
               ↓
           superpowers:test-driven-development  +  /tdd
               ↓
           [并行任务？]
               ├─ 当前会话 → superpowers:subagent-driven-development
               └─ 后台异步 → bg-agents via agent-spawn.sh
               ↓
           superpowers:requesting-code-review  +  code-reviewer agent
               ↓
           superpowers:verification-before-completion  +  /security-scan
               ↓
           superpowers:finishing-a-development-branch  +  /update-docs
```

---

*安装来源：obra/superpowers-marketplace | 2026-03-02 集成*
