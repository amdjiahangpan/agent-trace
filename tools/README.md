# tools/ — 工具箱

> 本工作区的工具库，分两类：
> - `skills/` — AI 技能库（操作手册 + 工作流 SOP，从 `[tool-signal]` 整理生成）
> - `scripts/` — Multi-Agent 自动化脚本（AI 内部调用，用户无需手动运行）

---

## 目录结构

```
tools/
├── README.md       ← 本文件（工具箱索引）
├── skills/         ← AI 技能库
│   └── README.md   ← skill 生成规范
└── scripts/        ← Multi-Agent 核心脚本
    ├── lib/        ← 共享模块（config.sh, registry.py 等）
    ├── agent-spawn.sh
    ├── agent-kill.sh
    ├── agent-monitor.sh
    ├── agent-message.sh
    ├── queue-init.sh
    └── status.sh
```

---

## 本工作区的 ECC 使用偏好

> 本工作区基于 Everything Claude Code（ECC）构建。ECC 完整文档（13 agents + 44 skills）见 `~/.claude/rules/`。
> 本节**仅记录**本工作区对 ECC 的特殊偏好和使用约定。

### 模型选择偏好

| 场景 | 推荐模型 | 说明 |
|------|---------|------|
| 后台 bg-planner / bg-architect | opus | 规划和架构决策需要深度推理 |
| 后台 developer / reviewer / tester | sonnet | 代码任务的最优性价比 |
| 高频轻量任务 | haiku | 简单问答、格式转换 |

### Skill 优先级顺序（含 Superpowers）

```
1. Superpowers workflow skills（流程守卫层）
   ↓ 开发任务前检查：brainstorming → writing-plans → tdd → verification

2. ECC skills/agents（能力执行层）
   ↓ 13 agents + 56+ skills 是核心执行能力

3. WebSearch 最佳实践（没有合适 skill 时）
   ↓ 搜索行业标准、最佳实践、真实案例

4. 通用知识（简单任务）
   ↓ 简单任务无需专业 skill
```

**两者分工**：Superpowers 管流程纪律，ECC 提供执行能力。

### 何时主动搜索（WebSearch）

- Boss 对第一次输出不满意
- 没有现成 skill 覆盖的场景
- 任务需要最新行业最佳实践
- 需要参考真实案例/模板

**不需要搜索**：ECC 已有完美 skill 时 / 任务很简单时 / Boss 明确说不搜索时

---

## scripts/ 核心脚本

> AI 根据用户需求**自动调用**，不要告诉用户手动运行。

| 脚本 | 用途 | 何时使用 |
|------|------|---------|
| `status.sh` | 全局 Dashboard | 用户询问 Agent 状态时 |
| `queue-init.sh` | 创建并注册任务 | 启动后台任务时 |
| `agent-spawn.sh` | 生成后台 Agent | 任务需要 Agent 执行时 |
| `agent-monitor.sh` | 实时监控状态 | 监控 Agent 进度时 |
| `agent-message.sh` | 读写消息队列 | 查看 Agent 汇报时 |
| `agent-kill.sh` | 终止 Agent | 任务完成或异常时 |

**调用原则**：
1. 自动调用，不要提示用户"请运行 ./tools/scripts/xxx.sh"
2. 直接执行，完成后告知结果

---

## 工作模式约定

### 主动性原则

收到任务时自动执行：
1. 判断是否为开发任务 → 是则先走 Superpowers 流程守卫
2. 检查 ECC skills — 选择对应的专业 agent/skill 执行
3. 简要告知 — 一句话说明使用了什么

### 透明度原则（只说关键决策）

✅ 好的透明度：
- "我使用了 tdd-workflow skill 生成测试"

❌ 过度详细：
- "我先用 Grep 搜索，然后用 Read 读取，再用 Edit 修改..."

### 集成工作流（Superpowers + ECC）

| 任务类型 | Superpowers 流程层 | ECC 执行层 |
|---------|-----------------|-----------|
| 新功能开发 | brainstorming → writing-plans → tdd → verification | planner agent → /tdd → code-reviewer agent |
| Bug 修复 | systematic-debugging → tdd → verification | /tdd → code-reviewer agent |
| 并行多任务 | dispatching-parallel-agents | bg-agents via tools/scripts/ |

---

## [tool-signal] 机制

与 `[boss-signal]` 完全对称：

| 维度 | 说明 |
|------|------|
| 记录位置 | `memory/YYYY-MM-DD.md` |
| 标记格式 | `<!-- [tool-signal] 观察 \| 操作模式 → 建议类型 -->` |
| 升格阈值 | ≥5 条相同模式 |
| 整理触发 | 用户说"整理工具" |
| 整理结果 | 生成 `tools/skills/YYYY-MM-DD-<name>.md` |

---

## 路径约定

- **claude-assistant 内部**: 使用相对路径（`./tools/`, `./memory/`）
- **跨工作区引用**: 使用环境变量风格（`$WORKSPACE_ROOT/claude-assistant/`）
- **禁止**: 硬编码绝对路径

---

*ECC 完整参考见 `~/.claude/rules/` 和 `~/.claude/agents/`*
