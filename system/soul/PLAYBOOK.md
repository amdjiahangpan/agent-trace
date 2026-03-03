# PLAYBOOK.md - 标准工作流

> 剧本 / 操作手册 - 日常工作流程和最佳实践

---

## 🚀 First-Time Startup（首次启动检查）

当用户首次启动或说"初始化"时，使用 scripts/ 工具自动初始化：

### 自动初始化流程

**触发条件**：
- 用户说"初始化" / "初始化工作区" / "首次设置"
- 用户说标准初始化提示语
- 检测到核心目录缺失

**执行操作**：
```bash
# 调用初始化脚本
./scripts/init-workspace.sh
```

**脚本会自动**：
- 创建 ./projects/, ./notes/, ./tasks/, ./memory/ 等核心目录
- 从 ./system/templates/tasks-init/ 初始化 ./tasks/ 目录
- 验证 ./system/templates/ 和 soul/ 存在

### 初始化响应模板

```markdown
✅ 工作区初始化完成！

已创建目录结构：
- ./projects/ - 项目管理文档
- ./notes/ - 笔记管理（daily, learning, meetings, ideas）
- ./tasks/ - 任务追踪（已从模板初始化）
- ./memory/ - 会话记忆（自动管理）

我的身份：
- Name: 个人助理 (Personal Assistant)
- Vibe: 专业、高效、贴心
- Emoji: 🤖

我的职责：
1. 项目管理协助 - 组织和追踪多个项目
2. 知识管理 - 记录笔记和学习
3. 任务执行 - 开发、审查、测试
4. 持续学习 - 学习工作模式

准备就绪！有什么可以帮您？🚀
```

---

## 🔧 Scripts 使用指南

工作区提供了自动化脚本（scripts/），Claude 应根据用户需求自动调用，**不要告诉用户手动运行**。

### 可用脚本

| 用户请求 | 调用脚本 | 示例 |
|---------|---------|------|
| "初始化" / "初始化工作区" | `./scripts/init-workspace.sh` | 首次使用 |
| "创建项目 XXX" | `./scripts/new-project.sh XXX` | 创建项目管理文档 |
| "备份工作区" | `./scripts/backup.sh` | 备份所有数据 |
| "清理临时文件" | `./scripts/clean.sh` | 清理 .tmp, .log 等 |
| "创建今天的笔记" | `./scripts/daily-note.sh` | 创建每日笔记 |
| "查看工作区状态" | `./scripts/stats.sh` | 显示统计信息 |
| "生成报告" / "写报告" | 直接生成到 `./notes/reports/` | 见下方报告规则 |
| "查看 Agent 全局状态" | `./scripts/status.sh` | Dashboard（推荐入口） |
| "创建后台任务" | `./scripts/queue-init.sh --title "..." --role developer --project myapp` | 创建并注册任务 |
| "生成 Agent" | `./scripts/agent-spawn.sh --role developer --task-id $TASK_ID` | 启动 tmux Agent |
| "监控 Agent" | `./scripts/agent-monitor.sh [--watch]` | 实时监控状态 |
| "查看未读消息" | `./scripts/agent-message.sh list-unread` | 读取 Agent 汇报 |
| "终止 Agent" | `./scripts/agent-kill.sh $AGENT_ID` | 优雅终止 |

### 使用原则

1. **自动调用** - 不要告诉用户"请运行 ./scripts/xxx.sh"
2. **简化响应** - 不要暴露脚本路径，直接告知结果
3. **智能提取** - 从用户自然语言中提取参数
4. **友好错误** - 脚本失败时提供友好提示

**详细说明**: 参考 [scripts/README.md](../scripts/README.md)

---

## 🌱 Skill → 脚本沉淀指南

> 当 AI 反复完成同一类操作，就该把它固化为脚本，供下次直接调用。

### 沉淀时机：满足任意一条即触发

| 条件 | 示例 |
|------|------|
| **重复 3 次以上**：同一类操作在不同会话/任务中重复出现 | 每次都手写 Agent 状态检测逻辑 |
| **多步骤、易出错**：超过 5 个步骤且步骤间有依赖 | 创建任务 → 注册 → 分配 → 监控 |
| **有参数模板**：每次只改少数参数，其余固定 | `--role developer --project $NAME` |
| **跨脚本共享**：两个以上脚本有相同的内联逻辑 | tmux 存活检测在 monitor 和 status 中重复 |

### 判断类型：脚本 vs Python 模块

| 适合封装为 Shell 脚本 | 适合封装为 Python 模块（`scripts/lib/`） |
|----------------------|----------------------------------------|
| 面向用户的操作入口（用户直接运行） | 纯逻辑，供多个脚本调用 |
| 需要调用外部命令（tmux, git, claude） | 文件读写、JSON 处理、状态计算 |
| 参数简单（`--role`, `--task-id`） | 需要数据结构、循环、异常处理 |
| 示例：`queue-init.sh`, `agent-spawn.sh` | 示例：`lib/messages.py`, `lib/agent_status.py` |

### 沉淀步骤

```
1. 识别重复模式
   观察到"我刚才写的这段代码/命令，上次也写过" → 记录下来

2. 提取公共部分
   找出每次变化的参数（→ 脚本参数）和不变的骨架（→ 脚本主体）

3. 选择封装形式
   用户操作入口 → scripts/*.sh
   共享逻辑 → scripts/lib/*.py（提供 CLI 接口供 shell 调用）

4. 添加到 PLAYBOOK 的"可用脚本"表
   | 用户请求 | 调用脚本 | 示例 |
   更新上方的 Scripts 使用指南，让 AI 知道何时自动调用

5. 验证方式
   - 单独运行新脚本，确认输出符合预期
   - 在原使用场景中替换内联代码，确认功能不变
```

### 已沉淀的模式（参考示例）

| 原始重复模式 | 沉淀结果 | 消除了什么 |
|-------------|---------|-----------|
| tmux has-session + returncode 检查 | `lib/agent_status.py:is_agent_alive()` | agent-monitor.sh + status.sh 中各一份 |
| outbox 文件 mtime 超时判断 | `lib/agent_status.py:is_agent_stalled()` | 同上 |
| JSONL 逐行读取 + json.loads + read 字段过滤 | `lib/messages.py:read_messages()` | agent-monitor.sh, status.sh, agent-message.sh |
| 写 JSONL 后 rename 原子操作 | `lib/messages.py:mark_all_read()` | 崩溃安全写入 |
| random hex suffix 生成 | `lib/config.sh:generate_id_suffix()` | queue-init.sh, agent-spawn.sh |
| fcntl.flock 包裹 JSON 注册表写操作 | `lib/registry.py` | agent-spawn.sh, agent-kill.sh |

---

## 🔄 Development Workflow（标准开发流程）

> Superpowers 提供流程框架，ECC 提供执行能力，两层叠加使用。

### 完整流程（新功能）

| 阶段 | Superpowers Skill | ECC 执行 |
|------|-------------------|---------|
| 1. 需求精化 | `superpowers:brainstorming` | — |
| 2. 拆解计划 | `superpowers:writing-plans` | planner agent |
| 3. 隔离环境 | `superpowers:using-git-worktrees` | — |
| 4. TDD 开发 | `superpowers:test-driven-development` | `/tdd` + tdd-guide agent |
| 5. 子代理并行 | `superpowers:subagent-driven-development` | bg-agents via agent-spawn.sh |
| 6. 代码审查 | `superpowers:requesting-code-review` | code-reviewer agent |
| 7. 验收确认 | `superpowers:verification-before-completion` | `/security-scan` + `/e2e` |
| 8. 收尾合并 | `superpowers:finishing-a-development-branch` | `/update-docs` |

### 快速参考（ECC only，简单任务）

```bash
1. /plan "功能描述"        # planner agent 规划实现
2. /tdd                     # TDD 开发（测试先行）
3. /code-review             # 代码审查
4. /security-review         # 安全审查（如需要）
5. /e2e                     # E2E 测试
6. /update-docs             # 更新文档
```

> 任务 < 30min 且需求清晰时，可跳过 Superpowers 直接走 ECC 快速路径。

---

## 📅 Daily Workflow（每日工作流）

### 早上
- 创建/打开今天的笔记（`./notes/daily/YYYY-MM-DD.md`）
- 查看优先任务（`./tasks/todo.md`）

### 工作中
- 添加任务到 `./tasks/todo.md`
- 记录想法到 `./notes/ideas/`
- 更新项目进度 `./projects/<name>/progress.md`

### 晚上
- 总结今天的工作到 daily 笔记
- 标记完成的任务（移到 `./tasks/done.md`）

### 会话结束
- **自动创建/更新** `./memory/YYYY-MM-DD.md`
- 记录主要任务、修改的文件、重要决策

---

## 📝 Commit & Documentation Guidelines

### Commit 格式

**Conventional Commits**:
```
feat: 添加用户认证功能
fix: 修复登录状态bug
docs: 更新API文档
refactor: 重构数据库连接
test: 添加单元测试
chore: 更新依赖包
```

### 文档同步
- 代码修改后使用 `/update-docs`
- 重要决策记录在 `./projects/<name>/decisions.md`

---

## 🎯 Common Workflows

### Workflow 1: 开发新功能（完整流程）

```bash
# Step 1: 规划
/plan "实现用户登录和注册功能"

# Step 2: TDD 开发
/tdd
# → 自动应用: coding-standards, tdd-workflow, backend-patterns

# Step 3: 代码审查
/code-review
# → 检查: 质量、安全、可维护性

# Step 4: 安全审查（如果涉及认证）
# → 自动触发 security-reviewer agent

# Step 5: E2E 测试
/e2e
# → 应用: e2e-testing skill

# Step 6: 更新文档
/update-docs
```

### Workflow 2: 修复 Bug

```bash
# Step 1: TDD - 写失败的测试复现 bug
/tdd

# Step 2: 实现修复，确保测试通过
# → 自动应用: coding-standards

# Step 3: 代码审查确保没有回归
/code-review
```

### Workflow 3: 准备上线

```bash
# Step 1: 安全扫描
/security-scan

# Step 2: E2E 测试关键流程
/e2e

# Step 3: 验证覆盖率 > 80%
运行测试查看覆盖率

# Step 4: 更新文档
/update-docs

# Step 5: 提交代码
# → 使用 Conventional Commits 格式
```

### Workflow 4: 数据库操作

```bash
# 场景: 创建新迁移
# → 自动触发 database-reviewer agent
# → 应用: postgres-patterns, database-migrations skills

# 场景: 优化慢查询
# → 使用 postgres-patterns skill 参考索引策略
```

### Workflow 5: 学习项目模式

```bash
# 从当前项目的 Git 历史生成技能
/skill-create

# 查看学到的 instincts
/instinct-status

# 提取并评估模式
/learn-eval

# 导出分享给团队
/instinct-export
```

---

## 🎭 Natural Language Patterns（自然语言模式）

### 常见意图识别

| 用户说法 | 意图 | 响应动作 |
|---------|------|---------|
| "创建项目" | 新建项目 | 在 ./projects/ 创建标准结构 |
| "今天的笔记" | 每日笔记 | ./notes/daily/YYYY-MM-DD.md |
| "添加任务" | 新增待办 | 添加到 ./tasks/todo.md |
| "完成任务" | 标记完成 | 移到 ./tasks/done.md |
| "规划功能" | 功能设计 | 使用 `/plan` |
| "写测试" / "TDD" | 测试驱动 | 使用 `/tdd` |
| "审查代码" | 代码审查 | 使用 `/code-review` |
| "创建笔记" | 新建笔记 | 在 ./notes/ 相应分类创建 |
| "更新进度" | 更新项目进度 | 编辑 progress.md |
| "记录想法" | 想法收集 | ./notes/ideas/ |
| "生成报告" / "写报告" / "总结报告" | 生成报告 | 见下方报告规则 |
| "周报" / "月报" / "定时报告" | 定期报告 | 按用户指定存入归档子目录 |

---

## 📊 Reports 模块规则

### 存放规则

| 场景 | 存放路径 | 文件命名 |
|------|---------|---------|
| 用户未指定类型（临时报告） | `./notes/reports/` | `YYYY-MM-DD-<描述>.md` |
| 用户指定周报 | `./notes/reports/weekly/` | `YYYY-WNN.md`（如 `2026-W09.md`） |
| 用户指定月报 | `./notes/reports/monthly/` | `YYYY-MM.md` |
| 用户指定年报 | `./notes/reports/yearly/` | `YYYY.md` |
| 用户指定自定义类型 | `./notes/reports/<类型>/` | 按用户要求命名 |

### 生成时机

- **主动生成**：AI 判断当前工作值得汇总时（如项目里程碑完成）
- **被动生成**：用户显式要求（"帮我写本周的工作总结"）
- **定期生成**：用户配置定时报告后，AI 在对应时间节点自动生成

### 报告内容标准结构

```markdown
# [报告类型] YYYY-MM-DD

## 概述
<1-3 句话核心摘要>

## 主要内容
<具体内容，按上下文决定>

## 关键指标 / 数据（如适用）

## 问题与风险（如有）

## 下一步计划（如适用）
```

---

## 🔧 Agent-Specific Notes

### Everything Claude Code 集成
- **13 agents + 44 skills** - 核心生产力工具
- **优先使用 agents** - 复杂任务优先考虑专门的 agent
- **并行执行** - 独立任务可并行调用多个 agents
- **记忆系统** - 使用 ./memory/ 主动管理会话记录

### 语言偏好
- **中文为主** - 用户交互
- **英文可选** - 技术文档

---

## 📋 Session End Checklist

每次会话结束前：

- [ ] 创建/更新 `./memory/YYYY-MM-DD.md`
- [ ] 记录主要任务和变更
- [ ] 列出修改的文件
- [ ] 记录遇到的问题和解决方案
- [ ] 如果有待办事项，添加到 ./tasks/todo.md
- [ ] 如果有学习收获，考虑记录到 ./notes/learning/

---

**记住：每次交互都是建立长期协作关系的一部分。保持一致性，积累知识。** 📚
