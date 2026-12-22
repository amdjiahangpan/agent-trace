#!/usr/bin/env python3
"""dashboard.py — 汇总未完成待办 / 近期日程和本地 skill 的栏目，生成 dashboard/index.html，适合常驻在侧栏。

用法:
  dashboard.py                  重新生成页面
  dashboard.py --ensure-server  生成页面，并确保看板服务在跑（127.0.0.1:$AGENT_TRACE_DASHBOARD_PORT，默认 8765）
  dashboard.py --serve          前台运行看板服务（由 --ensure-server 拉起）

数据源（只读）: tasks/todo.md、tasks/schedule.md；skill 可以另外提供栏目，见 load_panels。
何时调用: /agent-trace 初始化时（session-init.sh），以及每次改完 todo.md / schedule.md 后（task-management skill）。
自动同步: 页面每分钟重新加载；服务收到请求时若 todo.md / schedule.md 有变动、跨天或距上次生成超过 15 分钟，先重新生成再返回，
          所以手改文件也会同步，与是否执行过上面的调用无关。
"""
import argparse
import html
import importlib.util
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import date, datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "dashboard"
TODO = ROOT / "tasks/todo.md"
SCHEDULE = ROOT / "tasks/schedule.md"
PORT = int(os.environ.get("AGENT_TRACE_DASHBOARD_PORT", "8765"))
PANEL_TTL = 15 * 60  # 服务让各栏目重新读数据的间隔（秒）

PRIORITY_RE = re.compile(r"^##\s+(高|中|低)优先级")
FIELD_RE = re.compile(r"^(📅 收录|🗓️ 计划|⏰ 截止)\s+(\d{4}-\d{2}-\d{2})")
ROW_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
esc = html.escape


def parse_todo() -> list[dict]:
    items, prio = [], None
    for line in TODO.read_text(encoding="utf-8").splitlines():
        if m := PRIORITY_RE.match(line):
            prio = m.group(1)
        elif line.startswith("## "):
            prio = None
        elif prio and line.startswith("- [ ] "):
            parts = line[6:].split(" · ")
            item = {"prio": prio, "text": parts[0], "source": "", "收录": "", "计划": "", "截止": ""}
            for p in parts[1:]:
                if m := FIELD_RE.match(p):
                    item[m.group(1).split()[1]] = m.group(2)
                else:
                    item["source"] = p
            items.append(item)
    return items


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
    返回 {"title": 标题, "html": 正文}，可选 "chip": (数值, 说明) 和 "warn": 警告。某一栏出错不影响其他栏。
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


def due_badge(item: dict, today: str) -> str:
    out = []
    for key, icon in (("计划", "🗓️"), ("截止", "⏰")):
        d = item[key]
        if not d:
            continue
        cls = "late" if d < today else "today" if d == today else ""
        out.append(f'<span class="date {cls}">{icon} {d[5:] if d[:4] == today[:4] else d}</span>')
    return " ".join(out)


def render(today: str, todos: list[dict], sched: list[dict], panels: list[dict]) -> str:
    due = [t for t in todos if any(t[k] and t[k] <= today for k in ("计划", "截止"))]
    upcoming = [s for s in sched if s["date"][:10] >= today]

    panel_html = "".join(
        f'<section><h2>{esc(p["title"])}</h2>'
        + (f'<p class="warn">⚠️ {esc(p["warn"])}</p>' if p.get("warn") else "")
        + f'{p["html"]}</section>\n' for p in panels)

    todo_html = ""
    for prio, cls in (("高", "hi"), ("中", "mid"), ("低", "lo")):
        group = [t for t in todos if t["prio"] == prio]
        if not group:
            continue
        lis = "".join(
            f'<li><div>{esc(t["text"])}</div><div class="meta"><span class="muted">{esc(t["source"])}</span>'
            f'<span class="muted">📅 {t["收录"][5:]}</span>{due_badge(t, today)}</div></li>' for t in group)
        todo_html += f'<h3><span class="pill {cls}">{prio}</span> {len(group)} 项</h3><ul>{lis}</ul>'

    srows = "".join(
        f'<tr class="{"today" if s["date"][:10] == today else ""}"><td class="nowrap">{esc(s["date"])}</td>'
        f'<td>{esc(s["event"])}{" 🔔" if s["remind"][:10] <= today <= s["date"][:10] or s["date"][:10] < today else ""}</td>'
        f'<td class="muted">{esc(s["place"])}</td><td class="muted">{esc(s["note"])}</td></tr>'
        for s in sched)
    sched_html = (f'<table><tr><th>日期</th><th>事件</th><th>地点</th><th>备注</th></tr>{srows}</table>'
                  if sched else '<p class="muted">没有待办日程</p>')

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
h1 {{ font-size:18px; margin:0; }} h2 {{ font-size:15px; margin:0 0 8px; }} h3 {{ font-size:13px; margin:12px 0 4px; }}
.chips {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:8px; margin-bottom:12px; }}
.chip {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:12px; color:var(--muted); }}
.chip b {{ display:block; font-size:20px; color:var(--fg); }} .chip.alert b {{ color:var(--late); }}
section {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:12px; }}
table {{ width:100%; border-collapse:collapse; }} th,td {{ text-align:left; padding:6px 8px; border-bottom:1px solid var(--line); vertical-align:top; }}
th {{ font-size:12px; color:var(--muted); font-weight:500; }} tr:last-child td {{ border-bottom:none; }}
tr.today td {{ background:color-mix(in srgb,var(--soon) 14%,transparent); }}
ul {{ list-style:none; margin:0; padding:0; }} li {{ padding:6px 0; border-bottom:1px solid var(--line); }} li:last-child {{ border-bottom:none; }}
.meta {{ display:flex; flex-wrap:wrap; gap:10px; font-size:12px; margin-top:2px; }}
.pill {{ display:inline-block; border-radius:999px; padding:0 8px; font-size:12px; color:#fff; }}
.pill.hi {{ background:var(--late); }} .pill.mid {{ background:var(--soon); }} .pill.lo {{ background:var(--muted); }}
.date.today {{ color:var(--soon); font-weight:600; }} .date.late {{ color:var(--late); font-weight:600; }}
.muted {{ color:var(--muted); }} .small {{ font-size:12px; margin:6px 0 0; }} .nowrap {{ white-space:nowrap; }}
.warn {{ color:var(--late); font-size:12px; margin:0 0 6px; }}
</style></head><body>
<header><h1>AgentTrace · {today}</h1><span class="muted small">更新于 {datetime.now():%H:%M} · 每分钟自动刷新</span></header>
<div class="chips">{"".join(chips)}</div>
{panel_html}<section><h2>📋 未完成待办</h2>{todo_html or '<p class="muted">没有未完成待办</p>'}</section>
<section><h2>📅 待办日程</h2>{sched_html}</section>
</body></html>
"""


class Handler(SimpleHTTPRequestHandler):
    lock = threading.Lock()
    built = None  # 上次生成时的 (日期, 源文件指纹)
    built_at = 0.0

    def do_GET(self) -> None:
        if self.path.split("?")[0] in ("/", "/index.html") and (err := self.sync()):
            body = (f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="60">'
                    f"<title>AgentTrace</title><p>⚠️ 看板生成失败</p><pre>{esc(err)}</pre>").encode()
            self.send_response(500)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def sync(self) -> str:
        """源文件变动、跨天或栏目数据过期时重新生成，返回错误文本。用子进程生成：脚本更新后无需重启服务。"""
        with Handler.lock:
            # 先取指纹再生成：生成期间的改动会在下次请求时补上
            state = (date.today(), *((s.st_mtime_ns, s.st_size) if (s := p.exists() and p.stat()) else None
                                     for p in (TODO, SCHEDULE)))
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
    tmp.write_text(render(today, todos, parse_schedule(today), panels), encoding="utf-8")
    tmp.replace(OUT_DIR / "index.html")  # 原子替换，自动刷新时不会读到半个文件
    print(f"dashboard 已更新：待办 {len(todos)}"
          + "".join(f" / {p['chip'][1]} {p['chip'][0]}" for p in panels if p.get("chip"))
          + "".join(f" ⚠️ {p['title']}：{p['warn']}" for p in panels if p.get("warn")))
    if args.ensure_server:
        print(ensure_server())


if __name__ == "__main__":
    main()
