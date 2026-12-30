#!/usr/bin/env python3
"""dashboard.py — 汇总未完成待办 / 近期日程和本地 skill 的栏目，生成 dashboard/index.html，适合常驻在侧栏。

用法:
  dashboard.py                  重新生成页面
  dashboard.py --ensure-server  生成页面，并确保看板服务在跑（127.0.0.1:$AGENT_TRACE_DASHBOARD_PORT，默认 8765）
  dashboard.py --serve          前台运行看板服务（由 --ensure-server 拉起）

数据源: tasks/todo.md、tasks/done.md、tasks/schedule.md；skill 可以另外提供栏目，见 load_panels。
按钮: 「完成」「撤销」通过 POST /todo 交给 lib/todo.py 移动那一行，除此之外页面不改任何文件。
何时调用: /agent-trace 初始化时（session-init.sh），以及每次改完 todo.md / schedule.md 后（task-management skill）。
自动同步: 页面每分钟重新加载；服务收到请求时若 todo.md / done.md / schedule.md 有变动、跨天或距上次生成超过 15 分钟，先重新生成再返回，
          所以手改文件也会同步，与是否执行过上面的调用无关。
"""
import argparse
import importlib.util
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import date, datetime, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from lib.board import detail, esc, fold, row, table
from lib.todo import DONE, DONE_RE, PRIORITY_RE, TODO

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "dashboard"
TODO_CLI = ROOT / "tools/scripts/lib/todo.py"
SCHEDULE = ROOT / "tasks/schedule.md"
PORT = int(os.environ.get("AGENT_TRACE_DASHBOARD_PORT", "8765"))
PANEL_TTL = 15 * 60  # 服务让各栏目重新读数据的间隔（秒）
DONE_DAYS = 7  # 完成多少天内的待办还列在看板上，可以撤销
SOON_DAYS = 30  # 更晚的日程默认折叠，到了提醒日的除外
FIELD_RE = re.compile(r"^(📅 收录|🗓️ 计划|⏰ 截止)\s+(\d{4}-\d{2}-\d{2})")
ROW_DATE_RE = re.compile(r"^(\d{4}-\d{2}-)(\d{2})(?:~(\d{2})\b)?")  # 2026-04-15、2026-04-07~11、2026-04-15 14:00
# 「标题（补充）：说明」「标题：说明」「标题（补充）」拆成主副标题
TITLE_RE = re.compile(r"^(.+?)(?:（([^（）]*)）)?：(.+)$|^(.+?)（(.+)）$")

TODO_COLS = [("优先级", "56px", "prio"), ("事项", "27%", "main"), ("说明", "auto", "desc"), ("来源", "100px", "opt"),
             ("收录", "60px", "opt"), ("到期", "92px", "state"), ("操作", "64px", "act")]
DONE_COLS = [("完成日", "64px", "when"), ("事项", "auto", ""), ("操作", "64px", "act")]
SCHED_COLS = [("日期", "104px", "when"), ("星期", "48px", "opt"), ("事项", "27%", "main"), ("说明", "auto", "desc"),
              ("地点", "90px", "opt"), ("提醒日", "92px", "opt"), ("倒计时", "96px", "state")]


def parse_todo() -> list[dict]:
    items, prio = [], None
    for line in TODO.read_text(encoding="utf-8").splitlines():
        if m := PRIORITY_RE.match(line):
            prio = m.group(1)
        elif line.startswith("## "):
            prio = None
        elif prio and line.startswith("- [ ] "):
            parts = line[6:].split(" · ")
            item = {"line": line, "prio": prio, "text": parts[0], "source": "", "收录": "", "计划": "", "截止": ""}
            for p in parts[1:]:
                if m := FIELD_RE.match(p):
                    item[m.group(1).split()[1]] = m.group(2)
                else:
                    item["source"] = p
            items.append(item)
    return items


def parse_done(today: str) -> list[dict]:
    if not DONE.exists():
        return []
    since = (date.fromisoformat(today) - timedelta(days=DONE_DAYS - 1)).isoformat()
    items = [{"line": line, "text": m["body"].split(" · ")[0], "date": m["date"]}
             for line in DONE.read_text(encoding="utf-8").splitlines()
             if (m := DONE_RE.match(line)) and m["date"] >= since]
    return sorted(items, key=lambda t: t["date"], reverse=True)


def parse_schedule(today: str) -> list[dict]:
    rows = []
    for line in SCHEDULE.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not ROW_DATE_RE.match(cells[0]) or "已过" in cells[4]:
            continue
        rows.append(dict(zip(("date", "event", "place", "remind", "status", "note"), cells)))
    return sorted(rows, key=lambda r: r["date"])


def load_panels(today: str, max_age: int) -> list[dict]:
    """收集 tools/skills/<name>/script/dashboard_panel.py 提供的栏目，每个文件要有 panel(today, max_age)。

    today 为 YYYY-MM-DD；栏目自己的缓存不超过 max_age 秒时可以直接用，0 表示重新读。
    返回 {"title": 标题, "html": 正文}，可选 "chip": (数值, 说明)、"warn": 警告、"bottom": True 排到待办后面。
    某一栏出错不影响其他栏。
    正文用 lib/board.py 的表格来写，一个信息维度一列。
    """
    panels = []
    for path in sorted((ROOT / "tools/skills").glob("*/script/dashboard_panel.py")):
        name = path.parts[-3]
        try:
            spec = importlib.util.spec_from_file_location(f"dashboard_panel_{name}", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            panels.append(mod.panel(today, max_age))
        except (Exception, SystemExit) as e:
            panels.append({"title": name, "html": "", "warn": f"栏目加载失败：{e}"})
    return panels


def short(day: str, today: str) -> str:
    return day[5:] if day[:4] == today[:4] else day


def split_title(text: str) -> tuple[str, str]:
    """拆成 (事项, 说明)。"""
    if not (m := TITLE_RE.match(text)):
        return text, ""
    return m[1] or m[4], "；".join(p for p in (m[2], m[3], m[5]) if p)


def todo_due(item: dict) -> str:
    return min((item[k] for k in ("计划", "截止") if item[k]), default="")


def todo_row(item: dict, today: str) -> str:
    due = todo_due(item)
    cls, label = "", short(due, today)
    if due:
        days = (date.fromisoformat(due) - date.fromisoformat(today)).days
        if days < 0:
            cls, label = "late", f"逾期 {-days} 天"
        elif days < 2:
            cls, label = ("today", "今天") if days == 0 else ("", "明天")
    pill = {"高": "hi", "中": "mid", "低": "lo"}[item["prio"]]
    title, note = split_title(item["text"])
    dates = [f"{icon} {k} {item[k]}" for k, icon in (("计划", "🗓️"), ("截止", "⏰")) if item[k]]
    return row(TODO_COLS, [
        f'<span class="pill {pill}">{item["prio"]}</span>', esc(title),
        detail("todo:" + item["line"], note, dates if note else []), esc(item["source"]), short(item["收录"], today),
        f'<span class="{cls}">{label}</span>' if label else "", button("done", "完成", item)])


def schedule_row(s: dict, today: str) -> tuple[bool, str]:
    """返回 (是否折叠, 表格行)。到了提醒日就高亮；过了日期还没改状态的标红，一直留着。"""
    month, first, last = ROW_DATE_RE.match(s["date"]).groups()
    start, end = month + first, month + (last or first)
    days = (date.fromisoformat(start) - date.fromisoformat(today)).days
    if end < today:
        cls, left = "late", f"已过 {(date.fromisoformat(today) - date.fromisoformat(end)).days} 天"
    elif days <= 0:
        cls, left = "today", "进行中" if last else "今天"
    else:
        cls, left = "today" if s["remind"][:10] <= today else "", "明天" if days == 1 else f"{days} 天后"
    place, note, remind = ("" if s[k] == "—" else s[k] for k in ("place", "note", "remind"))
    title, sub = split_title(s["event"])
    return not cls and days > SOON_DAYS, row(SCHED_COLS, [
        esc(short(s["date"], today)), "周" + "一二三四五六日"[date.fromisoformat(start).weekday()], esc(title),
        detail("sched:" + s["date"] + s["event"], sub, note.split("；")), esc(place), esc(short(remind, today)),
        f'<span class="{cls}">{"🔔 " if cls else ""}{left}</span>'], cls)


def button(action: str, label: str, item: dict) -> str:
    return (f'<button type="button" data-action="{action}" data-line="{esc(item["line"])}" '
            f'aria-label="{label}：{esc(item["text"])}">{label}</button>')


def render(today: str, todos: list[dict], done: list[dict], sched: list[dict], panels: list[dict]) -> str:
    due = [t for t in todos if todo_due(t) and todo_due(t) <= today]
    upcoming = [s for s in sched if s["date"][:10] >= today]

    top, bottom = ("".join(
        f'<section><h2>{esc(p["title"])}</h2>'
        + (f'<p class="warn">⚠️ {esc(p["warn"])}</p>' if p.get("warn") else "")
        + f'{p["html"]}</section>\n' for p in panels if bool(p.get("bottom")) == low) for low in (False, True))

    # 今天到期和逾期的排最前，其余按优先级、再按日期
    todos = sorted(todos, key=lambda t: (t not in due, "高中低".index(t["prio"]), todo_due(t) or "9999"))
    todo_html = (table(TODO_COLS, [todo_row(t, today) for t in todos]) if todos
                 else '<p class="muted">没有未完成待办</p>') + fold(
        "done", f"最近 {DONE_DAYS} 天完成", DONE_COLS,
        [row(DONE_COLS, [t["date"][5:], f'<s class="muted">{esc(t["text"])}</s>', button("undo", "撤销", t)]) for t in done])

    sched_rows = [schedule_row(s, today) for s in sched]
    near = [r for later, r in sched_rows if not later]
    sched_html = (table(SCHED_COLS, near) if near else f'<p class="muted">{SOON_DAYS} 天内没有日程</p>') + fold(
        "later", f"{SOON_DAYS} 天以后", SCHED_COLS, [r for later, r in sched_rows if later])

    nxt = upcoming[0] if upcoming else None
    chips = [
        *(f'<div class="chip"><b>{esc(str(p["chip"][0]))}</b>{esc(p["chip"][1])}</div>' for p in panels if p.get("chip")),
        f'<div class="chip"><b>{len(todos)}</b>未完成待办</div>',
        f'<div class="chip {"alert" if due else ""}"><b>{len(due)}</b>今天到期/逾期</div>',
        f'<div class="chip"><b>{esc(nxt["date"][5:10]) if nxt else "—"}</b>{esc(nxt["event"]) if nxt else "下个日程"}</div>',
    ]
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>AgentTrace · {today}</title>
<style>
:root {{ --bg:#fafafa; --card:#fff; --fg:#1f2328; --muted:#6b7280; --line:#e5e7eb; --accent:#2563eb; --late:#dc2626; --soon:#d97706; --ok:#16a34a; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0f1115; --card:#171a21; --fg:#e6e6e6; --muted:#9aa0a6; --line:#2a2f3a; --accent:#60a5fa; --late:#f87171; --soon:#fbbf24; --ok:#4ade80; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; padding:16px; background:var(--bg); color:var(--fg); font:14px/1.5 system-ui,-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; }}
header {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px; }}
h1 {{ font-size:18px; margin:0; }} h2 {{ font-size:15px; margin:0 0 8px; }}
.chips {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:8px; margin-bottom:12px; }}
.chip {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:12px; color:var(--muted); }}
.chip {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }} .chip b {{ display:block; font-size:20px; color:var(--fg); }} .chip.alert b {{ color:var(--late); }}
section {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:12px; }}
.list {{ width:100%; border-collapse:collapse; table-layout:fixed; }}
th,td {{ text-align:left; padding:7px 6px; border-bottom:1px solid var(--line); vertical-align:top; overflow-wrap:anywhere; }}
th {{ padding:4px 6px; font-size:12px; font-weight:500; color:var(--muted); white-space:nowrap; }} tr:last-child td {{ border-bottom:none; }}
tr.today td {{ background:color-mix(in srgb,var(--soon) 12%,transparent); }} tr.late td {{ background:color-mix(in srgb,var(--late) 10%,transparent); }}
td.main {{ font-weight:500; }} td.desc,td.opt {{ font-size:13px; color:var(--muted); }}
td.opt {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }} td:empty::after {{ content:"—"; color:var(--muted); }}
.when,.state {{ white-space:nowrap; font-variant-numeric:tabular-nums; }} .state,.act {{ text-align:right; }} td.state {{ font-size:13px; color:var(--muted); }}
span.today {{ color:var(--soon); font-weight:600; }} span.late {{ color:var(--late); font-weight:600; }}
summary {{ cursor:pointer; list-style:none; }} summary::-webkit-details-marker {{ display:none; }} summary:hover {{ color:var(--accent); }}
.desc summary {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }} .desc details[open] > summary {{ white-space:normal; }}
.more {{ margin-top:4px; padding-left:8px; border-left:2px solid var(--line); font-size:12px; color:var(--muted); }}
.fold {{ border-top:1px solid var(--line); padding-top:8px; }} .fold > summary {{ font-size:12px; color:var(--muted); }}
.fold > summary::before {{ content:"▸ "; }} .fold[open] > summary::before {{ content:"▾ "; }}
@media (max-width:640px) {{
  thead {{ display:none; }} .list tr {{ display:flex; flex-wrap:wrap; align-items:baseline; border-bottom:1px solid var(--line); padding:4px 0; }}
  td {{ border:none; padding:2px 6px; }} td.main {{ flex:1 1 40%; }} td.desc {{ order:1; flex:1 0 100%; min-width:0; }} td.opt {{ order:2; font-size:12px; }}
  td.opt::before {{ content:attr(data-label) " "; opacity:.7; }} td.opt:empty,td.desc:empty {{ display:none; }}
}}
button {{ font:inherit; font-size:12px; padding:2px 10px; border:1px solid var(--line); border-radius:6px; background:transparent; color:var(--accent); cursor:pointer; }}
button:hover {{ border-color:var(--accent); }} button:disabled {{ opacity:.5; cursor:wait; }}
#msg {{ position:sticky; top:0; background:var(--card); border:1px solid var(--late); border-radius:8px; padding:8px 10px; }}
.pill {{ display:inline-block; border-radius:999px; padding:0 8px; font-size:12px; color:#fff; }}
.pill.hi {{ background:var(--late); }} .pill.mid {{ background:var(--soon); }} .pill.lo {{ background:var(--muted); }}
.muted {{ color:var(--muted); }} .small {{ font-size:12px; margin:6px 0 0; }}
.warn {{ color:var(--late); font-size:12px; margin:0 0 6px; }}
</style></head><body>
<header><h1>AgentTrace · {today}</h1><span class="muted small">更新于 {datetime.now():%H:%M} · 每分钟自动刷新</span></header>
<div class="chips">{"".join(chips)}</div>
<p id="msg" class="warn" role="alert" hidden></p>
{top}<section><h2>📅 日程</h2>{sched_html}</section>
<section><h2>📋 待办</h2>{todo_html}</section>
{bottom}<script>{{
// 页面每分钟刷新，记住哪些行是展开的
const open = new Set(JSON.parse(sessionStorage.getItem("open") || "[]"));
for (const d of document.querySelectorAll("details[data-key]")) {{
  d.open = open.has(d.dataset.key);
  d.addEventListener("toggle", () => {{
    open[d.open ? "add" : "delete"](d.dataset.key);
    sessionStorage.setItem("open", JSON.stringify([...open]));
  }});
}}
const msg = document.getElementById("msg");
document.addEventListener("click", async (ev) => {{
  const b = ev.target.closest("button[data-action]");
  if (!b) return;
  b.disabled = true;
  let err;
  try {{
    const r = await fetch("/todo", {{ method: "POST", headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ action: b.dataset.action, line: b.dataset.line }}) }});
    if (r.ok) return location.reload();
    err = r.status === 501 ? "看板服务还是旧版本，重启后才能用按钮" : await r.text();
  }} catch {{ err = "连不上看板服务，用 dashboard.py --ensure-server 启动"; }}
  msg.textContent = "⚠️ 没改成：" + err;
  msg.hidden = false;
  b.disabled = false;
}});
}}</script>
</body></html>
"""


class Handler(SimpleHTTPRequestHandler):
    lock = threading.Lock()
    todo_lock = threading.Lock()  # 和 lock 分开：重读日历可能要几秒，点按钮不用等它
    built = None  # 上次生成时的 (日期, 源文件指纹)
    built_at = 0.0

    def do_GET(self) -> None:
        if self.path.split("?")[0] in ("/", "/index.html") and (err := self.sync()):
            self.reply(500, f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="60">'
                            f"<title>AgentTrace</title><p>⚠️ 看板生成失败</p><pre>{esc(err)}</pre>", "text/html")
            return
        # 修改时间只精确到秒，同一秒内重新生成会误判成没变（304），点完按钮还显示旧页面
        del self.headers["If-Modified-Since"]
        super().do_GET()

    def do_POST(self) -> None:
        # 服务没有登录，只认看板页面自己发来的请求，否则你打开的任何网页都能改待办
        host = self.headers.get("Host", "")
        if host not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}") or self.headers.get("Origin") != f"http://{host}":
            self.reply(403, "只接受看板页面发来的请求")
            return
        if self.path != "/todo":
            self.reply(404, "没有这个地址")
            return
        try:
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            action, line = req["action"], req["line"]
            if action not in ("done", "undo") or not isinstance(line, str):
                raise ValueError(action)
        except (ValueError, KeyError, TypeError):
            self.reply(400, "请求格式不对")
            return
        with Handler.todo_lock:
            r = subprocess.run([sys.executable, str(TODO_CLI), action, "--queue"], input=line.encode(),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.reply({0: 200, 1: 409}.get(r.returncode, 500), r.stdout.decode()[-1500:].strip())

    def reply(self, status: int, text: str, kind: str = "text/plain") -> None:
        body = text.encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def sync(self) -> str:
        """源文件变动、跨天或栏目数据过期时重新生成，返回错误文本。用子进程生成：脚本更新后无需重启服务。"""
        with Handler.lock:
            # 先取指纹再生成：生成期间的改动会在下次请求时补上
            state = (date.today(), *((s.st_mtime_ns, s.st_size) if (s := p.exists() and p.stat()) else None
                                     for p in (TODO, DONE, SCHEDULE)))
            now = time.time()
            expired = now - Handler.built_at >= PANEL_TTL
            if state == Handler.built and not expired:
                return ""
            max_age = 0 if expired and Handler.built else PANEL_TTL
            try:
                r = subprocess.run([sys.executable, __file__, "--max-age", str(max_age)], timeout=60,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            except subprocess.TimeoutExpired:
                return "生成超过 60 秒"
            if r.returncode:
                return r.stdout[-1500:]
            Handler.built, Handler.built_at = state, now
            return ""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args) -> None:
        pass


def ensure_server() -> str:
    url = f"http://127.0.0.1:{PORT}/"
    with socket.socket() as s:
        in_use = s.connect_ex(("127.0.0.1", PORT)) == 0
    if in_use:
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=3) as r:
                ours = b"<title>AgentTrace" in r.read(1000)
        except OSError:
            ours = False
        if ours:
            return f"看板服务已在运行：{url}"
        sys.exit(f"⚠️ 端口 {PORT} 被其他程序占用，用 AGENT_TRACE_DASHBOARD_PORT 换一个")
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--serve"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                     start_new_session=True)
    return f"看板服务已启动：{url}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ensure-server", action="store_true")
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--max-age", type=int, default=0, help="栏目缓存不超过这么多秒时不重新读数据")
    args = ap.parse_args()
    if args.serve:
        ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=str(OUT_DIR))).serve_forever()

    today = date.today().isoformat()
    todos = parse_todo()
    panels = load_panels(today, args.max_age)
    OUT_DIR.mkdir(exist_ok=True)
    tmp = OUT_DIR / f"index.html.{os.getpid()}.tmp"
    tmp.write_text(render(today, todos, parse_done(today), parse_schedule(today), panels), encoding="utf-8")
    tmp.replace(OUT_DIR / "index.html")  # 原子替换，自动刷新时不会读到半个文件
    print(f"dashboard 已更新：待办 {len(todos)}"
          + "".join(f" / {p['chip'][1]} {p['chip'][0]}" for p in panels if p.get("chip"))
          + "".join(f" ⚠️ {p['title']}：{p['warn']}" for p in panels if p.get("warn")))
    if args.ensure_server:
        print(ensure_server())


if __name__ == "__main__":
    main()
