---
name: slide-export
description: |
  使用 Marp CLI 将 .marp.md 文件转换为 HTML 和 PDF 演示文稿。
  包含：CSS 样式规范、生成命令、浏览器截断验证流程。
  每次生成后必须用 MCP Playwright 打开 HTML 验证各页内容无截断，确认通过后才能交付。
metadata:
  version: "1.0.0"
  category: presentation
  tags: ["marp", "ppt", "html", "pdf", "slide"]
compatibility:
  universal: true
---

# slide-export — Marp 演示文稿生成与验证

## When to Use

- 用户要求做 PPT / 演示文稿 / Slides
- 需要将 Markdown 内容转换为 HTML 或 PDF 输出
- 做完 PPT 需要验证内容是否被截断

## 工具依赖

```bash
# 检查 Marp CLI 是否已安装
marp --version

# 如果没安装：
npm install -g @marp-team/marp-cli
```

---

## 工作流程（强制，不可跳过任何步骤）

### Step 1：写 .marp.md 内容文件

文件必须以 YAML frontmatter 开头，然后每页用 `---` 分隔：

```markdown
---
marp: true
theme: default
paginate: true
style: |
  /* 见下方 CSS 模板 */
---

<!-- _class: cover -->
# 标题

副标题

---

# 第 2 页标题

内容...
```

**命名约定**：
- 源文件：`<name>.marp.md`
- HTML 输出：`<name>.html`
- PDF 输出：`<name>.pdf`

### Step 2：运行构建脚本生成 HTML 和 PDF

```bash
bash agent-trace/tools/skills/slide-export/script/marp-build.sh <input.marp.md> [output-dir]
```

**示例**：
```bash
bash agent-trace/tools/skills/slide-export/script/marp-build.sh docs/ppt/report.marp.md docs/ppt/
```

脚本输出：
- `<output-dir>/<name>.html`
- `<output-dir>/<name>.pdf`

### Step 3：用 MCP Playwright 验证每页无截断（必须）

MCP 浏览器**不支持 file:// URL**，必须先起 HTTP 服务：

```bash
# 在 HTML 所在目录起服务（端口可自定，建议 18080）
cd <output-dir>
npx --yes serve -p 18080 . &
# 服务就绪后：http://localhost:18080/<name>.html
```

验证流程：
```
# 1. 打开 HTML（通过 HTTP）
mcp__playwright__browser_navigate  url=http://localhost:18080/<name>.html

# 2. 设置窗口大小（Marp 标准 16:9）
mcp__playwright__browser_resize  width=1280  height=720

# 3. 截图检查第 1 页
mcp__playwright__browser_take_screenshot  filename=slide-01.png

# 4. 翻页（ArrowRight 键）+ 截图，逐页检查
mcp__playwright__browser_press_key  key=ArrowRight
mcp__playwright__browser_take_screenshot  filename=slide-02.png
# ... 重复直到最后一页

# 5. 发现截断 → 回到 Step 1 修复（减少文字/拆页/缩字体）
# 6. 所有页面通过 → 删除截图 → 关闭服务 → 交付
```

**验证完成后必须执行清理：**

```bash
# 删除所有验证截图（默认保存在 Claude Code 当前工作目录）
rm -f slide-*.png

# 关闭 HTTP 服务
kill $(ss -tlnp | grep 18080 | grep -oP '(?<=pid=)\d+') 2>/dev/null
```

**截断判断标准**：
- 表格最后一行不完整或消失
- 段落末尾被切断（看不到结尾）
- 页面底部出现滚动条（Marp 不应该有滚动条）
- 内容明显超出幻灯片边界

### Step 4：交付

确认无截断后，告知用户：
- HTML 文件路径（可在浏览器直接打开演示）
- PDF 文件路径（可打印/分享）
- 幻灯片总页数

---

## CSS 样式模板（推荐基础样式）

```css
---
marp: true
theme: default
paginate: true
style: |
  :root {
    --color-dark:  #1F4E79;
    --color-mid:   #2E75B6;
    --color-light: #BDD7EE;
    --color-green: #70AD47;
    --color-white: #FFFFFF;
    --color-gray:  #F5F5F5;
    --color-text:  #1A1A2E;
  }

  section {
    background: var(--color-white);
    color: var(--color-text);
    font-family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    font-size: 22px;
    padding: 50px 60px;
    box-sizing: border-box;
  }

  /* 封面页 */
  section.cover {
    background: linear-gradient(135deg, #1F4E79 0%, #2E75B6 60%, #70AD47 100%);
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: flex-start;
    padding: 60px 80px;
  }
  section.cover h1 {
    font-size: 44px;
    font-weight: 700;
    color: white;
    border: none;
    margin-bottom: 16px;
    line-height: 1.2;
  }
  section.cover .subtitle {
    font-size: 22px;
    color: rgba(255,255,255,0.85);
    margin-bottom: 40px;
  }
  section.cover .date {
    font-size: 17px;
    color: rgba(255,255,255,0.65);
    border-top: 1px solid rgba(255,255,255,0.3);
    padding-top: 16px;
    width: 100%;
  }

  /* 通用标题 */
  h1 {
    font-size: 30px;
    font-weight: 700;
    color: var(--color-white);
    background: var(--color-dark);
    margin: -50px -60px 30px -60px;
    padding: 20px 60px;
    letter-spacing: 0.02em;
  }
  h2 {
    font-size: 20px;
    font-weight: 700;
    color: var(--color-dark);
    border-left: 5px solid var(--color-green);
    padding-left: 12px;
    margin: 20px 0 10px 0;
  }

  /* 表格 */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 17px;
    margin: 8px 0;
  }
  thead tr {
    background: var(--color-dark);
    color: white;
  }
  thead th {
    padding: 10px 14px;
    text-align: left;
    font-weight: 600;
  }
  tbody tr:nth-child(even) { background: var(--color-gray); }
  tbody tr:nth-child(odd)  { background: white; }
  tbody td {
    padding: 9px 14px;
    border-bottom: 1px solid #E0E0E0;
  }

  /* 列表 */
  ul, ol { margin: 6px 0; padding-left: 22px; }
  li { margin: 5px 0; line-height: 1.5; }

  /* 代码 */
  code {
    background: #EEF3F8;
    color: var(--color-dark);
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 0.9em;
  }
  pre { font-size: 16px; margin: 8px 0; }
---
```

---

## 防截断最佳实践

| 场景 | 解决方法 |
|------|---------|
| 表格行太多 | 拆成两页；减少列；缩小 `font-size` |
| 文字段落太长 | 用列表代替段落；压缩措辞 |
| 代码块太长 | 只保留关键行，用 `...` 省略 |
| 多列内容 | 使用 CSS Grid/Flex 布局双列 |
| 字体太大 | `section { font-size: 18px; }` |

**黄金法则**：每页内容≤ 1 个主题，子项≤ 6 条。

---

## Paired Script

- **构建脚本**: `agent-trace/tools/skills/slide-export/script/marp-build.sh`
  - 用法: `bash marp-build.sh <input.marp.md> [output-dir]`
  - 输出: `.html` + `.pdf`

---

## Examples

### 最小可用示例

```markdown
---
marp: true
theme: default
paginate: true
---

# 第一页

- 要点 A
- 要点 B

---

# 第二页

| 列1 | 列2 |
|-----|-----|
| A   | 1   |
| B   | 2   |
```

### 生成命令

```bash
# 生成 HTML（主要格式，用于验证）
marp report.marp.md --html --output report.html

# 生成 PDF
marp report.marp.md --pdf --output report.pdf

# 或使用封装脚本（推荐）
bash agent-trace/tools/skills/slide-export/script/marp-build.sh report.marp.md ./
```
