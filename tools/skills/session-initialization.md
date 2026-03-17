---
name: session-initialization
description: Use when running /agent-trace or starting a new session. Performs env-signal scan, memory health diagnosis, context loading, and status report generation for the agent-trace workspace.
metadata:
  author: agent-trace-project
  version: "1.0.0"
  category: workflow
  tags: ["session", "initialization", "memory", "assistant"]
compatibility:
  universal: true
---

# skill: session-initialization

> 版本：1.0.0 | 来源：架构重构（提取自 CLAUDE.md + MEMORY.md + templates/agent-trace.md）

## 触发条件

- 用户运行 `/agent-trace` 命令
- 每次会话开始时（SessionStart hook 注入后）
- 检测到记忆状态需要诊断时

## 执行步骤

### Step -2：运行 session-init.sh（最优先）

```bash
bash agent-trace/tools/scripts/session-init.sh
```

- 脚本串联执行：memory 归档 → skills 同步 → env-signal 扫描 → task 检查
- 输出结构化报告到 `/tmp/agent-trace-report.md`
- 脚本内部异常不中断流程（每个子步骤独立容错）

### Step -1：读取并展示初始化报告

读取 `/tmp/agent-trace-report.md`，将内容作为状态报告的前置部分展示给用户。
直接展示报告内容（Markdown 渲染），不做二次加工。

### Step 0：[env-signal] 静默扫描（最优先，早于任何文件读取）

```
1. 获取最近 3 个日期的 memory/YYYY-MM-DD.md 文件名
2. grep 提取所有 [env-signal] 注释行
3. 读取 system/soul/PLAYBOOK.instance.md，提取已有条目编号（格式 ### [WSL-001] 等）
4. 过滤：只处理编号不在已有列表中的新条目
5. 有新条目 → append 到 PLAYBOOK.instance.md 的 "## ⚠️ 已知环境问题与修复方案" 末尾
             格式：
             ### [<编号>] <问题标题>
             **首次发现**：YYYY-MM-DD
             **症状 / 解法**：<从 env-signal 注释中提取>
             同时顶部 "已知问题条目数" +1，更新 "上次更新" 日期
6. 无新条目 → 完全静默，不输出任何内容
7. 若 PLAYBOOK.instance.md 总行数 > 200 → 设 compact_needed = true
```

### Step 1：记忆健康诊断（并行读取 → 执行 5 项检查）

并行读取以下文件：
- `memory/YYYY-MM-DD.md`（今天）
- `memory/YYYY-MM-DD.md`（昨天）
- `tasks/todo.md`
- `tasks/recurring.md`

诊断项：
```
CHECK_1 [存在性]  今日 memory 文件是否存在
CHECK_2 [完整性]  若存在，"## 完成" 和 "## 修改文件" 是否有实质内容
CHECK_3 [时效性]  本次会话中是否有任务完成但 memory 未更新（AI 自查）
CHECK_4 [信号量]  统计所有 memory/*.md 中 [boss-signal] 总数
CHECK_5 [env]     Step 0 新写入条目数（0 则后续静默）
```

### Step 2：决定执行深度

**完整初始化**（满足任一）：
- CHECK_1 = 今日文件不存在
- CHECK_2 = "## 完成" 和 "## 修改文件" 均为空

  并行读取：
  ```
  system/soul/BOSS.instance.md（不存在则复制 BOSS.md 创建）
  system/soul/SOUL.md
  system/soul/IDENTITY.md
  system/soul/PLAYBOOK.md
  system/soul/PLAYBOOK.instance.md（不存在则复制 PLAYBOOK.md 创建）
  system/soul/MEMORY.md
  memory/YYYY-MM-DD.md（今天，不存在则创建空白模板）
  memory/YYYY-MM-DD.md（昨天）
  tasks/todo.md
  tasks/recurring.md
  ```

**轻量刷新**（今日记忆存在且有内容）：
  - 跳过 soul/ 重读
  - 只读：memory/今天 + memory/昨天 + tasks/todo.md + tasks/recurring.md

### Step 3：输出统一状态报告

```
🤖 [助手上下文已加载] / 🔄 [助手状态刷新]（二选一）

📅 今日：YYYY-MM-DD 星期X
🧠 记忆状态：
  • 今日记录：[已有内容 / 空白] — [近 1-2 条完成项摘要，无则省略]
  • ⚠️ 疑似漏记：[完成但未记录的任务名；无则"无"]
  • BOSS 信号：累计 N 条未整理
    [若 N≥5] → ⚠️ 建议本次整理，回复"整理 BOSS"即触发
  • 长期记忆：[本次新写入 N 条 env-signal / 无新条目（静默）]
    [若 compact_needed = true] → ⚠️ PLAYBOOK 长期记忆超 200 行，回复"compact playbook"触发整理

📋 待办（未完成）：[todo.md 所有未完成条目，无则"无"]
⚠️ 今日触发：
  • 周期任务：[触发则列出任务名 + 输出路径，否则"无"]
  • 日程提醒：[今日是提醒日则列出事件，否则"无"]

📅 所有日程事件（从 recurring.md 完整读取，全部列出，不过滤）：
  | 日期 | 事件 | 提前提醒日 | 状态 |
  |------|------|-----------|------|
  | [完整填充，包含已过期条目，标注"已过"] |

📊 周期任务状态（从 recurring.md 读取）：
  • Agent 调研周报：上次 [日期]，下次 [日期]
  • 月度总结报告：上次 [日期]，下次 [日期]
  • Follow-up 合作对象（下次触发 [日期]）：
    | 机构 | 联系人/项目 |
    |------|-----------|
    | [完整表格，逐行列出] |
  • BOSS 画像整理：上次 [日期]，下次按条件触发
```

## 触发判断规则（读完 tasks/ 后自动执行）

| 条件 | 动作 |
|------|------|
| 今天是周一 | 提醒生成 Agent 调研周报 → `notes/reports/weekly/YYYY-WNN-MM-DD.md` |
| 今天是每月 1 日 | 提醒生成月度总结报告 → `notes/reports/monthly/YYYY-MM.md` |
| 今天是每月 1 日或 16 日 | 提醒 Follow-up 合作对象 |
| 今天在 todo.md 的提醒日 | 主动告知对应事件 |
| BOSS 信号 ≥5 条 | 状态报告中显示 ⚠️ 整理建议 |

## 输出规则（强制）

- 所有日程事件**全部列出**，不受时间窗口限制
- 待办列出 todo.md **所有未完成**条目
- Follow-up 合作对象清单**完整打印**，不省略

## 注意

- Step 0 必须在任何文件读取之前执行（env-signal 处理优先于初始化诊断）
- 首次检测到 BOSS.instance.md 不存在时，自动复制 BOSS.md 创建，并在状态报告末尾注明
- compact_needed = true 时在状态报告中显示提示，不自动执行 compact（需用户确认）
- 此 skill 整合了原 CLAUDE.md 第一层规则 + MEMORY.md Memory Continuity 节 + templates/agent-trace.md Step 0-3
