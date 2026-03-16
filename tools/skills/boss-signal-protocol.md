---
name: boss-signal-protocol
description: Use when observing user preferences, habits, or corrections during a session (record as boss-signal in daily memory), or when user says "整理 BOSS" or ≥5 unprocessed signals are detected (consolidate to BOSS.instance.md).
metadata:
  author: claude-assistant-project
  version: "1.0.0"
  category: workflow
  tags: ["boss", "user-profile", "signal", "memory"]
compatibility:
  universal: true
---

# skill: boss-signal-protocol

> 版本：1.0.0 | 来源：架构重构（提取自 MEMORY.md + PLAYBOOK.md + templates/claude-assistant.md）

## 触发条件

**会话中（即时触发）**：
- 观察到 Boss 明确说出偏好、习惯、背景信息
- Boss 否定 AI 做法并解释原因
- 同一行为跨 2+ 会话重复出现

**定期整理（批量触发）**：
- 用户说"整理 BOSS"
- `/claude-assistant` 检测到 ≥5 条未整理 boss-signal
- 距上次整理超过 7 天

## 执行步骤

### 会话中：标记信号

在当天 `memory/YYYY-MM-DD.md` 末尾追加一行：

```
[boss-signal] <类型> | <观察内容>
```

**类型判断**：

| 类型 | 判断标准 | 示例 |
|------|---------|------|
| `明确` | Boss 亲口说偏好、习惯、背景 | "我以后都用 TypeScript" |
| `隐式` | Boss 否定 AI 做法并解释原因 | "太啰嗦了，直接给结论" |
| `模式` | 同一行为跨 2+ 会话重复出现 | 连续多次在夜间工作 |

**不标记**：任务执行细节 / 无原因的单次否定 / 纯猜测

### 定期整理：更新 BOSS.instance.md

**触发条件满足时执行**（满足任一即触发）：
- 用户说"整理 BOSS"
- ≥5 条 `[boss-signal]` 条目
- 距上次整理 >7 天

**执行流程**：

```
1. 扫描所有 memory/*.md，收集所有 [boss-signal] 条目
   命令参考：grep -r "[boss-signal]" memory/*.md
2. 提取跨会话重复出现的模式（单次观察不升格置信度）
3. 更新 system/soul/BOSS.instance.md 对应维度
   - 有对应维度 → 追加或修订
   - 无对应维度 → 在合适章节新增
   - 更新文件顶部"上次整理"日期
4. 在当日 memory 补写整理记录：
   整理了 BOSS.instance.md，涉及 N 条信号，变更：[新增/更新/删除了哪些维度]
5. 更新 tasks/recurring.md 系统维护执行记录
6. 向用户输出变更摘要（新增/更新/删除了哪些维度）
```

## 信号计数

```bash
# 统计当前未整理的 boss-signal 数量
grep -r "\[boss-signal\]" memory/*.md | wc -l
```

## 注意

- **会话中不碰 BOSS.instance.md**，只在 daily memory 里标记，定期整理时才更新
- BOSS.instance.md 只存**结论**，不保留原始信号行
- 单次观察不足以改变画像，需跨会话重复出现才升格
- 整理后 AI 主动输出变更摘要，无需用户追问
- 此 skill 整合了原 MEMORY.md Boss 画像信号节（lines 62-113）+ PLAYBOOK.md 工具沉淀指南 + templates/claude-assistant.md 整理 BOSS 流程
