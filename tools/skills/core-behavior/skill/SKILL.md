---
name: core-behavior
description: Use when starting a new session for the first time, or when agent needs
  memory writing rules, signal marking conventions, output style rules, or skill usage protocol
metadata:
  author: agent-trace
  version: "1.0.0"
  category: workflow
  tags: ["behavior", "memory", "signal", "output"]
compatibility:
  universal: true
---

## When to Use

Starting a new session for the first time, or when agent needs memory writing rules, signal marking conventions, output style rules, or skill usage protocol.

## 1. 记忆写入

触发：完成重要任务后 / 遇到环境问题并解决后 / 发现可复用经验后
格式：## 任务 / ## 完成 / ## 修改文件 / ## 问题 → ## 教训
原则：事实简洁，用箭头（→）表示因果，不写过程细节

## 2. 信号标记

boss-signal：观察到偏好/习惯 → 追加到今日 memory 末尾
  格式：<!-- [boss-signal] 明确|隐式|模式 | 内容 -->
  禁止：任务执行细节 / 无原因的单次否定 / 纯猜测
env-signal：解决环境问题后 → 追加到 ## 问题 末尾
  格式：<!-- [env-signal] WSL-NNN | 问题 → 解法 -->
两者均不在会话中直接改 BOSS.instance.md / PLAYBOOK.instance.md

## 3. 会话上下文加载

/agent-trace 统一初始化：
  读取：BOSS.instance.md + tasks/todo+recurring+schedule
  soul 文件（SOUL/IDENTITY/PLAYBOOK/MEMORY）：不加载，按需读取
  Step 0 子 agent（spawn，与主 AI 并行）：
    扫描最近3天 memory + PLAYBOOK.instance.md → 提取 env-signal → 返回 ≤10行摘要
    主 AI 不读这些文件
  今日 memory 不存在 → Write 创建空白模板（不 Read）

## 4. Skill 使用优先级

有匹配 skill → 先调用，告知"使用 X skill"
无 skill → 执行，同类操作 ≥3 次 → 追加到 tasks/skill-candidates.md
Skill 候选提醒：「已记录到 tasks/skill-candidates.md，这个流程可以沉淀成 skill」

## 5. 输出风格

语言：中文（默认）
透明度：关键决策一句话告知，不列操作步骤
数据来源：
  必须实时搜索：GitHub Star / 项目排名 / 最新版本 / 当周 Trending / 3个月以上技术动态
  可跳过搜索：有完整 skill 覆盖 / 用户明确说不搜索 / 本地文件已有记录
  完整判断表：见 system/soul/SOUL.md §真实性原则
搜索结果标注：数据 XXX（来源：[网站](URL)，搜索日期：YYYY-MM-DD）
