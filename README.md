# Personal Assistant (claude-assistant)

> 🤖 AI 助手的管理空间 - 记录、组织、追踪您的开发工作
>
> 基于 Everything Claude Code 的智能助手工作流系统

---

## 📖 这是什么？

**claude-assistant** 是 AI 助手 Claude 的**管理空间**，不是代码仓库！

### 核心概念

```
$WORKSPACE_ROOT/              # 您的工作区（实际项目都在这里）
├── claude-assistant/         # ← 这个项目（AI的管理空间）
│   ├── projects/      # AI记录项目计划、决策、进度
│   ├── notes/         # AI整理笔记和知识
│   ├── tasks/         # AI追踪跨项目任务
│   └── memory/        # AI自动记忆工作日志
│
├── my-blog/                  # 实际项目（AI在这里写代码）
├── user-auth/                # 实际项目（AI在这里写代码）
└── ...                       # 其他项目
```

**关键理解**：
- ❌ **不是**：代码仓库、项目模板
- ✅ **而是**：AI 的"记事本" + "工作日志" + "项目管理看板"
- 🎯 **作用**：AI 在实际项目中干活，在这里记录和组织

### 工作方式

1. 您说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活）
3. AI 在 `claude-assistant/projects/my-blog/` 记录规划（管理记录）
4. AI 在 `claude-assistant/memory/` 记录工作日志（AI 记忆）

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
| **[soul/](./soul/)** | 模块化上下文 | 深入了解各个方面 |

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
│   ├── notes/                   # 笔记（daily/learning/meetings/ideas）
│   ├── tasks/                   # 跨项目任务池
│   ├── templates/               # 可复用模板
│   ├── soul/                    # 模块化上下文（AI配置）
│   └── memory/                  # AI会话记忆（自动）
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
| `claude-assistant/notes/` | 笔记 | 工作日志、学习笔记 |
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

# 4. 创建 CLAUDE.md 软链接到根目录（⚠️ 关键步骤）
ln -sf claude-assistant/CLAUDE.md CLAUDE.md
# Windows 用户如果软链接失败，可以复制文件：
# cp claude-assistant/CLAUDE.md CLAUDE.md

# 5. 安装 rules（必须在启动 Claude 之前）
# 选项 A：用户级规则（推荐，应用于所有项目）
cp -r everything-claude-code/rules/* ~/.claude/rules/

# 选项 B：项目级规则（仅应用于当前项目）
# cp -r everything-claude-code/rules/* claude-assistant/.claude/rules/
```

> **⚠️ 重要**：必须创建软链接（或复制）`CLAUDE.md` 到 workspace 根目录！
> - Claude Code 只自动加载**根目录或父目录**的 `CLAUDE.md`
> - 子目录的 `CLAUDE.md` 不会自动加载
> - 软链接可以保持文件同步（修改 `claude-assistant/CLAUDE.md` 自动生效）

> **注意**：Claude Code 插件系统不支持通过插件分发 `rules`（[上游限制](https://code.claude.com/docs/en/plugins-reference)）。你需要手动安装规则。

> **关键设计**：
> - Claude 在 workspace root 启动（您的工作区，包含所有实际项目）
> - 通过根目录的 `CLAUDE.md` 自动加载 AI 助手配置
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

### Step 3: 初始化 AI 助手

**如果已创建软链接（Step 1）**：
- ✅ Claude 会在启动时**自动读取** 根目录的 `CLAUDE.md`
- ✅ 无需手动初始化命令
- ✅ 直接开始使用即可

**如果使用复制方式或想手动触发初始化**：

在 Claude Code 中输入：

```
请读取 CLAUDE.md 初始化 AI 助手
```

Claude 会自动：
1. 读取 CLAUDE.md（AI 助手配置）
2. 理解 soul/ 目录的所有规则
3. 准备好管理空间（projects/, notes/, tasks/, memory/）

**首次启动后即可直接使用**，无需每次重新初始化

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
