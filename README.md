# AgentTrace

> 📝 AI 工作留痕与追踪系统
>
> 结构化记录、项目追踪、多 Agent 编排和跨会话记忆沉淀——与执行层无关，Layer 2-4 在任意 coding agent 下完全相同

---

## 📖 这是什么？

**AgentTrace** 是一个 **AI 工作留痕框架**，核心价值主张：

> 工作不能只存在于聊天对话里。每一个决策、每一个任务、每一次修改——
> 都应该被记录、被追踪、被沉淀，形成可查阅、可继承的工作轨迹。
>
> 执行层（Layer 1）是**可替换的**，本项目与执行层无关。
> 核心差异点在上层：结构化工作记录、跨会话记忆沉淀、项目追踪体系和多 Agent 编排协议。

### 架构分层

```
┌─────────────────────────────────────────────────────────┐
│  Layer 4：办公 PM 层                                      │  ← 本项目核心差异点
│  projects/ tasks/ notes/ memory/                         │
├─────────────────────────────────────────────────────────┤
│  Layer 3：角色人格层                                      │  ← system/soul/ 目录
│  IDENTITY / SOUL / PLAYBOOK(.md + .instance.md) /        │
│  BOSS(.md + .instance.md)                                 │
│  ↑ *.instance.md = AI 长期记忆（不上传 GitHub）            │
├─────────────────────────────────────────────────────────┤
│  Layer 2：编排层                                          │  ← tools/skills/ + tools/scripts/
│  session-init / task / auto-agent / queue / monitor      │
├─────────────────────────────────────────────────────────┤
│  Layer 1：执行层（可替换）                                 │
│  任意 coding agent 均可：Claude Code / Gemini CLI /        │
│  Aider / Goose / Ripperdoc / ...                         │
│  CA_AGENT_RUNNER=claude-code（默认）                      │
└─────────────────────────────────────────────────────────┘
```

**Layer 1 可替换**：通过 `CA_AGENT_RUNNER` 环境变量切换执行引擎，Layer 2-4 完全不变。详见[执行层替换指南](#-执行层替换指南)。

### 核心概念

```
$WORKSPACE_ROOT/              # 您的工作区（实际项目都在这里）
├── agent-trace/         # ← 这个项目（AI 的管理空间 + 编排层）
│   ├── projects/      # AI 记录项目计划、决策、进度
│   ├── notes/         # AI 整理笔记和知识（daily/learning/meetings/ideas/reports/activities）
│   ├── tasks/         # AI 追踪跨项目任务
│   ├── memory/        # AI 自动记忆工作日志
│   ├── tools/         # 工具箱（skills/ + scripts/）
│   └── system/        # AI 系统内部（soul/ agents/ templates/）
│
├── my-blog/                  # 实际项目（AI 在这里写代码）
├── user-auth/                # 实际项目（AI 在这里写代码）
└── ...                       # 其他项目
```

**关键理解**：
- ❌ **不是**：任何执行层插件的替代品或竞品
- ✅ **而是**：在执行层之上的留痕层（记录 + 追踪 + 沉淀 + 编排）
- 🎯 **作用**：AI 在实际项目中干活，在这里留痕、沉淀和追踪全过程

### 工作方式

1. 您说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活）
3. AI 在 `agent-trace/projects/my-blog/` 记录规划（管理记录）
4. AI 在 `agent-trace/memory/` 记录工作日志（跨会话记忆）

---

## ✨ 核心功能

AI 助手可以：

- 📦 **统一管理多个项目** - 在一个地方追踪所有项目的计划、任务、决策和进度
- 📝 **组织知识和笔记** - 结构化记录每日工作、学习笔记、会议记录和想法
- ✅ **统一任务系统** - `task.sh` CLI 管理 todo.md，支持 `[agent:*]` 标记语法，一键获取 Agent 启动建议
- 🤖 **自动初始化闭环** - `/agent-trace` 触发 `session-init.sh`，串联归档 → skills 同步 → env-signal 扫描 → 任务检查，输出结构化状态报告
- 🧠 **AI 会话记忆** - 自动记录每次会话的工作内容，7/90/365天三级自动归档
- 🔌 **插件生态** - 与主流 Claude Code 插件兼容，通过推荐插件扩展执行能力和工作流守卫

---

## 📚 文档导航

| 文档 | 用途 | 适合 |
|------|------|------|
| **[TUTORIAL.md](./TUTORIAL.md)** | 场景导向操作教程 | 找到你的场景，跟着做 |
| **README.md** | 项目概览和安装配置 | 首次了解 |
| **[QUICKSTART.md](./QUICKSTART.md)** | 5分钟快速上手 | 立即开始 |
| **[REFERENCE.md](./REFERENCE.md)** | 命令速查手册 | 日常查询 |
| **[CLAUDE.md](./CLAUDE.md)** | AgentTrace 上下文 | AI 参考（自动加载） |
| **[system/soul/](./system/soul/)** | 模块化上下文 | 深入了解各个方面 |
| **[system/soul/PLAYBOOK.instance.md](./system/soul/PLAYBOOK.instance.md)** | **AI 长期记忆** ⭐ | 由 `[env-signal]` 等信号量自动采集；记录环境坑、SOP、既定约束等跨会话必知知识；不止于环境问题，随使用持续扩展 |

---

## 🧠 AI 长期记忆系统

AgentTrace 有两类长期记忆，形成完整的知识积累闭环：

| 文件 | 记录内容 | 信号来源 | 处理方式 |
|------|---------|---------|---------|
| `system/soul/BOSS.instance.md` | **关于人**：用户画像、偏好、沟通风格 | `[boss-signal]` | 累积 ≥5 条后用户触发整理 |
| `system/soul/PLAYBOOK.instance.md` | **关于环境**：已知问题、SOP、既定约束 | `[env-signal]` 等 | 每次初始化**全自动**静默写入 |

> PLAYBOOK.instance.md 定位为通用长期记忆容器，当前实现 `[env-signal]`（环境问题），
> 未来可扩展 `[workflow-signal]`（个人 SOP）、`[constraint-signal]`（既定约束）等类型。

---

## 💡 设计哲学：文件系统即上下文

> **File System as Context** — 文件既是存储，也是检索单元，也是 AI 直接消费的上下文格式。

传统 AI 记忆/编排系统把三件事分开做：
```
持久化层（数据库）→ 检索层（向量搜索/MCP）→ 上下文注入层（prompt 构造）
```

本项目把三者合并为一层：
```
文件（Markdown/JSONL）= 存储 + 检索 + 上下文
```

Claude 读 `memory/2026-02-26.md` 的方式，和它工作的方式是**同一件事**。不需要向量数据库，不需要 MCP server，不需要嵌入模型。这个选择来自一个第一原则：**AI 的最佳上下文格式，就是 AI 原生理解的格式。**

### 具体含义

| 传统方式 | 文件系统即上下文 |
|---------|---------------|
| 记忆存数据库，检索时转 embedding | 记忆写 Markdown，Claude 直接读 |
| Agent 通信走 API / 消息队列服务 | Agent 通信写 JSONL，`tail -f` 即可调试 |
| 状态在进程内存里，重启即丢 | 状态在文件里，`git log` 看历史 |
| 调试需要数据库客户端 | 调试只需要 `cat` |

### Skill + Script 双轨

> 能力通过 Skill 沉淀，流程通过 Script 固化。两者配对形成可重复、可审计的执行闭环。

- **Skill**（`tools/skills/<name>/skill/SKILL.md`）：AI 原生消费的 Markdown，定义「何时触发」「如何决策」「输出什么」。每个 skill 是独立目录包，含 `skill/`（定义）、`script/`（实现脚本）、`tests/`（测试）三层。
- **Script**（`tools/scripts/*.sh`）：Multi-Agent 编排脚本（spawn/monitor/message/kill），跨 skill 共用；session 初始化等场景脚本已归入对应 skill 的 `script/` 子目录。

| 层 | 承载形式 | 角色 |
|----|---------|------|
| Script（`tools/scripts/`） | Bash 脚本 | Multi-Agent 编排：任务队列、Agent 生命周期管理 |
| Skill（`tools/skills/<name>/script/`） | Bash 脚本 | 场景初始化执行逻辑（session-init、env-signal-scan 等） |
| Skill（`tools/skills/<name>/skill/SKILL.md`） | Markdown | 操作逻辑、判断规则、AI 直接消费 |

Skill 随使用持续精化（能力沉淀），Script 保持单一职责（执行固化）。

### 权衡（诚实说明）

- **不适合大规模**：数万条记忆时，需要手动归档，没有自动向量检索
- **上下文窗口是硬上限**：不能无限量读取文件
- **对个人助理场景**：这两个限制都在合理范围内，且换来了零运行时依赖和完全透明的状态

---

## 🎯 核心价值

统一管理多个项目、标准化工作流程、AI增强生产力

---

## 📁 工作区结构

### 双层结构（Boss工作区 + AI管理空间）

```
$WORKSPACE_ROOT/                        # Boss的工作区（AI实际干活的地方）
├── agent-trace/                   # AI的管理空间（AI记录组织的地方）
│   ├── projects/                # 项目管理文档（对项目的记录，不含代码）
│   ├── notes/                   # 笔记管理
│   │   ├── daily/               # 每日笔记（YYYY-MM-DD.md）
│   │   ├── learning/            # 学习笔记
│   │   ├── meetings/            # 会议记录
│   │   ├── ideas/               # 想法收集
│   │   ├── reports/             # 报告（周报/月报/分析）
│   │   └── activities/          # 活动文档（策划方案、参会记录、反馈复盘）
│   ├── tasks/                   # 跨项目任务池
│   ├── memory/                  # AI会话记忆（自动）
│   ├── tools/                   # 工具箱（skills/ + scripts/）
│   └── system/                  # AI系统内部（soul/ agents/ templates/）
│
├── my-blog/                            # 实际项目（AI在这里干活）
│   ├── .git/                    # ← AI在这里执行git
│   └── src/                     # ← AI在这里写代码
│
└── <other-projects>/            # 其他项目
```

**关键理解**：
- `$WORKSPACE_ROOT/` = **Boss的工作区**（AI帮你实际干活的地方）
- `agent-trace/` = **AI的管理空间**（AI记录和组织工作的地方）
- `<project>/` = **实际项目**（AI在这里写代码、git操作）
- `agent-trace/projects/<project>/` = **项目管理文档**（AI记录计划、决策、进度）

**路径说明**：
- `$WORKSPACE_ROOT` = Claude 启动时的当前工作目录
- 示例：Linux/macOS `/Users/you/workspace`，Windows WSL `/mnt/c/Users/you/Documents/workspace`

### 工作流程示例

1. Boss说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活）
3. AI 在 `agent-trace/projects/my-blog/plan.md` 记录规划
4. AI 在 `agent-trace/memory/` 记录工作日志

### 目录用途

| 目录 | 性质 | 用途 |
|------|------|------|
| `<project>/` | **实际项目** | AI在这里写代码、git操作 |
| `agent-trace/projects/` | 管理文档 | AI记录项目计划、决策、进度 |
| `agent-trace/tasks/` | 任务清单 | 跨项目快速任务 |
| `agent-trace/notes/` | 笔记 | 工作日志、学习笔记、报告、活动策划与复盘 |
| `agent-trace/memory/` | AI记忆 | AI自动记录工作 |
| `agent-trace/_archive/` | 回收站 | 删除文件的30天备份 |

**设计优势**：清晰区分"实际工作"和"管理记录"、避免Git嵌套、多项目共享管理空间

---

## 🚀 安装与配置

### 前置条件

确保已安装 [Claude Code CLI](https://claude.ai/download)

> **工作区设计**：
> - Claude 在 `workspace/` 根目录启动
> - `agent-trace/` 是 workspace 下的 AI 管理子目录
> - Claude Code 自动读取 workspace 根目录的 `CLAUDE.md`（内置行为）
> - `/agent-trace` 是本项目的初始化命令，通过 workspace 级 `.claude/commands/` 配置

```
workspace/                          ← claude 启动目录
├── CLAUDE.md → agent-trace/CLAUDE.md   ← 软链接（Step 3）
├── .claude/
│   └── commands/
│       └── agent-trace.md    ← copy 自仓库模板（Step 4）
├── agent-trace/               ← AI 管理空间（本仓库）
│   ├── CLAUDE.md                  ← 真实文件（极简 ≤8 规则，行为规则在 skill 中）
│   ├── tools/
│   │   ├── skills/            ← skill 包目录（<name>/skill/SKILL.md + script/ + tests/）
│   │   └── scripts/           ← Multi-Agent 编排脚本
│   ├── system/templates/
│   │   └── agent-trace.md   ← 命令模板（仓库内维护）
│   ├── memory/
│   └── tasks/
└── your-project/                   ← 实际项目
```

---

### Step 1: 克隆仓库，建立软链接

```bash
# 1. 创建并进入工作区
mkdir -p ~/workspace && cd ~/workspace
# Windows WSL: mkdir -p /mnt/c/Users/YourName/Documents/workspace && cd $_

# 2. 克隆本仓库
git clone https://github.com/amdjiahangpan/agent-trace.git

# 3. 软链接 CLAUDE.md 到 workspace 根目录（Claude Code 自动读取）
ln -s agent-trace/CLAUDE.md CLAUDE.md

# 4. 复制 /agent-trace 命令到 workspace 级 .claude/commands/
mkdir -p .claude/commands
cp agent-trace/system/templates/agent-trace.md .claude/commands/agent-trace.md

# 5. 验证
ls -la CLAUDE.md && ls .claude/commands/
```

> **为什么用 cp 而非软链接？**
> `agent-trace/` 是普通子目录，不是 Claude Code 启动目录，不需要 `.claude/`。
> 命令文件 copy 到 `workspace/.claude/commands/` 一次即可，后续若仓库更新命令定义，重新 copy 一次。
>
> **为什么是 workspace 级而非全局？**
> 全局 `~/.claude/commands/` 会在所有项目中注册 `/agent-trace`，造成干扰。
> workspace 级 `.claude/commands/` 只在此工作区生效。

---

### Step 2: 安装推荐插件（可选）

> agent-trace 与执行层无关，Layer 2-4 完全相同。以下插件以 Claude Code 为基准，理论可跨执行层。

#### 执行层工具（选其一使用）

| 工具 | 特点 | 运行时 |
|------|------|--------|
| [Claude Code](https://github.com/anthropics/claude-code) | 本开发环境，优先支持 | Node.js |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | Google 官方，免费额度慷慨，1M 上下文 | Node.js 20+ |
| [Aider](https://github.com/Aider-AI/aider) | 最成熟开源 pair-programming，强 Git 集成 | Python 3.10+ |
| [Goose](https://github.com/block/goose) | Block 出品，原生 MCP 支持，模型无关 | Rust binary |
| [Ripperdoc](https://github.com/quantmew/ripperdoc) | 轻量，架构近似 Claude Code | Python 3.10+ |

> 注：agent-trace 与执行层无关，Layer 2-4 完全相同。详见[执行层替换指南](#-执行层替换指南)。

#### 推荐插件（Claude Code 生态）

| 插件 | 类型 | 安装 |
|------|------|------|
| [Everything Claude Code (ECC)](https://github.com/affaan-m/everything-claude-code) | agents + skills 执行能力 | `/plugin install everything-claude-code@everything-claude-code` |
| [Superpowers](https://github.com/obra/superpowers-marketplace) | 工作流守卫 skills | `/plugin install superpowers@superpowers-marketplace` |
| [gstack](https://github.com/garrytan/gstack) | 15 角色 slash commands | 复制 `.md` 到 `.claude/commands/` |
| [claude-dev-toolkit](https://github.com/anthropics/claude-code) | 开发工具集 | 待调研 |

#### 安装插件后的分层设计

AgentTrace 采用「公共模板 + 个人实例」分层管理插件规范：

| 层级 | 文件 | 内容 | 是否上传 |
|------|------|------|---------|
| 公共模板 | `system/soul/PLAYBOOK.md` | 插件条目的**格式标准**（空表） | ✅ 上传 |
| 个人实例 | `system/soul/PLAYBOOK.instance.md` | 该插件的**实际用法**（填充表） | ❌ 不上传 |

>安装插件后，Claude 会自动将使用规范写入 `PLAYBOOK.instance.md`。

---

### Step 3: 首次启动，运行 /agent-trace 初始化

```bash
cd ~/workspace && claude
```

启动后输入：

```
/agent-trace
```

Claude 会自动执行初始化流程：加载今日记忆、检查待办事项、判断周期任务触发，并输出当日上下文摘要。

---

### 日常使用：何时再次运行 /agent-trace

| 场景 | 操作 |
|------|------|
| 每次新开会话 | 运行 `/agent-trace`，确认上下文已加载 |
| 发现 Claude 没有提醒当日日程 | 运行 `/agent-trace` |
| 发现 Claude 遗忘之前的记忆 | 运行 `/agent-trace`（常见于 Compaction 后）|
| 手动更新记忆/任务后想刷新 | 运行 `/agent-trace` |

---

## 🎯 常用命令

### AgentTrace 内置命令

| 命令 | 用途 |
|------|------|
| `/agent-trace` | 初始化会话上下文（每次必跑） |

### 插件命令示例（以 ECC + Superpowers 为例）

| 命令 / Skill | 用途 |
|------|------|
| `/plan` | 规划功能实现方案 |
| `/tdd` | 测试驱动开发 |
| `/code-review` | 代码审查 |
| `/build-fix` | 修复构建错误 |
| `/e2e` | E2E 测试 |
| `/security-scan` | 安全扫描 |
| `superpowers:brainstorming` | 功能开发前精化需求 |
| `superpowers:verification-before-completion` | 声称"完成"前验收 |

**查看所有命令**: [REFERENCE.md](./REFERENCE.md)

---


## 🗑️ 回收站机制

### 安全删除

AI 删除文件时会自动备份到 `_archive/`：

```
用户: "删除 old-project 项目"
AI:
  1. 备份到 _archive/2026-02-25/projects/old-project/
  2. 创建元数据记录（删除时间、原因、过期时间）
  3. 删除原文件
  4. 告知："已删除并备份，保留 30 天"
```

### 恢复文件

```
用户: "从回收站恢复 old-project"
AI: 从 _archive/ 恢复到原位置
```

### 清理过期备份

```bash
# 清理 30 天前的备份
bash agent-trace/tools/scripts/cleanup-archive.sh

# 预览（不实际删除）
bash agent-trace/tools/scripts/cleanup-archive.sh --dry-run

# 自定义保留天数
bash agent-trace/tools/scripts/cleanup-archive.sh --days 7
```

详见：`_archive/README.md`

---

## 🛠️ 编排层工具速查

### 初始化脚本（自动调用，无需手动）

| 脚本 | 触发方式 | 作用 | 对应 Skill |
|------|---------|------|-----------|
| `session-init.sh` | `/agent-trace` 自动触发 | 初始化主入口，串联所有子脚本，输出 `/tmp/agent-trace-report.md` | `session-initialization` |
| `env-signal-scan.sh` | session-init 自动调用 | 扫描 memory 中 `[env-signal]` 行，写入 PLAYBOOK.instance.md | `session-initialization` |
| `task-check.sh` | session-init 自动调用 | 检查待办、`[agent:*]` 标记、周期任务触发 | `task-management` |
| `archive-memory.sh` | session-init 自动调用 | memory/ 文件按 7/90/365 天三级自动归档 | `session-initialization` |
| `sync-skills.sh` | session-init 自动调用 | 同步 tools/skills/ → ~/.claude/skills/ | — |

> 以上脚本（`session-init.sh`、`env-signal-scan.sh`、`archive-memory.sh`）位于 `tools/skills/session-initialization/script/`；`task-check.sh`、`sync-skills.sh` 位于 `tools/scripts/`。

### 任务管理（手动调用）

| 命令 | 作用 | 对应 Skill |
|------|------|-----------|
| `bash agent-trace/tools/scripts/task.sh add "任务描述"` | 添加普通任务到 todo.md | `task-management` |
| `bash agent-trace/tools/scripts/task.sh add "..." --agent developer` | 添加 Agent 标记任务 | `task-management` |
| `bash agent-trace/tools/scripts/task.sh list` | 查看所有待办 | `task-management` |
| `bash agent-trace/tools/scripts/task.sh done 1` | 标记任务完成 | `task-management` |
| `bash agent-trace/tools/scripts/task.sh suggest-agents` | 输出 Agent 启动建议 | `task-management` |
| `bash agent-trace/tools/scripts/auto-agent.sh` | 扫描 `[agent:*]` 并输出启动命令 | `agent-role-developer` / `agent-role-reviewer` / `agent-role-researcher` |

**`[agent:*]` 标记语法**：在 todo.md 中用 `[agent:developer]`、`[agent:reviewer]`、`[agent:researcher]` 标记需要子 Agent 执行的任务，`suggest-agents` 或 `auto-agent.sh` 自动输出启动命令。

### Multi-Agent 编排（按需手动）

```bash
TASK_ID=$(bash agent-trace/tools/scripts/queue-init.sh --title "..." --role developer --project myapp)
AGENT_ID=$(bash agent-trace/tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID)
bash agent-trace/tools/scripts/agent-monitor.sh --watch
```

---

## 🔄 执行层替换指南

Layer 1（执行层）通过 `CA_AGENT_RUNNER` 环境变量控制，**Layer 2-4 完全不需要修改**。

### 推荐执行层工具

> **系统要求**：以下所有工具均支持 **Linux 原生** 和 **WSL2**，Windows CMD/PowerShell 均有限支持。
> 星标数据采集于 2026-03-16。

| 工具 | Stars | 运行时 | 一句话定位 | 兼容状态 |
|------|-------|-------|-----------|---------|
| [Claude Code](https://github.com/anthropics/claude-code) | —（默认） | Node.js | Anthropic 官方 CLI，插件生态最完整 | ✅ 原生支持 |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | ⭐ 97.6k | Node.js 20+ | Google 出品，免费额度慷慨（60次/分），1M 上下文 | 🔧 需 wrapper |
| [Aider](https://github.com/Aider-AI/aider) | ⭐ 41.6k | Python 3.10+ | 最成熟的开源 pair-programming 代理，强 Git 集成 | 🔧 需 wrapper |
| [Goose](https://github.com/block/goose) | ⭐ 33.1k | Rust binary | Block 出品，原生 MCP 支持，模型无关，本地自主执行 | 🔧 需 wrapper |
| [Ripperdoc](https://github.com/quantmew/ripperdoc) | ⭐ 52 | Python 3.10+ | 受 Claude Code 启发，架构最近似，30+ 内置工具（新兴项目） | ✅ 原生支持 |

> 🔧 **需 wrapper**：在 `tools/scripts/agent-spawn.sh` 的 `case "$CA_AGENT_RUNNER"` 中添加对应分支，适配 `--system-prompt-file / --message` 接口契约。详见下方[自定义执行层](#自定义执行层)。

### 默认执行层（claude-code）

```bash
# 默认，无需设置
CA_AGENT_RUNNER=claude-code ./tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID
```

### 调试模式（不实际运行，仅打印命令）

```bash
CA_AGENT_RUNNER=echo ./tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID
# 输出：[DRY-RUN] CA_AGENT_RUNNER=echo; system-prompt: ...; user-msg: ...
```

### 自定义执行层

```bash
# 自定义 runner 接收两个参数：
#   --system-prompt-file <path>   角色定义（Markdown 文件）
#   --message <string>            用户消息（读 inbox，写 outbox 的指令）
CA_AGENT_RUNNER=/path/to/my-runner ./tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID
```

### 替换时：哪些保留，哪些修改

| 组件 | 替换时 | 说明 |
|------|--------|------|
| `system/soul/` 角色人格层 | **保留** | 与执行层无关 |
| `projects/` `notes/` `tasks/` `memory/` | **保留** | PM 层与执行层无关 |
| `system/agents/roles/*.md` 角色定义 | **保留内容，按需调整格式** | 内容不变；若新 runner 的 system-prompt 格式不同，需调整 Markdown 结构 |
| `system/agents/queue/` JSONL 消息协议 | **保留** | message/v1 schema 是编排协议，与执行层无关 |
| `tools/scripts/` 编排脚本（除 agent-spawn） | **保留** | queue-init / monitor / message / kill / status 均与执行层无关 |
| `tools/scripts/agent-spawn.sh` | **只加 case 分支** | 在 `case "$CA_AGENT_RUNNER"` 中添加新分支 |
| `tools/scripts/lib/config.sh` | **只改默认值** | 修改 `CA_AGENT_RUNNER` 的默认值 |
| `.gitignore` | **按需追加** | 如新 runner 产生新的运行时目录 |

### Runner 接口契约

替换执行层时，新 runner 必须遵守以下约定：

```
输入（由 agent-spawn.sh 传入）：
  --system-prompt-file <path>   角色定义 Markdown 文件（含任务元信息）
  --message <string>            "Read your inbox at <inbox> and begin executing..."

输出（新 runner 必须产生）：
  写入文件：system/agents/queue/routing/<agent-id>/outbox.jsonl
  格式：{"schema":"message/v1", "type":"task_complete"|"blocked"|"progress_update", ...}
  方式：append-only，每条消息一行 JSON
```

---

## 🔒 隐私与安全

### Git 忽略敏感文件

编辑 `.gitignore`:

```
# 私密项目和笔记
agent-trace/projects/private/
agent-trace/notes/private/

# 环境变量
.env
.env.local

# Claude Code 配置（如包含敏感信息）
.claude/settings.local.json
```

### 备份策略

```bash
# 定期提交到 Git
git add .
git commit -m "docs: 更新工作记录"
git push

# 或手动备份
rsync -av agent-trace/ backup/assistant-$(date +%Y%m%d)/
```

---

## 📖 相关资源

| 资源 | 链接 |
|------|------|
| Claude Code | https://github.com/anthropics/claude-code |
| Everything Claude Code (ECC) | https://github.com/affaan-m/everything-claude-code |
| Superpowers | https://github.com/obra/superpowers-marketplace |
| gstack | https://github.com/scopevale/gstack |
| Gemini CLI | https://github.com/google-gemini/gemini-cli |
| Aider | https://github.com/Aider-AI/aider |

---


有问题？查看 [REFERENCE.md](./REFERENCE.md)
