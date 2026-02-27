# Personal Assistant (claude-assistant)

> 🤖 面向办公的 AI 个人助理框架
>
> 在 Everything Claude Code（ECC）之上，叠加角色人格、项目管理、多 Agent 编排和跨会话记忆

---

## 📖 这是什么？

**claude-assistant** 是一个 **AI 助手框架**，设计目标是：

> 以 claude-code + ECC 作为**默认执行层**，但执行层本身是**可替换的**。
> 本项目的核心差异点在上层：角色人格、办公 PM 能力、多 Agent 编排协议和记忆系统。

### 架构分层

```
┌─────────────────────────────────────────┐
│  Layer 4：办公 PM 层                      │  ← 本项目核心差异点
│  projects/ tasks/ notes/ memory/         │     ECC 没有这些
├─────────────────────────────────────────┤
│  Layer 3：角色人格层                      │  ← system/soul/ 目录
│  IDENTITY / SOUL / WORKSPACE / PLAYBOOK  │     ECC 没有身份和人格
├─────────────────────────────────────────┤
│  Layer 2：编排层                          │  ← scripts/ 目录
│  task queue / message routing / monitor  │     ECC 没有 Agent 间通信
├─────────────────────────────────────────┤
│  Layer 1：执行层（默认 claude-code + ECC）  │  ← 可替换
│  CA_AGENT_RUNNER=claude-code             │
└─────────────────────────────────────────┘
```

**Layer 1 可替换**：通过 `CA_AGENT_RUNNER` 环境变量切换执行引擎，Layer 2-4 完全不变。详见[执行层替换指南](#-执行层替换指南)。

### 核心概念

```
$WORKSPACE_ROOT/              # 您的工作区（实际项目都在这里）
├── claude-assistant/         # ← 这个项目（AI 的管理空间 + 编排层）
│   ├── projects/      # AI 记录项目计划、决策、进度
│   ├── notes/         # AI 整理笔记和知识
│   ├── tasks/         # AI 追踪跨项目任务
│   ├── memory/        # AI 自动记忆工作日志
│   ├── scripts/       # 编排脚本（spawn/monitor/message/kill）
│   └── system/        # AI 系统内部（soul/ agents/ templates/）
│
├── my-blog/                  # 实际项目（AI 在这里写代码）
├── user-auth/                # 实际项目（AI 在这里写代码）
└── ...                       # 其他项目
```

**关键理解**：
- ❌ **不是**：ECC 的替代品或竞品
- ✅ **而是**：在 ECC 之上的增强层（角色 + PM + 编排 + 记忆）
- 🎯 **作用**：AI 在实际项目中干活，在这里记录、组织和协调多 Agent

### 工作方式

1. 您说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活，ECC 提供工具）
3. AI 在 `claude-assistant/projects/my-blog/` 记录规划（管理记录）
4. AI 在 `claude-assistant/memory/` 记录工作日志（跨会话记忆）

---

## ✨ 核心功能

基于 [Everything Claude Code](https://github.com/affaan-m/everything-claude-code)，AI 助手可以：

- 📦 **统一管理多个项目** - 在一个地方追踪所有项目的计划、任务、决策和进度
- 📝 **组织知识和笔记** - 结构化记录每日工作、学习笔记、会议记录和想法
- ✅ **追踪任务状态** - 跨项目的任务池，清晰的工作流（todo → in-progress → done）
- 🧠 **AI 会话记忆** - 自动记录每次会话的工作内容，构建长期知识库
- 🎯 **Everything Claude Code 集成** - 13 个专业 Agents + 44 个 Skills 的完整开发工作流

---

## 📚 文档导航

| 文档 | 用途 | 适合 |
|------|------|------|
| **README.md** | 项目概览和安装配置 | 首次了解 |
| **[QUICKSTART.md](./QUICKSTART.md)** | 3分钟快速上手 | 立即开始 |
| **[REFERENCE.md](./REFERENCE.md)** | 命令速查手册 | 日常查询 |
| **[CLAUDE.md](./CLAUDE.md)** | Claude 上下文 | AI 助手参考（自动加载） |
| **[system/soul/](./system/soul/)** | 模块化上下文 | 深入了解各个方面 |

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
├── claude-assistant/                   # AI的管理空间（AI记录组织的地方）
│   ├── projects/                # 项目管理文档（对项目的记录，不含代码）
│   ├── notes/                   # 笔记（daily/learning/meetings/ideas/reports）
│   ├── tasks/                   # 跨项目任务池
│   ├── memory/                  # AI会话记忆（自动）
│   ├── scripts/                 # 操作脚本（status/spawn/monitor/message）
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
- `claude-assistant/` = **AI的管理空间**（AI记录和组织工作的地方）
- `<project>/` = **实际项目**（AI在这里写代码、git操作）
- `claude-assistant/projects/<project>/` = **项目管理文档**（AI记录计划、决策、进度）

**路径说明**：
- `$WORKSPACE_ROOT` = Claude 启动时的当前工作目录
- 示例：Linux/macOS `/Users/you/workspace`，Windows WSL `/mnt/c/Users/you/Documents/workspace`

### 工作流程示例

1. Boss说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活）
3. AI 在 `claude-assistant/projects/my-blog/plan.md` 记录规划
4. AI 在 `claude-assistant/memory/` 记录工作日志

### 目录用途

| 目录 | 性质 | 用途 |
|------|------|------|
| `<project>/` | **实际项目** | AI在这里写代码、git操作 |
| `claude-assistant/projects/` | 管理文档 | AI记录项目计划、决策、进度 |
| `claude-assistant/tasks/` | 任务清单 | 跨项目快速任务 |
| `claude-assistant/notes/` | 笔记 | 工作日志、学习笔记、报告 |
| `claude-assistant/memory/` | AI记忆 | AI自动记录工作 |
| `claude-assistant/_archive/` | 回收站 | 删除文件的30天备份 |

**设计优势**：清晰区分"实际工作"和"管理记录"、避免Git嵌套、多项目共享管理空间

---

## 🚀 安装与配置

### 前置条件

确保已安装 [Claude Code CLI](https://claude.ai/download)

---

### Step 1: 克隆仓库（准备阶段）

在命令行执行以下操作，**不需要启动 Claude**：

```bash
# 1. 创建工作区目录（示例路径，可自定义）
mkdir -p ~/workspace  # Linux/macOS
# 或 mkdir -p /mnt/c/Users/YourName/Documents/workspace  # Windows WSL
cd ~/workspace

# 2. 克隆 Everything Claude Code（获取 rules）
git clone https://github.com/affaan-m/everything-claude-code.git

# 3. 克隆 AI 管理空间（claude-assistant）
git clone https://github.com/amdjiahangpan/claude-assistant.git

# 4. 安装 rules（必须在启动 Claude 之前）
# 选项 A：用户级规则（推荐，应用于所有项目）
cp -r everything-claude-code/rules/* ~/.claude/rules/

# 选项 B：项目级规则（仅应用于当前项目）
# cp -r everything-claude-code/rules/* claude-assistant/.claude/rules/
```

> **注意**：Claude Code 插件系统不支持通过插件分发 `rules`（[上游限制](https://code.claude.com/docs/en/plugins-reference)）。你需要手动安装规则。

> **关键设计**：
> - Claude 在 workspace root 启动（您的工作区，包含所有实际项目）
> - `CLAUDE.md` 通过 Step 3 的 SessionStart Hook 自动注入，无需软链接
> - `claude-assistant/` 是 AI 管理空间，其他目录是实际项目

---

### Step 2: 启动 Claude 并安装插件

```bash
# 在 workspace 根目录启动 Claude（使用你创建的目录）
cd ~/workspace  # 或你的自定义路径

# 启动 Claude Code
claude
```

在 Claude Code 中执行：

```bash
# 1. 添加 marketplace
/plugin marketplace add affaan-m/everything-claude-code

# 2. 安装插件
/plugin install everything-claude-code@everything-claude-code

# 3. 验证插件安装
/plugin list
```

**验证成功标志**：
- 看到 `everything-claude-code@everything-claude-code` 已安装
- 可以使用 `/plan`, `/tdd`, `/code-review` 等命令

---

### Step 3: 配置 SessionStart Hook（一次性，永久生效）

Hook 让每次 Claude Code 在 **此工作区** 启动时**自动注入** `CLAUDE.md`，无需手动说"初始化"。

> **为什么不写到全局 `~/.claude/settings.json`？**
> 全局 hook 会在你打开任何项目时执行，包括无关项目。
> 工作区级 hook 只在 `$WORKSPACE_ROOT` 下启动 Claude 时才生效。

**在启动 Claude 之前**，手动执行以下命令（替换为你的实际路径）：

```bash
# 1. 在 workspace root 下创建 .claude 目录（若不存在）
mkdir -p ~/workspace/.claude   # Linux/macOS
# 或
mkdir -p /mnt/c/Users/YourName/Documents/workspace/.claude   # Windows WSL

# 2. 创建工作区级配置文件（包含 SessionStart hook）
cat > ~/workspace/.claude/settings.local.json << 'EOF'
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "cat /path/to/your/workspace/claude-assistant/CLAUDE.md"
          }
        ]
      }
    ]
  }
}
EOF
```

> **⚠️ 替换路径**：把 `command` 中的路径改为你的实际 workspace 路径：
> - Linux/macOS：`/Users/you/workspace/claude-assistant/CLAUDE.md`
> - Windows WSL：`/mnt/c/Users/you/Documents/workspace/claude-assistant/CLAUDE.md`

> **为什么用 `settings.local.json` 而不是 `settings.json`？**
> `settings.local.json` 不会被 git 追踪（建议加入 `.gitignore`），适合存放本机路径等个人配置。

**验证方式**：重新启动 Claude Code，第一条消息前 hook 会自动执行（无界面提示，在后台注入上下文）。

> **注意**：`.claude/` 目录必须在**启动 Claude 之前**手动创建，Claude 不会自动创建它。

---

### Step 4: 验证安装

**配置了 SessionStart Hook（Step 3）**：
- ✅ 重新启动 Claude Code，无需任何操作，上下文已自动注入
- ✅ 直接开始使用即可

**未配置 Hook / 手动触发**：

在 Claude Code 中输入：

```
请读取 CLAUDE.md 初始化 AI 助手
```

**配置完成后，之后每次启动均自动生效，无需重复操作。**

---

## 🎯 常用命令（Top 10）

| 命令 | 用途 | 示例 |
|------|------|------|
| `/plan` | 规划功能 | `/plan "添加用户登录"` |
| `/tdd` | 测试驱动开发 | `/tdd` |
| `/code-review` | 代码审查 | `/code-review` |
| `/build-fix` | 修复构建 | `/build-fix` |
| `/e2e` | E2E测试 | `/e2e` |
| `/learn-eval` | 学习模式 | `/learn-eval` |
| `/skill-create` | 生成技能 | `/skill-create` |
| `/refactor-clean` | 清理代码 | `/refactor-clean` |
| `/update-docs` | 更新文档 | `/update-docs` |
| `/orchestrate` | 多Agent | `/orchestrate` |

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
# 手动清理 30 天前的备份
bash scripts/cleanup-archive.sh

# 预览模式（不实际删除）
bash scripts/cleanup-archive.sh --dry-run
```

详见：`_archive/README.md`

---

## 🔄 执行层替换指南

Layer 1（执行层）通过 `CA_AGENT_RUNNER` 环境变量控制，**Layer 2-4 完全不需要修改**。

### 默认执行层（claude-code + ECC）

```bash
# 默认，无需设置
CA_AGENT_RUNNER=claude-code ./scripts/agent-spawn.sh --role developer --task-id $TASK_ID
```

### 调试模式（不实际运行，仅打印命令）

```bash
CA_AGENT_RUNNER=echo ./scripts/agent-spawn.sh --role developer --task-id $TASK_ID
# 输出：[DRY-RUN] CA_AGENT_RUNNER=echo; system-prompt: ...; user-msg: ...
```

### 自定义执行层

```bash
# 自定义 runner 接收两个参数：
#   --system-prompt-file <path>   角色定义（Markdown 文件）
#   --message <string>            用户消息（读 inbox，写 outbox 的指令）
CA_AGENT_RUNNER=/path/to/my-runner ./scripts/agent-spawn.sh --role developer --task-id $TASK_ID
```

### 替换时：哪些保留，哪些修改

| 组件 | 替换时 | 说明 |
|------|--------|------|
| `system/soul/` 角色人格层 | **保留** | 与执行层无关 |
| `projects/` `notes/` `tasks/` `memory/` | **保留** | PM 层与执行层无关 |
| `system/agents/roles/*.md` 角色定义 | **保留内容，按需调整格式** | 内容不变；若新 runner 的 system-prompt 格式不同，需调整 Markdown 结构 |
| `system/agents/queue/` JSONL 消息协议 | **保留** | message/v1 schema 是编排协议，与执行层无关 |
| `scripts/` 编排脚本（除 agent-spawn） | **保留** | queue-init / monitor / message / kill / status 均与执行层无关 |
| `scripts/agent-spawn.sh` | **只加 case 分支** | 在 `case "$CA_AGENT_RUNNER"` 中添加新分支 |
| `scripts/lib/config.sh` | **只改默认值** | 修改 `CA_AGENT_RUNNER` 的默认值 |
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
claude-assistant/projects/private/
claude-assistant/notes/private/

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
rsync -av claude-assistant/ backup/assistant-$(date +%Y%m%d)/
```

---

## 📖 相关资源

### Everything Claude Code 官方文档

- **插件文档**: `everything-claude-code/README.md`
- **示例**: `everything-claude-code/examples/`
- **Shorthand Guide**: [X/Twitter Guide](https://x.com/affaanmustafa/status/2012378465664745795)
- **Longform Guide**: [X/Twitter Longform](https://x.com/affaanmustafa/status/2014040193557471352)

### Claude Code 文档

- **官方网站**: https://claude.ai/download
- **GitHub**: https://github.com/anthropics/claude-code

---


有问题？查看 [REFERENCE.md](./REFERENCE.md)
