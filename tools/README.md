# tools/

> AgentTrace 的工具箱。
>
> 当前版本只保留两类内容：**skills** 与 **共享 harness 脚本**。

---

## 目录结构

```text
tools/
├── README.md
├── skills/
│   └── <name>/
│       ├── skill/SKILL.md
│       ├── script/
│       └── tests/
└── scripts/
    ├── status.sh
    ├── garden.sh
    ├── validate.sh
    ├── enforce.sh
    ├── sync-skills.sh
    ├── task.sh
    ├── task-check.sh
    ├── cleanup-archive.sh
    └── lib/
```

---

## 1. `skills/`：工作流能力包

每个 skill 都是一个目录包，而不是单独一份 markdown。

结构固定为：

```text
tools/skills/<name>/
├── skill/SKILL.md
├── script/
└── tests/
```

含义：

- `skill/SKILL.md`：定义触发条件、判断逻辑、输出要求
- `script/`：该 skill 的脚本实现
- `tests/`：skill 的回归测试

当前可见的核心 skill 包括：

- `session-initialization`
- `core-behavior`
- `task-management`
- `boss-signal-protocol`
- `weekly-report`
- `monthly-report`
- `agent-role-developer`
- `agent-role-researcher`
- `agent-role-reviewer`
- `slide-export`

### 新增 skill 的规则

在 AgentTrace 中新增 skill 时：

1. 先使用 `skill-creator`
2. 产物落到 `tools/skills/<name>/skill/SKILL.md`
3. 脚本与测试分别放到 `script/`、`tests/`

---

## 2. `scripts/`：共享 harness 脚本

`scripts/` 里放的是**跨 skill 复用**的共享脚本，不是旧式编排中心。

### 当前脚本职责

| 脚本 | 作用 |
|------|------|
| `status.sh` | 输出 harness 总体状态 |
| `garden.sh` | 进行健康巡检与清理建议 |
| `validate.sh` | 对关键结构化文件做校验 |
| `enforce.sh` | 执行架构约束检查 |
| `sync-skills.sh` | 把 skill 发到 `.agents/skills/` 和 `.claude/skills/` |
| `dashboard.py` | 把待办 / 日程和本地 skill 的栏目投影成 `dashboard/index.html`，并提供本地看板服务 |
| `task.sh` | 维护 todo |
| `task-check.sh` | 检查待办和周期任务 |
| `cleanup-archive.sh` | 清理回收站中过期备份 |

### `lib/` 的作用

`tools/scripts/lib/` 保存共享函数和配置，比如：

- `config.sh`
- `quality.sh`

这些文件为 `status.sh`、`garden.sh`、`validate.sh` 等脚本提供基础能力。

---

## 3. 与顶层文档的关系

| 文档 | 关注点 |
|------|------|
| `README.md` | 项目定位与整体结构 |
| `QUICKSTART.md` | 最短上手路径 |
| `REFERENCE.md` | 当前事实索引 |
| `tools/README.md` | 工具箱本身：skills 与 scripts |
| `system/INDEX.md` | AI 按需加载规则 |

---

## 4. 当前版本不再强调的内容

以下内容不再属于 `tools/` 的主叙事：

- 旧的编排脚本中心
- 已删除的后台代理控制脚本
- 执行层切换抽象
- 旧工具整理机制说明

如果你在其他文档里看到这些内容仍被当成当前核心能力，应视为文档未更新。

---

## 5. 推荐阅读顺序

1. `README.md`
2. `QUICKSTART.md`
3. `REFERENCE.md`
4. `tools/README.md`
5. `system/INDEX.md`