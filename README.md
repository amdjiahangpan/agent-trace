# AgentTrace

> AI 工作留痕、上下文组织与办公管理系统。
>
> 它的重点不是某个执行器，而是把 AI 的工作过程沉淀成一个可初始化、可追踪、可复用的系统。

---

## 这是什么

`agent-trace/` 是放在 `$WORKSPACE_ROOT` 里的 **AI 管理空间**，不是业务代码仓库本体。

你可以把它理解成一套“AI 办公操作系统”：

- 负责会话初始化
- 负责知识地图与上下文入口
- 负责任务、笔记、项目、记忆这些工作面
- 负责把反馈写回为下一次可继续使用的上下文

真实的编码、分析、交付工作，仍然发生在 `$WORKSPACE_ROOT/<project>/` 里；`agent-trace/` 负责组织这些工作的轨迹与约束。

---

## 四层结构

```text
Layer 4 = business work surface
Layer 3 = persona / memory interface
Layer 2 = runtime / workflow core
Layer 1 = execution foundation
```

### Layer 4：business work surface

对应：`projects/`、`tasks/`、`notes/`、`memory/`

这是你最常直接感知到的层：项目管理、待办、日程、周报月报、每日记录都在这里。业务文件可能分散，但职责是稳定的：它们承接“今天要做什么、做了什么、留下什么”。

### Layer 3：persona / memory interface

对应：`system/soul/`

这一层描述 AI 如何理解用户、如何维持长期记忆、如何校准协作方式。它更像接口层和参考层，不应该反过来定义 runtime 真相。

### Layer 2：runtime / workflow core

对应：`tools/`、`system/INDEX.md`、`system/templates/agent-trace.md`

这是当前系统的核心真相来源。会话如何初始化、哪些文件会被读取、哪些文件只做摘要、任务上下文如何进入下一次工作，应该以这一层为准。

### Layer 1：execution foundation

对应：Claude Code 以及真实项目目录

这一层是具体执行现场。代码修改、命令执行、测试验证都在真实工作目录里发生。

---

## 像前后端一样理解这个系统

如果你想快速抓住重点，可以这样理解：

- **Layer 2 像后端**：提供 runtime / workflow core，定义会话入口、状态报告、上下文装配与约束。
- **Layer 3 + Layer 4 像前端**：把人格、记忆、任务、项目、笔记这些工作界面挂在 Layer 2 之上。
- **Layer 1 像执行环境**：真正去跑命令、改代码、生成产物。

所以这套系统的关键不是“上层文件多不多”，而是它们有没有通过 Layer 2 被组织起来。

---

## 当前最重要的运行入口

当前统一入口是：

```text
/agent-trace
```

它会进入：

```text
/agent-trace
-> session initialization
-> state report
-> task/context usage
-> feedback/writeback/selection
-> next task
```

在这个模型里：

- `system/INDEX.md` 决定“按需读什么”
- `tasks/todo.md` 直接参与初始化
- `tasks/schedule.md` 与 `tasks/recurring.md` 只做摘要，不全量读取
- Layer 2 是 runtime truth source

---

## 最小验证应该验证什么

初始化项目后，至少应能完成这条最小验证路径：

1. 从 workspace 根目录启动 Claude
2. 运行 `/agent-trace`
3. 看到状态报告
4. 确认任务 / 日程 / 周期提醒入口正常
5. 确认当前上下文选择的最小可观测字段已在文档与代码中对齐：

```text
priority_bucket
bucket_count
original_index
```

---

## 你最常会接触到的目录

```text
agent-trace/
├── projects/   # 项目管理文档
├── tasks/      # 待办、计划、日程、周期任务
├── notes/      # 报告、会议、分析
├── memory/     # 每日记录与 signal 来源
├── system/     # 知识地图、soul、模板
└── tools/      # skills 与共享脚本
```

其中：

- `projects/ tasks/ notes/ memory/` 更偏业务工作面
- `system/ tools/` 更偏系统核心与运行约束

---

## 文档怎么分工

| 文档 | 作用 |
|------|------|
| `README.md` | 系统定位、分层解释、核心与业务的关系 |
| `CLAUDE.md` | 仓库级操作约束 |
| `QUICKSTART.md` | 最短启动路径与最小验证 |
| `TUTORIAL.md` | 场景化使用教程 |
| `REFERENCE.md` | 事实索引与静态速查 |
| `system/INDEX.md` | 知识地图，指导按需加载 |

---

## 建议的使用顺序

### 只想先跑起来

读 `QUICKSTART.md`

### 想按场景用

读 `TUTORIAL.md`

### 想查脚本、skill、关键文件

读 `REFERENCE.md`

### 想理解 AI 为什么这样读文件

读 `system/INDEX.md`

---

## 当前版本的边界

如果某份文档还在强调这些内容：

- 旧的多 Agent 编排中心叙事
- queue / spawn / monitor 作为主入口
- runner 切换抽象
- 让 Layer 3 或 Layer 4 充当 runtime truth

那它就不是当前版本最可靠的入口。

当前版本的判断原则很简单：**Layer 2 定义运行真相，上层围绕它组织。**
