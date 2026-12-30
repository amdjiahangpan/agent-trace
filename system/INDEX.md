# AgentTrace 知识索引

> 这是地图，不是内容。
> 按“加载时机”决定是否 Read 文件，不在这里重复系统叙事。
> enforce.sh 约束：总行数 ≤ 120，每行只放路径、作用、加载时机。

## 身份与校准

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| Boss 用户画像 | `system/soul/BOSS.instance.md` | session 启动（必读） |
| 已知环境问题 | `system/soul/PLAYBOOK.instance.md` | 遇到 WSL / 网络 / 工具报错时 |
| AI 工作哲学 | `system/soul/SOUL.md` | 价值观判断时（按需） |
| AI 身份定义 | `system/soul/IDENTITY.md` | 初次配置或角色冲突时 |
| Agent 角色定义 | `system/agents/roles/` | 需要派生对应角色时 |

## 任务与计划

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 待办事项 | `tasks/todo.md` | session 启动（必读） |
| 进行中任务 | `tasks/in-progress.md` | 有跨会话任务时 |
| 活跃执行计划 | `tasks/plans/active/` | 执行对应任务时（按文件名找） |
| 日程 | `tasks/schedule.md` | shell 摘要，永不 Read 全文 |
| 周期任务状态 | `tasks/recurring.md` | shell 摘要，永不 Read 全文 |

## 笔记与知识

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 技术调研报告 | `notes/reports/analysis/` | 调研相关主题时 |
| 会议记录 | `notes/meetings/` | 涉及对应项目或合作方时 |
| 项目进度 | `projects/` | 涉及对应项目时 |
| 周报 / 月报 | `notes/reports/weekly/` `notes/reports/monthly/` | 生成新报告时 |

## 工具与 Harness

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 系统健康状态 | `tools/scripts/status.sh` | 需要查询 harness 状态时 |
| Skill 列表 | `tools/skills/` | session-init 已枚举，无需重复 Read |
| 工具优先级 | `tools/README.md` | 选型决策时 |
| Harness 脚本说明 | `tools/scripts/` | 调试 harness 时 |
| `/agent-trace` 命令模板 | `system/templates/agent-trace.md` | 检查入口行为或文案时 |

## Memory（只 grep，永不 Read）

| 内容 | 路径 | 操作 |
|------|------|------|
| 今日工作日志 | `memory/YYYY/YYYY-QN/YYYY-WNN/YYYY-MM-DD.md` | shell grep signal 计数 |
| 历史记录 | `memory/YYYY/` | shell grep 历史 signal |

## 当前 session-init 必读集合

| 内容 | 路径 | 规则 |
|------|------|------|
| 知识地图 | `system/INDEX.md` | session 启动必读 |
| 用户画像校准 | `system/soul/BOSS.instance.md` | session 启动必读 |
| 当前待办 | `tasks/todo.md` | session 启动必读 |
| 日程摘要 | `tasks/schedule.md` | shell 提取，不全文读取 |
| 周期摘要 | `tasks/recurring.md` | shell 提取，不全文读取 |