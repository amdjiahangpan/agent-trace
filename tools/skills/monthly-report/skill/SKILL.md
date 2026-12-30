---
name: monthly-report
description: Use when generating, redoing or backfilling the monthly AI / Agent research report (Agent 调研月报) — 生成月报, 补月报, 月初提醒. Wraps the Horizon news radar - reuses the month's weekly scores, scores what is new, writes up only the top items plus vendor landscape.
---

# Monthly Report

和周报用同一套脚本与规则。**先读 `agent-trace/tools/skills/weekly-report/skill/SKILL.md`**，这里只写不同的地方。

- **周期**：上一个完整自然月，文件为 `notes/reports/monthly/YYYY-MM.md`，`<key>` 形如 `2026-12`。
- **抓取**：`python3 tools/skills/weekly-report/script/radar.py fetch month`。当月周报里 5 分以上的条目会带着分数直接进候选，只需给新增的打分。
- **数量**：约 24 条，其中必读 8 条；各类配额是周报的两倍。
- **缺口**：多数订阅源只保留最近一段时间的文章，整月覆盖主要靠每周的周报留档。当月缺了哪几周，在「来源与口径」里写明。

## 多出的两节

- **🏢 厂商格局**：只写本报告里有证据的厂商，每行对应报告中的条目或榜单，不凑齐名单。
- **📅 下月关注**：3 条以内，写要盯什么、依据是什么，不写确定性预测。

## 上传 Confluence（用户要求时）

```bash
python3 tools/scripts/publish-report.py notes/reports/monthly/YYYY-MM.md --dry-run
python3 tools/scripts/publish-report.py notes/reports/monthly/YYYY-MM.md
```
