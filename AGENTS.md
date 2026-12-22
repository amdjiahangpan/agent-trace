# AgentTrace

> 所有 coding agent 的共同入口。规则只写在这里；`CLAUDE.md` 只是引用本文件。
> 路径相对于工作区根目录 `$WORKSPACE_ROOT`，也就是 `agent-trace/` 的上一级。

- **工作区**：`agent-trace/` 是 AI 管理空间，真实项目在它旁边的目录里
- **语言**：中文（默认）
- **会话入口**：新会话或刷新上下文时，用户会说 `/agent-trace` 或「初始化 agent-trace」，两者等价
- **初始化规则**：收到会话入口后，必须执行 `session-initialization` skill（`agent-trace/tools/skills/session-initialization/skill/SKILL.md`）
- **Skill 查找**：当前 agent 没有自动发现某个 skill 时，直接读 `agent-trace/tools/skills/<name>/skill/SKILL.md` 并照做
- **Skill 创建**：新增或重构 skill 前，先调用 `skill-creator`；产物保存到 `agent-trace/tools/skills/<name>/skill/SKILL.md`，正文不写死某一家 agent 的名字和专有工具
- **Soul 加载边界**：`agent-trace/system/soul/` 默认为人类参考层，除 `BOSS.instance.md` 外不主动加载
- **Skill 提醒**：写记忆/记录→`core-behavior`；Boss 偏好/习惯重复出现→`boss-signal-protocol`；任务维护→`task-management`；派生 Agent→对应 `agent-role-*`
