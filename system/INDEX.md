# AgentTrace 知识索引

> 这是地图，不是内容。按"加载时机"列决定是否 Read 文件。
> enforce.sh 约束：总行数 ≤ 120，每行只允许路径 + 一行描述 + 加载时机，禁止段落说明。

## 身份与校准

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| Boss 用户画像 | system/soul/BOSS.instance.md | session 启动（必读） |
| 已知环境问题 | system/soul/PLAYBOOK.instance.md | 遇到 WSL/网络/工具报错时 |
| AI 工作哲学 | system/soul/SOUL.md | 价值观决策时（按需） |
| Agent 角色定义 | system/agents/roles/ | 需要派生对应角色时 |
| AI 身份定义 | system/soul/IDENTITY.md | 初次配置或角色冲突时 |

## 任务与计划

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 待办事项 | tasks/todo.md | session 启动（必读） |
| 进行中任务 | tasks/in-progress.md | 有跨会话任务时 |
| 活跃执行计划 | tasks/plans/active/ | 执行对应任务时（按文件名找） |
| 日程 | tasks/schedule.md | bash grep，永不 Read 全文 |
| 周期任务状态 | tasks/recurring.md | bash grep，永不 Read 全文 |

## 笔记与知识

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 技术调研报告 | notes/reports/analysis/ | 调研相关主题时 |
| 会议记录 | notes/meetings/ | 涉及对应项目或合作方时 |
| 项目进度 | projects/ | 涉及对应项目时 |
| 周报 / 月报 | notes/reports/weekly|monthly/ | 生成新报告时 |

## 工具与 Harness

| 内容 | 路径 | 加载时机 |
|------|------|---------|
| 系统健康状态 | 运行 tools/scripts/status.sh | Agent 需查询 harness 状态时 |
| Skill 列表 | tools/skills/ | session-init 已枚举，无需重复 Read |
| 工具优先级 | tools/README.md | 选型决策时 |
| Harness 脚本说明 | tools/scripts/ 各脚本头注释 | 调试 harness 时 |

## Memory（只 grep，永不 Read）

| 内容 | 路径 | 操作 |
|------|------|------|
| 今日工作日志 | memory/YYYY-MM-DD.md | bash grep 信号计数 |
| 历史记录 | memory/YYYY-WNN/ | bash grep 历史信号 |
