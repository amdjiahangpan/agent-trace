#!/usr/bin/env bash
# marp-build.sh — 将 .marp.md 转换为 HTML + PDF，并打印验证提示
#
# 用法:
#   bash marp-build.sh <input.marp.md> [output-dir]
#
# 参数:
#   input.marp.md  — 源文件（必须）
#   output-dir     — 输出目录（可选，默认与源文件同目录）
#
# 输出:
#   <output-dir>/<basename>.html
#   <output-dir>/<basename>.pdf
#
# 示例:
#   bash marp-build.sh docs/ppt/report.marp.md docs/ppt/
#   bash marp-build.sh report.marp.md

set -euo pipefail

# ─── 参数解析 ───────────────────────────────────────────────────────────────
INPUT="${1:-}"
OUTPUT_DIR="${2:-}"

if [[ -z "$INPUT" ]]; then
  echo "错误：未指定输入文件" >&2
  echo "用法: bash marp-build.sh <input.marp.md> [output-dir]" >&2
  exit 1
fi

if [[ ! -f "$INPUT" ]]; then
  echo "错误：文件不存在: $INPUT" >&2
  exit 1
fi

# 确定输出目录（默认与源文件同目录）
INPUT_DIR="$(cd "$(dirname "$INPUT")" && pwd)"
INPUT_FILE="$(basename "$INPUT")"
BASENAME="${INPUT_FILE%.marp.md}"
BASENAME="${BASENAME%.md}"

if [[ -z "$OUTPUT_DIR" ]]; then
  OUTPUT_DIR="$INPUT_DIR"
else
  OUTPUT_DIR="$(cd "$OUTPUT_DIR" 2>/dev/null || { mkdir -p "$OUTPUT_DIR" && cd "$OUTPUT_DIR"; }; pwd)"
fi

HTML_OUT="$OUTPUT_DIR/${BASENAME}.html"
PDF_OUT="$OUTPUT_DIR/${BASENAME}.pdf"
INPUT_ABS="$(cd "$INPUT_DIR" && pwd)/$INPUT_FILE"

# ─── 检查 Marp CLI ───────────────────────────────────────────────────────────
if ! command -v marp &>/dev/null; then
  echo "错误：未找到 marp 命令" >&2
  echo "请先安装：npm install -g @marp-team/marp-cli" >&2
  exit 1
fi

MARP_VERSION="$(marp --version 2>/dev/null | head -1)"

# ─── 生成 HTML ──────────────────────────────────────────────────────────────
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📄 Marp Build"
echo "   工具版本: $MARP_VERSION"
echo "   输入: $INPUT_ABS"
echo "   输出目录: $OUTPUT_DIR"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo "▶ 生成 HTML..."
marp "$INPUT_ABS" \
  --html \
  --allow-local-files \
  --output "$HTML_OUT" \
  2>&1

if [[ -f "$HTML_OUT" ]]; then
  HTML_SIZE="$(du -sh "$HTML_OUT" | cut -f1)"
  echo "  ✓ HTML 生成成功: $HTML_OUT ($HTML_SIZE)"
else
  echo "  ✗ HTML 生成失败" >&2
  exit 1
fi

# ─── 生成 PDF ──────────────────────────────────────────────────────────────
echo ""
echo "▶ 生成 PDF..."
PDF_OK=0
if marp "$INPUT_ABS" \
  --pdf \
  --allow-local-files \
  --output "$PDF_OUT" \
  2>&1; then
  if [[ -f "$PDF_OUT" ]]; then
    PDF_SIZE="$(du -sh "$PDF_OUT" | cut -f1)"
    echo "  ✓ PDF 生成成功: $PDF_OUT ($PDF_SIZE)"
    PDF_OK=1
  fi
fi
if [[ $PDF_OK -eq 0 ]]; then
  echo "  ⚠ PDF 生成失败（可能是文件被占用或权限问题）" >&2
  echo "    提示：关闭正在打开该 PDF 的程序后重试" >&2
fi

# ─── 验证提示 ──────────────────────────────────────────────────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 构建完成"
echo ""
echo "⚠️  下一步：必须在浏览器中验证内容无截断"
echo ""
echo "   HTML: file://$HTML_OUT"
echo "   PDF:  $PDF_OUT"
echo ""
echo "   检查要点："
echo "   1. 每页标题完整显示"
echo "   2. 表格最后一行可见"
echo "   3. 列表内容未被切断"
echo "   4. 页面底部无滚动条"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
