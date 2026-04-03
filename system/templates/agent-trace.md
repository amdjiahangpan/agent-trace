## Step 0: 调用 session-initialization skill

skill 位于：`agent-trace/tools/skills/session-initialization/skill/SKILL.md`

执行 session-initialization skill 的完整流程：
- bash 初始化（script/session-init.sh）
- 记忆健康诊断
- 轻量状态加载（BOSS.instance.md + todo + schedule）
- env-signal 扫描（spawn 子 agent）
- 状态报告 + skill 菜单输出

---

# /agent-trace — 助手上下文加载 + 记忆健康诊断

## Step 1: 记忆健康诊断（不加载文件内容，仅扫描）

用 Bash/grep 执行以下检查，**不 Read 内存文件**：

`
CHECK_1 [存在性] ls memory/YYYY-MM-DD.md（今天）是否存在
CHECK_2 [完整性] 若存在，grep "## 完成" memory/今天 后是否有实质内容行（非空白）
CHECK_4 [信号量] grep -r "\[boss-signal\]" memory/*.md | wc -l → 统计信号总数
`

## Step 2: 加载上下文（只 Read 必要文件，其余 bash 提取）

**必须 Read（AI 需要理解内容）：**
- agent-trace/system/soul/BOSS.instance.md（若不存在则复制 BOSS.md 创建）
- agent-trace/tasks/todo.md

**用 bash 提取关键信息（不 Read 全文）：**
```bash
TODAY=$(date +%Y-%m-%d); DOW=$(date +%u); DOM=$(date +%d)
# 今日日程提醒
grep "$TODAY" agent-trace/tasks/schedule.md 2>/dev/null || true
# 周期任务上次执行记录
grep -E "上次|last_run" agent-trace/tasks/recurring.md 2>/dev/null | head -20
```

> recurring.md / schedule.md 是人类可读数据，不 Read 全文加载进上下文
> 若今日 memory 不存在 → Write 创建空白模板（不 Read）
> soul 文件（SOUL/IDENTITY/PLAYBOOK/MEMORY）：按需加载，不主动加载
> PLAYBOOK.instance.md：Step 0 子 agent 已处理，主 AI 不读取

## Step 3: 输出统一状态报告

无论哪种模式，末尾统一输出以下报告：

`
🤖 [助手上下文已加载] / 🔄 [助手状态刷新]（二选一）

📅 今日：YYYY-MM-DD 星期X
🧠 记忆状态：
  • 今日记录：[已有内容 / 空白]（memory 由人工维护，不加载内容）
  • ⚠️ 疑似漏记：[本次会话有任务完成但未写入 memory，提醒用户手动补写；否则"无"]
  • BOSS 信号：累计 N 条未整理
    [若 N≥5] → ⚠️ 建议本次整理，回复"整理 BOSS"即触发
  • 长期记忆（env）：[Step 0 子 agent 返回的 env 摘要，若失败则显示 ⚠️ env扫描不可用]

📋 待办（未完成）：[todo.md 所有未完成条目，无则"无"]
⚠️ 今日触发：
  • 周期任务：[触发则列出任务名 + 输出路径，否则"无"]
  • 日程提醒：[今日是提醒日则列出事件，否则"无"]

📅 近期日程（前14天起 · 完整日程见 tasks/schedule.md）：
  | 日期 | 事件 | 地点 | 提醒日 | 状态 | 备注 |
  |------|------|------|--------|------|------|
  | [显示 today-14天 至未来所有日程；保留原始日期格式（单日/带时间/区间）；提醒日=今日则标 ⚠️ 今日；备注列完整输出] |

📊 周期任务状态（从 recurring.md 执行记录读取）：
  • Agent 调研周报：上次 [日期]，下次 [日期]
  • 月度总结报告：上次 [日期]，下次 [日期]
  • Follow-up 合作对象（下次触发 [日期]）：
    | 机构 | 联系人/项目 |
    |------|-----------|
    | [完整表格，逐行列出] |
  • 每周日程提醒：上次 [日期]，下次 [日期]
  • BOSS 画像整理：上次 [日期]，下次按条件触发
`

## 输出规则（强制）

- 日程事件：显示**今日前 14 天起至未来**的事件；更早历史见 	asks/schedule.md
- 待办列出 todo.md 中**所有未完成**条目（含定期提醒）
- Follow-up 合作对象清单**完整打印**，不省略
- 今日提醒判断：schedule.md 中提醒日 = 今日的事件在状态列标注 ⚠️ 今日
- BOSS 信号计数：grep -r "\[boss-signal\]" memory/*.md | wc -l

## 触发判断规则（读完 tasks/ 后自动执行）

- 今天是**周一** → 提醒生成 Agent 调研周报，输出至 
otes/reports/weekly/YYYY-WNN-MM-DD.md
- 今天是**每月 1 日** → 提醒生成月度总结报告，输出至 
otes/reports/monthly/YYYY-MM.md
- 今天是**每月 1 日或 16 日** → 提醒 Follow-up 合作对象
- 今天是 schedule.md 某条目的**提醒日** → 主动告知对应事件
- BOSS 信号 ≥5 条 → 在状态报告中输出 ⚠️ 整理建议

## "整理 BOSS" 触发流程

用户回复"整理 BOSS"后立即执行：
1. 扫描所有 memory/*.md，收集 [boss-signal] 条目
2. 提取跨会话重复模式（单次观察不升格置信度）
3. 更新 system/soul/BOSS.instance.md 对应节 + 更新"上次整理"日期
4. 当日 memory 补写：整理了 BOSS.instance.md，涉及 N 条信号，变更摘要
5. 更新 	asks/recurring.md 系统维护执行记录
6. 向用户输出变更摘要（新增/更新/删除了哪些维度）

## "compact playbook" 触发流程

用户回复"compact playbook"后立即执行：
1. 读取 system/soul/PLAYBOOK.instance.md 的 "## ⚠️ 已知环境问题与修复方案" 章节
2. 合并编号相同或描述高度重叠的重复条目（保留最新解法和最早发现日期）
3. 删除已明确过期的条目（如工具已升级、网络环境已变更）；不确定是否过期的标注"待确认"
4. 更新文件顶部 "上次 compact" 日期 + "已知问题条目数"
5. 当日 memory 补写：compact playbook，合并 N 条，删除 N 条
6. 向用户输出变更摘要（合并/删除了哪些条目，保留了哪些）
