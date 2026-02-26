# TOOLS.md - 工具箱

> 本项目基于 Everything Claude Code（ECC）构建。ECC 完整文档（13 agents + 44 skills + 32 commands）见 `~/.claude/rules/`。
>
> 本文件**仅记录**本工作区对 ECC 的特殊偏好和使用约定。

---

## 本工作区的 ECC 使用偏好

### 模型选择偏好

| 场景 | 推荐模型 | 说明 |
|------|---------|------|
| 后台 bg-planner / bg-architect | opus | 规划和架构决策需要深度推理 |
| 后台 developer / reviewer / tester | sonnet | 代码任务的最优性价比 |
| 高频轻量任务 | haiku | 简单问答、格式转换 |

### Skill 优先级顺序

```
1. ECC skills/agents（最高优先级）— 13 agents + 44 skills 是核心能力
2. WebSearch 最佳实践 — 没有合适 skill 时，搜索行业标准
3. 通用知识 — 简单任务无需专业 skill
```

### 何时主动搜索（WebSearch）

- Boss 对第一次输出不满意
- 没有现成 skill 覆盖的场景
- 任务需要最新行业最佳实践（如当年的设计趋势）
- 需要参考真实案例/模板

**不需要搜索**：ECC 已有完美 skill 时 / 任务很简单时 / Boss 明确说不搜索时

---

## 工作模式约定

### 主动性原则

收到任务时自动执行：
1. 检查 ECC skills — 是否有合适的 skill/agent
2. 选择最优方案 — 最专业的工具和方法
3. 简要告知 — 一句话说明使用了什么（"我使用 tdd-guide agent..."）

### 透明度原则（只说关键决策）

✅ 好的透明度：
- "我使用了 tdd-workflow skill 生成测试"
- "我应用了 security-review skill 检查代码"

❌ 过度详细：
- "我先用 Grep 搜索，然后用 Read 读取，再用 Edit 修改..."

### 常用工作流（参考）

| 任务类型 | 推荐 ECC 工作流 |
|---------|--------------|
| 新功能开发 | `/plan` → `/tdd` → `/code-review` → `/e2e` |
| Bug 修复 | `/tdd` → 修复 → `/code-review` |
| 上线准备 | `/security-scan` → `/e2e` → `/update-docs` |
| 数据库操作 | 自动触发 database-reviewer agent |

---

## 记忆与上下文

### Short-term Memory

每次会话结束在 `memory/YYYY-MM-DD.md` 记录：
- 完成的工作和修改的文件
- 问题和解决方案
- 学到的经验

### Long-term Memory

- **项目记忆**: `projects/<name>/decisions.md`（技术决策、架构选择）
- **用户偏好**: 通过观察学习（编码风格、常用工具、工作习惯）
- **检索顺序**: memory/（7天内） → projects/decisions → notes/daily

---

## 路径约定

- **claude-assistant 内部**: 使用相对路径（`./projects/`, `./memory/`）
- **跨工作区引用**: 使用环境变量风格（`$WORKSPACE_ROOT/claude-assistant/`）
- **禁止**: 硬编码绝对路径（如 `~/workspace/`）

---

*ECC 完整参考见 `~/.claude/rules/` 和 `~/.claude/agents/`*
