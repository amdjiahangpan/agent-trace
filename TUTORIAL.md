# Tutorial

> 这份教程只讲当前版本的真实工作流。
>
> 如果你想先快速跑起来，看 `QUICKSTART.md`；如果你想查文件和脚本，看 `REFERENCE.md`。

---

## 场景 1：新会话启动并加载上下文

### 你什么时候会用到

- 刚打开一个新 Claude 会话
- 觉得上下文丢了，需要刷新
- 没看到今天的任务或日程提醒

### 怎么做

在 workspace 根目录里输入：

```text
/agent-trace
```

### 会发生什么

AI 会调用 `session-initialization`，并执行：

- memory 归档
- skills 同步
- env-signal 扫描
- todo / recurring 检查
- 读取 `system/INDEX.md`、`BOSS.instance.md`、`tasks/todo.md`
- 输出当天状态报告

### 你应该关注什么

- 今天是否有待办
- 今天是否有 schedule 提醒
- 是否触发 weekly / monthly / follow-up 类周期任务
- BOSS signal 是否堆积过多

---

## 场景 2：查看和维护任务 / 日程

### 你什么时候会用到

- 想看今天有哪些待办
- 想加一条新事项
- 想确认某个提醒是否已进入 schedule / recurring

### 常见说法

```text
查看当前未完成任务
```

```text
把这件事加入待办
```

```text
看看今天有没有日程提醒
```

```text
检查这个周期任务什么时候该执行
```

### 背后对应的核心位置

- `tasks/todo.md`
- `tasks/schedule.md`
- `tasks/recurring.md`
- `task-management`

### 适合的理解方式

- `todo.md`：现在还没做完的事
- `schedule.md`：具体日期提醒
- `recurring.md`：周报、月报、follow-up 这类周期动作

---

## 场景 3：生成周报 / 月报

### 你什么时候会用到

- 周一生成 Agent 调研周报
- 每月 1 日生成月报
- 初始化状态提示你某个周期任务已触发

### 常见说法

```text
生成这周周报
```

```text
生成本月月报
```

### 对应 skill

- `weekly-report`
- `monthly-report`

### 产出位置

- 周报：`notes/reports/weekly/`
- 月报：`notes/reports/monthly/`

### 当前推荐做法

先跑 `/agent-trace`，确认当天是否命中触发条件，再生成对应报告。

---

## 场景 4：新增或整理 skill

### 你什么时候会用到

- 想把重复工作流沉淀成 skill
- 想整理已有 skill 的结构
- 想补充 script / tests

### 当前规则

先用 `skill-creator`，再按目录式 skill 包结构落地。

### 目标结构

```text
tools/skills/<name>/
├── skill/SKILL.md
├── script/
└── tests/
```

### 常见说法

```text
帮我把这个流程整理成一个新 skill
```

```text
按当前 skill 包结构重构这个 skill
```

### 注意

当前版本不建议再回到单文件 skill 叙事；也不应把 skill 写进 `docs/` 或其他散落位置。

---

## 场景 5：排查 harness 异常或文档漂移

### 你什么时候会用到

- 初始化报告显示健康问题
- skills 没同步
- memory 最近缺失
- 文档和实际结构不一致

### 当前可用检查点

- `tools/scripts/status.sh`
- `tools/scripts/garden.sh`
- `tools/scripts/validate.sh`
- `tools/scripts/enforce.sh`

### 如何理解它们

- `status.sh`：给你一张总览仪表盘
- `garden.sh`：告诉你哪里该清理、哪里在变脏
- `validate.sh`：确认关键结构化文件格式没坏
- `enforce.sh`：确认当前架构约束没有被破坏

### 常见说法

```text
帮我检查当前 harness 状态
```

```text
看看最近是不是有结构漂移
```

```text
检查为什么初始化结果不对
```

---

## 什么时候读哪份文档

| 你现在的需求 | 去看哪份文档 |
|------|------|
| 我想先跑起来 | `QUICKSTART.md` |
| 我想理解项目定位 | `README.md` |
| 我想查脚本 / 文件 / skill | `REFERENCE.md` |
| 我想理解工具箱职责 | `tools/README.md` |
| 我想理解 AI 为什么读这些文件 | `system/INDEX.md` |

---

## 当前版本的一个判断原则

如果某份说明仍在强调：

- 旧的多 Agent 编排脚本
- queue / spawn / monitor
- runner 切换抽象
- 旧的 orchestration 中心叙事

那它就不是当前版本最可靠的入口。

请优先回到：

- `README.md`
- `QUICKSTART.md`
- `REFERENCE.md`
- `tools/README.md`
- `system/INDEX.md`

这几份文档来理解当前系统。