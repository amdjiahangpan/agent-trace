# Reference

> 当前版本 AgentTrace 的事实索引。
>
> 这个文件负责回答：现在有哪些目录、脚本、skill、关键文件、常用入口。

---

## 1. 常用入口

| 入口 | 作用 |
|------|------|
| `/agent-trace` | 新会话初始化、刷新上下文、触发状态报告 |
| `session-initialization` | `/agent-trace` 对应的核心 skill |
| `task-management` | 任务相关维护 |
| `weekly-report` | 生成周报 |
| `monthly-report` | 生成月报 |
| `skill-creator` | 新建或整理 skill |

---

## 2. 目录职责

| 目录 | 作用 |
|------|------|
| `memory/` | 每日工作记录、信号源、历史归档 |
| `notes/` | 周报、月报、分析、会议等产出 |
| `projects/` | 面向具体项目的管理文档 |
| `tasks/` | todo、计划、日程、周期任务 |
| `system/` | 知识地图与 soul 文件 |
| `tools/` | skills 与共享 harness 脚本 |
| `_archive/` | 删除内容的临时回收站 |

---

## 3. 当前关键文件

| 文件 | 作用 |
|------|------|
| `system/INDEX.md` | 知识地图，决定何时加载什么 |
| `system/soul/BOSS.instance.md` | 用户画像与协作偏好 |
| `system/soul/PLAYBOOK.instance.md` | 环境问题、SOP、长期约束 |
| `tasks/todo.md` | 当前待办 |
| `tasks/schedule.md` | 日程提醒 |
| `tasks/recurring.md` | 周期任务记录 |
| `tasks/plans/` | 执行计划与设计计划 |
| `memory/YYYY-MM-DD.md` | 当日记录 |

---

## 4. 当前 scripts 速查

### `tools/scripts/`

| 脚本 | 作用 |
|------|------|
| `status.sh` | 输出 harness 状态总览 |
| `garden.sh` | 健康巡检与清理建议 |
| `validate.sh` | 校验结构化内容是否满足基本约束 |
| `enforce.sh` | 执行架构约束检查 |
| `sync-skills.sh` | 同步本地 skill 到 Claude skills 目录 |
| `task.sh` | todo 的增删改查辅助脚本 |
| `task-check.sh` | 检查待办和周期任务 |
| `cleanup-archive.sh` | 清理 `_archive/` 中过期备份 |

### skill 内部脚本示例

| 脚本 | 位置 | 作用 |
|------|------|------|
| `session-init.sh` | `tools/skills/session-initialization/script/` | 会话初始化主入口 |
| `archive-memory.sh` | `tools/skills/session-initialization/script/` | memory 自动归档 |

---

## 5. 当前 skills 速查

当前仓库内可见的 skill 包：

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
| `slide-export` | 导出 slide 相关能力 |

skill 结构统一为：

```text
tools/skills/<name>/
├── skill/SKILL.md
├── script/
└── tests/
```

---

## 6. 当前初始化流程

`/agent-trace` 的实际含义：

1. 调用 `session-initialization`
2. 运行 `tools/skills/session-initialization/script/session-init.sh`
3. 生成 `/tmp/agent-trace-report.md`
4. 加载 `system/INDEX.md`、`BOSS.instance.md`、`tasks/todo.md`
5. 用 bash 摘要方式检查 `schedule.md` 与 `recurring.md`
6. 输出状态报告与 skill 菜单

---

## 7. 什么时候看哪个文件

| 你想知道什么 | 先看什么 |
|------|------|
| 当前系统是什么 | `README.md` |
| 最短怎么跑起来 | `QUICKSTART.md` |
| 按场景怎么用 | `TUTORIAL.md` |
| tools 的职责 | `tools/README.md` |
| AI 该按需读什么 | `system/INDEX.md` |
| 当前有哪些任务 | `tasks/todo.md` |
| 今天有什么提醒 | `tasks/schedule.md` |
| 周期任务是否该触发 | `tasks/recurring.md` |

---

## 8. 当前版本的边界

以下内容不再是当前文档体系的核心，不应再作为项目主叙事：

- 旧的编排中心叙事
- 已删除的后台代理控制入口
- 执行层切换抽象
- 旧消息队列协议层

如果某处说明仍在强调这些内容，应视为待更新文档。

---

## 9. 相关文档

- `README.md`
- `QUICKSTART.md`
- `TUTORIAL.md`
- `tools/README.md`
- `system/INDEX.md`