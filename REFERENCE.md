# 快速参考 - 常用命令

> 命令速查手册 - 日常查询、快速查找命令

---

## 🎯 Top 10 必备命令

| 命令 | 用途 | 使用示例 |
|------|------|---------|
| `/plan` | 规划功能实现 | `/plan "添加用户认证"` |
| `/tdd` | 测试驱动开发 | `/tdd` → 先写测试后实现 |
| `/code-review` | 代码质量审查 | `/code-review` |
| `/build-fix` | 修复构建错误 | `/build-fix` |
| `/e2e` | E2E 测试 | `/e2e` |
| `/learn-eval` | 提取学习模式 | `/learn-eval` |
| `/instinct-status` | 查看学到的内容 | `/instinct-status` |
| `/skill-create` | 从Git生成技能 | `/skill-create` |
| `/refactor-clean` | 清理死代码 | `/refactor-clean` |
| `/update-docs` | 更新文档 | `/update-docs` |

---

## 📋 完整命令列表

### 开发工作流

| 命令 | 说明 |
|------|------|
| `/plan` | 创建实现计划 |
| `/tdd` | 测试驱动开发流程 |
| `/code-review` | 代码审查 |
| `/build-fix` | 修复构建错误 |
| `/e2e` | 生成和运行 E2E 测试 |
| `/refactor-clean` | 清理死代码 |
| `/update-docs` | 更新文档 |
| `/update-codemaps` | 更新代码地图 |

### 学习与优化

| 命令 | 说明 |
|------|------|
| `/learn` | 从会话提取模式 |
| `/learn-eval` | 提取并评估模式 |
| `/instinct-status` | 查看学到的 instincts |
| `/instinct-import` | 导入 instincts |
| `/instinct-export` | 导出 instincts |
| `/evolve` | 将 instincts 进化成 skills |
| `/skill-create` | 从 Git 历史生成技能 |

### 测试与验证

| 命令 | 说明 |
|------|------|
| `/verify` | 运行验证循环 |
| `/checkpoint` | 保存验证状态 |
| `/test-coverage` | 分析测试覆盖率 |
| `/eval` | 根据标准评估 |

### 语言特定

| 命令 | 说明 |
|------|------|
| `/go-review` | Go 代码审查 |
| `/go-test` | Go TDD 工作流 |
| `/go-build` | 修复 Go 构建错误 |
| `/python-review` | Python 代码审查 |

### 多 Agent 编排

| 命令 | 说明 |
|------|------|
| `/orchestrate` | 多 agent 协调 |
| `/multi-plan` | 多模型协作规划 |
| `/multi-execute` | 多模型协作执行 |
| `/multi-backend` | 后端多服务编排 |
| `/multi-frontend` | 前端多服务编排 |
| `/multi-workflow` | 通用多服务工作流 |

### 工具与配置

| 命令 | 说明 |
|------|------|
| `/setup-pm` | 配置包管理器 |
| `/pm2` | PM2 服务生命周期 |
| `/sessions` | 会话历史管理 |

---

## 🔥 常用工作流

### 工作流 1: 新功能开发

```bash
/plan "功能描述"      # 规划
/tdd                   # 开发（测试先行）
/code-review          # 审查
/e2e                  # E2E 测试
/update-docs          # 更新文档
```

### 工作流 2: Bug 修复

```bash
/tdd                   # 先写失败测试复现 bug
# 实现修复
/code-review          # 审查确保无回归
```

### 工作流 3: 重构代码

```bash
/plan "重构目标"      # 规划
/refactor-clean       # 清理死代码
/tdd                   # 确保测试覆盖
/code-review          # 审查
```

### 工作流 4: 准备上线

```bash
/security-scan        # 安全扫描
/e2e                  # E2E 测试
# 验证覆盖率 > 80%
/update-docs          # 更新文档
```

### 工作流 5: 学习提取

```bash
/skill-create         # 从 Git 生成技能
/instinct-status      # 查看学到的内容
/learn-eval           # 提取并评估
/instinct-export      # 导出分享
```

---

## 🤖 13 个 Agents 速查

| Agent | 使用场景 | 触发 |
|-------|---------|------|
| **planner** | 复杂功能前规划 | `/plan "描述"` |
| **tdd-guide** | 写新功能、修bug | `/tdd` |
| **code-reviewer** | 代码修改后 | `/code-review` |
| **security-reviewer** | 认证/支付/敏感数据 | 自动触发 |
| **build-error-resolver** | 构建失败 | 自动触发 |
| **e2e-runner** | 关键用户流程测试 | `/e2e` |
| **refactor-cleaner** | 清理死代码 | `/refactor-clean` |
| **doc-updater** | 代码变更后 | `/update-docs` |
| **architect** | 架构决策 | 自动建议 |
| **database-reviewer** | SQL/迁移/查询优化 | 自动触发 |
| **python-reviewer** | Python 代码审查 | `/python-review` |
| **go-reviewer** | Go 代码审查 | `/go-review` |
| **go-build-resolver** | Go 构建失败 | `/go-build` |

---

## 🎯 44 个 Skills 速查（精选20个）

### 开发类

- **coding-standards** - TS/JS/React/Node.js 规范（自动应用）
- **tdd-workflow** - 测试先行、80%+ 覆盖率（`/tdd`）
- **security-review** - OWASP Top 10 检查（自动触发）
- **frontend-patterns** - React/Next.js 模式（自动应用）
- **backend-patterns** - Node.js/Express 模式（自动应用）
- **api-design** - REST API 设计（手动参考）

### 数据库类

- **postgres-patterns** - PostgreSQL 优化（自动应用）
- **database-migrations** - 数据库迁移（手动参考）

### 测试类

- **e2e-testing** - Playwright E2E（`/e2e`）
- **python-testing** - pytest + TDD
- **golang-testing** - table-driven tests

### 部署类

- **deployment-patterns** - CI/CD 工作流（手动参考）
- **docker-patterns** - 容器化（手动参考）

### 语言特定

- **python-patterns** - PEP 8、type hints（自动应用）
- **golang-patterns** - 惯用法、并发（自动应用）
- **swiftui-patterns** - SwiftUI 架构
- **springboot-patterns** - Spring Boot 开发

### 学习与优化

- **continuous-learning-v2** - 自动学习（`/learn-eval`）
- **skill-create** - 从 Git 提取（`/skill-create`）

---

## 🌐 自然语言命令（AI 管理功能）

### 项目管理

```bash
"创建项目 X"                    # projects/ 创建标准结构
"更新 X 的进度"                 # 编辑 progress.md
"列出所有项目"                  # 读取 projects/ 并总结
```

### 笔记管理

```bash
"创建今天的笔记"                # notes/daily/YYYY-MM-DD.md
"记录学习内容"                  # notes/learning/
"会议记录"                      # notes/meetings/
"记录想法"                      # notes/ideas/
```

### 任务管理

```bash
"添加任务：实现登录"            # tasks/todo.md
"查看优先任务"                  # 查询 tasks/todo.md
"标记完成"                      # 移到 tasks/done.md
"开始任务"                      # 移到 tasks/in-progress.md
```

---

## 💡 实用技巧

### 技巧 1: 自动触发 vs 手动触发

**自动触发**（无需命令）:
- security-reviewer（检测到认证/支付代码）
- database-reviewer（检测到 SQL/迁移文件）
- coding-standards（所有代码编写）

**手动触发**（需要命令）:
- `/plan`（规划功能）
- `/tdd`（开始 TDD 流程）
- `/code-review`（代码审查）

### 技巧 2: 并行执行多个 Agents

```bash
"并行执行以下审查：
1. 安全审查 auth 模块
2. 性能审查 cache 系统
3. 类型检查 utils"
```

### 技巧 3: 覆盖率目标

- 关键业务逻辑: 90%+
- 一般功能: 80%+
- 工具函数: 100%
- UI 组件: 60%+

---

## 📖 更多资源

- **项目概览**: [README.md](./README.md)
- **快速上手**: [QUICKSTART.md](./QUICKSTART.md)
- **AI 上下文**: [CLAUDE.md](./CLAUDE.md)（完整使用指南）
- **在线指南**: [Shorthand Guide](https://x.com/affaanmustafa/status/2012378465664745795)
