# tools/skills/ — AI 技能库（项目模板）

> **这是项目的技能模板目录**，用于留档和分享。
> 运行时副本位于 `~/.claude/skills/`（本地自动生成，不进入 git）。

---

## 架构：模板 → 运行时

```
tools/skills/<name>/              ← skill 包（committed to git，可分享）
├── skill/
│   └── SKILL.md                  ← 核心定义：触发条件 + 执行步骤
├── script/                       ← 功能脚本（可为空，用 .gitkeep 占位）
└── tests/                        ← 测试用例（可为空）
        │
        │  sync-skills.sh 自动同步
        ▼
<workspace-root>/.claude/skills/<name>/
    SKILL.md                      ← Claude 自动发现（gitignore）
```

**原则**：
- `tools/skills/<name>/` 写在这里，别处不维护
- `.claude/skills/` 只读，由 `sync-skills.sh` 生成，删了可以重新同步
- skill 作用域是这个 workspace，不污染全局 `~/.claude/skills/`
- skill 文件带 YAML frontmatter，同时满足「可读文档」和「Claude 自动注入」两个需求

---

## Skill 文件格式

每个 skill 文件 = YAML frontmatter（Claude 发现用）+ Markdown 正文（人读）

```markdown
---
name: my-skill-name
description: Use when [触发条件，Claude 用此字段决定何时注入此 skill]
metadata:
  author: <ntid 或 project 名>
  version: "1.0.0"
  category: workflow | development | reference
  tags: ["tag1", "tag2"]
compatibility:
  universal: true
---

# skill: my-skill-name

> 版本：1.0.0 | 来源：<origin>

## 触发条件
用户说"..."，或检测到...

## 执行步骤
1. ...
2. ...

## 注意
- 常见错误 → 解决方法
```

**description 字段规则**（决定 Claude 是否自动加载）：
- 以 `Use when...` 开头，描述**触发场景**，不描述执行过程
- 包含用户可能说的关键词（中英文均可）
- 上限 1024 字符，尽量 200 字符内

---

## 同步命令

```bash
# 从 agent-trace/ 目录运行

# 预览（不修改）
./tools/scripts/sync-skills.sh --check

# 同步新增/更新的 skill
./tools/scripts/sync-skills.sh

# 强制重新同步所有 skill
./tools/scripts/sync-skills.sh --force
```

会话初始化时 CLAUDE.md 会提示执行同步（见 `tools/skills/session-initialization/skill/SKILL.md`）。

---

## 创建新 Skill 的流程

### 方式 A：用 skill-creator（推荐）

```bash
# 在 agent-trace/ 目录运行
# skill-creator 已安装在 ~/.claude/skills/skill-creator/

# 创建 skill 骨架（--output-dir 指定到项目模板目录）
~/.claude/skills/skill-creator/scripts/init_skill.py \
  --name "my-skill" \
  --category "workflow" \
  --description "Use when..." \
  --output-dir tools/skills/

# 生成后：编辑 tools/skills/my-skill/skill/SKILL.md 填写执行步骤
# 然后同步到运行时
./tools/scripts/sync-skills.sh
```

### 方式 B：信号累积（自动）

```
[tool-signal] × ≥5 条相同模式
  → 用户说"整理工具"
  → AI 生成 tools/skills/<name>/skill/SKILL.md
  → 自动执行 sync-skills.sh
```

### 方式 C：用户直接请求

```
用户说"给我做一个 skill for X"
  → AI 直接创建 tools/skills/<name>/skill/SKILL.md
  → 自动执行 sync-skills.sh
  → 更新此 README 的索引表
```

---

## 测试新 Skill

创建后必须测试（TDD 三阶段）：

```
RED   先禁用 skill，确认 AI 在没有指引时行为不符合预期
        mv ~/.claude/skills/<name> ~/.claude/skills/_disabled_<name>

GREEN 恢复 skill，让 sub-agent 面对触发场景（不告知 skill 存在）
        mv ~/.claude/skills/_disabled_<name> ~/.claude/skills/<name>
        验证：AI 是否自动发现并正确执行 skill？

REFACTOR 根据测试结果改进 description 或执行步骤，循环直到可靠
```

测试用 sub-agent prompt 模板：
```
你是 agent-trace 工作区的 AI 助手。
今日日期：{date}，工作区：{path}
场景：{触发场景}
要求：先读 CLAUDE.md，按规则执行，报告读了哪些文件、是否发现了 skill。
```

---

## 现有 Skills

| 目录 | description（触发场景） | 版本 | 创建方式 |
|------|------------------------|------|---------|
| `session-initialization/` | Use when running /agent-trace or starting a new session | 2.0.0 | skill-creator |
| `core-behavior/` | Use when starting a new session for the first time, or when agent needs memory/signal/output rules | 1.0.0 | restructure |
| `task-management/` | Use when managing tasks — adding todos, marking done, checking agent-tagged tasks | 2.0.0 | skill-creator |
| `boss-signal-protocol/` | Use when observing user preferences/habits or "整理 BOSS" requested | 2.0.0 | skill-creator |
| `agent-role-developer/` | Use when spawning or guiding a developer agent for implementation tasks | 2.0.0 | skill-creator |
| `agent-role-researcher/` | Use when spawning or guiding a researcher agent for investigation and analysis | 2.0.0 | skill-creator |
| `agent-role-reviewer/` | Use when spawning or guiding a reviewer agent for code review tasks | 2.0.0 | skill-creator |
| `slide-export/` | 使用 Marp CLI 将 .marp.md 转换为 HTML 和 PDF 演示文稿，含截断验证流程 | 1.0.0 | skill-creator |

> `slide-creator` 为全局安装 skill，不在本目录管理，见 `~/.claude/skills/slide-creator/`

---

## [tool-signal] 记录格式

在 `memory/YYYY-MM-DD.md` 中用注释记录，累积 ≥5 条相同模式后整理为 skill：

```markdown
<!-- [tool-signal] 观察 | 操作模式描述 → 建议 skill 名称 -->
```
