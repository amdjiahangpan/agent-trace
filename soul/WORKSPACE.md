# WORKSPACE.md - 工作空间布局

> 工作区结构和目录判断规则

---

## 📁 Workspace Layout

**完整工作区**（双层结构）：

```
~/workspace/
├── claude-assistant/              # ⚙️ Meta-layer（元层：管理和组织）
│   ├── CLAUDE.md          # AI 上下文和工作规则（本文件）
│   ├── README.md          # 用户手册和配置说明
│   ├── QUICKSTART.md      # 快速上手指南
│   ├── REFERENCE.md       # 命令速查表
│   │
│   ├── claude-assistant/projects/          # 📂 项目管理文档（不含代码）
│   │   ├── my-blog/
│   │   │   ├── plan.md            # 项目规划
│   │   │   ├── tasks.md           # 任务清单
│   │   │   ├── decisions.md       # 技术决策
│   │   │   ├── progress.md        # 进度记录
│   │   │   └── README.md          # 代码位置：~/workspace/my-blog
│   │   └── user-auth/
│   │       └── ...
│   │
│   ├── claude-assistant/notes/             # 📝 笔记管理
│   │   ├── daily/         # 每日笔记（YYYY-MM-DD.md）
│   │   ├── learning/      # 学习笔记
│   │   ├── meetings/      # 会议记录
│   │   └── ideas/         # 想法收集
│   │
│   ├── claude-assistant/tasks/             # ✅ 任务追踪（跨项目、碎片任务）
│   │   ├── todo.md
│   │   ├── in-progress.md
│   │   ├── done.md
│   │   └── backlog.md
│   │
│   ├── claude-assistant/templates/         # 📋 可复用模板
│   └── claude-assistant/memory/            # 🧠 会话记忆（YYYY-MM-DD.md）
│
├── my-blog/               # 💻 代码仓库（实际项目代码）
│   ├── .git/
│   ├── src/
│   ├── package.json
│   └── ...
│
├── user-auth/             # 💻 另一个代码仓库
│   └── ...
│
└── other-projects/        # 💻 其他代码项目
    └── ...
```

**关键原则**：
- **claude-assistant/projects/** = 项目管理文档（plan, tasks, decisions, progress）
- **~/workspace/<project>/** = 实际代码仓库（.git, src, package.json 等）
- **分离的好处**：
  - ✅ 避免 Git 仓库嵌套问题
  - ✅ 灵活管理代码位置（可以在 ~/workspace/ 或其他位置）
  - ✅ 管理文档独立于代码（不受代码迁移影响）
  - ✅ 多个项目共享一个管理工作区

### File Organization Principles

- **Projects** (`claude-assistant/projects/`): 项目管理文档（仅管理层面，不含代码）
  - 每个项目一个文件夹，包含：plan.md, tasks.md, decisions.md, progress.md
  - 在 plan.md 或 README.md 中记录代码仓库位置
- **Notes** (`claude-assistant/notes/`): 按分类组织笔记
  - `daily/` - 用户每日工作日志（用户主动要求时创建）
  - `learning/`, `meetings/`, `ideas/` - 各类笔记
- **Tasks** (`claude-assistant/tasks/`): 跨项目、碎片任务追踪
  - 快速、简单、1-2小时完成的任务
  - 工作流：todo → in-progress → done
- **Memory** (`claude-assistant/memory/`): AI 会话记忆（自动管理）
  - 每次会话结束自动创建/更新
  - 记录 AI 做了什么、修改了哪些文件
- **Templates** (`claude-assistant/templates/`): 可复用模板，不直接编辑
  - `tasks-init/` - tasks/ 目录初始化模板（todo.md, in-progress.md, done.md, backlog.md）
  - 其他项目和笔记模板

**重要提示 - tasks/ 初始化**：
- claude-assistant/tasks/ 目录在 .gitignore 中被排除（个人数据）
- 模板文件在 claude-assistant/templates/tasks-init/ 中（上传到 GitHub）
- Claude 会在首次初始化时自动从 claude-assistant/templates/tasks-init/ 复制到 claude-assistant/tasks/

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

#### 1. claude-assistant/memory/ - AI 工作日志（自动管理）

**何时使用**:
- ✅ 每次会话结束时自动创建/更新
- ✅ 记录 AI 做了什么工作

**内容**:
- AI 完成的任务列表
- 修改的文件清单
- 遇到的问题和解决方案
- 重要技术决策

**格式**: `claude-assistant/memory/YYYY-MM-DD.md`

**触发**: 会话结束时自动

---

#### 2. claude-assistant/notes/daily/ - 用户每日日志（用户主动要求）

**何时使用**:
- ✅ 用户说"创建今天的笔记"
- ✅ 用户说"记录今天的工作"
- ✅ 用户要求记录个人想法/总结

**内容**:
- 用户的工作内容（从用户视角）
- 个人反思和总结
- 今日完成的事项
- 明日计划

**格式**: `claude-assistant/notes/daily/YYYY-MM-DD.md`

**触发**: 用户明确要求创建 daily 笔记

---

#### 3. claude-assistant/tasks/ - 跨项目碎片任务（快速任务池）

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

**格式**: 添加到 `claude-assistant/tasks/todo.md`，完成后移到 `claude-assistant/tasks/done.md`

---

#### 4. claude-assistant/projects/ - 结构化项目（完整项目管理）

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
- `README.md` - 代码仓库位置（如 `~/workspace/my-blog`）

**不适合**:
- ❌ 1-2 小时的小改动（用 claude-assistant/tasks/）
- ❌ 个人笔记和想法（用 claude-assistant/notes/）

---

#### 判断流程图

```
用户请求 → AI 判断：

是否明确说"创建项目"？
├─ 是 → claude-assistant/projects/
└─ 否 → 继续判断

是否是"创建今天的笔记"？
├─ 是 → notes/daily/
└─ 否 → 继续判断

是否需要多天开发 + 详细规划？
├─ 是 → claude-assistant/projects/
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

**示例 4: GitHub 项目 → projects/ + ~/workspace/**
```
用户: "我克隆了一个博客项目，帮我管理"
AI: ✅ 在 projects/my-blog/ 创建管理文档
    ✅ 在 plan.md 中记录：代码位置 ~/workspace/my-blog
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
