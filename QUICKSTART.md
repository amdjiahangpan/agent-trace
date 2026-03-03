# 快速开始（3分钟）

> 最快的上手方式 - 3 分钟内开始使用

---

## 📋 前置条件

- ✅ 已安装 [Claude Code CLI](https://claude.ai/download)
- ✅ 命令行工具可用（bash/zsh）

> **首次安装？** 请先完成 [README.md](./README.md) 中的"安装与配置"步骤。

---

## ⚡ 快速开始（已完成安装）

### Step 1: 启动 Claude

```bash
cd ~/workspace  # 或你的工作区目录
claude
```

### Step 2: 初始化 AI 助手上下文

启动后运行 `/claude-assistant` 命令：

```
/claude-assistant
```

Claude 会并行读取 soul/ 记忆文件、今日任务和周期任务，输出当日上下文摘要。每次新开会话都运行一次。

**验证成功标志**：Claude 输出类似以下摘要即为成功 ✅
```
🤖 [助手上下文已加载]
📅 今日：2026-03-02（周一）
🧠 记忆摘要：...
📋 待办：...
```

✅ **可以尝试的命令**：
```
# 创建今天的笔记
"创建今天的笔记"

# 开始一个开发任务（走完整 Superpowers + ECC 流程）
"实现用户登录功能"
```

---

## 🎯 5 个必学功能

### 1. `brainstorming` → `/plan` - 需求精化 + 规划（开发类）

> **有了 Superpowers，开发任务的起点从 `/plan` 变为 `brainstorming`。**

```bash
# 方式一：直接说功能意图，AI 自动走完整流程
"实现用户认证系统"
# → 触发 superpowers:brainstorming（苏格拉底对话精化需求）
# → 触发 superpowers:writing-plans（拆解为 2-5 分钟粒度任务）
# → 结合 ECC planner agent 输出正式实现计划

# 方式二：需求已清晰时，跳过 brainstorming 直接规划
/plan "实现用户认证系统"
```

**效果**：brainstorming 会先问"你真正想解决什么问题？"，防止 AI 拿到模糊需求直接写代码

---

### 2. 项目管理（AI 管理功能）

```bash
# 创建新项目（会在 claude-assistant/projects/ 创建管理文档）
"我要做一个博客项目"
# → Claude 会在 claude-assistant/projects/blog/ 创建 plan.md, tasks.md, decisions.md, progress.md

# GitHub 项目管理
"我克隆了一个项目到 $WORKSPACE_ROOT/my-app，帮我管理"
# → Claude 会在 claude-assistant/projects/my-app/ 创建管理文档
#   并在 plan.md 中记录代码位置

# 更新进度
"更新 blog 项目的进度"
```

**效果**：
- ✅ `claude-assistant/projects/` 包含管理文档（plan, tasks, decisions, progress）
- ✅ 代码仓库在 `$WORKSPACE_ROOT/<project>/`
- ✅ 管理与代码分离，避免 Git 嵌套问题

**重要提示**：`claude-assistant/projects/` 只放管理文档，不放代码！

---

### 3. 任务管理（快速任务池）

```bash
# 添加快速任务（1-2小时）
"添加任务：修复导航栏在移动端的显示问题"
# → 自动判断：快速任务 → claude-assistant/tasks/todo.md

# 复杂功能（多天开发）
"实现用户认证系统"
# → 自动判断：复杂功能 → claude-assistant/projects/user-auth/

# 查看任务
"查看优先任务"
"将任务移到 done"
```

**效果**：
- ✅ 快速任务 → `claude-assistant/tasks/`（跨项目、短期）
- ✅ 复杂功能 → `claude-assistant/projects/`（单项目、长期）
- ✅ AI 会自动判断，用户无需指定

---

### 4. 笔记管理（AI 管理功能）

```bash
# 每日笔记（用户视角）
"创建今天的笔记"
# → claude-assistant/notes/daily/2026-02-25.md（用户的工作日志）

# 学习笔记
"在 notes/learning/ 记录学习内容"

# 想法收集
"记录想法到 notes/ideas/"
```

**效果**：记录工作和学习

**注意区别**：
- `claude-assistant/notes/daily/` - 用户每日日志（用户要求时创建）
- `claude-assistant/memory/` - AI 会话记忆（AI 自动管理）

---

### 5. `/tdd` + `verification` - 测试驱动 + 验收（开发类）

```bash
/tdd   # 触发 superpowers:test-driven-development + ECC tdd-guide agent
       # RED: 写失败测试 → GREEN: 最小实现 → REFACTOR: 优化
```

实现完成后，声称"完成"前必须过验收门控：

```bash
# Superpowers 验收（自动要求展示真实命令输出）
# → superpowers:verification-before-completion
# → 必须运行并粘贴：npm test / pytest / go test 的实际输出
```

**效果**：先写测试，再实现功能，覆盖率 > 80%；禁止在没有证据的情况下声称测试通过

---

## 📋 工作流示例

### 场景 1: 开发新功能（完整流程 = Superpowers + ECC）

```bash
# Step 1: 精化需求（Superpowers brainstorming）
"添加用户个人资料编辑功能"
# → superpowers:brainstorming 展开苏格拉底对话：
#   "这个功能给哪类用户？需要支持头像上传吗？..."

# Step 2: 拆解计划（Superpowers writing-plans + ECC planner agent）
# → 输出 2-5 分钟粒度的任务清单
# → 在 claude-assistant/projects/user-profile-edit/ 创建管理文档

# Step 3: 隔离工作环境（Superpowers worktrees）
# → superpowers:using-git-worktrees 在 /tmp/ca-worktrees/ 创建隔离分支

# Step 4: TDD 开发（Superpowers tdd + ECC tdd-guide agent）
/tdd
# → RED: 先写失败测试 → GREEN: 最小实现 → REFACTOR

# Step 5: 代码审查（Superpowers requesting-code-review + ECC code-reviewer）
/code-review

# Step 6: 验收（Superpowers verification-before-completion）
# → 必须运行测试并展示真实输出，不能只声称"完成"

# Step 7: 收尾合并（Superpowers finishing-a-development-branch）
# → 确认合并策略（squash merge / PR / 直接合并）

# 注意路径：
# - claude-assistant/projects/user-profile-edit/ = 管理文档
# - $WORKSPACE_ROOT/your-app/ = 实际代码
```

### 场景 2: 每日工作流

```bash
# 早上
"创建今天的笔记"
# → AI 判断：claude-assistant/notes/daily/2026-02-25.md（用户日志）

"查看优先任务"
# → 读取 claude-assistant/tasks/todo.md

# 工作中
"添加任务：修复响应式布局"
# → AI 判断：1-2小时任务 → claude-assistant/tasks/todo.md

"记录想法：用 Tailwind 重构样式系统"
# → claude-assistant/notes/ideas/

# 晚上
"总结今天的工作"
# → 更新 claude-assistant/notes/daily/2026-02-25.md

"将完成的任务移到 done"

# 会话结束后
# → AI 自动创建/更新 claude-assistant/memory/2026-02-25.md（AI 视角的工作记录）
```

### 场景 3: 管理 GitHub 项目

```bash
# Step 1: 克隆代码
# (在终端)  cd ~/workspace  # 或你的工作区目录 && git clone https://github.com/user/my-blog.git

# Step 2: 创建管理文档
"我克隆了一个博客项目到 $WORKSPACE_ROOT/my-blog，帮我管理"
# → AI 在 claude-assistant/projects/my-blog/ 创建：
#    - plan.md（记录代码位置：$WORKSPACE_ROOT/my-blog）
#    - tasks.md（任务清单）
#    - decisions.md（技术决策）
#    - progress.md（进度追踪）

# Step 3: 开发
# 在 $WORKSPACE_ROOT/my-blog/ 编写代码

# Step 4: 追踪进度
"更新 my-blog 的进度"
# → 更新 claude-assistant/projects/my-blog/progress.md
```

---

## 🎓 第一周使用计划

### Day 1 (今天)
- ✅ 初始化 AI 助手
- ✅ 创建第一个项目管理文档
- ✅ 创建今天的 daily 笔记

### Day 2-3
- 使用模板创建项目计划
- 尝试任务管理（todo → in-progress → done）
- 记录学习笔记

### Day 4-5
- 探索开发命令（ECC）：
  - `/plan` - 功能规划
  - `/tdd` - 测试驱动开发
  - `/code-review` - 代码审查
- 体验 Superpowers 流程守卫：
  - 说"实现XXX功能"，观察 brainstorming 如何精化需求
  - 观察 verification-before-completion 如何强制展示测试输出

### Day 6-7
- 建立每日工作流习惯
- 总结本周的工作
- 规划下周任务

---

## 💡 实用技巧

### 技巧 1: 模板复用

```bash
# 快速创建项目
"用 project-plan 模板创建新项目"

# 每日笔记
"用 daily-note 模板创建今天的笔记"
```

---

### 技巧 2: 自然语言交互

```bash
# 不需要记住复杂命令，直接说明意图
"帮我整理 claude-assistant/notes/learning/ 的笔记"
"分析我本周完成了哪些任务"
"创建一个新项目用于学习 React"
```

---

## 🔗 更多资源

- **项目概览**: [README.md](./README.md)
- **命令速查**: [REFERENCE.md](./REFERENCE.md)
- **AI 上下文**: [CLAUDE.md](./CLAUDE.md)
- **模块化上下文**: [soul/](./soul/)
- **在线指南**: [Shorthand Guide](https://x.com/affaanmustafa/status/2012378465664745795)

---

## ❓ 常见问题

### Q: 如何在其他项目中使用插件功能？

**A**: 插件已全局安装，在任何项目都可用:
```bash
cd ~/my-project
claude
/plan "功能描述"  # 直接使用
```

---

### Q: projects/ 和 notes/ 要不要提交到 Git？

**A**: 建议提交，方便跨设备同步。如果有私密内容：
```bash
echo "claude-assistant/projects/private/" >> .gitignore
echo "claude-assistant/notes/private/" >> .gitignore
```

---

### Q: Superpowers 的 brainstorming 会不会太慢？

**A**: brainstorming 会先问几个问题确认需求，对于已明确的需求可以直接回答，通常 2-3 轮对话即可完成。如果需求非常清晰，可以直接用 `/plan` 跳过 brainstorming，走 ECC 快速路径。

---

### Q: 如何查看插件提供的所有命令？

**A**:
```bash
/plugin list everything-claude-code@everything-claude-code
/plugin list superpowers@superpowers-marketplace
```

或查看 [REFERENCE.md](./REFERENCE.md) 文件

---

## 🛠️ 故障排除

### 问题 1: 找不到 claude 命令

**解决方案**:
```bash
# 检查安装
which claude  # Linux/macOS
where.exe claude  # Windows

# 如果未安装，访问 https://claude.ai/download
```

### 问题 2: Claude 启动路径错误

**解决方案**:
```bash
# 确认当前路径
pwd

# 导航到您的工作区根目录（替换为你的实际路径）
cd ~/workspace  # 或 /mnt/c/Users/YourName/Documents/workspace
```

详细配置见 [README.md](./README.md)

### 问题 3: 插件命令不可用

**解决方案**:
```bash
# 检查插件是否安装
/plugin list

# 如果未安装，参考 README.md 的安装部分
```

---

## 🎯 现在就开始！

```bash
# 1. 进入工作区
cd ~/workspace  # 或你的工作区目录

# 2. 启动 Claude
claude

# 3. 初始化 AI 助手（首次）
"请读取 claude-assistant/CLAUDE.md，根据其中的配置初始化 claude-assistant 文件夹并理解其中的内容作为 assistant 为我服务"

# 4. 开始使用
"用 daily-note 模板创建今天的笔记"
"创建我的第一个项目"
```

**开始你的高效工作之旅！** 🚀

---

## 📚 下一步

完成快速开始后：

1. **查看命令速查**: [REFERENCE.md](./REFERENCE.md)
2. **了解完整功能**: [CLAUDE.md](./CLAUDE.md)
3. **深入学习**: [soul/](./soul/) - 模块化上下文
4. **个性化配置**: [README.md](./README.md)
5. **阅读在线指南**: [Longform Guide](https://x.com/affaanmustafa/status/2014040193557471352)
