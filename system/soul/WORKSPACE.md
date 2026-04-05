# WORKSPACE.md - 工作空间接口说明

> 说明 `agent-trace/` 在整个 workspace 中扮演什么角色。
> 这是 Layer 3 / Layer 4 的接口说明，不是 runtime 核心定义文件。

---

## 基本关系

```text
$WORKSPACE_ROOT/
├── agent-trace/      # AI 管理空间
├── <project-a>/      # 真实项目
├── <project-b>/      # 真实项目
└── ...
```

关键理解：

- `$WORKSPACE_ROOT/` 是你的工作区
- `agent-trace/` 是 AI 的管理空间
- `$WORKSPACE_ROOT/<project>/` 才是实际编码、测试、git 操作发生的地方

---

## 这份文档负责什么

它只回答两个问题：

1. `agent-trace/` 和真实项目目录如何分工
2. Layer 4 的业务工作面如何挂到 Layer 2 之上

它**不负责**定义：

- `/agent-trace` 的完整运行语义
- session 初始化加载顺序
- runtime 选择策略

这些内容应以 Layer 2 文档为准：

- `system/INDEX.md`
- `system/templates/agent-trace.md`
- `tools/skills/session-initialization/skill/SKILL.md`

---

## `agent-trace/` 的职责

`agent-trace/` 不是业务代码仓库，而是 AI 管理空间，主要承接：

- `projects/`：项目管理文档
- `tasks/`：待办、计划、日程、周期任务
- `notes/`：报告、会议、分析等笔记
- `memory/`：每日记录与 signal 来源
- `system/`：知识地图、人格/记忆接口、模板
- `tools/`：skills 与共享脚本

这些内容共同构成 Layer 4 的业务工作面，以及 Layer 3 的接口层。

---

## 真实项目目录的职责

真实项目目录位于 `$WORKSPACE_ROOT/<project>/`，负责：

- 写代码
- 跑测试
- 执行构建
- 做 git 操作
- 产出业务功能

因此常见工作方式是：

1. 在 `agent-trace/` 中记录任务、计划、决策
2. 在真实项目目录中执行开发与验证
3. 回到 `agent-trace/` 中沉淀结果

---

## 像前后端一样理解 workspace

可以把 workspace 粗略理解为：

- Layer 2 像后端：定义入口、加载边界、状态报告、上下文装配
- Layer 3 + Layer 4 像前端：承接人格、记忆、任务、项目、笔记这些工作界面
- 真实项目目录像执行现场：真正产生产物

所以 `agent-trace/` 的价值不在于替代项目目录，而在于组织它们。

---

## 目录判断原则

### 更适合放到 `tasks/`

- 跨项目的小任务
- 短期待办
- 日程和周期提醒

### 更适合放到 `projects/`

- 明确属于某个项目的长期工作
- 需要记录计划、决策、进度的事项

### 更适合放到 `notes/`

- 报告、会议、分析、研究材料

### 更适合放到 `memory/`

- AI 每日工作记录
- boss-signal / env-signal 来源

---

## 当前版本的边界

如果某份文档还在强调这些内容：

- 会话开始自动全量加载 soul 文件
- `agent-trace/` 直接替代真实项目目录
- Layer 3 / Layer 4 反向定义 runtime 核心
- 旧的多 Agent 编排中心作为主叙事

那应视为旧叙事，不应继续沿用。