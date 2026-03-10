## Step 0: [env-signal] 静默处理（每次必执行，最优先）

扫描 memory/ 最近 3 天文件中的 `[env-signal]` 标记，静默写入 PLAYBOOK.instance.md：

```
1. 获取最近 3 个日期的 memory/YYYY-MM-DD.md 文件名
2. grep 提取所有 [env-signal] 注释行
3. 单独读取 PLAYBOOK.instance.md（此时 soul/ 文件尚未通过标准流程加载，需独立读取），提取已有条目编号（格式：### [WSL-001] 等）
4. 过滤：只处理编号不在已有列表中的新条目
5. 有新条目 → append 到 PLAYBOOK.instance.md 的 "## ⚠️ 已知环境问题与修复方案" 末尾
             格式：
             ### [<编号>] <问题标题>
             **首次发现**：YYYY-MM-DD
             **症状 / 解法**：<从 env-signal 注释中提取>
             **信号来源**：`<!-- [env-signal] ... -->`
             同时将顶部 "已知问题条目数" +1，更新 "上次更新" 日期
6. 无新条目 → 静默跳过，不输出任何内容
7. 检查 PLAYBOOK.instance.md 总行数，若 > 200 → 设置 compact_needed = true
```

---

# /claude-assistant — 助手上下文加载 + 记忆健康诊断

## Step 1: 记忆健康诊断（4 项检查）

并行读取以下文件，完成后执行诊断：

```
CHECK_1 [存在性] memory/YYYY-MM-DD.md（今天）是否存在
CHECK_2 [完整性] 若存在，"## 完成"和"## 修改文件"板块是否有实质内容（非空行）
CHECK_3 [时效性] 本次会话上下文中是否有任务被完成，但 memory 未更新（AI 自查）
CHECK_4 [信号量] 统计 memory/*.md 中 [boss-signal] 条目总数
CHECK_5 [env-signal] Step 0 执行结果：新写入条目数（0 则后续静默）
```

## Step 2: 决定执行深度

**完整初始化**（满足任一条件）：
- CHECK_1 = 今日文件不存在
- CHECK_2 = "## 完成" 和 "## 修改文件" 均为空白

  执行完整初始化时，并行读取：
  - `claude-assistant/system/soul/BOSS.instance.md`（若不存在则复制 BOSS.md 创建）
  - `claude-assistant/system/soul/SOUL.md`
  - `claude-assistant/system/soul/IDENTITY.md`
  - `claude-assistant/system/soul/PLAYBOOK.md`
  - `claude-assistant/system/soul/PLAYBOOK.instance.md`（若不存在则复制 PLAYBOOK.md 创建）
  - `claude-assistant/system/soul/MEMORY.md`
  - `claude-assistant/memory/YYYY-MM-DD.md`（今天，不存在则创建空白模板）
  - `claude-assistant/memory/YYYY-MM-DD.md`（昨天）
  - `claude-assistant/tasks/todo.md`
  - `claude-assistant/tasks/recurring.md`

  > 首次检测到 BOSS.instance.md 不存在时，自动复制 BOSS.md → BOSS.instance.md，
  > 并在状态报告末尾注明："已为你创建个人 BOSS 画像文件，后续我会自动维护它"
  >
  > 对应 CLAUDE.md「每次会话 → 第一层」+「第一层补充」（9 项合并为一次并行读取）

**轻量刷新**（今日记忆存在且有内容）：
  - 跳过 soul/ 重读
  - 只读：memory/今天 + memory/昨天 + tasks/todo.md + tasks/recurring.md

## Step 3: 输出统一状态报告

无论哪种模式，末尾统一输出以下报告：

```
🤖 [助手上下文已加载] / 🔄 [助手状态刷新]（二选一）

📅 今日：YYYY-MM-DD 星期X
🧠 记忆状态：
  • 今日记录：[已有内容 / 空白] — [简短摘要近 1-2 条完成项，无则省略]
  • ⚠️ 疑似漏记：[若检测到任务完成但 memory 未更新，列出任务名；否则"无"]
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

📊 周期任务状态（从 recurring.md 执行记录读取）：
  • Agent 调研周报：上次 [日期]，下次 [日期]
  • 月度总结报告：上次 [日期]，下次 [日期]
  • Follow-up 合作对象（下次触发 [日期]）：
    | 机构 | 联系人/项目 |
    |------|-----------|
    | [完整表格，逐行列出] |
  • 每周日程提醒：上次 [日期]，下次 [日期]
  • BOSS 画像整理：上次 [日期]，下次按条件触发
```

## 输出规则（强制）

- 所有日程事件**全部列出**，不受任何时间窗口限制
- 待办列出 todo.md 中**所有未完成**条目（含定期提醒和日程提醒）
- Follow-up 合作对象清单**完整打印**，不省略
- 今日提醒判断：到达提醒日的事件在状态列标注 ⚠️
- BOSS 信号计数：`grep -r "\[boss-signal\]" memory/*.md | wc -l`

## 触发判断规则（读完 tasks/ 后自动执行）

- 今天是**周一** → 提醒生成 Agent 调研周报，输出至 `notes/reports/weekly/YYYY-WNN-MM-DD.md`
- 今天是**每月 1 日** → 提醒生成月度总结报告，输出至 `notes/reports/monthly/YYYY-MM.md`
- 今天是**每月 1 日或 16 日** → 提醒 Follow-up 合作对象
- 今天在 todo.md 的提醒日 → 主动告知对应事件
- BOSS 信号 ≥5 条 → 在状态报告中输出 ⚠️ 整理建议

## "整理 BOSS" 触发流程

用户回复"整理 BOSS"后立即执行：
1. 扫描所有 `memory/*.md`，收集 `[boss-signal]` 条目
2. 提取跨会话重复模式（单次观察不升格置信度）
3. 更新 `system/soul/BOSS.instance.md` 对应节 + 更新"上次整理"日期
4. 当日 memory 补写：整理了 BOSS.instance.md，涉及 N 条信号，变更摘要
5. 更新 `tasks/recurring.md` 系统维护执行记录
6. 向用户输出变更摘要（新增/更新/删除了哪些维度）

## "compact playbook" 触发流程

用户回复"compact playbook"后立即执行：
1. 读取 `system/soul/PLAYBOOK.instance.md` 的 "## ⚠️ 已知环境问题与修复方案" 章节
2. 合并编号相同或描述高度重叠的重复条目（保留最新解法和最早发现日期）
3. 删除已明确过期的条目（如工具已升级、网络环境已变更）；不确定是否过期的标注"待确认"
4. 更新文件顶部 "上次 compact" 日期 + "已知问题条目数"
5. 当日 memory 补写：compact playbook，合并 N 条，删除 N 条
6. 向用户输出变更摘要（合并/删除了哪些条目，保留了哪些）
