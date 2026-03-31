# Quickstart

> 目标：用最短路径把当前版本的 AgentTrace 跑起来。
>
> 想看完整背景：`README.md`
> 想看按场景使用：`TUTORIAL.md`
> 想查脚本和文件：`REFERENCE.md`

---

## 1. 进入 workspace 根目录启动 Claude

```bash
cd ~/workspace
claude
```

你应该在 **workspace 根目录** 启动，而不是在 `agent-trace/` 子目录里启动。

---

## 2. 运行 `/agent-trace`

在新会话里先输入：

```text
/agent-trace
```

这是当前版本的统一初始化入口。

它会触发 `session-initialization`，完成：

- 归档旧 memory
- 同步 skill
- 扫描 env-signal
- 检查 todo / recurring
- 读取 `system/INDEX.md`、`BOSS.instance.md`、`tasks/todo.md`
- 输出一份当天状态报告

---

## 3. 看懂初始化结果

正常情况下，你会看到一份简短状态摘要，重点关注：

- 记忆状态是否正常
- today 的待办数量
- 今天是否有 schedule 提醒
- 是否触发 weekly / monthly 类周期任务
- BOSS signal 是否需要整理

如果初始化输出显示 harness 健康问题，可以进一步检查：

- `tools/scripts/status.sh`：看整体状态
- `tools/scripts/garden.sh`：看清理与健康巡检结果
- `tools/scripts/validate.sh`：看结构校验
- `tools/scripts/enforce.sh`：看架构约束

---

## 4. 立刻可用的几种动作

### 场景 A：继续今天的工作

直接告诉 AI 你要做什么。

例如：

```text
检查今天未完成的任务
```

```text
继续上次的周报整理
```

```text
帮我更新某个项目的进度记录
```

### 场景 B：生成固定产出

如果今天满足触发条件，可以直接让 AI 使用：

- `weekly-report`
- `monthly-report`

例如：

```text
生成这周周报
```

```text
生成本月月报
```

### 场景 C：维护任务

任务相关入口围绕：

- `tasks/todo.md`
- `tasks/schedule.md`
- `tasks/recurring.md`
- `task-management` skill

例如：

```text
把这个事项加到待办
```

```text
查看今天要提醒的事项
```

### 场景 D：新增或整理 skill

如果你要新增工作流能力，先走 `skill-creator`，再落到：

```text
tools/skills/<name>/skill/SKILL.md
```

---

## 5. 当前版本最该记住的几点

1. **每次新会话先跑 `/agent-trace`**
2. **上下文入口是 `system/INDEX.md`，不是全量读仓库**
3. **skill 是目录包，不是单文件**
4. **harness 健康由 `status.sh` / `garden.sh` / `validate.sh` / `enforce.sh` 守住**
5. **代码项目在 workspace 其他目录里，`agent-trace/` 是 AI 管理空间**

---

## 常见问题

### 为什么我每次都要先跑 `/agent-trace`？

因为当前版本把会话初始化、上下文加载、周期检查、状态报告都收口到这个入口了。

### 如果我只想快速刷新上下文，也要跑它吗？

是。当前推荐做法仍然是重新执行 `/agent-trace`。

### 如果我看到文档还在讲旧的多 Agent 编排怎么办？

以当前仓库里的真实文件和脚本为准。当前版本的重点已经转到 harness engineering 与 AI 管理空间模型。

---

下一步建议：

- 想看完整定位：读 `README.md`
- 想看具体使用场景：读 `TUTORIAL.md`
- 想查脚本 / skill / 关键文件：读 `REFERENCE.md`