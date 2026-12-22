# 🐎 AgentTrace

> **📝 AI 工作留痕与接力系统**
>
> 换马不换鞍，agent 随时可以换，规则、记忆和做到一半的活都跟着你走。

美国西部的牛仔，马死了就留在原地，鞍却一定自己扛走，不管要在沙漠里走多远。马是消耗品，鞍是跟自己身体磨合好的界面。这段话出自东京大学名誉教授和田英一，[HHKB 键盘](https://happyhackingkb.com/jp/)是他和 PFU 一起研发的。他说的马是电脑，鞍是键盘。

放到现在，马是 coding agent，说不定下个月就换一匹。鞍是你定的规矩、你的偏好、待办和每天的工作记录，这些得自己带着。AgentTrace 做的是这副鞍：一个你自己管的文件夹，规矩和记录都写成 Markdown，哪个 agent 来了都能读。

这一层英文里常叫 outer harness，也就是外层 harness，中文还没有定译。harness 的本义是马具，[trace](https://en.wikipedia.org/wiki/Horse_harness#Traces) 是马具上的挽绳，马的力气靠它传到车上。trace 更常见的意思是痕迹，这里两个意思都用得上。

AgentTrace 自己不跑 agent，得配着 Claude Code、Codex 这类工具用。另外有个同名的 [Agent Trace](https://agent-trace.dev) 规范，用来标记哪些代码是 AI 写的，跟这里没关系。

## 🤔 为什么需要它

> **🛒 东市买骏马，西市买鞍鞯，南市买辔头，北市买长鞭**
>
> 木兰备齐一套鞍马，跑了四个集市。现在给 agent 配 harness，也差不多是这个跑法。

先认几个词：

| 词 | 意思 | 例子 |
|---|---|---|
| 🤖 coding agent | 能自己读写文件、跑命令的 AI 助手 | Claude Code、Codex、OpenCode |
| 🧰 harness | 模型以外，让 agent 能干活的所有东西 | 规则、工具、记忆、权限 |
| 🛩️ 控制平面（control plane） | 同时管好几个 agent 的界面，派活、看结果都在这里，像个驾驶舱 | [T3 Code](https://github.com/pingdotgg/t3code)、[Orca](https://github.com/stablyai/orca) |
| 📘 skill | 写给 agent 的操作说明，碰到那类事才会加载 | 怎么写周报、怎么维护待办 |

LangChain 有篇文章把 agent 写成 [Agent = Model + Harness](https://www.langchain.com/blog/the-anatomy-of-an-agent-harness)。Claude Code 和 Codex 出厂自带一套 harness，agent 循环、内置工具和系统提示词都在里面，这是内层。你自己往上加的规则文件、skill、检查脚本是外层。这个叫法取自 [Birgitta Böckeler 的文章](https://martinfowler.com/articles/harness-engineering.html)，她有时也写成 user harness，各家的叫法还没统一。

外层的麻烦是太散。光是 skill，Claude Code 从 `.claude/skills/` 读，Codex 从 `.agents/skills/` 读，两边得各放一份。记忆更是各存各的，换一个 agent 得从头交代一遍。一直用同一个也好不到哪儿去，上个月踩过的坑，它下个月照样可能再踩。

AgentTrace 把这些收到一处。入口是 [AGENTS.md](https://agents.md)，skill 按 [Agent Skills](https://agentskills.io) 的格式写，这两种格式很多 agent 都认。其余是普通的 Markdown 和一些脚本。

## 🏗️ 四层结构

> **🐢 中间三层，越往下变得越慢**
>
> Stewart Brand 讲文明怎么分层时写过一句「[快的负责学，慢的负责记](https://longnow.org/ideas/pace-layers/)」。这里拿来分文件夹。

<p align="center">
  <img src="assets/layers.svg" width="860" alt="最上面是控制平面，最下面是第 1 层执行层，中间第 4、3、2 层是 AgentTrace，也就是外层 harness。执行层把工作记录到第 4 层，再整理到第 3 层和第 2 层，下次开工时按需读回来。">
</p>

上面接控制平面，下面接 coding agent，中间三层是 AgentTrace。图是按分工画的，真跑起来，控制平面直接启动 agent，agent 再自己来读中间的文件。

- 📋 **第 4 层 工作状态，天天写。** 待办、计划、笔记、当天干了什么都放这里，记错了改掉就行。
- 🧠 **第 3 层 长期记忆，攒一阵才更新。** 存着你的偏好和踩过的坑。踩过的坑碰上报错才翻，偏好是每次开工必读的，所以随口说的一句话不会直接进来，要等整理。
- ⚙️ **第 2 层 规则与技能，轻易不动。** 入口、skill 和脚本会牵动所有 agent，改得最少。
- 🤖 **第 1 层 执行层，随时可以换。** agent 在这一层，也就是那匹马。它内部怎么跑，AgentTrace 不管。

写过后端的人可以把 agent 当成无状态的进程，随时能换掉重来，因为状态都在外面的文件夹里。

### 🧭 强在事前，弱在事后

Böckeler 把外层 harness 分成两类，动手前告诉 agent 怎么做的叫前馈（guides），做完检查对不对的叫反馈（sensors）。AgentTrace 明显偏前一类，`AGENTS.md`、skill，还有记着什么信息在哪个文件的[知识地图](./system/INDEX.md)，都属于前馈。

反馈这边只有 `validate.sh`、`enforce.sh` 几个脚本，查的也只是 AgentTrace 自己的文件。代码写得对不对，还得靠各个项目自己的测试和 lint。

## 🌱 记下来的东西怎么用

> **🏇 鞍是骑出来的**
>
> 你纠正过的话、踩过的坑、反复做的事，整理一遍，以后都用得上。

想让 agent 变好，除了等下一版模型，也可以[改它读的规则、skill 和记忆](https://www.langchain.com/blog/continual-learning-for-ai-agents)。难的是知道该改哪儿，这得翻以前留下的痕迹。这里的痕迹是整理过的工作日志，没有细到每一步调用。

| 记下的事 | 什么时候整理 | 变成什么 |
|---|---|---|
| 💬 你纠正了 agent，或者说了自己的偏好 | 攒够 5 条会提醒你，反复出现的才收 | 用户偏好 `BOSS.instance.md` |
| 🩹 解决了一个环境问题 | 下次初始化时自动收 | 环境经验 `PLAYBOOK.instance.md` |
| 🔁 至少 3 天的记录里都有同一种操作 | 每月 1 日检查，你同意了才建 | 一个新 skill |

只有环境问题是自动收的，另外两种都等你来定。问题反复出现，人再回头去改 harness，Böckeler 管这个叫 steering loop，目前做到这一步。

按[常见的记忆分类](https://docs.langchain.com/oss/python/concepts/memory)，每天的记录是情景记忆（发生过什么），偏好和环境经验是语义记忆（知道什么），skill 是程序性记忆（怎么做）。

### 🔭 再往前是 RSI

[RSI](https://hai.stanford.edu/ai-definitions/what-is-recursive-self-improvement)（Recursive Self-Improvement，递归自我改进）说的是 AI 改进自己，再用改进过的自己接着改。AgentTrace 离那儿还远，现在是先把数据攒下来。最缺的是判断哪条经验真的管用，[`task-runtime.py`](./tools/scripts/task-runtime.py) 里有个排序的原型，日常流程还没接上。

## 📂 放在哪里

> **📍 跟项目并排放，所有项目共用一份**
>
> 塞进其中一个，在别的项目里就看不到你的待办和偏好了。

```text
workspace/
├── AGENTS.md            🚪 指向 agent-trace/AGENTS.md
├── my-blog/             💻 真实项目，有自己的 git
├── another-project/     💻 真实项目，有自己的 git
└── agent-trace/
    ├── AGENTS.md        ⚙️ 所有 agent 的共同入口
    ├── tools/           ⚙️ skill 和脚本
    ├── system/          ⚙️ 知识地图和模板
    │   └── soul/        🧠 偏好和环境经验
    ├── tasks/           📋 待办、日程、周期任务
    ├── projects/        📋 各项目的计划和决策，不放代码
    ├── notes/           📋 报告、会议记录、调研
    ├── memory/          📋 每天干了什么
    └── dashboard/       📊 把待办和日程汇成一页，自动生成
```

这些记录也很私人，混在项目仓库里，哪天一个 `git add .` 全跟着提交了。

记得从 `workspace/` 启动 agent，它才能同时看到记录和代码。

## 🔄 换一个 agent 接着做

> **💬 周一 Claude Code，周四 Codex**
>
> 聊天窗口一关，留下来的是几行字。

<p align="center">
  <img src="assets/trace.svg" width="860" alt="周一用 Claude Code，周四用 Codex，下周用 OpenCode。三次对话画成三道弧线，每结束一次，底部就多一条线。">
</p>

周一你和 Claude Code 商量怎么给博客加搜索。聊完，`tasks/todo.md` 里多了一行：

```markdown
- [ ] 给 my-blog 接上全文搜索 · 🗣️ 口头 · 📅 收录 2026-03-16 · 🗓️ 计划 2026-03-19
```

当天的 `memory/2026-03-16.md` 也记了几句：

```markdown
## 完成
- my-blog 搜索选型 → 用 SQLite FTS5，不另起搜索服务

## 问题
- 默认分词把整句中文当成一个词 → 改用 trigram
```

周四换成 Codex，开场说一句「初始化 agent-trace」。它会去读待办、你的偏好和当天的日程，报一遍你手上还有什么事。你问起周一为什么选 SQLite，它再顺着知识地图去翻那天的记录，平时不会把历史全塞进上下文。

## ⚖️ 几个取舍

> **📌 四条规矩，定得比较死**
>
> 第三条会让你多确认一步，这是故意的。

- 📝 **规则和 skill 只维护一份。** 以前给 Codex 单独复制过一份 skill，几个月后有 4 个过时了，现在改由脚本同步。`CLAUDE.md` 是留给旧版 Claude Code 的，里面只有一行引用。
- 📄 **只用文本文件，没有数据库。** 你和 agent 改的是同一份。看板是从这些文件生成的，直接改它会被下一次生成盖掉。
- 🙋 **你点头才算数。** 外面来的消息里有像待办的事，agent 只会列成候选，你同意了才写进 `todo.md`。
- 🔒 **方法公开，日子自己留着。** 仓库里只有模板、通用 skill 和脚本。待办、记忆、笔记、偏好和看板都写进了 [`.gitignore`](./.gitignore)，不会传上来。你自己写的 skill 要是带了人名、频道或内部地址，记得把整个目录也加进去。

## 🚀 开始使用

> **⌨️ 六行命令，再对 agent 说一句话**
>
> 要有 Bash、Python 3，和一个装好的 coding agent。控制平面有没有都行，直接开终端也能用。

```bash
mkdir -p ~/workspace && cd ~/workspace
git clone https://github.com/amdjiahangpan/agent-trace.git
ln -s agent-trace/AGENTS.md AGENTS.md
cp -n agent-trace/system/templates/tasks-init/{todo,in-progress,done,backlog}.md agent-trace/tasks/
touch agent-trace/tasks/{schedule,recurring}.md
bash agent-trace/tools/scripts/sync-skills.sh
```

### 🔌 接 agent

各家 agent 读的位置不太一样，照这张表接：

| agent | 规则从哪里读 | skill 从哪里读 | 还要做什么 |
|---|---|---|---|
| Codex | `AGENTS.md` | `.agents/skills/` | 不用 |
| OpenCode | `AGENTS.md` | `.agents/skills/` | 不用 |
| Claude Code | `CLAUDE.md`，没有才读 `AGENTS.md` | `.claude/skills/` | 新版不用，2.1.277 以前的要 `ln -s agent-trace/CLAUDE.md CLAUDE.md` |
| Gemini CLI | `GEMINI.md` | `.agents/skills/` | 在 `.gemini/settings.json` 里把 `context.fileName` 设为 `AGENTS.md` |
| 其他 | 各不相同 | 各不相同 | 认不出来的话，开场让它先读 `AGENTS.md` |

### 🛩️ 接控制平面

用 T3 Code 或 Orca，要打开整个 `workspace/`。只打开里面某个项目，有的 agent 会找不到入口。

### ✅ 试一下

第一句话说「初始化 agent-trace」，看到状态报告就算通了。看板在 <http://localhost:8765/>，可以一直开在侧栏。

## 🧩 换成你的工作

> **🎒 四层照旧，只换 skill**
>
> 先想清楚事情从哪里来、做完要记什么。

下面是几个例子，仓库里没有现成的：

| 工作 | 事情从哪里来 | 做完记什么 |
|---|---|---|
| 💻 软件开发 | issue、代码评审、线上故障 | 为什么这么选、故障怎么排查的 |
| 🔬 科研 | 论文、实验结果、组会 | 实验记录、被否掉的假设 |
| 🎓 教学 | 课程安排、学生提问 | 教案改了哪里、学生常错在哪 |
| 🤝 运营和协作 | 活动、会议、合作方 | 会上定了什么、跟进到哪了 |

自己写的话，新建 `tools/skills/<name>/skill/SKILL.md`，写清楚什么时候触发、去哪里读、结果记到哪个文件。下次初始化会自动发给各个 agent。

想让它每天开工先跑一遍，在 frontmatter 的 `metadata` 里加一行 `hook: session-init`，找到的事会列出来给你挑。细节见 [skill 说明](./tools/skills/README.md)。

## 📚 继续看

- ⚡ [QUICKSTART](./QUICKSTART.md)：先跑通一次
- 🗺️ [TUTORIAL](./TUTORIAL.md)：按场景找做法
- 🔍 [REFERENCE](./REFERENCE.md)：查目录、脚本和 skill
