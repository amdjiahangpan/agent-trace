# AgentTrace

- **工作区**：`agent-trace/` 是相对于 `$WORKSPACE_ROOT` 的 AI 管理空间
- **语言**：中文（默认）
- **会话入口**：每次新会话或刷新上下文，先走 `/agent-trace`
- **初始化规则**：`/agent-trace` 必须调用 `session-initialization` skill（`tools/skills/session-initialization/skill/SKILL.md`）
- **Skill 创建**：新增或重构 skill 前，先调用 `skill-creator`；产物保存到 `tools/skills/<name>/skill/SKILL.md`
- **Soul 加载边界**：`system/soul/` 默认为人类参考层，除 `BOSS.instance.md` 外不主动加载
- **Skill 提醒**：写记忆/记录→`core-behavior`；Boss 偏好/习惯重复出现→`boss-signal-protocol`；任务维护→`task-management`；派生 Agent→对应 `agent-role-*`
