# AgentTrace

- **工作区**：`agent-trace/`（AI 管理空间），相对于 `$WORKSPACE_ROOT`
- **语言**：中文（默认）
- **每次会话**：调用 `session-initialization` skill（`tools/skills/session-initialization/skill/SKILL.md`）
- **Skill 创建**：必须先调用 `skill-creator` skill；产出保存到 `tools/skills/<name>/skill/SKILL.md`
- **Soul 文件**（`system/soul/`）：纯人类参考文档，AI 不主动加载
- **主动提醒**：识别到以下场景时询问用户是否启用对应 skill：
  - 写/整理记忆/记录 → `core-behavior`
  - Boss 偏好/习惯≥2次 → `boss-signal-protocol`（若同时涉及记忆，优先 boss-signal-protocol）
  - 添加/查看任务 → `task-management`
  - 派生 Agent → `agent-role-developer` / `agent-role-researcher` / `agent-role-reviewer`
