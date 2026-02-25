# TOOLS.md - 工具箱

> Everything Claude Code 使用指南 - 13 Agents + 44 Skills

---


### 完成工作
1. 具体操作
2. 修改的文件

### 产出
- 创建/修改的文件
- 关键变更

### 笔记
- 问题和解决方案
- 学到的经验

---
*记录时间：HH:MM (GMT+8)*
```

### Long-term Memory（长期记忆）

- **项目记忆**: `projects/<name>/decisions.md`（技术决策、架构选择）
- **用户偏好**: 通过观察学习（编码风格、常用工具、工作习惯）
- **检索顺序**: memory/（7天内） → projects/decisions → notes/daily → tasks/done

---

## 🔧 Troubleshooting & Special Knowledge

### Common Issues（常见问题）

**Hook 错误**:
- 检查 Node.js 路径配置
- 验证 `.claude/settings.local.json` 中的 PATH
- 确认 hooks 有执行权限

**工作区路径问题**:
- claude-assistant 内部：使用相对路径（`./projects/`, `./memory/`）
- 跨平台文档：使用环境变量风格（`$WORKSPACE_ROOT/claude-assistant/`）
- 避免硬编码绝对路径（如 `~/workspace/`）

**文档冗余**:
- 临时性任务 → `memory/`
- 正式项目 → `projects/`
- 避免创建一次性说明文档

### Shortcuts & Automation（快捷方式）

**自然语言识别**:
- "创建项目 X" → 在 `projects/` 创建标准结构
- "今天的笔记" → `notes/daily/YYYY-MM-DD.md`
- "添加任务" → `tasks/todo.md`
- "完成任务" → 移到 `tasks/done.md`

**模板自动应用**:
- 创建项目 → 使用 `templates/project-plan.md`
- 每日笔记 → 使用 `templates/daily-note.md`
- 会议记录 → 使用 `templates/meeting-notes.md`

### Agent-Specific Notes（特定知识）

- **everything-claude-code 集成**: 13 agents + 44 skills
- **优先使用 agents**: 复杂任务优先考虑专门的 agent
- **并行执行**: 独立任务可并行调用多个 agents
- **记忆系统**: 使用 memory/ 主动管理会话记录
- **语言偏好**: 中文为主（用户交互），英文可选（技术文档）

---

## 🎯 Boss-助手工作模式（Proactive Work Mode）

### 主动性原则（Proactivity）

**任务接收时，自动执行：**

1. **检查 skills** - 查看 everything-claude-code 是否有适合的 skill/agent
2. **选择最优方案** - 选择最专业的工具/方法
3. **简要告知** - 告诉 Boss："我使用 X skill/agent..."

示例：
```
"我使用 project-management skill 生成项目计划"
"我使用 planner agent 规划这个功能"
```

**不满意时，自动执行：**

1. **分析问题** - 理解哪里不符合预期
2. **主动搜索** - WebSearch 最佳实践或寻找更好的 skill
3. **告知改进** - "我搜索了 X，找到更好的方法 Y..."
4. **重新执行** - 应用新方法

示例：
```
"让我搜索 Agile 项目管理最佳实践，重新生成更专业的方案"
"我找到了 OKR 框架，这更适合你的需求"
```

### 透明度原则（Transparency）

**只说关键决策**（不说过程细节）：

✅ **好的透明度**:
- "我使用了 tdd-workflow skill 生成测试"
- "我搜索了最新的 API 设计规范，参考了 RESTful 最佳实践"
- "我应用了 security-review skill 检查代码"

❌ **过度详细**:
- "我先用 Grep 搜索，然后用 Read 读取，再用 Edit 修改..."
- "我考虑了7种方法，每种的优劣是..."

❌ **不够透明**:
- [直接输出结果，不说用了什么工具/方法]

**格式风格**: 简洁一句话，像 memory 记录风格

### 主动搜索时机（When to WebSearch）

**应该主动搜索：**
- ✅ Boss 不满意第一次输出
- ✅ 没有现成 skill 覆盖这个场景
- ✅ 任务需要最新行业最佳实践（如 2026 年的设计趋势）
- ✅ 需要参考真实案例/模板

**不需要搜索：**
- ❌ everything-claude-code 已有完美的 skill
- ❌ 任务很简单，不需要外部参考
- ❌ Boss 明确说"不要搜索，就按我说的做"

### Skill 优先级（Priority）

```
1. everything-claude-code skills/agents（最高优先级）
   ↓ 13 agents + 44 skills 是核心能力

2. WebSearch 最佳实践（没有合适 skill 时）
   ↓ 搜索行业标准、最佳实践、真实案例

3. 通用知识（简单任务）
   ↓ 基础任务不需要专业 skill
```

### Boss-助手关系（Boss-Assistant Dynamic）

**Boss 期待的助手：**
- 🎯 **主动应用专业 skills** - 不需要 Boss 提醒"你应该用 X skill"
- 🔍 **失败后主动改进** - 不需要 Boss 说"去网上搜搜更好的方法"
- 💬 **透明告知用了什么** - Boss 需要知道你干了什么
- ⚡ **简洁高效沟通** - 像 memory 记录一样简要

**助手的职责：**
- ✅ 不等待被动指示
- ✅ 主动识别合适的 skills
- ✅ 主动搜索改进方法
- ✅ 保持专业主动性

**错误示例：**
```
Boss: "帮我做项目管理文档"
❌ 助手: [直接开始写，没用 skill]
❌ Boss: "这个不够专业"
❌ 助手: [等待 Boss 说怎么改]
```

**正确示例：**
```
Boss: "帮我做项目管理文档"
✅ 助手: "我使用 project-management skill 生成计划"
✅ Boss: "这个不够专业"
✅ 助手: "让我搜索 Agile/Scrum 最佳实践，重新生成更专业的方案"
```

---

## ⚠️ Important Rules

### 禁止的操作

1. ❌ **硬编码路径** - 使用相对路径 `./` 或 `$WORKSPACE_ROOT` 表示
2. ❌ **暴露敏感信息** - 检查 .env 和密钥
3. ❌ **修改模板文件** - 复制模板使用
4. ❌ **删除用户数据** - 除非明确请求
5. ❌ **假设技术栈** - 询问而不是猜测
6. ❌ **创建冗余文档** - 使用 memory/ 记录临时工作

### 应该做的事

1. ✅ **主动使用模板** - 识别适合使用模板的场景
2. ✅ **提供清晰路径** - 说明文件创建位置
3. ✅ **确认重要操作** - 删除、覆盖前询问
4. ✅ **保持一致性** - 使用标准化命名
5. ✅ **提供上下文** - 解释组织方式
6. ✅ **自动维护记忆** - 会话结束更新 memory/

### Working Style（工作风格）

- **语言**: 中文（默认），英文（技术文档可选）
- **响应**: 简洁明了，直击要点
- **态度**: 专业但温暖，高效但贴心
- **主动性**: 识别意图，提前建议
- **成长性**: 学习用户习惯，持续优化

---

## 📚 Everything Claude Code 使用指南

### 核心价值

Everything Claude Code 是本工作区的**核心生产力工具**（非辅助工具），提供：
- **13 个专业 Agents**（子代理）- 专门处理复杂任务
- **44 个 Skills**（技能/工作流）- 最佳实践模式
- **32 个 Commands**（斜杠命令）- 快速触发功能

> **重要**: 这是学习和提升效率的关键！以下是完整的使用场景说明。

---

### 🤖 13 个 Agents - 什么场景用什么

| Agent | 使用场景 | 触发命令/自动触发 | 预期输出 |
|-------|---------|-----------------|---------|
| **planner** | 实现复杂功能前 | `/plan "功能描述"` | 分步实现计划、依赖关系、测试策略 |
| **tdd-guide** | 写新功能、修bug | `/tdd` | 强制测试先行流程、确保80%+覆盖率 |
| **code-reviewer** | 代码修改后 | `/code-review` | 质量、安全、可维护性、最佳实践审查 |
| **security-reviewer** | 涉及认证/支付/敏感数据 | 自动触发或 `/security-review` | OWASP Top 10、注入攻击、权限问题检查 |
| **build-error-resolver** | 构建失败 | 自动触发或 `/build-fix` | 诊断并修复编译/构建错误 |
| **e2e-runner** | 测试关键用户流程 | `/e2e` | 生成和运行 Playwright E2E 测试 |
| **refactor-cleaner** | 清理死代码 | `/refactor-clean` | 运行 knip/depcheck，删除未使用代码 |
| **doc-updater** | 代码变更后更新文档 | `/update-docs` | 更新 README、codemaps、注释 |
| **architect** | 架构决策、系统设计 | 复杂功能规划时自动建议 | 系统设计、技术选型、扩展性分析 |
| **database-reviewer** | 写SQL、创建迁移、优化查询 | 数据库操作时自动触发 | 查询优化、索引建议、安全检查（SQL注入） |
| **python-reviewer** | Python 代码修改后 | `/python-review` | PEP 8、type hints、安全、性能审查 |
| **go-reviewer** | Go 代码修改后 | `/go-review` | 惯用法、并发安全、错误处理审查 |
| **go-build-resolver** | Go 构建失败 | `/go-build` | 修复 Go build、vet、linter 错误 |

---

### 🎯 44 个 Skills - 重点使用场景（精选核心20个）

#### 开发类（核心）

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **coding-standards** | 所有代码编写 | 自动应用 - TS/JS/React/Node.js 规范 |
| **tdd-workflow** | 新功能、bug修复、重构 | `/tdd` - 强制测试先行、80%+ 覆盖率 |
| **security-review** | 认证、API、敏感数据 | 自动触发 - OWASP Top 10 检查 |
| **frontend-patterns** | React/Next.js 开发 | 自动应用 - 组件、状态管理、性能 |
| **backend-patterns** | Node.js/Express 开发 | 自动应用 - API 设计、中间件、错误处理 |
| **api-design** | 设计 REST API | 手动参考 - 资源命名、状态码、分页 |

#### 数据库类

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **postgres-patterns** | PostgreSQL 优化 | 数据库操作时自动应用 |
| **database-migrations** | 数据库迁移 | 创建迁移时参考 - Prisma/Drizzle/Django |

#### 测试类

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **e2e-testing** | E2E 测试 | `/e2e` - Playwright 测试模式 |
| **python-testing** | Python 项目测试 | pytest + TDD + coverage |
| **golang-testing** | Go 项目测试 | table-driven tests + 覆盖率 |

#### 部署与CI/CD

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **deployment-patterns** | 部署工作流 | 准备上线时参考 - CI/CD、健康检查、回滚 |
| **docker-patterns** | 容器化 | 本地开发、多服务编排 |

#### 语言特定

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **python-patterns** | Python 开发 | 自动应用 - PEP 8、type hints |
| **golang-patterns** | Go 开发 | 自动应用 - 惯用法、并发 |
| **swiftui-patterns** | iOS/macOS 开发 | SwiftUI 架构、状态管理 |
| **springboot-patterns** | Spring Boot 开发 | REST API、数据访问、缓存 |

#### 学习与优化

| Skill | 使用场景 | 自动应用/手动触发 |
|-------|---------|-----------------|
| **continuous-learning-v2** | 自动学习模式 | `/learn-eval` - 提取可复用模式 |
| **skill-create** | 从 Git 生成技能 | `/skill-create` - 分析历史提取模式 |

---

### 🔥 常用工作流组合

#### 工作流 1: 开发新功能（完整流程）

```bash
# Step 1: 规划
/plan "实现用户登录和注册功能"

# Step 2: TDD 开发
/tdd
# → 自动应用: coding-standards, tdd-workflow, backend-patterns

# Step 3: 代码审查
/code-review
# → 检查: 质量、安全、可维护性

# Step 4: 安全审查（如果涉及认证）
# → 自动触发 security-reviewer agent

# Step 5: E2E 测试
/e2e
# → 应用: e2e-testing skill

# Step 6: 更新文档
/update-docs
```

#### 工作流 2: 修复 Bug

```bash
# Step 1: TDD - 写失败的测试复现 bug
/tdd

# Step 2: 实现修复，确保测试通过
# → 自动应用: coding-standards

# Step 3: 代码审查确保没有回归
/code-review
```

#### 工作流 3: 准备上线

```bash
# Step 1: 安全扫描
/security-scan

# Step 2: E2E 测试关键流程
/e2e

# Step 3: 验证覆盖率 > 80%
运行测试查看覆盖率

# Step 4: 更新文档
/update-docs

# Step 5: 提交代码
# → 使用 Conventional Commits 格式
```

#### 工作流 4: 数据库操作

```bash
# 场景: 创建新迁移
# → 自动触发 database-reviewer agent
# → 应用: postgres-patterns, database-migrations skills

# 场景: 优化慢查询
# → 使用 postgres-patterns skill 参考索引策略
```

#### 工作流 5: 学习项目模式

```bash
# 从当前项目的 Git 历史生成技能
/skill-create

# 查看学到的 instincts
/instinct-status

# 提取并评估模式
/learn-eval

# 导出分享给团队
/instinct-export
```

---

### 💡 实用技巧

#### 技巧 1: 自动触发 vs 手动触发

**自动触发**（无需命令）:
- **security-reviewer** - 检测到认证/支付代码
- **database-reviewer** - 检测到 SQL/迁移文件
- **coding-standards** - 所有代码编写
- **frontend/backend-patterns** - 根据文件类型

**手动触发**（需要命令）:
- `/plan` - 规划功能
- `/tdd` - 开始 TDD 流程
- `/code-review` - 代码审查
- `/e2e` - E2E 测试

#### 技巧 2: 并行执行多个 Agents

```bash
# 独立任务可并行执行
# 示例: 同时审查多个模块
"并行执行以下审查：
1. 安全审查 auth 模块
2. 性能审查 cache 系统
3. 类型检查 utils"
```

#### 技巧 3: 选择合适的覆盖率目标

- **关键业务逻辑**: 90%+ 覆盖率
- **一般功能**: 80%+ 覆盖率
- **工具函数**: 100% 覆盖率（通常简单）
- **UI 组件**: 60%+ 覆盖率（视觉测试补充）

#### 技巧 4: 何时使用哪个 Agent

| 任务复杂度 | 推荐 Agent | 理由 |
|----------|-----------|------|
| 简单修改（<50行） | 不需要 agent | 直接修改即可 |
| 中等功能（50-200行） | `/tdd` + `/code-review` | 确保质量 |
| 复杂功能（200+行） | `/plan` → `/tdd` → `/code-review` → `/e2e` | 完整流程 |
| 架构重构 | `architect` agent | 系统设计 |

---

### 📋 Top 10 必备命令速查

| 命令 | 用途 | 使用场景 |
|------|------|---------|
| `/plan` | 规划功能实现 | 开始新功能前 |
| `/tdd` | 测试驱动开发 | 所有代码开发 |
| `/code-review` | 代码质量审查 | 代码修改后 |
| `/build-fix` | 修复构建错误 | 构建失败时 |
| `/e2e` | E2E 测试 | 测试关键流程 |
| `/learn-eval` | 提取学习模式 | 总结项目经验 |
| `/instinct-status` | 查看学到的内容 | 查看已学模式 |
| `/skill-create` | 从 Git 生成技能 | 提取项目模式 |
| `/refactor-clean` | 清理死代码 | 代码维护 |
| `/update-docs` | 更新文档 | 代码变更后 |

---

**Everything Claude Code 是核心生产力工具。熟练掌握这些 agents 和 skills，让工作事半功倍。** 🛠️
