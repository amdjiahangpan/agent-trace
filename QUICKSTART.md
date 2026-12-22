# Quickstart

> 目标：用最短路径初始化 AgentTrace，并完成一次最小验证。
>
> 看系统定位：`README.md`
> 看场景教程：`TUTORIAL.md`
> 看事实索引：`REFERENCE.md`

---

## 1. 在 workspace 根目录启动你的 agent

```bash
cd ~/workspace
codex        # 或 claude、opencode、gemini……
```

不要在 `agent-trace/` 子目录里启动。当前模型假设你站在 `$WORKSPACE_ROOT`，而 `agent-trace/` 只是其中的 AI 管理空间。

---

## 2. 运行 `/agent-trace`

新会话第一句说「初始化 agent-trace」，任何 agent 都认。也可以输入：

```text
/agent-trace
```

多数 agent 要先注册斜杠命令，否则会提示未知命令。Claude Code 的做法是把 `agent-trace/system/templates/agent-trace.md` 复制到 `.claude/commands/`；其他 agent 放到各自的命令目录。

它会统一执行当前真实初始化路径：

1. 调用 `session-initialization`
2. 运行 `tools/skills/session-initialization/script/session-init.sh`
3. 检查 memory / skills / task 状态
4. 读取 `system/INDEX.md`、`system/soul/BOSS.instance.md`、`tasks/todo.md`
5. 用 shell 摘要 `tasks/schedule.md` 与 `tasks/recurring.md`
6. 输出状态报告和可用 skill 菜单

---

## 3. 看懂初始化结果

状态报告最值得先看这 5 件事：

- 记忆状态是否正常
- `tasks/todo.md` 是否有未完成事项
- 今天是否命中 `tasks/schedule.md` 提醒
- 是否触发周期动作（如周报 / 月报 / follow-up）
- BOSS signal 是否堆积过多

如果初始化提示 harness 有异常，再检查：

- `tools/scripts/status.sh`
- `tools/scripts/garden.sh`
- `tools/scripts/validate.sh`
- `tools/scripts/enforce.sh`

---

## 4. 理解最小运行闭环

当前最小闭环不是“打开会话直接聊天”，而是：

```text
/agent-trace
-> session initialization
-> 状态报告
-> 选择今天要做的任务
-> 使用上下文继续工作
-> 反馈 / writeback / 下次再选取上下文
```

这个闭环由外层 harness 的三层配合完成：

- Layer 2 是规则与技能，决定 agent 怎么做
- Layer 3 是长期记忆，Layer 4 是工作状态，记录学到了什么、做到哪了

---

## 5. 完成最小验证

做一次最小验证，确认当前文档描述和系统逻辑一致：

### 验证 A：入口正确

确认你能成功执行：

```text
/agent-trace
```

并看到：

- 初始化状态摘要
- 今日提醒 / 周期提醒
- skill 菜单

### 验证 B：任务入口正确

确认状态报告里明确出现或引用：

- `tasks/todo.md`
- `tasks/schedule.md`
- `tasks/recurring.md`

### 验证 C：当前上下文选择可观测字段已定义

当前 runtime 的最小可观测字段是：

```text
priority_bucket
bucket_count
original_index
```

它们表示：

- `priority_bucket`：当前记录落在哪个优先级桶
- `bucket_count`：该桶对应的反馈计数
- `original_index`：原始顺序位置

你不需要在初始化报告里直接看到这些字段，但后续文档和代码都应围绕这三个字段保持一致。

---

## 6. 初始化后最常见的下一步

### 继续今天的工作

```text
检查今天未完成的任务
```

### 生成本周周报

```text
生成这周周报
```

### 加一条待办

```text
把这件事加入待办
```

### 检查今天提醒

```text
看看今天有没有日程提醒
```

---

## 记住这 5 点

1. 每次新会话先跑 `/agent-trace`
2. `system/INDEX.md` 是知识地图，不是内容本体
3. `agent-trace/` 是 AI 管理空间，不是业务代码仓库
4. `tasks/todo.md` 直接参与初始化；`schedule.md` / `recurring.md` 只做摘要读取
5. 最小验证关注入口、状态报告、任务文件、以及 `priority_bucket` / `bucket_count` / `original_index`
