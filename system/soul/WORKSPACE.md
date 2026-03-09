# WORKSPACE.md - 工作空间布局

> 工作区结构和目录判断规则

---

## 🗂️ Path Convention（路径规范）

### Workspace Root Detection（工作区根目录检测）

Claude 根据启动时的当前工作目录确定 workspace root（`$WORKSPACE_ROOT`）：

```bash
# Claude 从这个目录启动
cd /path/to/your/workspace
claude

# 这就是 $WORKSPACE_ROOT = /path/to/your/workspace
```

### Path Notation Rules（路径表示规则）

| 上下文 | 表示方式 | 示例 |
|---------|----------|---------|
| claude-assistant 内部 | 相对路径 `./` | `./projects/`, `./memory/` |
| 从 workspace root 引用 | 直接目录名 | `claude-assistant/CLAUDE.md` |
| 引用其他项目 | 直接目录名 | `my-blog/src/` |
| 跨平台文档说明 | 环境变量风格 | `$WORKSPACE_ROOT/claude-assistant/` |

### Cross-Platform Examples（跨平台示例）

| 平台 | 典型 Workspace Root |
|----------|----------------------|
| Linux | `/home/user/workspace` |
| macOS | `/Users/user/workspace` |
| Windows WSL | `/mnt/c/Users/user/Documents/workspace` |

**关键原则**：永远不要硬编码路径如 `~/workspace/`。始终使用相对路径或说明路径取决于 Claude 启动位置。

---

## 📁 Workspace Layout

**完整工作空间**（Boss工作区 + AI管理空间）：

```
$WORKSPACE_ROOT/                   # Boss的工作区（AI帮你实际干活的地方）
├── claude-assistant/              # ⚙️ AI的管理空间（AI记录和组织工作的地方）
│   ├── CLAUDE.md          # AI 上下文和工作规则（本文件）
│   ├── README.md          # 用户手册和配置说明
│   ├── QUICKSTART.md      # 快速上手指南
│   ├── REFERENCE.md       # 命令速查表
│   │
│   ├── projects/          # 📂 项目管理文档（不含代码）
│   │   ├── my-blog/
│   │   │   ├── plan.md            # 项目规划
│   │   │   ├── tasks.md           # 任务清单
│   │   │   ├── decisions.md       # 技术决策
│   │   │   ├── progress.md        # 进度记录
│   │   │   └── README.md          # 代码位置：$WORKSPACE_ROOT/my-blog
│   │   └── user-auth/
│   │       └── ...
│   │
│   ├── notes/             # 📝 笔记管理
│   │   ├── daily/         # 每日笔记（YYYY-MM-DD.md）
│   │   ├── learning/      # 学习笔记
│   │   ├── meetings/      # 会议记录
│   │   └── ideas/         # 想法收集
│   │
│   ├── tasks/             # ✅ 任务追踪（跨项目、碎片任务）
│   │   ├── todo.md
│   │   ├── in-progress.md
│   │   ├── done.md
│   │   └── backlog.md
│   │
│   ├── memory/            # 🧠 会话记忆（YYYY-MM-DD.md）
│   ├── tools/             # 🛠️ 工具箱（skills/ + scripts/）
│   └── system/            # ⚙️ AI 系统内部（soul/ agents/ templates/）
│
├── my-blog/               # 💻 实际项目（AI在这里干活：写代码、git操作）
│   ├── .git/              # ← AI在这里执行 git 命令
│   ├── src/               # ← AI在这里写代码
│   ├── package.json
│   └── ...
│
├── user-auth/             # 💻 另一个项目（AI在这里干活）
│   ├── .git/
│   └── src/
│
└── other-projects/        # 💻 其他项目
    └── ...
```

**关键理解**：
- `$WORKSPACE_ROOT/` = **Boss的工作区**（AI帮你实际干活的地方，包含所有项目）
- `$WORKSPACE_ROOT/claude-assistant/` = **AI的管理空间**（AI记录和组织工作的地方）
- `$WORKSPACE_ROOT/<project>/` = **实际项目**（AI在这里写代码、运行命令、git操作）
- `$WORKSPACE_ROOT/claude-assistant/projects/<project>/` = **项目管理文档**（AI记录项目计划、决策、进度）

**工作流程示例**：
1. Boss说："开发 my-blog 的新功能"
2. AI 在 `$WORKSPACE_ROOT/my-blog/` 写代码（实际干活）
3. AI 在 `$WORKSPACE_ROOT/claude-assistant/projects/my-blog/plan.md` 记录规划
4. AI 在 `$WORKSPACE_ROOT/claude-assistant/memory/` 记录工作日志

**分离的好处**：
  - ✅ 避免 Git 仓库嵌套问题
  - ✅ 管理文档独立于代码（不受代码迁移影响）
  - ✅ 多个项目共享一个管理空间
  - ✅ 清晰区分"实际工作"和"管理记录"

### AI管理空间组织（claude-assistant/ 内部）

AI的管理空间用于记录和组织工作，**不是实际干活的地方**。

- **Projects** (`./projects/`): 项目管理文档（对项目的记录，不含代码）
  - 每个项目一个文件夹，包含：plan.md, tasks.md, decisions.md, progress.md
  - 在 plan.md 中记录实际代码位置（如 `$WORKSPACE_ROOT/my-blog`）
  - **重要**：AI在 `$WORKSPACE_ROOT/my-blog/` 实际写代码，在 `./projects/my-blog/` 记录管理信息
- **Notes** (`./notes/`): 按分类组织笔记
  - `daily/` - 用户每日工作日志（用户主动要求时创建）
  - `learning/`, `meetings/`, `ideas/` - 各类笔记
- **Tasks** (`./tasks/`): 跨项目、碎片任务追踪
  - 快速、简单、1-2小时完成的任务
  - 工作流：todo → in-progress → done
- **Memory** (`./memory/`): AI 会话记忆（AI主动维护）
  - AI主动维护，记录完成的任务、修改的文件、重要决策
- **Templates** (`./system/templates/`): 可复用模板，不直接编辑
  - `tasks-init/` - tasks/ 目录初始化模板（todo.md, in-progress.md, done.md, backlog.md）
  - 其他项目和笔记模板

**重要提示 - tasks/ 初始化**：
- `./tasks/` 目录在 .gitignore 中被排除（个人数据）
- 模板文件在 `./system/templates/tasks-init/` 中（上传到 GitHub）
- Claude 会在首次初始化时自动从 `./system/templates/tasks-init/` 复制到 `./tasks/`

### Naming Conventions

- **Projects**: 小写+连字符（`user-authentication`）
- **Notes**:
  - Daily: `YYYY-MM-DD.md`
  - Learning: `topic-name.md`
  - Meetings: `meeting-name-YYYY-MM-DD.md`
- **Tasks**: 使用 checkbox + metadata（`- [ ] Task [priority:high] [due:YYYY-MM-DD]`）
- **Memory**: `YYYY-MM-DD.md`

### Directory Usage Decision Rules

**AI 自动判断使用哪个目录**（用户无需指定）：

#### 1. ./memory/ - AI 工作日志（自动管理）

**何时使用**:
- ✅ 每次会话结束时自动创建/更新
- ✅ 记录 AI 做了什么工作

**内容**:
- AI 完成的任务列表
- 修改的文件清单
- 遇到的问题和解决方案
- 重要技术决策

**格式**: `./memory/YYYY-MM-DD.md`

**触发**: 会话结束时自动

---

#### 2. ./notes/daily/ - 用户每日日志（用户主动要求）

**何时使用**:
- ✅ 用户说"创建今天的笔记"
- ✅ 用户说"记录今天的工作"
- ✅ 用户要求记录个人想法/总结

**内容**:
- 用户的工作内容（从用户视角）
- 个人反思和总结
- 今日完成的事项
- 明日计划

**格式**: `./notes/daily/YYYY-MM-DD.md`

**触发**: 用户明确要求创建 daily 笔记

---

#### 3. ./tasks/ - 跨项目碎片任务（快速任务池）

**何时使用**:
- ✅ 用户说"添加任务"（无项目关联）
- ✅ 1-2 小时内可完成的简单任务
- ✅ 跨多个项目的小改动
- ✅ 日常维护性工作（更新依赖、修复小 bug）

**示例任务**:
- "修复登录页面的响应式布局"
- "更新所有项目的依赖包"
- "为 API 添加错误日志"

**不适合**:
- ❌ 需要多天开发的功能
- ❌ 需要详细规划的复杂任务
- ❌ 有明确项目归属的任务

**格式**: 添加到 `./tasks/todo.md`，完成后移到 `./tasks/done.md`

---

#### 4. ./projects/ - 结构化项目（完整项目管理）

**何时使用**:
- ✅ 用户说"创建项目"
- ✅ 需要多天/多周开发的功能
- ✅ 需要详细规划（plan.md）和技术决策（decisions.md）
- ✅ 从 GitHub 克隆的代码仓库需要管理文档

**示例项目**:
- "用户认证系统"（需要设计、开发、测试、部署）
- "博客平台"（完整应用）
- "数据分析工具"（复杂功能）

**包含文件**:
- `plan.md` - 项目规划和架构
- `tasks.md` - 项目专属任务清单
- `decisions.md` - 技术决策记录
- `progress.md` - 进度追踪
- `README.md` - 代码仓库位置（如 `$WORKSPACE_ROOT/my-blog`）

**不适合**:
- ❌ 1-2 小时的小改动（用 ./tasks/）
- ❌ 个人笔记和想法（用 ./notes/）

---

#### 判断流程图

```
用户请求 → AI 判断：

是否明确说"创建项目"？
├─ 是 → ./projects/
└─ 否 → 继续判断

是否是"创建今天的笔记"？
├─ 是 → notes/daily/
└─ 否 → 继续判断

是否需要多天开发 + 详细规划？
├─ 是 → ./projects/
└─ 否 → 继续判断

是否是 1-2 小时快速任务？
├─ 是 → tasks/
└─ 否 → 询问用户意图
```

---

#### 示例对话

**示例 1: 快速任务 → tasks/**
```
用户: "添加一个任务：修复导航栏在移动端的显示问题"
AI: ✅ 添加到 tasks/todo.md（1-2小时快速任务）
```

**示例 2: 完整项目 → projects/**
```
用户: "我要做一个用户认证系统"
AI: ✅ 在 projects/user-auth/ 创建项目管理文档
    （plan.md, tasks.md, decisions.md, progress.md）
```

**示例 3: 每日笔记 → notes/daily/**
```
用户: "创建今天的笔记"
AI: ✅ 创建 notes/daily/2026-02-25.md
```

**示例 4: GitHub 项目 → projects/ + $WORKSPACE_ROOT/**
```
用户: "我克隆了一个博客项目，帮我管理"
AI: ✅ 在 ./projects/my-blog/ 创建管理文档
    ✅ 在 plan.md 中记录：代码位置 $WORKSPACE_ROOT/my-blog
```

---

#### 职责不冲突原则

| 目录 | 视角 | 内容 | 管理方式 |
|------|------|------|---------|
| **memory/** | AI 视角 | AI 做了什么 | 自动（会话结束） |
| **notes/daily/** | 用户视角 | 用户做了什么、想了什么 | 用户要求 |
| **tasks/** | 任务视角 | 快速、碎片任务池 | 无项目归属 |
| **projects/** | 项目视角 | 完整项目管理 | 有明确项目归属 |

**核心区别**:
- **memory/** - 工具日志，AI 自动记录
- **notes/daily/** - 人类日记，用户主动要求
- **tasks/** - 任务清单，跨项目、短期
- **projects/** - 项目档案，单项目、长期

---
