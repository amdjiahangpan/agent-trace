# 快速参考 - 常用命令

> 命令速查手册 - 日常查询、快速查找命令

---

## 🎯 AgentTrace 内置命令

| 命令 | 用途 |
|------|------|
| `/agent-trace` | 初始化会话上下文（每次必跑） |

---

## 🔌 插件命令示例

> 以下命令来自已安装插件，根据实际安装情况使用。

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
| `/security-scan` | 安全扫描 |

### 学习与优化

| 命令 | 说明 |
|------|------|
| `/learn-eval` | 提取并评估模式 |
| `/skill-create` | 从 Git 历史生成技能 |
| `/instinct-status` | 查看学到的 instincts |
| `/instinct-export` | 导出 instincts |

### 语言特定

| 命令 | 说明 |
|------|------|
| `/go-review` | Go 代码审查 |
| `/go-test` | Go TDD 工作流 |
| `/python-review` | Python 代码审查 |

---

## 🔥 常用工作流

### 工作流 1: 新功能开发

```bash
/plan "功能描述"   # 规划
/tdd               # 开发（测试先行）
/code-review       # 审查
/e2e               # E2E 测试
/update-docs       # 更新文档
```

### 工作流 2: Bug 修复

```bash
/tdd              # 写失败测试复现 bug，再实现修复
/code-review      # 审查确保无回归
```

### 工作流 3: 准备上线

```bash
/security-scan    # 安全扫描
/e2e              # E2E 测试关键流程
/update-docs      # 更新文档
```

### 工作流 4: 学习提取

```bash
/skill-create     # 从 Git 生成技能
/learn-eval       # 提取并评估
/instinct-export  # 导出分享
```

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

### 技巧 1: 覆盖率目标

- 关键业务逻辑: 90%+
- 一般功能: 80%+
- 工具函数: 100%
- UI 组件: 60%+

### 技巧 2: 并行执行多个任务

```bash
"并行执行以下审查：
1. 安全审查 auth 模块
2. 性能审查 cache 系统
3. 类型检查 utils"
```

---

## 📖 更多资源

- **项目概览**: [README.md](./README.md)
- **快速上手**: [QUICKSTART.md](./QUICKSTART.md)
- **AI 上下文**: [CLAUDE.md](./CLAUDE.md)（AgentTrace 极简规则，AI 每次自动加载）
- **插件安装**: 见 [README.md](./README.md) 中"推荐插件"章节
