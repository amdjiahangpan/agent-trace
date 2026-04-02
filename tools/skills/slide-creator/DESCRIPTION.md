Slide Creator 现已切换为官方 `anthropics/skills` 中 `pptx` skill 的本地替代入口，但保留原名称 `slide-creator`。

这个 skill 用于任何与 `.pptx` 相关的任务：创建、读取、总结、修改、合并、拆分、重排、模板化处理。默认工作方式如下：

- 先把原始输入整理成可审阅的 Markdown 要点
- 先确认要点无误，再继续生成 PPTX
- 要点确认后，总是询问是否提供 PPTX 模板参考
- 无模板：使用 `PptxGenJS` 从零创建
- 有模板：按模板主题与排版做内容映射
- 读取现有 PPTX：使用 `python3 -m markitdown`
- 交付前：必须做内容 QA 和视觉 QA

设计上遵循官方 pptx skill 的核心原则：
- 不做无聊的纯 bullet slides
- 每页必须有视觉元素
- 颜色、字体、版式要成体系
- 先做结构，再做样式，再做 QA

配套参考：
- `references/pptxgenjs.md` — PptxGenJS 用法与常见坑摘要
- `references/editing.md` — 模板式编辑 PPTX 的流程摘要

本地脚手架：
- `scripts/create_outline_md.js` — 从 outline.json 生成 Markdown 要点稿
- `scripts/create_pptx.js` — 从 plan.json 生成 PPTX
- `scripts/read_pptx.sh` — 提取 PPTX 文本
- `scripts/qa_pptx.sh` — 生成 QA 工件（文本、PDF、JPEG）
- `scripts/sample-outline.json` — 要点稿示例输入
- `scripts/sample-outline.md` — 要点稿示例输出
- `scripts/sample-plan.json` — PPTX 生成示例输入
