"""board.py — 看板表格的共用写法，dashboard.py 和各 skill 的 dashboard_panel.py 都用它。

一列写成 (表头, 宽度, 类名)，宽度用 CSS 写法。类名：
  main  主信息，加粗          desc  说明，一行放不下就省略，点开看全文
  opt   次要信息，窄屏时带着表头名换到下一行        其余类名（when / state / act）只管对齐
"""
import html

esc = html.escape
Col = tuple[str, str, str]


def table(cols: list[Col], rows: list[str], attrs: str = "") -> str:
    head = "".join(f'<th class="{cls}" style="width:{width}">{label}</th>' for label, width, cls in cols)
    return f'<table class="list" {attrs}><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def row(cols: list[Col], cells: list[str], cls: str = "", attrs: str = "") -> str:
    """cells 是已经转义好的 HTML，和 cols 一一对应；空字符串显示为 —。"""
    tds = "".join(f'<td class="{c}" data-label="{label}">{cell}</td>'
                  for (label, _, c), cell in zip(cols, cells, strict=True))
    return f'<tr class="{cls}" {attrs}>{tds}</tr>'


def detail(key: str, text: str, more: list[str] = ()) -> str:
    """说明列：平时一行，点开显示全文和 more。key 在整页唯一，展开状态靠它跨刷新保留。"""
    more = [m for m in more if m]
    if not text and more:
        text, *more = more
    if not text:
        return ""
    lines = "".join(f"<div>{esc(m)}</div>" for m in more)
    return (f'<details data-key="{esc(key)}"><summary>{esc(text)}</summary>'
            + (f'<div class="more">{lines}</div>' if lines else "") + "</details>")


def fold(key: str, label: str, cols: list[Col], rows: list[str]) -> str:
    return (f'<details class="fold" data-key="{key}"><summary>{label} · {len(rows)}</summary>{table(cols, rows)}</details>'
            if rows else "")
