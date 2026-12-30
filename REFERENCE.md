# Reference

> 当前版本 AgentTrace 的事实索引。
>
> 这个文件回答：现在有哪些入口、目录、关键文件、脚本、skill，以及初始化路径是什么。

---

## 1. 常用入口

| 入口 | 作用 |
|------|------|
| `/agent-trace` 或「初始化 agent-trace」 | 新会话初始化、刷新上下文、输出状态报告 |
| `session-initialization` | `/agent-trace` 对应的核心 skill |
| `task-management` | 任务维护入口 |
| `weekly-report` | 生成周报 |
| `monthly-report` | 生成月报 |
| `skill-creator` | 新建或整理 skill |

---

## 2. 四层结构速查

| Layer | 角色 | 主要位置 |
|------|------|------|
| Layer 4 | 工作状态（state） | `projects/` `tasks/` `notes/` `memory/` |
| Layer 3 | 长期记忆（long-term memory） | `system/soul/` |
| Layer 2 | 规则与技能（instructions & skills） | `AGENTS.md` `tools/` `system/INDEX.md` `system/templates/agent-trace.md` |
| Layer 1 | 执行层（模型 + 内层 harness） | 任意 coding agent 与真实工作目录 |

说明：Layer 2 到 Layer 4 合起来是外层 harness（outer harness）。运行规则只由 Layer 2 定义，Layer 3 和 Layer 4 只消费和承接它。

---

## 3. 目录职责

| 目录 | 作用 |
|------|------|
| `memory/` | 每日工作记录、signal 来源、历史归档 |
| `notes/` | 周报、月报、分析、会议等产出 |
| `projects/` | 面向具体项目的管理文档 |
| `tasks/` | todo、计划、日程、周期任务 |
| `system/` | 知识地图、soul、模板 |
| `tools/` | skills 与共享 harness 脚本 |
| `_archive/` | 删除内容的临时回收站 |

---

## 4. 当前关键文件

| 文件 | 作用 |
|------|------|
| `README.md` | 项目定位、四层结构、安装 |
| `AGENTS.md` | 所有 agent 的共同入口与操作约束 |
| `CLAUDE.md` | 只有一行 `@AGENTS.md`，供 Claude Code 读取 |
| `QUICKSTART.md` | 装好以后第一天怎么用 |
| `TUTORIAL.md` | 场景化操作教程 |
| `system/INDEX.md` | 知识地图，决定何时加载什么 |
| `system/templates/agent-trace.md` | `/agent-trace` 命令模板 |
| `system/soul/BOSS.instance.md` | 会话必读的用户画像校准文件 |
| `tasks/todo.md` | 当前待办 |
| `tasks/schedule.md` | 日程提醒 |
| `tasks/recurring.md` | 周期任务记录 |

---

## 5. 当前初始化流

`/agent-trace` 的真实路径：

```text
/agent-trace
-> session-initialization
-> session-init.sh
-> memory / skills / task check -> 刷新 dashboard
-> Read: system/INDEX.md + system/soul/BOSS.instance.md + tasks/todo.md
-> shell 摘要: tasks/schedule.md + tasks/recurring.md
-> 本地来源：声明 hook: session-init 的 skill（没有则跳过）
-> 状态报告 -> 用户确认待办候选 -> 写入 tasks/ -> 刷新 dashboard
```

这条链路是当前入口级事实。更低层的 runtime 选择与上下文挂接逻辑，不在这里展开，由 Layer 2 文档和代码负责。

---

## 6. 当前 runtime 可观测字段

当前上下文选择策略最小可观测字段为：

```text
priority_bucket
bucket_count
original_index
```

这些字段来自当前选择策略与 attach 边界，用于说明上下文是如何排序和保留元数据的。这套排序还是原型，只有 `tools/scripts/task-runtime.py` 和测试会用到，`/agent-trace` 初始化不经过它。

---

## 7. 当前 scripts 速查

### `tools/scripts/`

| 脚本 | 作用 |
|------|------|
| `status.sh` | 输出 harness 状态总览 |
| `garden.sh` | 健康巡检与清理建议 |
| `validate.sh` | 校验结构化内容是否满足基本约束 |
| `enforce.sh` | 执行架构约束检查 |
| `sync-skills.sh` | 把 skill 发到 `.agents/skills/` 和 `.claude/skills/` |
| `dashboard.py` | 生成并提供本地看板 `http://localhost:8765/`，待办可以点「完成」和「撤销」 |
| `lib/board.py` | 看板表格的共用写法，skill 的 `dashboard_panel.py` 也用它 |
| `lib/todo.py` | 在 `todo.md` 和 `done.md` 之间移动一条待办，看板按钮和 `task.sh done` 共用 |
| `task.sh` | todo 的增删改查辅助脚本 |
| `task-check.sh` | 检查待办和周期任务 |
| `cleanup-archive.sh` | 清理 `_archive/` 中过期备份 |

### skill 内部脚本示例

| 脚本 | 位置 | 作用 |
|------|------|------|
| `session-init.sh` | `tools/skills/session-initialization/script/` | 会话初始化主入口 |
| `archive-memory.sh` | `tools/skills/session-initialization/script/` | memory 自动归档 |
| `dashboard_panel.py` | `tools/skills/<name>/script/`（可选） | 给看板加一栏 |

---

## 8. 当前 skills 速查

| Skill | 用途 |
|------|------|
| `session-initialization` | `/agent-trace` 初始化流程 |
| `core-behavior` | 新会话基础行为规则 |
| `task-management` | 任务管理 |
| `boss-signal-protocol` | 整理用户偏好与行为信号 |
| `weekly-report` | 生成周报 |
| `monthly-report` | 生成月报 |
| `agent-role-developer` | 派生开发型 agent 的指导 |
| `agent-role-researcher` | 派生研究型 agent 的指导 |
| `agent-role-reviewer` | 派生评审型 agent 的指导 |

统一结构：

```text
tools/skills/<name>/
├── skill/SKILL.md
├── script/
└── tests/
```

---

## 9. 什么时候看哪个文件

| 你想知道什么 | 先看什么 |
|------|------|
| 当前系统是什么 | `README.md` |
| 装好以后第一天怎么用 | `QUICKSTART.md` |
| 按场景怎么用 | `TUTORIAL.md` |
| tools 的职责 | `tools/README.md` |
| AI 该按需读什么 | `system/INDEX.md` |
| 当前有哪些任务 | `tasks/todo.md` |
| 今天有什么提醒 | `tasks/schedule.md` |
| 周期任务是否该触发 | `tasks/recurring.md` |

---

