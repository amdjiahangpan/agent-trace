# ⚡ 第一天怎么用

> **☕ 记一件事，做掉它，再换个会话接着聊**
>
> 走完这一遍，你就知道 AgentTrace 平时是怎么用的了。

还没装的话，先照 [README 的「开始使用」](./README.md#-开始使用)装好，再回到这里。

## 1. 🚪 开工

从放项目的目录启动 agent，别进到 `agent-trace/` 或某个项目里面：

```bash
cd ~/workspace
claude        # 或 codex、opencode、gemini
```

第一句话说：

```text
初始化 agent-trace
```

以后每次新开会话，都从这句话开始。

## 2. 👀 看报告

agent 会读一遍你的待办、偏好和日程，然后报给你，开头大概是这样：

```text
📝 AgentTrace 初始化完成 [2026-03-16]

记忆状态：✅ 正常
待办事项：1 项
今日日程：无
周期任务：无
BOSS 信号：0 条
```

先看待办和日程，今天要干什么都在这两行。剩下几行平时扫一眼就行：

- **记忆状态**：今天的工作记录建好没有。刚装好时有 ⚠️ 很正常，用起来就有了。
- **周期任务**：每周、每月固定要做的事，今天轮到了会提醒你。
- **BOSS 信号**：BOSS 就是你。你纠正过 agent 的话会先攒在这里，满 5 条会提醒你整理成长期偏好。

待办里那条「示例任务」是模板自带的，让 agent 删掉就行。

## 3. ✍️ 记一件事，做掉它

挑一件今天真要做的小事，直接说：

```text
把「给 my-blog 的 README 补上安装步骤」加入待办，计划今天做
```

打开 `agent-trace/tasks/todo.md`，里面会多一行。接着让它干：

```text
做刚才那条待办，做完更新状态，再记一笔今天的工作记录
```

做完再看两个地方：`todo.md` 里那条已经不在未完成的事里，`agent-trace/memory/` 下今天日期的文件里，写着做了什么。

## 4. 🐎 换匹马试试

关掉这个会话，新开一个，最好换一个 agent。先说「初始化 agent-trace」，再问：

```text
今天做了什么？还剩什么没做？
```

新来的 agent 没见过刚才的对话，答案是从那两个文件里读出来的。

## 💬 平时怎么说

| 你想 | 就说 |
|---|---|
| 看还剩什么没做 | 检查今天未完成的任务 |
| 记一件要做的事 | 把这件事加入待办，周四做 |
| 标记一件事做完了 | 组会的 PPT 做完了，标记完成。也可以在看板上点「完成」，点错了点「撤销」 |
| 到时候提醒我 | 4 月 2 日有组会，提前一天提醒我 |
| 查以前为什么这么定 | 翻翻记录，搜索当时为什么选了 SQLite |
| 让它记住一个习惯 | 以后提交信息都用中文，记下来 |
| 把常做的事变成 skill | 把刚才这个流程整理成一个 skill |

提醒会出现在当天的初始化报告里，不会弹窗，所以那天得开一次工才看得到。

## 🩹 卡住了

| 碰到的情况 | 怎么办 |
|---|---|
| agent 不知道 agent-trace 是什么 | 看看是不是从 `workspace/` 启动的。是的话，让它先读 `agent-trace/AGENTS.md` |
| 它说找不到某个 skill | 在 `workspace/` 里跑 `bash agent-trace/tools/scripts/sync-skills.sh`，再新开会话 |
| 看板打不开 | 跑 `python3 agent-trace/tools/scripts/dashboard.py --ensure-server`，再开 <http://localhost:8765/> |
| 报告里有 ⚠️ 看不懂 | 直接问它这条是什么意思、要不要处理 |

想打 `/agent-trace` 代替那句开场白，得先注册成命令。Claude Code 这样做，其他 agent 放到各自的命令目录：

```bash
mkdir -p .claude/commands
cp agent-trace/system/templates/agent-trace.md .claude/commands/
```

## 📚 接下来

想知道为什么这么设计，看 [README 的「设计原则」](./README.md#-设计原则)。想按场景找做法，看 [TUTORIAL](./TUTORIAL.md)。
