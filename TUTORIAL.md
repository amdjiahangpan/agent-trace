# Tutorial

> 这份教程讲当前版本的真实使用场景。
>
> 想快速跑起来，看 `QUICKSTART.md`；想查目录、脚本、skill，看 `REFERENCE.md`。

---

## 场景 1：新会话启动

### 什么时候用

- 刚打开 Claude 会话
- 觉得上下文丢了
- 没看到今天的任务或提醒

### 怎么做

```text
/agent-trace
```

### 会发生什么

AI 会走当前统一入口：

- 调用 `session-initialization`
- 运行初始化脚本
- 检查 memory、skills、todo、周期提醒
- 读取 `system/INDEX.md`、`system/soul/BOSS.instance.md`、`tasks/todo.md`
- 摘要读取 `tasks/schedule.md`、`tasks/recurring.md`
- 输出状态报告

### 你该关注什么

- 今天有没有待办
- 今天有没有提醒日命中的事件
- 是否触发周报 / 月报 / follow-up
- BOSS signal 是否需要整理

---

## 场景 2：最小闭环演示

这一节不追求覆盖所有能力，只用 2 个简单任务验证当前系统是否能从 Layer 4 发起工作，经由 Layer 2 组织上下文，在 Layer 1 完成执行，再把结果回写到 Layer 4。

```text
Layer 4 -> Layer 2 -> Layer 1 -> Layer 4
```

### 引导任务 A：文档任务闭环

#### 目标

验证一个文档型任务能否从 Layer 4 的任务表达进入系统，经由 Layer 2 组织上下文与执行，在 Layer 1 修改真实文件，最后把结果回写到 Layer 4。

#### 你可以直接这样说

```text
把“补一段最小闭环演示说明”加入待办，并完成这个文档任务；完成后更新任务状态，再补一条今天的工作记录。
```

#### 预期链路

```text
Layer 4: tasks/todo.md 提出任务
-> Layer 2: /agent-trace + 当前上下文装配 + 任务执行
-> Layer 1: 实际修改某个文档文件
-> Layer 4: 回写 todo / memory / notes 中的结果
```

#### 预期产物

- `tasks/todo.md` 中有该任务进入或状态变化
- 一个实际文档文件被修改
- 有一条工作记录被写回（例如 memory 或相关记录层）

#### 验证点

- 是否先通过 `/agent-trace` 完成初始化
- 是否把任务作为待办入口处理
- 是否真的修改了一个文档文件
- 是否在完成后回写了任务状态与工作记录

### 引导任务 B：代码任务闭环

#### 目标

验证一个最小代码任务能否从 Layer 4 的任务入口进入工作流，经过 Layer 2 的上下文组织与执行路径，在 Layer 1 对真实文件做轻量修改并做最小验证，最终把结果回写到 Layer 4。

#### 你可以直接这样说

```text
创建一个最小代码任务：对一个现有脚本或模板做一个小改动，完成后做最小验证，并更新任务状态与今天的工作记录。
```

#### 适合的改动范围

- 改一个脚本输出文案
- 改一个模板中的示例字段
- 改一个小型说明字符串

不要把这个任务扩展成多文件重构、新 feature、长链路调试或外部依赖安装。

#### 预期链路

```text
Layer 4: tasks/todo.md 提出代码任务
-> Layer 2: /agent-trace + 任务上下文 + 执行决策
-> Layer 1: 修改真实文件并做最小验证
-> Layer 4: 回写任务状态和工作记录
```

#### 预期产物

- `tasks/todo.md` 中有任务进入或状态变化
- 一个现有脚本 / 模板 / 代码文件被修改
- 至少完成一次最小验证
- 工作结果被补写回记录层

#### 验证点

- 是否先通过 `/agent-trace` 装配上下文
- 是否把代码修改作为任务推进，而不是直接跳过任务层
- 是否真的修改了现有文件
- 是否做了最小验证
- 是否在完成后回写了任务状态与工作记录

---

## 场景 3：查看和维护任务 / 日程

### 什么时候用

- 想看今天还没做完什么
- 想新增待办
- 想确认某个提醒是否已经进入系统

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

### 背后对应文件

- `tasks/todo.md`
- `tasks/schedule.md`
- `tasks/recurring.md`
- `task-management`

### 应该怎么理解

- `todo.md`：当前没做完的事
- `schedule.md`：带具体提醒日的事件
- `recurring.md`：周报、月报、follow-up 这类周期动作

---

## 场景 4：生成周报 / 月报

### 什么时候用

- 周一生成 Agent 调研周报
- 每月 1 日生成月报
- 初始化状态提示你今天命中了周期触发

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

### 输出位置

- 周报：`notes/reports/weekly/`
- 月报：`notes/reports/monthly/`

### 推荐顺序

先跑 `/agent-trace`，确认今天是否命中触发条件，再生成对应报告。

---

## 场景 5：新增或整理 skill

### 什么时候用

- 想把重复工作沉淀成 skill
- 想把旧 skill 调整成当前包结构
- 想补 script / tests

### 当前规则

先调用 `skill-creator`，再按统一目录落地。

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

---

## 场景 6：检查 harness 健康

### 什么时候用

- 初始化报告显示健康问题
- skill 没同步
- 最近 memory 缺失
- 文档和系统结构看起来对不上

### 当前可用检查点

- `tools/scripts/status.sh`
- `tools/scripts/garden.sh`
- `tools/scripts/validate.sh`
- `tools/scripts/enforce.sh`

### 如何理解

- `status.sh`：总览仪表盘
- `garden.sh`：哪里该清理、哪里在变脏
- `validate.sh`：关键结构有没有坏
- `enforce.sh`：当前架构约束有没有被破坏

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
| 我想理解系统定位 | `README.md` |
| 我想查文件 / 脚本 / skill | `REFERENCE.md` |
| 我想理解 AI 为什么读这些文件 | `system/INDEX.md` |
| 我想看当前 operator 约束 | `CLAUDE.md` |

---

## 当前版本的判断原则

如果某份说明还在强调这些内容：

- 旧的多 Agent 编排主叙事
- queue / spawn / monitor 作为主入口
- runner 切换抽象
- 把 Layer 3 或 Layer 4 写成 runtime 真相来源

那它就不是当前版本最可靠的入口。

当前版本应以 Layer 2 为 runtime truth source，再让 Layer 3 / Layer 4 挂接其上。