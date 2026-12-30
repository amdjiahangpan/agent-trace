# 🐎 AgentTrace

> **📝 AI 工作留痕与接力系统**
>
> 换马不换鞍，agent 随时可以换，规则、记忆和做到一半的活都跟着你走。

美国西部的牛仔，马死了就留在原地，鞍却一定自己扛走，不管要在沙漠里走多远。马是消耗品，鞍是跟自己身体磨合好的界面。这段话出自东京大学名誉教授和田英一，[HHKB 键盘](https://happyhackingkb.com/jp/)是他和 PFU 一起研发的。他说的马是电脑，鞍是键盘。

放到现在，马是 coding agent，就是 Claude Code、Codex 这类能自己读写文件、跑命令的 AI，说不定下个月就换一匹。鞍是你定的规矩、你的偏好、待办和每天的工作记录，这些得自己带着。

AgentTrace 就是这副鞍。它是一种范式，约定你的规矩和记录按什么结构存，哪些值得留，agent 什么时候来读。落到电脑上是一个文件夹，规矩和记录都写成 Markdown，配着你手上的 agent 用。名字里的 trace 是痕迹，也是马具上的[挽绳](https://en.wikipedia.org/wiki/Horse_harness#Traces)，马的力气靠它传到车上。

想直接装，跳到[开始使用](#-开始使用)。如果你找的是标记 AI 代码的 [Agent Trace](https://agent-trace.dev) 规范，那是另一个同名项目。

## 🤔 为什么需要它

> **🛒 东市买骏马，西市买鞍鞯，南市买辔头，北市买长鞭**
>
> 木兰备齐一套鞍马，跑了四个集市。现在给 agent 配规则、装 skill，也差不多是这个跑法。

agent 用久了，你手上会攒下不少东西：写过的规则，装过的 skill（写给 agent 的操作说明），让它记住的偏好。可它们散在各家自己的目录里。光是 skill，Claude Code 从 `.claude/skills/` 读，Codex 从 `.agents/skills/` 读，两边得各放一份。记忆更是各存各的，换一个 agent 得从头交代一遍。一直用同一个也好不到哪儿去，上个月踩过的坑，它下个月照样可能再踩。

这些都属于 harness。这个词本义是马具，现在指[模型以外、让 agent 能干活的所有东西](https://www.langchain.com/blog/the-anatomy-of-an-agent-harness)。Claude Code 和 Codex 出厂自带一套，内置工具、系统提示词都在里面，这是内层。你自己加的规则、skill 这些是[外层](https://martinfowler.com/articles/harness-engineering.html)（outer harness）。

AgentTrace 把外层收进一个文件夹。你只写一份，换哪个 agent 都能用。规则写在 [AGENTS.md](https://agents.md) 里，skill 用 [Agent Skills](https://agentskills.io) 格式，这两种写法很多 agent 都认。其余是普通的 Markdown，哪天你不用 AgentTrace 了，记录照样打得开。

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

当天的 `memory/2026/2026-Q1/2026-W12/2026-03-16.md` 也记了几句：

```markdown
## 完成
- my-blog 搜索选型 → 用 SQLite FTS5，不另起搜索服务

## 问题
- 默认分词把整句中文当成一个词 → 改用 trigram
```

周四换成 Codex，开场说一句「初始化 agent-trace」。它会去读待办、你的偏好和当天的日程，报一遍你手上还有什么事。你问起周一为什么选 SQLite，它再去翻那天的记录，平时不会把历史全塞进上下文。

## 🏗️ 四层结构

> **🐢 中间三层，越往下变得越慢**
>
> Stewart Brand 讲文明怎么分层时写过一句「[快的负责学，慢的负责记](https://longnow.org/ideas/pace-layers/)」。文件夹也可以这么分。

<p align="center">
  <img src="assets/layers.svg" width="860" alt="你在最上面的控制平面派活，最下面是第 1 层执行层，中间第 4、3、2 层是 AgentTrace，也就是外层 harness。执行层把工作记录到第 4 层，再整理到第 3 层和第 2 层，下次开工时按需读回来。">
</p>

最上面是你派活的地方。控制平面（control plane）指同时管好几个 agent 的界面，像个驾驶舱，比如 [T3 Code](https://github.com/pingdotgg/t3code) 和 [Orca](https://github.com/stablyai/orca)。没有也不要紧，直接开终端就行。最下面是干活的 agent。

中间三层是 AgentTrace，agent 开工前来读，干完写回去。越往下牵动的越多，所以改得越少。

- 📋 **第 4 层 工作状态，天天写。** 待办、计划、笔记、当天干了什么都放这里，记错了改掉就行。
- 🧠 **第 3 层 长期记忆，攒一阵才更新。** 存着你的偏好和踩过的坑。agent 每次开工都会先读你的偏好，所以你随口说一句不会马上写进来，反复出现才算。
- ⚙️ **第 2 层 规则与技能，轻易不动。** 这里改一处，所有 agent 都跟着变。哪类东西记在哪个文件，也写在这一层的[知识地图](./system/INDEX.md)里，agent 靠它找东西。
- 🤖 **第 1 层 执行层，随时可以换。** agent 在这一层，也就是那匹马。要记住的东西都在上面三层，换掉它不会丢。

## 🌱 记下来的东西怎么用

> **🏇 鞍是骑出来的**
>
> 你纠正过的话、踩过的坑、反复做的事，整理一遍，以后都用得上。

想让 agent 更合手，除了等下一版模型，也可以[改它读的规则、skill 和记忆](https://www.langchain.com/blog/continual-learning-for-ai-agents)。难的是知道该改哪儿，这得翻以前的记录。AgentTrace 会从里面挑出三样：

| 记下的事 | 什么时候整理 | 变成什么 |
|---|---|---|
| 💬 你纠正了 agent，或者说了自己的偏好 | 攒够 5 条会提醒你，反复出现的才收 | 你的偏好 `BOSS.instance.md`，BOSS 就是你 |
| 🩹 解决了一个环境问题，比如代理不通 | 下次初始化时自动收 | 环境经验 `PLAYBOOK.instance.md` |
| 🔁 至少 3 天的记录里都有同一种操作 | 每月 1 日检查，你同意了才建 | 一个新 skill |

只有环境问题是自动收的，另外两种都等你来定。偏好和环境经验存在 `system/soul/` 里，觉得哪条不对，直接打开改。

## 🧭 设计原则

> **🕸️ 一套数据结构，一张筛网**
>
> AgentTrace 是一种范式，规定工作环境里的信息怎么记、怎么筛、怎么用。

- 🌍 **只改环境，不改模型。** 规则、偏好和进度都写成文件，agent 开工前来读。
- 📓 **记忆归你，不归 agent。** 记录放在你的文件夹里，所有 agent 读写同一份。
- 📝 **先记录，后判断。** 当天的事照实写下，有没有用以后再看。
- 🕸️ **筛过才能长期保留。** 反复出现的偏好、已经解决的环境问题、经常重复的操作，才进长期记忆或变成 skill。
- 🔧 **改规则要有依据。** 从记录里找问题，一次只改一条。
- 🔁 **改完接着用，用完接着改。** 这个循环交给 agent 自己跑，就是 [RSI](https://hai.stanford.edu/ai-definitions/what-is-recursive-self-improvement)（Recursive Self-Improvement，递归自我改进）。

## ⚖️ 用之前要知道的

> **📌 五条，有好有坏**
>
> 第三条会让你多确认一步，这是故意的。

- 📝 **规则和 skill 只改一处。** `.claude/skills/` 和 `.agents/skills/` 里的是自动发过去的副本，直接改会在下次初始化时被盖掉，要改 `agent-trace/` 里的原件。
- 📄 **只用文本文件，没有数据库。** 你和 agent 改的是同一份，用什么编辑器都行。看板是照着这些文件生成的网页，待办可以在上面点「完成」和「撤销」，其他内容去改文件。
- 🙋 **你点头才算数。** agent 自己发现的待办会先列出来给你挑，你同意了才写进 `todo.md`。
- 🔒 **你的记录不进 git。** 待办、项目记录、笔记、记忆、偏好和看板都在 [`.gitignore`](./.gitignore) 里，你 fork 了再推，也不会把它们带出去。反过来也没人替你备份，重要的自己另存一份。自己写的 skill 要是带了人名、频道或内部地址，记得把整个目录也写进 `.gitignore`。
- 🧪 **代码对不对，交给测试。** AgentTrace 管开工前让 agent 知道该怎么做，做完的检查归你项目里的测试和 lint。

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
    └── dashboard/       📊 看板，把待办和日程汇成一页
```

⚙️ 🧠 📋 就是上面的第 2、3、4 层。这些记录也很私人，混在项目仓库里，哪天一个 `git add .` 全跟着提交了。

记得从 `workspace/` 启动 agent，别进到单个项目里启动，这样它才能同时看到记录和代码。

## 🚀 开始使用

> **⌨️ 六行命令，再对 agent 说一句话**
>
> 在 Linux 或 Windows 的 WSL 里用，要有 Bash、Python 3，和一个装好的 coding agent。

```bash
# 进到放项目的目录，没有就新建
mkdir -p ~/workspace && cd ~/workspace

# 下载 AgentTrace，给 agent 放一个入口
git clone https://github.com/amdjiahangpan/agent-trace.git
ln -s agent-trace/AGENTS.md AGENTS.md

# 建好待办和日程文件
cp -n agent-trace/system/templates/tasks-init/{todo,in-progress,done,backlog}.md agent-trace/tasks/
touch agent-trace/tasks/{schedule,recurring}.md

# 把 skill 复制到 .claude/skills/ 和 .agents/skills/，agent 会去那里读
bash agent-trace/tools/scripts/sync-skills.sh
```

已经有放项目的目录，就把 `~/workspace` 换成它。项目不用搬，也不会被改动。

### 🔌 你用的是哪个 agent

Codex、OpenCode 和新版 Claude Code 到这里就接好了。下面几种情况多做一步：

| 你的情况 | 多做的一步 |
|---|---|
| Claude Code 早于 2.1.277，用 `claude --version` 看 | `ln -s agent-trace/CLAUDE.md CLAUDE.md` |
| 目录里本来就有 `AGENTS.md` 或 `CLAUDE.md` | 在里面加一句「开工前先读 agent-trace/AGENTS.md，按里面的规则来」。上面建链接那行要是报错，不用管 |
| Gemini CLI | 在 `.gemini/settings.json` 里把 `context.fileName` 设为 `AGENTS.md` |
| 别的 agent | 认不出来的话，开场让它先读 `AGENTS.md` |

用 T3 Code 或 Orca，要打开整个 `workspace/`。只打开里面某个项目，有的 agent 会找不到入口。

### ✅ 试一下

启动 agent，第一句话直接说「初始化 agent-trace」，看到状态报告就算通了。

看板会跟着启动，在 <http://localhost:8765/>，只有你本机打得开，可以一直开着。Codex 的沙箱不让它起本地服务，打不开就自己在终端里跑一次 `python3 agent-trace/tools/scripts/dashboard.py --ensure-server`。

想看看换马是什么感觉，就让它记一条待办，关掉，换另一个 agent 说「初始化 agent-trace，然后告诉我还有什么待办」，刚才那条还在。手上只有一个 agent，新开一个会话试也行。

## 🧩 换成你的工作

> **🎒 四层照旧，只换 skill**
>
> 先想清楚事情从哪里来、做完要记什么。

不光写代码能用。下面是几个例子，对应的 skill 要按你自己的情况来写，让 agent 代笔也行：

| 工作 | 事情从哪里来 | 做完记什么 |
|---|---|---|
| 💻 软件开发 | issue、代码评审、线上故障 | 为什么这么选、故障怎么排查的 |
| 🔬 科研 | 论文、实验结果、组会 | 实验记录、被否掉的假设 |
| 🎓 教学 | 课程安排、学生提问 | 教案改了哪里、学生常错在哪 |
| 🤝 运营和协作 | 活动、会议、合作方 | 会上定了什么、跟进到哪了 |

在 `agent-trace/` 里新建 `tools/skills/<name>/skill/SKILL.md`，写清楚什么时候触发、去哪里读、结果记到哪个文件。下次初始化会自动发给各个 agent。

想让它每天开工先跑一遍，在 `SKILL.md` 开头的 `metadata` 里加一行 `hook: session-init`，找到的事会列出来给你挑。细节见 [skill 说明](./tools/skills/README.md)。

## 📚 继续看

- ⚡ [QUICKSTART](./QUICKSTART.md)：装好以后，第一天怎么用
- 🗺️ [TUTORIAL](./TUTORIAL.md)：按场景找做法
- 🔍 [REFERENCE](./REFERENCE.md)：查目录、脚本和 skill
