# 快速上手（5分钟）

> 完整场景教程见 [TUTORIAL.md](./TUTORIAL.md) | 命令速查见 [REFERENCE.md](./REFERENCE.md)

---

## Step 1：启动

```bash
cd ~/workspace  # 或你的工作区根目录
claude
```

## Step 2：初始化 AgentTrace

```
/claude-assistant
```

你会看到今日状态报告（记忆、任务、追踪进展）。每次新开会话都运行一次。

---

## 3 个最常见场景（立即能用）

### 场景 1：写技术调研报告

```
帮我调研 [技术名称]，输出一份结构化分析报告
```

-> 报告自动保存至 `notes/reports/analysis/`
-> [完整流程见 TUTORIAL.md -> 场景A](./TUTORIAL.md#场景a写一篇技术调研报告)

---

### 场景 2：开发一个新功能

```
我想给 [项目] 实现 [功能描述]
```

-> 助手会先问几个问题确认需求，再自动完成开发、测试、验收
-> [完整流程见 TUTORIAL.md -> 场景B](./TUTORIAL.md#场景b开发一个新功能)

---

### 场景 3：记录今天的工作

```
创建今天的笔记
```

或

```
帮我整理今天的工作：[粘贴要点]
```

-> 笔记保存至 `notes/daily/`
-> [完整流程见 TUTORIAL.md -> 场景D](./TUTORIAL.md#场景d整理今天的工作记录)

---

## 更多场景

| 我想… | 看这里 |
|------|--------|
| 修复一个 Bug | [TUTORIAL.md -> 场景C](./TUTORIAL.md#场景c快速修复一个-bug) |
| 同时做多个任务 | [TUTORIAL.md -> 场景E](./TUTORIAL.md#场景e同时处理多个独立任务) |
| 建立并追踪项目 | [TUTORIAL.md -> 场景F](./TUTORIAL.md#场景f建立并追踪一个项目) |
| 查所有命令 | [REFERENCE.md](./REFERENCE.md) |

---

## 常见问题

**Q: 每次打开 Claude 都要运行 `/claude-assistant` 吗？**
A: 是的，每次新会话运行一次，AgentTrace 才能加载记忆、追踪状态和日程提醒。

**Q: 助手说的文件路径在哪里找？**
A: 都在 `claude-assistant/` 目录下，相对于你的工作区根目录。

**Q: 插件命令不可用怎么办？**
A: 检查是否在正确目录启动：`pwd` 确认是工作区根目录，而非子目录。

---

*首次安装？见 [README.md](./README.md) 安装步骤*
