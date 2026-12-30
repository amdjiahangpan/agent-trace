---
name: weekly-report
description: Use when generating, redoing or backfilling the weekly AI / Agent research report (Agent 调研周报) — 生成周报, 补周报, 更新周报, 周一提醒. Wraps the Horizon news radar - fetches the last full week, scores every item 0-10, writes up only the top dozen.
---

# Weekly Report

读者注意力有限：候选有几百条，周报只写得分最高的约 12 条。抓取、打分标准、门槛和配额用 [Horizon](https://github.com/Thysrael/Horizon)；它没有的（HuggingFace 榜单、OpenRouter 价格、跨期对比、整周回溯）由 `script/radar.py` 补齐。

打分由你来做，不需要模型 key。脚本首次运行会把锁定版本的 Horizon 装到 `~/.local/share/agent-trace/horizon`（可用 `HORIZON_PATH` 改位置）。

## 周期

周报永远覆盖**上一个完整 ISO 周**（周一至周日），哪天补做都一样，不写进行中的这一周。周号取覆盖周，文件名末尾是生成日：`notes/reports/weekly/2026-W52-12-28.md`。脚本会算好，不要手改。

## 步骤

以下命令在 `agent-trace/` 下运行，`<key>` 形如 `2026-W52`。

1. **抓取**
   ```bash
   python3 tools/skills/weekly-report/script/radar.py fetch week
   ```
   输出候选数和失败来源。提示已存在，说明本期抓过了：继续下一步；只有用户要求重抓才加 `--force`（会清掉已有打分）。

2. **打分**：通读 `notes/reports/data/<key>/candidates.md` 的全部候选，按文件开头的 Horizon 标准和关注重点打分，写到同目录 `scores.txt`。
   ```
   42 | 9 | AMD 开源的 kernel 优化 agent
   269 | 5 | 同一事件的后续 | 187
   3,8,15 | 2
   ```
   - 四列依次是序号、分数、理由、重复于哪一条；后两列可省，低分可以合并成一行。
   - 同一事件只留信息最全的一条，其余填第四列。
   - 每条都要打，漏打、重复或格式错误时脚本会报出来。

3. **筛选**
   ```bash
   python3 tools/skills/weekly-report/script/radar.py select <key>
   ```
   生成报告草稿（榜单、价格、跨期变化已填好）和 `selected.md`（入选条目的原文摘录）。对结果不满意，就改 `scores.txt` 后加 `--force` 重跑；草稿会被覆盖，所以先定名单再写正文。

4. **写正文**：填掉草稿里所有 `<!-- 待填 -->`。
   - **必读**每条先打开原文再写，不能只凭标题或摘录。写清发生了什么、为什么重要、和我们的关系；没有关系就不写最后一项。
   - **值得一看**每条一句话，写结论和关键数字。
   - 厂商自测的数字注明「厂商自测」。原文没有的不写，打不开原文就写明。
   - **趋势**要有本报告里的依据；只有一个来源的标「单源观察」。

5. **检查**
   ```bash
   python3 tools/skills/weekly-report/script/radar.py check <key>
   ```

6. **汇报**：给出本期要点、报告路径、失败来源。

7. **上传 Confluence**（用户要求时）：`publish-report.py` 是本地私有脚本，不存在就跳过。
   ```bash
   python3 tools/scripts/publish-report.py notes/reports/weekly/<文件名>.md --dry-run
   python3 tools/scripts/publish-report.py notes/reports/weekly/<文件名>.md
   ```
   它按 H1 建页或更新同名页，并补索引行。完成后把页面 ID 记到 `tasks/recurring.md` 执行记录和当日 memory。

## 调整

| 想改什么 | 改哪里 | 之后 |
|---|---|---|
| 更关注或不关注某类内容 | `script/focus.private.md`（没有就从 `focus.md` 复制） | 重新打分 |
| 条数、门槛、各类配额 | `script/horizon.json` 的 `digest`、`threshold` | `select --force` |
| 新闻来源 | `script/horizon.json` 的 `rss` | `fetch --force` |
| 升级 Horizon | `radar.py` 的 `HORIZON_COMMIT` | 跑一遍 `fetch` 确认 |

`horizon.json` 里的 `ai` 只是 Horizon 要求的占位，不会被调用。
