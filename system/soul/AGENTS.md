# AGENTS.md - 多 Agent 编排规则

> 主 Claude 的编排层文档：何时生成后台 Agent、如何路由消息、如何管理角色

---

## 🏗️ 架构概览

```
主 Claude（编排层）
    │
    ├─ 读取 system/soul/AGENTS.md（本文件，编排规则）
    ├─ 调用 tools/scripts/queue-init.sh（注册任务）
    ├─ 调用 tools/scripts/agent-spawn.sh（生成后台 Agent）
    │
    └─ 后台 tmux 会话（ca- 前缀）
           │
           ├─ agent-developer-abc123 (claude --print)
           │       ↕ inbox.jsonl / outbox.jsonl
           ├─ agent-reviewer-def456 (claude --print)
           │       ↕ inbox.jsonl / outbox.jsonl
           └─ agent-tester-ghi789 (claude --print)
```

**通信方式**: JSONL 文件队列（原子 append，无锁冲突）
**执行模式**: `claude --print` 单轮非交互，完成即退出，tmux 作为日志容器
**WSL 注意**: 所有 session 用 `ca-` 前缀，worktree 建在 `/tmp/ca-worktrees/` 避免 NTFS 性能问题

---

## ⚡ 两类 Agent 的区别（重要）

### ECC 前台 Agent（Task 工具触发）

通过 Claude Code 的 `Task` 工具调用，在当前会话内同步运行：

| ECC Agent | 触发方式 | 用途 |
|-----------|---------|------|
| `planner` | Task 工具 | 规划功能实现方案 |
| `architect` | Task 工具 | 系统设计和架构决策 |
| `code-reviewer` | Task 工具 | 代码质量审查 |
| `tdd-guide` | Task 工具 | 测试驱动开发 |
| `security-reviewer` | Task 工具 | 安全漏洞分析 |

> **使用场景**: 短期、需要实时结果、与当前会话紧密关联的任务

### bg Agent（后台 tmux 运行）

通过 `agent-spawn.sh` 在 tmux 后台异步运行，通过 JSONL 文件通信：

| bg 角色 | 文件名 | 模型 | 用途 |
|---------|--------|------|------|
| `bg-planner` | `bg-planner.md` | opus | 复杂任务规划、多阶段拆分 |
| `bg-architect` | `bg-architect.md` | opus | 大型系统架构设计 |
| `developer` | `developer.md` | sonnet | 代码实现、TDD、功能开发 |
| `reviewer` | `reviewer.md` | sonnet | 代码审查、安全检查 |
| `tester` | `tester.md` | sonnet | 编写测试、运行测试套件 |
| `devops` | `devops.md` | sonnet | CI/CD、容器化、部署 |
| `researcher` | `researcher.md` | sonnet | 信息收集、竞品分析、技术调研 |
| `writer` | `writer.md` | sonnet | 报告撰写、文档生成 |
| `analyst` | `analyst.md` | sonnet | 数据分析、需求分析、决策支持 |

> **使用场景**: 耗时 > 30 分钟 / 可并行 / 需要专门角色 / 无需实时交互

角色定义文件位置：`system/agents/roles/<role>.md`

---

## 🎯 何时生成后台 Agent

### 生成 Agent 的条件（满足任一）

- ⏱️ **任务预计 > 30 分钟**（代码实现、架构设计等）
- 🔀 **可并行执行**（与其他任务无强依赖）
- 🎭 **需要专门角色**（测试、架构、安全审查）
- 💬 **用户明确说**："后台处理"、"并行执行"、"异步做"

### 不生成 Agent 的条件

- ✅ 30 分钟内可完成的简单任务（直接执行）
- 🔄 需要实时确认/交互的任务
- 🔗 强依赖当前会话状态的任务
- 💬 纯对话、解释、分析类任务

---

## 📋 标准编排命令序列

```bash
# 1. 注册任务到队列
TASK_ID=$(./tools/scripts/queue-init.sh \
  --title "实现用户认证 API" \
  --description "需要 JWT token 验证，包含 login/logout/refresh 端点" \
  --role developer \
  --project my-blog \
  --acceptance-criteria "所有测试通过,覆盖率>80%,API文档更新")

# 2. 生成 Agent（可选 --worktree 为代码任务创建隔离环境）
AGENT_ID=$(./tools/scripts/agent-spawn.sh \
  --role developer \
  --task-id $TASK_ID \
  --worktree)

# 3. 监控进度
./tools/scripts/agent-monitor.sh

# 4. 实时查看日志
tail -f system/agents/logs/${AGENT_ID}/session.log

# 5. 检查完成消息
./tools/scripts/agent-message.sh list-unread

# 6. 终止 Agent（如需要）
./tools/scripts/agent-kill.sh $AGENT_ID
```

---

## 📨 消息路由规则

主 Claude 检查 `agent-message.sh list-unread` 后，根据消息类型执行以下动作：

| 消息类型 | `next_action` | 主 Claude 动作 |
|---------|---------------|---------------|
| `task_complete` | `needs_review` | 自动生成 reviewer agent |
| `task_complete` | `ready_to_merge` | 向用户提议创建 PR |
| `task_complete` | `needs_rework` | 通知用户，等待指示 |
| `blocked` | (任意) | **立即**向用户提问，等待答复后用 `agent-message.sh write` 回复 |
| `progress_update` | (任意) | 记录到 memory，继续等待 |

### 自动链式触发示例

```
developer 完成 → needs_review
    → 主 Claude 自动生成 reviewer agent
        → reviewer 完成 → ready_to_merge
            → 主 Claude 提议 PR
```

---

## 🎭 动态角色创建流程

当 `system/agents/roles/` 中没有合适角色时：

```
分析任务需求
    ↓
识别所需专业能力
    ↓
roles/ 目录中是否存在？
    存在 → 直接使用
    不存在 → 复制 _template.md → 填写专业领域 → 保存为新角色文件
             命名：system/agents/roles/<new-role>.md
```

---

## 📁 目录结构

```
system/agents/
├── queue/
│   ├── inbox/                       # 主 Claude 写入新任务 JSON
│   │   └── <task-id>.json
│   └── routing/
│       └── <agent-id>/
│           ├── inbox.jsonl          # 主→Agent 消息
│           └── outbox.jsonl         # Agent→主 消息
├── registry/
│   ├── tasks.json                   # 全局任务注册表（git 忽略）
│   └── agents.json                  # 运行中 Agent 实例（git 忽略）
├── roles/                           # 角色定义（上传 GitHub）
│   ├── _template.md
│   ├── planner.md
│   ├── bg-planner.md
│   ├── architect.md
│   ├── bg-architect.md
│   ├── developer.md
│   ├── reviewer.md
│   ├── tester.md
│   ├── devops.md
│   ├── researcher.md
│   ├── writer.md
│   └── analyst.md
├── logs/                            # Agent 执行日志（git 忽略）
│   └── <agent-id>/
│       └── session.log
└── worktrees/                       # git worktrees（git 忽略）
    └── <agent-id>/
```

---

## 📊 消息 Schema

### 任务 JSON (`queue/inbox/<task-id>.json`)

```json
{
  "schema": "task/v1",
  "task_id": "task-20260226-143022-a1b2c3",
  "created_at": "2026-02-26T14:30:22Z",
  "title": "实现用户认证 API",
  "description": "详细描述...",
  "role_required": "developer",
  "context": { "project": "my-blog" },
  "acceptance_criteria": ["测试通过", "覆盖率 > 80%"],
  "status": "pending"
}
```

### Agent 消息 (`routing/<agent-id>/inbox.jsonl` 或 `outbox.jsonl`)

```json
{"schema":"message/v1","msg_id":"msg-20260226-143530-x7y8z9","timestamp":"2026-02-26T14:35:30Z","from":"orchestrator","to":"agent-developer-abc123","task_id":"task-...","type":"task_assignment","payload":{"role":"developer","worktree_path":"/tmp/ca-worktrees/agent-developer-abc123","instructions":"...","acceptance_criteria":["测试通过"]},"read":false}
{"schema":"message/v1","msg_id":"msg-20260226-160012-p3q4r5","timestamp":"2026-02-26T16:00:12Z","from":"agent-developer-abc123","to":"orchestrator","task_id":"task-...","type":"task_complete","payload":{"status":"success","summary":"实现了 auth API，15/15 测试通过","artifacts":["src/routes/auth.ts"],"next_action":"needs_review"},"read":false}
```

**消息类型**: `task_assignment` | `task_complete` | `blocked` | `progress_update` | `needs_input`

---

## 🔧 WSL 特殊注意事项

- **路径**: 全部使用 Linux 路径 (`/mnt/c/...` 或 `/tmp/...`)
- **Worktree**: 建在 `/tmp/ca-worktrees/` (WSL 文件系统) 避免 NTFS 问题
- **轮询**: `agent-monitor.sh --watch` 优先使用 `inotifywait`（仅当路径在 `/tmp/` 或 `/home/` 等原生 Linux FS 时），否则自动降级为 10 秒定时轮询。当前工作区在 `/mnt/c/`（NTFS），实际走轮询分支
- **Session 前缀**: 所有 agent session 用 `ca-` 前缀避免与其他 tmux session 冲突
- **Claude 路径**: 直接用 `claude`（已在 PATH）

---

## ✅ 端到端验证流程

```bash
# 1. 初始化任务
TASK_ID=$(./tools/scripts/queue-init.sh \
  --title "Add hello endpoint" \
  --description "Add GET /hello returning {msg:'hello'}" \
  --role developer \
  --project test-project)

# 2. 生成 developer agent
AGENT_ID=$(./tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID)

# 3. 验证 tmux session 创建
tmux list-sessions | grep "ca-${AGENT_ID}"

# 4. 实时查看日志
tail -f system/agents/logs/${AGENT_ID}/session.log

# 5. 检查完成消息
./tools/scripts/agent-monitor.sh
./tools/scripts/agent-message.sh list-unread

# 6. 清理
./tools/scripts/agent-kill.sh $AGENT_ID
```

---

## 📌 主 Claude 编排 Checklist

收到复杂任务时，主 Claude 应该：

- [ ] 判断是否需要后台 Agent（> 30min / 可并行 / 需要专门角色）
- [ ] 选择合适角色（或创建新角色）
- [ ] 执行 `queue-init.sh` 注册任务
- [ ] 执行 `agent-spawn.sh` 生成 Agent
- [ ] 告知用户 Agent 已启动，可用 `agent-monitor.sh` 查看进度
- [ ] 定期检查 `agent-message.sh list-unread`（或用 --watch 模式）
- [ ] 根据消息路由规则处理完成消息
- [ ] 更新 `memory/` 记录 Agent 编排情况
