# AgentTrace

> 📝 AI 工作留痕与追踪系统
>
> 结构化记录、项目追踪、跨会话记忆沉淀与 harness engineering 约束——重点不在某个执行器，而在 AI 工作系统本身。

---

## 📖 这是什么？

**AgentTrace** 是一个放在 `$WORKSPACE_ROOT/` 下的 **AI 管理空间**。

它不是业务代码仓库本体，而是把 AI 的工作过程组织成一个可初始化、可追踪、可复用系统的那一层：

> 工作不能只存在于聊天对话里。每一个决策、每一个任务、每一次修改——
> 都应该被记录、被追踪、被沉淀，形成可查阅、可继承的工作轨迹。

真实的编码、分析、交付工作，仍然发生在 `$WORKSPACE_ROOT/<project>/`；`agent-trace/` 负责记录、追踪、沉淀、校准与约束。

### 架构分层

```text
┌─────────────────────────────────────────────────────────┐
│  Layer 4：办公 / 业务工作面层                           │
│  projects/ tasks/ notes/ memory/                       │
├─────────────────────────────────────────────────────────┤
│  Layer 3：角色 / 记忆接口层                             │
│  system/soul/                                           │
│  ↑ 默认是人类参考层，除 BOSS.instance.md 外不主动加载   │
├─────────────────────────────────────────────────────────┤
│  Layer 2：runtime / workflow core                      │
│  tools/ + system/INDEX.md + /agent-trace 模板入口      │
│  ↑ 当前 runtime truth source                           │
├─────────────────────────────────────────────────────────┤
│  Layer 1：执行层                                         │
│  Claude Code 与真实项目目录中的实际执行现场             │
└─────────────────────────────────────────────────────────┘
```

可以轻量地把它理解成：**Layer 2 更像后端核心，Layer 3 + Layer 4 更像工作界面，Layer 1 是实际执行环境。** 这个类比只用于帮助快速理解，真正的运行判断仍以 Layer 2 为准。

### 核心概念

```text
$WORKSPACE_ROOT/              # 你的工作区（真实项目都在这里）
├── agent-trace/              # ← 这个项目（AI 的管理空间）
│   ├── projects/             # 项目计划、决策、进度
│   ├── notes/                # 周报、月报、分析、会议记录
│   ├── tasks/                # 待办、日程、周期任务、计划
│   ├── memory/               # 每日记录与 signal 来源
│   ├── tools/                # skills 与共享脚本
│   └── system/               # 知识地图、soul、模板
│
├── my-blog/                  # 真实项目（AI 在这里写代码）
├── user-auth/                # 真实项目（AI 在这里写代码）
└── ...
```

**关键理解**：
- `agent-trace/` 不是业务代码仓库，而是 **AI 的管理空间**
- 真实开发仍然发生在 `$WORKSPACE_ROOT/<project>/`
- AgentTrace 负责记录、追踪、沉淀、校准与约束

### 工作方式

1. 你说：“开发 my-blog 的新功能”
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码
3. AI 在 `agent-trace/projects/my-blog/` 记录规划与进度
4. AI 在 `agent-trace/memory/` 记录工作痕迹

---

## ✨ 核心功能

AI 助手可以：

- 📦 **统一管理多个项目** —— 在一个地方追踪项目计划、任务、决策和进度
- 📝 **组织知识和笔记** —— 结构化记录周报、月报、分析、会议、活动与学习内容
- ✅ **统一任务系统** —— 维护 `todo`、`schedule`、`recurring` 等跨会话任务面板
- 🤖 **自动初始化闭环** —— `/agent-trace` 触发 `session-initialization`，加载当天上下文与状态报告
- 🧠 **AI 会话记忆** —— 每日工作记录自动归档，形成长期可追溯的记忆层
- 🔧 **Harness 守护** —— 通过 `status.sh`、`garden.sh`、`validate.sh`、`enforce.sh` 持续检查系统健康与结构约束

---

## 📚 文档导航

| 文档 | 用途 | 适合 |
|------|------|------|
| **[TUTORIAL.md](./TUTORIAL.md)** | 场景导向操作教程 | 找到你的场景，跟着做 |
| **README.md** | 项目概览和设计介绍 | 首次了解 |
| **[QUICKSTART.md](./QUICKSTART.md)** | 最短启动路径与最小验证 | 立刻开始 |
| **[REFERENCE.md](./REFERENCE.md)** | 目录 / 脚本 / 关键入口速查 | 日常查询 |
| **[CLAUDE.md](./CLAUDE.md)** | AgentTrace 项目规则 | AI 自动加载 |
| **[tools/README.md](./tools/README.md)** | tools/ 工具箱说明 | 理解工作流能力与脚本职责 |
| **[system/INDEX.md](./system/INDEX.md)** | 知识地图 | 理解按需加载上下文 |

---

## 🎯 核心价值

统一管理多项目、标准化工作流、让 AI 的工作过程可持续、可追溯、可复用。

---

## 📁 工作区结构

### 双层结构（Boss 工作区 + AI 管理空间）

```text
$WORKSPACE_ROOT/                        # Boss 的工作区（AI 实际干活的地方）
├── agent-trace/                       # AI 的管理空间（AI 记录组织的地方）
│   ├── projects/                      # 项目管理文档（不含业务代码）
│   ├── notes/                         # reports / meetings / analysis / activities
│   ├── tasks/                         # 跨项目任务池
│   ├── memory/                        # AI 会话记忆（自动）
│   ├── tools/                         # 工具箱（工作流能力 + 共享脚本）
│   └── system/                        # AI 系统内部（soul / index / templates）
│
├── my-blog/                           # 实际项目（AI 在这里干活）
│   ├── .git/
│   └── src/
│
└── <other-projects>/
```

**关键理解**：
- `$WORKSPACE_ROOT/` = 你的工作区
- `agent-trace/` = AI 的管理空间
- `<project>/` = 实际项目
- `agent-trace/projects/<project>/` = 项目管理文档

### 目录用途

| 目录 | 性质 | 用途 |
|------|------|------|
| `<project>/` | **实际项目** | AI 在这里写代码、执行 git 操作 |
| `agent-trace/projects/` | 管理文档 | 记录项目计划、决策、进度 |
| `agent-trace/tasks/` | 任务清单 | 跨项目任务与周期事项 |
| `agent-trace/notes/` | 笔记 | 报告、会议、分析、活动记录 |
| `agent-trace/memory/` | AI 记忆 | 每日工作记录与信号 |
| `agent-trace/system/` | 系统层 | 知识地图、soul、模板、入口定义 |
| `agent-trace/tools/` | runtime 层 | skills、共享脚本、workflow 能力 |

**设计优势**：清晰区分“实际工作”和“管理记录”，避免 Git 嵌套，让多个项目共享同一个 AI 管理空间。

---

## 🚀 安装与配置

### 前置条件

确保已安装 Claude Code CLI。

> 工作区设计：
> - Claude 在 `workspace/` 根目录启动
> - `agent-trace/` 是 workspace 下的 AI 管理子目录
> - Claude Code 读取 workspace 根目录的 `CLAUDE.md`
> - `/agent-trace` 是本项目的初始化命令，通过 workspace 级 `.claude/commands/` 配置

```text
workspace/
├── CLAUDE.md -> agent-trace/CLAUDE.md
├── .claude/
│   └── commands/
│       └── agent-trace.md
├── agent-trace/
└── your-project/
```

### Step 1: 克隆仓库，建立入口

```bash
mkdir -p ~/workspace && cd ~/workspace
git clone https://github.com/amdjiahangpan/agent-trace.git
ln -s agent-trace/CLAUDE.md CLAUDE.md
mkdir -p .claude/commands
cp agent-trace/system/templates/agent-trace.md .claude/commands/agent-trace.md
```

### Step 2: 首次启动，运行 `/agent-trace`

```bash
cd ~/workspace && claude
```

启动后输入：

```text
/agent-trace
```

Claude 会进入当前统一入口：

```text
/agent-trace
-> session-initialization
-> 状态报告
-> task/context usage
-> feedback/writeback/selection
-> next task
```

其中当前版本最重要的判断是：

- `/agent-trace` 必须调用 `session-initialization`
- `system/INDEX.md` 是知识地图，指导按需加载
- `tasks/todo.md` 直接参与初始化
- `tasks/schedule.md` 与 `tasks/recurring.md` 只做摘要，不全量读取
- Layer 2 是 runtime truth source

### 日常什么时候再次运行 `/agent-trace`

| 场景 | 操作 |
|------|------|
| 每次新开会话 | 运行 `/agent-trace` |
| 发现上下文丢失 | 运行 `/agent-trace` |
| 发现今天提醒没出现 | 运行 `/agent-trace` |
| 更新记忆 / 任务后想刷新 | 运行 `/agent-trace` |

---

## 🛠️ Harness 工具速查

### 初始化相关

| 脚本 | 触发方式 | 作用 |
|------|---------|------|
| `session-init.sh` | `/agent-trace` 自动触发 | 初始化主入口，输出 `/tmp/agent-trace-report.md` |
| `archive-memory.sh` | session-init 内部调用 | 归档 memory |
| `task-check.sh` | session-init 内部调用 | 检查待办与周期任务 |
| `sync-skills.sh` | session-init 内部调用 | 同步本地 skills |

### 健康与约束

| 脚本 | 作用 |
|------|------|
| `status.sh` | 输出 harness dashboard |
| `garden.sh` | 做清理与健康巡检 |
| `validate.sh` | 检查结构化文件合法性 |
| `enforce.sh` | 检查架构约束 |
| `cleanup-archive.sh` | 清理过期归档 |

### 任务辅助

| 脚本 | 作用 |
|------|------|
| `task.sh` | 维护 todo 列表 |

---

## 🗂️ 回收站机制

### 安全删除

AI 删除文件时会先备份到 `_archive/`。

### 清理过期备份

```bash
bash agent-trace/tools/scripts/cleanup-archive.sh
bash agent-trace/tools/scripts/cleanup-archive.sh --dry-run
bash agent-trace/tools/scripts/cleanup-archive.sh --days 7
```

详见：`_archive/README.md`

---

## 🔒 隐私与安全

### Git 忽略敏感文件

```text
agent-trace/projects/private/
agent-trace/notes/private/
.env
.env.local
.claude/settings.local.json
```

### 备份策略

```bash
git add .
git commit -m "docs: 更新工作记录"
git push

rsync -av agent-trace/ backup/assistant-$(date +%Y%m%d)/
```

---

## 📖 相关资源

| 资源 | 链接 |
|------|------|
| Claude Code | https://github.com/anthropics/claude-code |
| Gemini CLI | https://github.com/google-gemini/gemini-cli |
| Aider | https://github.com/Aider-AI/aider |
| Ripperdoc | https://github.com/quantmew/ripperdoc |

---

有问题？查看 [REFERENCE.md](./REFERENCE.md)
