# MEMORY.md - 记忆接口说明

> 这份文档解释记忆是如何被组织和使用的。
> 它是 Layer 3 的接口说明，不是 session runtime 的单一真相来源。

---

## 记忆分层

当前工作区里的记忆相关内容主要分成三类：

| 类型 | 位置 | 作用 |
|------|------|------|
| 每日工作记录 | `memory/YYYY-MM-DD.md` | AI 每日完成事项、问题、经验、signal 来源 |
| 用户画像 | `system/soul/BOSS.instance.md` | 用户偏好、协作方式、长期行为校准 |
| 环境/长期经验 | `system/soul/PLAYBOOK.instance.md` | 环境问题、长期约束、SOP 参考 |

---

## 这份文档负责什么

它负责解释：

- 什么信息应该进入 daily memory
- 什么信息属于 Boss 画像
- 什么信息属于长期环境经验
- 为什么这些记录可以支持跨会话协作

它不负责定义：

- 每次 `/agent-trace` 的完整加载顺序
- 哪些文件由主 AI 直接 Read，哪些只做 shell 摘要
- 运行时上下文选择的底层实现

这些应以 Layer 2 文档和当前代码为准。

---

## daily memory 的角色

`memory/YYYY-MM-DD.md` 是 AI 的每日工作记录。

应该记录：

- 完成了什么重要任务
- 修改了哪些关键文件
- 遇到了什么问题、如何解决
- 哪些经验值得留下
- 哪些观察应转成 `boss-signal` 或 `env-signal`

不应该把它写成：

- 冗长流水账
- 完整架构文档
- 取代 `projects/` / `tasks/` / `notes/` 的总入口

---

## BOSS.instance.md 的角色

`system/soul/BOSS.instance.md` 记录用户画像与协作偏好。

它更像长期校准文件：

- 用户习惯什么沟通方式
- 用户偏好什么结构和节奏
- 哪些非一次性的偏好已足够稳定

日常会话中不应直接把零散观察实时写成最终画像，而应先在 daily memory 中留下 signal，再在整理时收敛。

---

## PLAYBOOK.instance.md 的角色

`system/soul/PLAYBOOK.instance.md` 记录环境问题、长期约束和可复用经验。

典型内容：

- WSL / 网络 / 工具链问题
- 已知修复路径
- 跨会话仍然有效的环境经验

如果该文件不存在于当前工作树或当前场景无须使用，不应在其他文档里把它描述成默认必读文件。

---

## signal 的作用

### boss-signal

用于观察用户偏好、习惯、协作模式。

典型流程：

```text
会话观察
-> 写入 daily memory
-> 达到整理条件
-> 更新 BOSS.instance.md
```

### env-signal

用于记录环境特异性问题与修复方式。

典型流程：

```text
解决环境问题
-> 写入 daily memory
-> 由相关处理链补充到 PLAYBOOK.instance.md
```

---

## 与 session 初始化的关系

记忆会被 session 初始化使用，但这里不重复声明完整流程。

当前只保留这条原则：

- 记忆体系服务于跨会话连续性
- 具体加载边界以 `system/INDEX.md`、`system/templates/agent-trace.md`、`session-initialization` skill 为准

也就是说，这份文档解释“为什么有这些记忆层”，而不是定义“每次启动具体怎么读”。

---

## 记忆维护原则

- 重要任务完成后及时补写 daily memory
- 经验要事实化、简洁化
- signal 先进入日志，再择机整理成长期记忆
- 不把 Layer 3 文档写成 Layer 2 runtime 说明书

---

## 当前版本的边界

如果某些说法仍然声称：

- `/agent-trace` 会默认全量读取所有记忆相关文件
- 会话结束存在系统级自动记忆写入
- Layer 3 文档本身定义了运行时语义

则应视为过期表述。当前版本应以 Layer 2 的入口与代码实现为准。