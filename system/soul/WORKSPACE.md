# WORKSPACE.md - 工作空间接口说明

> 说明 `agent-trace/` 在整个 workspace 中扮演什么角色。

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

它主要回答两个问题：

1. `agent-trace/` 和真实项目目录如何分工
2. 工作记录、任务、项目材料应该放在哪里

---

## `agent-trace/` 的职责

`agent-trace/` 不是业务代码仓库，而是 AI 管理空间，主要承接：

- `projects/`：项目管理文档
- `tasks/`：待办、计划、日程、周期任务
- `notes/`：报告、会议、分析等笔记
- `memory/`：每日记录与 signal 来源
- `system/`：知识地图、人格/记忆接口、模板
- `tools/`：skills 与共享脚本

这些内容共同构成 AI 在工作区中的记录面、任务面和协作面。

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

