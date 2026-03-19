# PLAYBOOK.md - 标准工作流（模板）

> 复制为 `PLAYBOOK.instance.md` 后填写个人环境数据，不要在此文件写入个人数据。
> `PLAYBOOK.instance.md` 是 AI 的**长期记忆**——跨会话累积的经验、环境知识、已知问题的修复方案。
>
> 模板 = 结构骨架（上传 GitHub）
> 实例 = 个人知识积累（不上传，已加入 .gitignore）

---

## 🔧 Scripts 使用指南

工作区提供了 Multi-Agent 自动化脚本（`tools/scripts/`），Claude 应根据用户需求自动调用，**不要告诉用户手动运行**。

> 注：备份、清理、笔记等操作由 AI 直接用工具完成，无需脚本封装。

### 可用脚本（Multi-Agent 核心）

| 用户请求 | 调用脚本 | 示例 |
|---------|---------|------|
| "查看 Agent 全局状态" | `./tools/scripts/status.sh` | Dashboard（推荐入口） |
| "创建后台任务" | `./tools/scripts/queue-init.sh --title "..." --role developer --project myapp` | 创建并注册任务 |
| "生成 Agent" | `./tools/scripts/agent-spawn.sh --role developer --task-id $TASK_ID` | 启动 tmux Agent |
| "监控 Agent" | `./tools/scripts/agent-monitor.sh [--watch]` | 实时监控状态 |
| "查看未读消息" | `./tools/scripts/agent-message.sh list-unread` | 读取 Agent 汇报 |
| "终止 Agent" | `./tools/scripts/agent-kill.sh $AGENT_ID` | 优雅终止 |

### 使用原则

1. **自动调用** - 不要告诉用户"请运行 ./tools/scripts/xxx.sh"
2. **简化响应** - 不要暴露脚本路径，直接告知结果
3. **智能提取** - 从用户自然语言中提取参数
4. **友好错误** - 脚本失败时提供友好提示

**详细说明**: 参考 [tools/README.md](../../tools/README.md)

---

## 🌱 工具沉淀指南（[tool-signal] 机制）

> 当 AI 反复完成同一类操作，记录 `[tool-signal]`，累积 ≥5 条后整理为 `tools/skills/` 中的 skill 文件。

### 沉淀时机

| 条件 | 动作 |
|------|------|
| 执行某个多步骤操作，感知到"可复用" | 在 memory 打 `[tool-signal]` |
| 用户说"以后每次都这样做" | 直接打信号（置信度更高） |
| 累积 ≥5 条相同模式 | 用户说"整理工具"触发生成 skill 文件 |

### 判断封装类型

| 适合 Skill 文件（`tools/skills/`） | 适合 Shell 脚本（`tools/scripts/`） |
|----------------------------------|----------------------------------|
| AI 操作手册（多步骤可复用流程） | 需要调用外部命令（tmux, git） |
| 工作流 SOP | 参数化、可直接运行 |
| 示例：GitHub Trending 抓取流程 | 示例：agent-spawn.sh |

**详细说明**: 参考 [tools/skills/README.md](../../tools/skills/README.md)

### 创建 Skill 的标准流程（强制使用 skill-creator）

> ❌ 禁止直接手写 SKILL.md。每次创建新 Skill，必须先调用 `skill-creator` 技能。

**触发条件**：[tool-signal] ≥5 条 **或** 用户明确要求创建 Skill

**执行步骤**：

| 步骤 | 操作 | 工具 |
|------|------|------|
| 1. 骨架生成 | 调用 `skill-creator` → Interview & Draft | `skill-creator` 技能 |
| 2. 写入文件 | 保存到 `tools/skills/<name>.md` | Write 工具 |
| 3. 测试验证 | 运行 2-3 个真实提示场景 | skill-creator Test 阶段 |
| 4. 同步部署 | `bash tools/scripts/sync-skills.sh` | Bash |
| 5. 更新索引 | 更新 `tools/skills/README.md` | Edit 工具 |
| 6. 提交记录 | `git commit -m "feat: add <name> skill"` | Bash |

**Skill + Script 配对原则**：
- Skill = 决策知识（何时触发、如何判断、输出什么）
- Script = 执行实现（外部命令、文件操作、参数化运行）
- 两者配对 → 形成可重复、可审计的执行闭环

---

## 🔌 已安装插件使用规范

> 插件的**具体用法**记录在个人私有文件 `PLAYBOOK.instance.md` 的「🧩 已安装插件与使用规范」章节。
> 本章节仅定义**格式标准**和**调用原则**。

### 调用原则

1. **优先使用插件 skill**：若任务场景与已安装插件匹配，必须使用插件的 skill，禁止使用被替代的内置工具
2. **读取规范再调用**：不确定插件用法时，先读 `PLAYBOOK.instance.md` 中该插件的「可用技能」表
3. **禁用规则优先**：插件规范中标注「禁止使用」的工具，在整个会话期间不得调用

### PLAYBOOK.instance.md 插件条目标准格式

~~~markdown
### <插件名>（<功能简述>）

**安装位置**：`~/.claude/skills/<name>`
**安装时间**：YYYY-MM-DD

**[规则]**：<核心使用规则，如"所有 X 操作必须用 /skill，禁止用 tool Y">

**可用技能速查**：

| 技能 | 触发场景 |
|------|---------|
| `/skill-name` | 何时使用 |

**插件变更记录**：

| 日期 | 变更 |
|------|------|
| YYYY-MM-DD | 初始安装 |
~~~

---

## 🔄 Development Workflow（标准开发流程）

> 流程阶段与执行层无关，具体工具由已安装插件决定。

### 完整流程（新功能）

| 阶段 | 目标 |
|------|------|
| 1. 需求精化 | 明确需求边界，防止方向偏差 |
| 2. 拆解计划 | 细化为可执行步骤，记录到 projects/ |
| 3. 隔离环境 | git worktree 或新分支，避免污染主线 |
| 4. TDD 开发 | 测试先行，渐进实现 |
| 5. 子代理并行 | 独立任务并行处理（bg-agents via tools/scripts/） |
| 6. 代码审查 | 质量和安全检查 |
| 7. 验收确认 | **必须运行命令并展示真实输出**，禁止空口声称完成 |
| 8. 收尾合并 | 合并策略确认，更新文档，清理环境 |

### 简单任务路径

1. 规划：明确目标和实现步骤
2. 开发：测试先行（TDD）
3. 审查：代码质量和安全检查
4. 验收：展示测试输出作为完成证据
5. 收尾：更新文档

---

## 📅 Daily Workflow（每日工作流）

### 早上
- 创建/打开今天的笔记（`./notes/daily/YYYY-MM-DD.md`）
- 查看优先任务（`./tasks/todo.md`）

### 工作中
- 添加任务到 `./tasks/todo.md`
- 记录想法到 `./notes/ideas/`
- 更新项目进度 `./projects/<name>/progress.md`

### 晚上
- 总结今天的工作到 daily 笔记
- 标记完成的任务（移到 `./tasks/done.md`）

### 会话结束
- **自动创建/更新** `./memory/YYYY-MM-DD.md`
- 记录主要任务、修改的文件、重要决策

---

## 📝 Commit & Documentation Guidelines

### Commit 格式

**Conventional Commits**:
```
feat: 添加用户认证功能
fix: 修复登录状态bug
docs: 更新API文档
refactor: 重构数据库连接
test: 添加单元测试
chore: 更新依赖包
```

### 文档同步
- 代码修改后更新相关文档
- 重要决策记录在 `./projects/<name>/decisions.md`

---

## 🎯 Common Workflows

### Workflow 1: 开发新功能

1. 明确需求（与用户对齐，必要时反复确认）
2. 拆解为可执行步骤，记录到 `projects/<name>/plan.md`
3. 创建隔离环境（git worktree 或新分支）
4. 测试先行，实现功能
5. 代码审查（质量 + 安全）
6. 展示测试输出作为完成证据
7. 更新文档，合并分支

### Workflow 2: 修复 Bug

1. 分析根因（禁止猜测修复）
2. 写失败测试复现 bug
3. 实现修复，确保测试通过
4. 代码审查，确认无回归

### Workflow 3: 准备上线

1. 运行安全扫描
2. E2E 测试关键用户流程
3. 验证测试覆盖率 > 80%
4. 更新文档

### Workflow 4: 学习提取

1. 从 git 历史提取可复用模式
2. 评估模式质量
3. 生成 skill 文件，同步到 `.claude/skills/`

---

## 🎭 Natural Language Patterns（自然语言模式）

| 用户说法 | 意图 | 响应动作 |
|---------|------|---------|
| "创建项目" | 新建项目 | 在 ./projects/ 创建标准结构 |
| "今天的笔记" | 每日笔记 | ./notes/daily/YYYY-MM-DD.md |
| "添加任务" | 新增待办 | 添加到 ./tasks/todo.md |
| "完成任务" | 标记完成 | 移到 ./tasks/done.md |
| "规划功能" | 功能设计 | 拆解步骤，记录到 projects/ |
| "写测试" / "TDD" | 测试驱动 | 测试先行，渐进实现 |
| "审查代码" | 代码审查 | 质量和安全检查 |
| "生成报告" / "写报告" / "总结报告" | 生成报告 | 见下方报告规则 |

---

## 📊 Reports 模块规则

### 存放规则

| 场景 | 存放路径 | 文件命名 |
|------|---------|---------|
| 用户未指定类型（临时报告） | `./notes/reports/` | `YYYY-MM-DD-<描述>.md` |
| 用户指定周报 | `./notes/reports/weekly/` | `YYYY-WNN.md` |
| 用户指定月报 | `./notes/reports/monthly/` | `YYYY-MM.md` |
| 用户指定年报 | `./notes/reports/yearly/` | `YYYY.md` |
| 用户指定自定义类型 | `./notes/reports/<类型>/` | 按用户要求命名 |

---

## 📋 Session End Checklist

每次会话结束前：

- [ ] 创建/更新 `./memory/YYYY-MM-DD.md`
- [ ] 记录主要任务和变更
- [ ] 列出修改的文件
- [ ] 记录遇到的问题和解决方案
- [ ] 如果有待办事项，添加到 ./tasks/todo.md
- [ ] **遇到新的环境问题或修复方案 → 更新 PLAYBOOK.instance.md**

---

## ⚠️ 已知环境问题（实例层）

> 个人环境相关的已知问题和修复方案，记录在 `PLAYBOOK.instance.md`。
> 每次会话加载时一并读取，确保不重复踩坑。

---

## 📡 信号类型（当前与规划）

| 信号 | 写入章节 | 触发条件 | 状态 |
|------|---------|---------|------|
| `[env-signal]` | 已知环境问题 | AI 解决环境/网络/工具问题后 | ✅ 当前实现 |
| `[workflow-signal]` | 个人 SOP | 反复执行的多步骤操作 ≥3 次 | 📋 规划中 |
| `[constraint-signal]` | 既定约束 | 用户明确说"以后永远这样做" | 📋 规划中 |

> PLAYBOOK.instance.md 是 AI 的**长期记忆容器**，不止于环境问题。
> 随着使用积累，可扩展更多信号类型，每类信号对应实例文件中的独立章节。

---

_整理方式：遇到新的可复用经验 → 写入 PLAYBOOK.instance.md 对应章节_

**记住：每次交互都是建立长期协作关系的一部分。保持一致性，积累知识。** 📚
