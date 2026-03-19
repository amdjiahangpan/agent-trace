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

## 工具优先级顺序

```
1. 已安装插件的 skills/agents（根据任务类型选择合适插件）
   ↓ 流程类：需求精化 → 计划 → TDD → 验收
   ↓ 执行类：代码审查、安全扫描、E2E 测试等

2. WebSearch 最佳实践（没有合适 skill 时）
   ↓ 搜索行业标准、最佳实践、真实案例

3. 通用知识（简单任务）
   ↓ 简单任务无需专业 skill
```

### 模型选择偏好

| 场景 | 推荐模型 | 说明 |
|------|---------|------|
| 后台 bg-planner / bg-architect | opus | 规划和架构决策需要深度推理 |
| 后台 developer / reviewer / tester | sonnet | 代码任务的最优性价比 |
| 高频轻量任务 | haiku | 简单问答、格式转换 |

### 何时主动搜索（WebSearch）

- Boss 对第一次输出不满意
- 没有现成 skill 覆盖的场景
- 任务需要最新行业最佳实践
- 需要参考真实案例/模板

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
1. 判断是否为开发任务 → 选择合适的工作流
2. 检查已安装插件 — 选择对应的专业 agent/skill 执行
3. 简要告知 — 一句话说明使用了什么

### 透明度原则（只说关键决策）

✅ 好的透明度：
- "我使用了 tdd-workflow skill 生成测试"

❌ 过度详细：
- "我先用 Grep 搜索，然后用 Read 读取，再用 Edit 修改..."

### 典型工作流

| 任务类型 | 流程 |
|---------|------|
| 新功能开发 | 需求精化 → 计划 → TDD → 代码审查 → 验收 |
| Bug 修复 | 根因分析 → TDD → 代码审查 |
| 并行多任务 | bg-agents via tools/scripts/ |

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

- **agent-trace 内部**: 使用相对路径（`./tools/`, `./memory/`）
- **跨工作区引用**: 使用环境变量风格（`$WORKSPACE_ROOT/agent-trace/`）
- **禁止**: 硬编码绝对路径

---

*插件参考见各插件文档；编排层脚本参考见 [system/soul/AGENTS.md](../system/soul/AGENTS.md)*
