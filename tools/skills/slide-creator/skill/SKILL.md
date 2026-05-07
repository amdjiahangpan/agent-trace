---
name: slide-creator
description: "Use this skill any time a .pptx file is involved in any way — as input, output, or both. This includes: creating slide decks, pitch decks, or presentations; reading, parsing, or extracting text from any .pptx file; editing, modifying, or updating existing presentations; combining or splitting slide files; working with templates, layouts, speaker notes, or comments. Trigger whenever the user mentions deck, slides, presentation, or a .pptx filename."
license: Proprietary reference summarized from anthropics/skills official pptx skill
---

# Slide Creator

这是对官方 `anthropics/skills` 中 `pptx` skill 的本地化替换版，**保留 skill 名称 `slide-creator`**，但工作模式改为官方 PPTX 流程。

## Quick Reference

| 任务 | 做法 |
|------|------|
| 读取/分析现有 PPTX | `python3 -m markitdown presentation.pptx` |
| 从零创建 PPTX | 先读 `references/pptxgenjs.md`，再用 `PptxGenJS` 生成 |
| 修改现有 PPTX | 先抽取内容与结构，再定向修改 |
| 视觉验收 | 导出 PDF / 图片后逐页检查 |

## 什么时候用

只要 `.pptx` 参与输入、输出或中间过程，就用这个 skill：

- 新建演示文稿
- 读取或总结现有 PPTX
- 修改现有 PPTX
- 合并、拆分、重排 slides
- 处理模板、布局、speaker notes、comments

## Workflow

### 1. 先判断任务类型

- **Read / Analyze**：提取文本、结构、备注、页面顺序
- **Edit Existing**：基于现有 deck 修改内容或样式
- **Create From Scratch**：没有模板时直接生成 `.pptx`
- **Template-based Create**：有参考模板时，按模板主题与排版生成

### 2. 先整理成 Markdown 要点稿

任何“帮我做 PPT / 改 PPT / 按这个主题出 deck”的请求，默认先把输入整理成 `md` 要点稿，而不是立刻生成 PPTX。

推荐用本地脚本：

```bash
node scripts/create_outline_md.js outline.json outline.md
```

要点稿至少包含：
- 标题
- Audience
- Goal
- Theme
- 每页标题
- 每页 key points
- 建议布局
- 可选备注 / callout

### 3. 先 check 要点，再继续

Markdown 要点稿出来后，必须先让用户确认：
- 信息是否完整
- 页序是否合理
- 哪些点该删、该补、该合并
- 哪些页需要更强视觉化

**要点没确认前，不进入 PPTX 生成。**

### 4. 总是询问是否提供 PPTX 模板参考

要点确认后，固定问用户是否提供 `pptx` 模板参考。

- **有模板**：进入模板映射流程
- **无模板**：进入现有 `PptxGenJS` 从零生成流程

### 5. 读取现有内容或模板内容

优先用：

```bash
python3 -m markitdown presentation.pptx
```

用于：
- 提取 slide 文本
- 快速检查顺序和缺失内容
- 做摘要、改写、重组前的输入
- 分析模板页的文字占位和结构

如果是修改已有 deck，先做这几件事：
1. 提取文本
2. 记录 slide 结构
3. 确认哪些页保留、删除、改写、新增
4. 再进入编辑或重建

### 6. 无模板时从零创建 PPTX

无模板时，默认走 **PptxGenJS**。

先读：
- `references/pptxgenjs.md`
- `references/editing.md`

创建原则：
- 不做无聊的白底黑字 bullet slides
- 每页都必须有视觉元素：图、图标、卡片、对比、流程、数据、形状至少一种
- 先定色板、字体组合、统一母题，再开始写代码
- 标题、正文、图表、边距、间距全部成体系

此时推荐链路是：
1. 先确认 `outline.md`
2. 再整理成 `plan.json`
3. 用 `create_pptx.js` 生成 `.pptx`

### 7. 设计要求

#### 配色

- 主题相关，不默认蓝色
- 一个主色占主导，1-2 个辅助色，一个强调色
- 可以采用“首尾深色 / 中间浅色”的 sandwich 结构，或全程深色

#### 排版

- 标题：36-44pt
- 小节标题：20-24pt
- 正文：14-16pt
- 图注：10-12pt
- 最小边距：0.5"
- 内容块间距：0.3"-0.5"

#### 每页必须视觉化

优先选择：
- 双栏布局
- 图标 + 文本行
- 2x2 / 2x3 卡片网格
- before/after 对比
- 时间线 / 流程箭头
- 大数字指标页

### 7. 有模板时按模板主题和排版生成

如果用户提供模板，默认按 `references/editing.md` 的模板式编辑流程处理：

1. 用 `markitdown` 先读模板文本
2. 看清模板每页的布局和占位
3. 把**已经确认过的 Markdown 要点稿**映射到模板页
4. 优先复用模板现有版式，而不是重新发明整套布局
5. 完成映射后再做内容替换与视觉检查

模板分支的目标不是机械复刻文本，而是继承：
- 主题气质
- 配色体系
- 页面层级
- 常用版式

### 8. QA 是强制步骤

#### 内容 QA

```bash
python3 -m markitdown output.pptx
```

检查：
- 内容是否缺失
- 是否有错别字
- 页顺序是否正确
- 是否还留有占位符文案

可额外检查残留占位符：

```bash
python3 -m markitdown output.pptx | grep -iE "xxxx|lorem|ipsum|this.*(page|slide).*layout"
```

#### 视觉 QA

导出成 PDF/图片后逐页检查：
- 重叠
- 溢出
- 对齐不齐
- 页边过近
- 文本框过窄导致过度换行
- 对比度不足
- 占位符未删

如果你做了改动，默认至少完成一轮：
1. 生成
2. 检查
3. 修复
4. 再检查

### 9. 依赖

```bash
pip install "markitdown[pptx]"
npm install -g pptxgenjs
```

常见附加依赖：
- `Pillow`：辅助图片处理
- `LibreOffice / soffice`：转 PDF
- `pdftoppm`：PDF 转图片做视觉验收

## 默认执行策略

### A. 用户说“总结这个 pptx”

1. 用 `markitdown` 提取文本
2. 按 slide 顺序总结
3. 必要时标注每页核心信息

### B. 用户说“修改这个 pptx”

1. 提取内容
2. 先整理成 Markdown 要点稿
3. 确认修改目标与页序
4. 询问是否需要参考模板
5. 再进入局部修改或重建
6. 完成后做内容 QA + 视觉 QA

### C. 用户说“帮我做一个 ppt”

1. 问清主题、受众、页数、目标动作
2. 先整理成 Markdown 要点稿
3. 先让用户确认要点
4. 总是询问是否提供 PPTX 模板参考
5. 无模板：把确认后的要点整理成 `plan.json`，再用 PptxGenJS 生成 `.pptx`
6. 有模板：按模板主题与排版做 slide mapping，再生成/修改目标 deck
7. 导出检查并修复

## 不要这样做

- 不要做纯文字页
- 不要每页都同一个模板
- 不要默认蓝色企业风
- 不要把正文居中
- 不要让视觉层级不明显
- 不要跳过 QA
- 不要在未检查导出效果前就交付

## 本地参考

- `references/pptxgenjs.md` — 官方 `pptxgenjs` 指南摘要
- `references/editing.md` — 官方模板编辑流程摘要

## 本地脚手架

- `scripts/create_outline_md.js <outline.json> <output.md>` — 从结构化输入生成 Markdown 要点稿
- `scripts/create_pptx.js <plan.json> <output.pptx>` — 用 PptxGenJS 从计划文件生成 PPTX
- `scripts/read_pptx.sh <presentation.pptx>` — 用 markitdown 提取内容
- `scripts/qa_pptx.sh <presentation.pptx> [output-dir]` — 导出文本、PDF、JPEG 做 QA
- `scripts/sample-outline.json` — Markdown 要点稿示例输入
- `scripts/sample-outline.md` — Markdown 要点稿示例输出
- `scripts/sample-plan.json` — 最小可运行示例
