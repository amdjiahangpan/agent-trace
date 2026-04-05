# Tasks Directory Initialization

> 初始化 `tasks/` 目录的模板文件。
> 这些文件负责承接待办、进行中、完成记录与 backlog。

## 这组模板负责什么

`tasks/` 是业务工作面的一部分，用来组织今天要做什么、做到哪里、还有哪些想法尚未落地。

它负责：

- 记录当前待办
- 区分进行中与已完成事项
- 保存未来想法和长期 backlog
- 为 `/agent-trace` 初始化后的工作提供任务入口

---

## 首次设置

在工作区根目录执行：

```bash
mkdir -p tasks
cp system/templates/tasks-init/*.md tasks/
```

如果只想单独复制某些模板，也可以手动执行：

```bash
cd tasks
cp ../system/templates/tasks-init/todo.md .
cp ../system/templates/tasks-init/in-progress.md .
cp ../system/templates/tasks-init/done.md .
cp ../system/templates/tasks-init/backlog.md .
```

---

## 文件分工

| 文件 | 作用 |
|------|------|
| `todo.md` | 当前待办入口；session 初始化时直接 Read |
| `in-progress.md` | 跨会话进行中的工作记录 |
| `done.md` | 已完成事项归档 |
| `backlog.md` | 暂不执行的想法、长期计划 |
| `schedule.md` | 日程提醒来源；只做 shell 摘要 |
| `recurring.md` | 周期任务状态来源；只做 shell 摘要 |

---

## 与 `/agent-trace` 的关系

当前版本下，任务相关文件与 `/agent-trace` 的关系应理解为：

```text
/agent-trace
-> session initialization
-> Read tasks/todo.md
-> shell 摘要 tasks/schedule.md + tasks/recurring.md
-> 输出状态报告
-> 继续今天的任务
```

因此：

- `tasks/todo.md` 是当前待办入口
- `tasks/schedule.md` / `tasks/recurring.md` 提供摘要信息
- 其他模板文件用于组织工作记录与推进状态

---

## 使用原则

- 待办先写进 `todo.md`
- 正在推进但未完成的事项可移到 `in-progress.md`
- 完成后归档到 `done.md`
- 暂不执行但值得保留的事项放入 `backlog.md`
