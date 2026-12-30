#!/usr/bin/env python3
"""todo.py — 完成 / 撤销完成一条待办：在 todo.md 和 done.md 之间移动，看板按钮和 task.sh 共用。

用法: todo.py <done|undo> [--queue]，从 stdin 读那一行的原文（按原文匹配，不用序号，免得页面过期时改错行）
退出码: 0 成功；1 找不到那一行或对应的节，此时文件不变，原因在 stdout

done.md 里的格式: - [x] <原文> · ✅ 完成 YYYY-MM-DD · <高|中|低>优先级，撤销时按优先级放回原来的节。
--queue: 没有 agent 在场时用。有 skill 声明了 hook: todo-change 就把这次改动记进 todo-changes.md，
         等 agent 处理；一件事点了完成又撤销，两条互相抵消。
"""
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TODO = Path(os.environ.get("TODO", ROOT / "tasks/todo.md")).resolve()
DONE = TODO.with_name("done.md").resolve()
CHANGES = TODO.with_name("todo-changes.md")

PRIORITY_RE = re.compile(r"^##\s+(高|中|低)优先级")
DONE_RE = re.compile(r"^- \[x\] (?P<body>.*?) · ✅ 完成 (?P<date>\d{4}-\d{2}-\d{2})(?: · (?P<prio>高|中|低)优先级)?$")
HOOK_RE = re.compile(r"^ +hook: *todo-change\s*$", re.M)


def read(path: Path) -> list[str]:
    # 不用 read_text：它会把 CRLF 换成 LF，写回时整个文件都变了
    return path.read_bytes().decode("utf-8").splitlines(keepends=True) if path.exists() else []


def write(path: Path, lines: list[str]) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_bytes("".join(lines).encode("utf-8"))
    tmp.replace(path)


def newline(lines: list[str]) -> str:
    return "\r\n" if lines and lines[0].endswith("\r\n") else "\n"


def take(lines: list[str], line: str) -> tuple[int, list[str]]:
    """取出一条待办和它下面缩进的内容，返回 (原位置, 去掉换行的各行)。"""
    start = next((i for i, s in enumerate(lines) if s.rstrip("\r\n") == line), None)
    if start is None:
        raise LookupError("这一条已经变了，刷新页面再试")
    end = start + 1
    while end < len(lines) and lines[end][0] in " \t" and lines[end].strip():
        end += 1
    block = [s.rstrip("\r\n") for s in lines[start:end]]
    del lines[start:end]
    return start, block


def insert(lines: list[str], at: int, block: list[str]) -> None:
    nl = newline(lines)
    if at and not lines[at - 1].endswith("\n"):
        lines[at - 1] += nl
    lines[at:at] = [s + nl for s in block]


def complete(line: str) -> str:
    todo, done = read(TODO), read(DONE)
    if not line.startswith("- [ ] "):
        raise LookupError("这一行不是未完成的待办")
    at, block = take(todo, line)
    prio = ""
    for s in todo[:at]:
        if s.startswith("## "):
            m = PRIORITY_RE.match(s)
            prio = f" · {m.group(1)}优先级" if m else ""
    body, today = line[6:], date.today().isoformat()
    block[0] = f"- [x] {body} · ✅ 完成 {today}{prio}"

    month = f"## {today[:7]}"
    head = next((i for i, s in enumerate(done) if s.strip() == month), None)
    if head is None:
        # 新的月份放在旧月份前面；一个月份都没有时放在分隔线前面
        head = next((i for i, s in enumerate(done) if re.match(r"## \d{4}-\d{2}", s)),
                    next((i for i, s in enumerate(done) if s.strip() == "---"), len(done)))
        insert(done, head, ([] if done else ["# 已完成", ""]) + [month, "", *block, ""])
    else:
        at = head + 1
        while at < len(done) and not done[at].strip():
            at += 1
        has_items = at < len(done) and done[at].startswith("- ")
        insert(done, at if has_items else head + 1, block if has_items else ["", *block])
    # 先写进新位置再从旧位置删：中途断掉只会重复，不会丢
    write(DONE, done)
    write(TODO, todo)
    return body


def restore(line: str) -> str:
    todo, done = read(TODO), read(DONE)
    if not (m := DONE_RE.match(line)):
        raise LookupError("这一行没有完成日期，撤销不了")
    _, block = take(done, line)
    prio = m["prio"] or "中"
    head = next((i for i, s in enumerate(todo) if (p := PRIORITY_RE.match(s)) and p.group(1) == prio), None)
    if head is None:
        raise LookupError(f"todo.md 里没有「{prio}优先级」这一节")
    block[0] = f"- [ ] {m['body']}"
    at, in_item = None, False
    for i in range(head + 1, len(todo)):
        if todo[i].startswith("## ") or todo[i].strip() == "---":
            break
        in_item = todo[i].startswith("- ") or (in_item and todo[i][0] in " \t" and bool(todo[i].strip()))
        if in_item:
            at = i + 1
    insert(todo, at or head + 1, block if at else ["", *block])
    write(TODO, todo)
    write(DONE, done)
    return m["body"]


def queue(action: str, body: str) -> None:
    skills = (ROOT / "tools/skills").glob("*/skill/SKILL.md")
    if not any(HOOK_RE.search(p.read_text(encoding="utf-8")) for p in skills):
        return
    opposite = {"完成": "撤销完成", "撤销完成": "完成"}[action]
    lines = read(CHANGES)
    undone = [s for s in lines if not s.rstrip("\r\n").endswith(f" · {opposite} · {body}")]
    if len(undone) == len(lines):
        insert(lines, len(lines), [f"- {datetime.now():%Y-%m-%d %H:%M} · {action} · {body}"])
        write(CHANGES, lines)
    elif undone:
        write(CHANGES, undone)
    else:
        CHANGES.unlink()


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] not in ("done", "undo") or args[1:] not in ([], ["--queue"]):
        print(__doc__)
        return 2
    line = sys.stdin.buffer.read().decode("utf-8").rstrip("\r\n")
    try:
        body = complete(line) if args[0] == "done" else restore(line)
    except LookupError as e:
        print(e)
        return 1
    if args[1:]:
        queue("完成" if args[0] == "done" else "撤销完成", body)
    print(f"✅ 已完成，移到 done.md：{body}" if args[0] == "done" else f"↩️ 已撤销，放回 todo.md：{body}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
