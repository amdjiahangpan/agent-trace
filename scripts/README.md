# Scripts - Claude 内部工具

> 🤖 给 Claude 使用的自动化脚本，不是给用户手动运行的

---

## 📋 重要说明

**这个目录是给 Claude（AI 助手）使用的，不是给用户手动运行的。**

- ✅ Claude 在需要时自动调用这些脚本
- ❌ 用户不应该被告知手动运行这些脚本
- ❌ 不要在用户手册（README.md, QUICKSTART.md）中提及这些脚本

---

## 🔧 脚本列表

| 脚本 | 用途 | Claude 何时使用 |
|------|------|----------------|
| init-workspace.sh | 初始化工作区目录结构 | 首次启动、用户说"初始化" |
| new-project.sh | 创建新项目管理文档 | 用户要求创建新项目时 |
| backup.sh | 备份工作区 | 用户要求备份时 |
| clean.sh | 清理临时文件 | 用户要求清理时 |
| daily-note.sh | 创建每日笔记 | 用户说"创建今天的笔记" |
| stats.sh | 查看统计信息 | 用户询问工作区状态时 |

---

## 📖 使用指南（给 Claude）

### init-workspace.sh

**何时使用**：
- 用户首次启动工作区
- 用户说"初始化" / "初始化工作区"
- 检测到核心目录缺失时

**调用方式**：
```bash
./scripts/init-workspace.sh
```

**执行内容**：
- 创建 claude-assistant/projects/, claude-assistant/notes/, claude-assistant/tasks/, claude-assistant/memory/ 等目录
- 从 claude-assistant/templates/tasks-init/ 初始化 claude-assistant/tasks/
- 验证 claude-assistant/templates/ 和 soul/ 存在

**响应用户**：
```
✅ 工作区初始化完成！

已创建目录结构：
- claude-assistant/projects/ - 项目管理文档
- claude-assistant/notes/ - 笔记管理（daily, learning, meetings, ideas）
- claude-assistant/tasks/ - 任务追踪（已从模板初始化）
- claude-assistant/memory/ - 会话记忆（自动管理）
```

---

### new-project.sh

**何时使用**：
- 用户说"创建项目 XXX"
- 用户说"我要做一个 XXX 项目"
- 用户说"帮我管理 XXX 项目"

**调用方式**：
```bash
# 基本用法
./scripts/new-project.sh PROJECT_NAME

# 指定代码路径
./scripts/new-project.sh PROJECT_NAME CODE_PATH
```

**参数说明**：
- `PROJECT_NAME`: 项目名称（小写+连字符，如 my-blog）
- `CODE_PATH`: 代码仓库路径（可选）

**示例**：
```bash
# 用户说："创建一个博客项目"
./scripts/new-project.sh my-blog

# 用户说："我克隆了项目到 $WORKSPACE_ROOT/my-blog，帮我管理"
./scripts/new-project.sh my-blog $WORKSPACE_ROOT/my-blog
```

**响应用户**：
```
✅ 项目创建完成！

已创建项目管理文档：
- claude-assistant/projects/my-blog/plan.md - 项目规划
- claude-assistant/projects/my-blog/tasks.md - 任务清单
- claude-assistant/projects/my-blog/decisions.md - 技术决策
- claude-assistant/projects/my-blog/progress.md - 进度追踪

下一步：
1. 编辑 plan.md 完善项目规划
2. 在 tasks.md 中添加具体任务
```

---

### backup.sh

**何时使用**：
- 用户说"备份工作区"
- 用户说"备份我的数据"

**调用方式**：
```bash
# 默认位置
./scripts/backup.sh

# 指定位置
./scripts/backup.sh /path/to/backup
```

**响应用户**：
```
✅ 备份完成！

备份位置: ~/backups/claude-assistant/assistant-20260225-143000
备份大小: 15M

备份内容包含：
- claude-assistant/projects/ - 项目管理文档
- claude-assistant/notes/ - 个人笔记
- claude-assistant/tasks/ - 任务清单
- claude-assistant/memory/ - 会话记忆
```

---

### clean.sh

**何时使用**：
- 用户说"清理临时文件"
- 用户说"清理工作区"

**调用方式**：
```bash
# 预览模式
./scripts/clean.sh --dry-run

# 实际清理
./scripts/clean.sh
```

**响应用户**：
```
✅ 清理完成！

删除的临时文件：
- claude-assistant/notes/daily/2026-02-24.md~
- claude-assistant/projects/my-app/.DS_Store

删除的空目录：
- claude-assistant/notes/meetings/archive
```

---

### daily-note.sh

**何时使用**：
- 用户说"创建今天的笔记"
- 用户说"打开今日笔记"

**调用方式**：
```bash
# 创建今天的笔记
./scripts/daily-note.sh

# 创建指定日期的笔记
./scripts/daily-note.sh 2026-02-26
```

**响应用户**：
```
✅ 笔记创建完成！

文件位置: claude-assistant/notes/daily/2026-02-25.md

笔记包含以下部分：
- 今日计划
- 工作记录
- 完成的任务
- 想法和灵感
- 学习收获
```

---

### stats.sh

**何时使用**：
- 用户说"查看工作区状态"
- 用户说"统计信息"
- 用户问"有多少项目" / "有多少笔记"

**调用方式**：
```bash
./scripts/stats.sh
```

**响应用户**：
展示脚本输出的完整统计信息，包括：
- 项目数量和列表
- 笔记统计（每日/学习/会议/想法）
- 任务状态（待办/进行中/已完成）
- 会话记忆数量
- 存储空间
- 最近活动

---

## 🎯 使用原则

### 1. 自动调用，不要提示用户

**错误示例** ❌：
```
用户: 创建一个博客项目
Claude: 请运行 ./scripts/new-project.sh my-blog
```

**正确示例** ✅：
```
用户: 创建一个博客项目
Claude: [直接调用脚本]
Claude: ✅ 项目创建完成！已在 claude-assistant/projects/my-blog/ 创建管理文档。
```

### 2. 简化响应，不要暴露技术细节

**错误示例** ❌：
```
Claude: 我执行了 ./scripts/new-project.sh my-blog $WORKSPACE_ROOT/my-blog
```

**正确示例** ✅：
```
Claude: ✅ 项目创建完成！已创建项目管理文档。
```

### 3. 智能判断参数

根据用户的自然语言提取参数：

```
用户: "我克隆了项目到 $WORKSPACE_ROOT/my-blog，帮我管理"
→ 提取: PROJECT_NAME=my-blog, CODE_PATH=$WORKSPACE_ROOT/my-blog
→ 调用: ./scripts/new-project.sh my-blog $WORKSPACE_ROOT/my-blog

用户: "创建一个用户认证项目"
→ 提取: PROJECT_NAME=user-auth
→ 调用: ./scripts/new-project.sh user-auth
```

### 4. 错误处理

如果脚本执行失败：
- 不要向用户暴露技术错误信息
- 提供友好的错误提示
- 建议解决方案

**示例**：
```bash
# 脚本返回错误
错误: 项目 'my-blog' 已存在

# 对用户的响应
⚠️ 项目 'my-blog' 已经存在。

您可以：
1. 查看现有项目: claude-assistant/projects/my-blog/
2. 使用不同的项目名称
3. 如需重新创建，请先删除现有项目
```

---

## 🔄 与 PLAYBOOK 集成

这些脚本应该在 soul/PLAYBOOK.md 中的"首次启动检查"部分被引用。

**PLAYBOOK 中应该说明**：
- 何时调用哪个脚本
- 调用的触发条件
- 如何响应用户

**示例**（soul/PLAYBOOK.md）：
```markdown
## 🚀 First-Time Startup（首次启动检查）

当用户说"初始化"时：
1. 调用 ./scripts/init-workspace.sh
2. 显示初始化完成消息
3. 告知身份和职责
```

---

## 📝 脚本设计原则

1. **跨平台** - 使用 bash，兼容 Linux/macOS/WSL
2. **安全第一** - 所有脚本使用 `set -euo pipefail`
3. **清晰输出** - 使用 emoji 和清晰的提示
4. **幂等性** - 多次运行不会产生错误
5. **错误处理** - 优雅处理各种边界情况

---

## ⚠️ 重要提醒

**给 Claude 的提醒**：

1. ✅ 这些脚本是内部工具，自动调用即可
2. ❌ 不要告诉用户"运行 ./scripts/xxx.sh"
3. ✅ 直接执行脚本，然后告知结果
4. ❌ 不要在用户手册中暴露这些脚本的存在
5. ✅ 根据用户自然语言智能判断何时使用哪个脚本

**记住**：这些脚本是为了让 Claude 更高效地完成任务，而不是增加用户的学习负担。

---

**设计理念：让 Claude 更智能，让用户体验更简单。** 🤖
