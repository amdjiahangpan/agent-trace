#!/usr/bin/env python3
"""周报 / 月报的抓取与筛选，建在 Horizon（github.com/Thysrael/Horizon）之上。

  radar.py fetch  week|month     抓取，输出待打分清单 candidates.md
  radar.py select <key>          读 scores.txt，筛选并生成报告草稿
  radar.py check  <key>          检查报告是否写完、入选条目和周期是否齐全

Horizon 负责新闻源抓取、打分标准、门槛和配额；打分由当前 agent 写进 scores.txt，不需要模型 key。
HuggingFace、OpenRouter 和跨期对比由本脚本补齐。
"""
from __future__ import annotations

import argparse
import asyncio
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parents[3] / "notes" / "reports"
DATA = REPORTS / "data"
HORIZON = Path(os.environ.get("HORIZON_PATH") or Path.home() / ".local/share/agent-trace/horizon")
HORIZON_REPO = "https://github.com/Thysrael/Horizon"
HORIZON_COMMIT = "e1893164b9b128154351addc224da62f676ba5a3"
# 有些企业代理的根证书缺 Authority Key Identifier，Python 3.13 起默认拒绝；3.12 仍正常校验证书。
PYTHON = "3.12"
FILL = "<!-- 待填"
CATEGORY = {"hn": "新闻", "vendor": "新闻", "blog": "工程", "release": "工程", "paper": "论文", "repo": "项目", "model": "模型"}
MUST_READ = {"week": 5, "month": 8}


# ---------- 周期 ----------

def period(kind: str, today: date) -> tuple[str, date, date]:
    """上一个完整的 ISO 周或自然月：(key, 首日, 末日)。"""
    if kind == "week":
        end = today - timedelta(days=today.isoweekday())
        start = end - timedelta(days=6)
        year, week, _ = start.isocalendar()
        return f"{year}-W{week:02d}", start, end
    end = today.replace(day=1) - timedelta(days=1)
    return f"{end:%Y-%m}", end.replace(day=1), end


def focus_file() -> Path:
    """个人偏好写在 focus.private.md（不进 git），没有就用通用的 focus.md。"""
    private = HERE / "focus.private.md"
    return private if private.exists() else HERE / "focus.md"


def kind_of(key: str) -> str:
    return "week" if "-W" in key else "month"


# ---------- 打分文件 ----------

def parse_scores(text: str, total: int, preset: set[int] = frozenset()) -> dict[int, dict]:
    """每行 `序号[,序号…] | 分数 | 理由 | 重复于序号`，后两列可省；必须覆盖全部候选。"""
    scores: dict[int, dict] = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cols = [c.strip() for c in line.split("|")]
        try:
            numbers = [int(n) for n in cols[0].split(",")]
            score = float(cols[1])
            duplicate = int(cols[3]) if len(cols) > 3 and cols[3] else None
        except (ValueError, IndexError):
            raise SystemExit(f"scores.txt 第 {lineno} 行格式不对：{line}")
        if not 0 <= score <= 10:
            raise SystemExit(f"scores.txt 第 {lineno} 行分数超出 0–10：{line}")
        for n in numbers:
            if not 1 <= n <= total or n in scores:
                raise SystemExit(f"scores.txt 第 {lineno} 行序号 {n} 不存在或重复打分")
            if duplicate == n or (duplicate is not None and not 1 <= duplicate <= total):
                raise SystemExit(f"scores.txt 第 {lineno} 行的重复序号 {duplicate} 无效")
            scores[n] = {"score": score, "reason": cols[2] if len(cols) > 2 else "", "duplicate": duplicate}
    missing = [n for n in range(1, total + 1) if n not in scores and n not in preset]
    if missing:
        raise SystemExit(f"还有 {len(missing)} 条没打分：{', '.join(map(str, missing))}")
    return scores


# ---------- Horizon 环境 ----------

def enter_horizon() -> None:
    """装好锁定版本的 Horizon，并切到它的虚拟环境里继续运行。"""
    python = HORIZON / ".venv/bin/python"
    if Path(sys.prefix).resolve() != (HORIZON / ".venv").resolve():
        run = lambda *cmd: subprocess.run(cmd, check=True, stdout=sys.stderr)
        if not (HORIZON / ".git").exists():
            HORIZON.parent.mkdir(parents=True, exist_ok=True)
            run("git", "clone", "-q", HORIZON_REPO, str(HORIZON))
        head = subprocess.check_output(["git", "-C", str(HORIZON), "rev-parse", "HEAD"], text=True).strip()
        if head != HORIZON_COMMIT:
            run("git", "-C", str(HORIZON), "fetch", "-q", "origin")
            run("git", "-C", str(HORIZON), "checkout", "-q", HORIZON_COMMIT)
        if head != HORIZON_COMMIT or not python.exists():
            run("uv", "sync", "-q", "--python", PYTHON, "--directory", str(HORIZON))
        os.execv(python, [str(python), str(Path(__file__).resolve()), *sys.argv[1:]])
    sys.path.insert(0, str(HORIZON))


def write_config(run_dir: Path, kind: str) -> Path:
    config = json.loads((HERE / "horizon.json").read_text(encoding="utf-8"))
    if kind == "month":
        config["digest"]["max_items"] *= 2
        for group in config["digest"]["category_groups"].values():
            group["limit"] *= 2
        for source in config["sources"]["github"]:
            if source["type"] == "trending":
                source["since"] = "monthly"
    path = run_dir / "horizon.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


# ---------- Horizon 没有的来源 ----------

def item(source: str, native: str, title: str, url: str, content: str, when: datetime, **meta):
    from src.models import ContentItem
    return ContentItem(id=f"{source}:item:{native}", source_type="hackernews" if source == "hackernews" else "rss",
                       title=title, url=url, content=content or None, published_at=when, profile="tech-news", metadata=meta)


async def hacker_news(client, start: datetime, end: datetime, points: int) -> list:
    """Horizon 只读 HN 当前首页，回溯整个周期要用历史搜索。"""
    window = f"created_at_i>={int(start.timestamp())},created_at_i<{int(end.timestamp())},points>={points}"
    r = await client.get("https://hn.algolia.com/api/v1/search",
                         params={"tags": "story", "numericFilters": window, "hitsPerPage": 200})
    r.raise_for_status()
    out = []
    for h in r.json()["hits"]:
        talk = f"https://news.ycombinator.com/item?id={h['objectID']}"
        out.append(item("hackernews", h["objectID"], h["title"], h.get("url") or talk, h.get("story_text") or "",
                        datetime.fromtimestamp(h["created_at_i"], timezone.utc), category="hn",
                        score=h["points"], descendants=h.get("num_comments") or 0, discussion_url=talk))
    return out


async def daily_papers(client, key: str, limit: int) -> list:
    """HuggingFace Daily Papers，按社区点赞取前几篇。"""
    r = await client.get("https://huggingface.co/api/daily_papers", params={kind_of(key): key, "limit": 100})
    r.raise_for_status()
    top = sorted((p["paper"] for p in r.json()), key=lambda p: -p["upvotes"])[:limit]
    return [item("papers", p["id"], p["title"], f"https://arxiv.org/abs/{p['id']}", p["summary"],
                 datetime.fromisoformat(p["publishedAt"]), category="paper", upvotes=p["upvotes"]) for p in top]


async def hf_trending(client) -> list[dict]:
    r = await client.get("https://huggingface.co/api/models", params={"sort": "trendingScore", "limit": 15})
    r.raise_for_status()
    return [{"id": m["id"], "downloads": m["downloads"], "likes": m["likes"], "type": m.get("pipeline_tag") or "-",
             "created": m["createdAt"], "tags": m.get("tags", [])} for m in r.json()]


async def openrouter_new(client, start: datetime, end: datetime) -> list[dict]:
    r = await client.get("https://openrouter.ai/api/v1/models")
    r.raise_for_status()
    per_million = lambda v: round(float(v) * 1e6, 4)
    return [{"id": m["id"], "name": m["name"], "created": m["created"], "context": m["context_length"],
             "input": per_million(m["pricing"]["prompt"]), "output": per_million(m["pricing"]["completion"]),
             "description": m["description"]}
            for m in sorted(r.json()["data"], key=lambda m: m["created"])
            if start.timestamp() <= m["created"] < end.timestamp() and ":" not in m["id"] and not m["id"].startswith("~")]


# ---------- fetch ----------

def previous(key: str) -> tuple[str, dict] | None:
    """同类报告中最近一期的榜单快照。"""
    keys = sorted(p.parent.name for p in DATA.glob("*/snapshots.json")
                  if kind_of(p.parent.name) == kind_of(key) and p.parent.name < key)
    return (keys[-1], json.loads((DATA / keys[-1] / "snapshots.json").read_text(encoding="utf-8"))) if keys else None


def carried_from_weeks(first: date, last: date, tz) -> list:
    """月报沿用当月各期周报里 5 分以上的条目，不再重复打分。"""
    from src.models import ContentItem
    out = []
    for path in sorted(DATA.glob("*-W*/scored_items.json")):
        for raw in json.loads(path.read_text(encoding="utf-8")):
            it = ContentItem.model_validate(raw)
            if it.processing.analysis.score >= 5 and first <= it.published_at.astimezone(tz).date() <= last:
                out.append(it)
    return out


def link_key(url) -> str:
    return re.sub(r"^https?://(www\.)?|[?#]utm_.*$|/$", "", re.sub(r"v\d+$", "", str(url)) if "arxiv.org" in str(url) else str(url))


async def fetch(kind: str, today: date, force: bool) -> None:
    import httpx
    from src.mcp.service import HorizonPipelineService

    key, first, last = period(kind, today)
    tz = datetime.now().astimezone().tzinfo
    start, end = datetime.combine(first, time(), tz), datetime.combine(last + timedelta(days=1), time(), tz)
    run_dir = DATA / key
    if run_dir.exists():
        if not force:
            raise SystemExit(f"{run_dir} 已存在；要重新抓取（会清掉已有打分）加 --force")
        shutil.rmtree(run_dir)

    # Horizon 的 create_run 要求目录不存在，配置先放旁边再移进去。
    DATA.mkdir(parents=True, exist_ok=True)
    config = write_config(DATA, kind)
    service = HorizonPipelineService(runs_root=DATA)
    hours = int((datetime.now(timezone.utc) - start).total_seconds() // 3600) + 1
    result = await service.fetch_items(hours=hours, run_id=key, horizon_path=str(HORIZON), config_path=str(config))
    config = config.rename(run_dir / "horizon.json")
    service.run_store.update_meta(key, {"config_path": str(config)})
    failures = [f"{s['source']}: {' '.join(s['error'].split())[:300]}" for s in result["fetch_report"]["sources"] if s.get("error")]

    from src.models import ContentItem
    raw = [ContentItem.model_validate(i) for i in service.run_store.load_items(key, "raw")]
    trending = [i for i in raw if i.metadata.get("category") == "repo"]
    items = trending + [i for i in raw if i not in trending and start <= i.published_at < end]

    async with httpx.AsyncClient(timeout=40, follow_redirects=True) as client:
        async def attempt(label, coro):
            try:
                return await coro
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                failures.append(f"{label}: {type(exc).__name__} {exc}")
                return []
        news, papers, hf, router = await asyncio.gather(
            attempt("Hacker News", hacker_news(client, start, end, 300 if kind == "week" else 800)),
            attempt("HF Daily Papers", daily_papers(client, key, 25 if kind == "week" else 40)),
            attempt("HuggingFace trending", hf_trending(client)),
            attempt("OpenRouter", openrouter_new(client, start, end)))

    before = previous(key)
    seen = {m["id"] for m in before[1]["huggingface"]} if before else set()
    now = datetime.now(timezone.utc)
    models = [item("hf", m["id"].replace("/", "_"), f"HF 新上榜：{m['id']}", f"https://huggingface.co/{m['id']}",
                   f"榜单第 {n} 位，{m['type']}，下载 {m['downloads']:,}，赞 {m['likes']:,}，标签 {', '.join(m['tags'][:8])}", now, category="model")
              for n, m in enumerate(hf, 1) if m["id"] not in seen]
    models += [item("openrouter", m["id"].replace("/", "_"), f"OpenRouter 新增：{m['name']}", f"https://openrouter.ai/{m['id']}",
                    f"上下文 {m['context']:,}，${m['input']}/${m['output']} 每百万 token。{m['description']}",
                    datetime.fromtimestamp(m["created"], timezone.utc), category="model") for m in router]

    carried = carried_from_weeks(first, last, tz) if kind == "month" else []
    merged: dict[str, object] = {}
    for it in carried + items + papers + news + models:
        known = merged.setdefault(link_key(it.url), it)
        if known is not it:  # 同一链接多处出现：保留先到的，补上热度和讨论
            known.metadata.update({k: v for k, v in it.metadata.items() if k not in known.metadata})
    final = list(merged.values())

    service.run_store.save_items(key, "raw", [i.model_dump(mode="json") for i in final])
    service.run_store.write_json(key, "snapshots.json", {
        "date": today.isoformat(), "start": first.isoformat(), "end": last.isoformat(), "failures": failures,
        "github": [{"id": i.title, "stars": i.metadata["stars_total"], "gain": i.metadata["stars_period"],
                    "language": i.metadata.get("language") or "-"} for i in trending],
        "huggingface": hf, "openrouter": router})
    (run_dir / "candidates.md").write_text(candidates_page(key, final), encoding="utf-8")
    pending = sum(i.processing is None for i in final)
    print(f"{key}（{first} ~ {last}）共 {len(final)} 条，待打分 {pending} 条 → {run_dir / 'candidates.md'}")
    print("失败来源：" + ("；".join(failures) if failures else "无"))


def title_of(it) -> str:
    """版本发布的标题常常只有版本号，补上项目名。"""
    if it.metadata.get("category") == "release":
        return f"{it.metadata['feed_name'].removesuffix(' releases')} {it.title}"
    return it.title


def heat(it) -> str:
    m, out = it.metadata, []
    if m.get("discussion_url"): out.append(f"HN {m['score']} 赞 / {m['descendants']} 评论")
    if m.get("upvotes") is not None: out.append(f"HF 论文 {m['upvotes']} 赞")
    if m.get("stars_period") is not None: out.append(f"+{m['stars_period']:,} 星")
    return "，".join(out)


def snippet(text: str | None, limit: int) -> str:
    text = re.sub(r"<[^>]+>|\s+", " ", html.unescape(text or "")).strip()
    return re.sub(r" {2,}", " ", text)[:limit]


def candidates_page(key: str, items: list) -> str:
    rubric = (HORIZON / "profiles/tech-news/analysis.md").read_text(encoding="utf-8")
    lines = [f"# {key} 待打分候选", "", rubric, focus_file().read_text(encoding="utf-8"),
             "# 打分格式", "", "写到同目录 `scores.txt`，每行 `序号 | 分数 | 理由 | 重复于序号`。",
             "低于 5 分的可以合并成一行并省略理由，如 `3,8,15 | 2`。每条都要打。", "", "# 候选", ""]
    for n, it in enumerate(items, 1):
        if it.processing is None:
            source = it.metadata.get("feed_name", "")
            tail = "，".join(x for x in (source, heat(it)) if x)
            lines.append(f"[{n}] {CATEGORY[it.metadata['category']]} | {title_of(it)} | {tail} | {snippet(it.content, 220)}")
    return "\n".join(lines) + "\n"


# ---------- select ----------

async def select(key: str, force: bool) -> None:
    from src.mcp.service import HorizonPipelineService
    from src.models import ContentItem, ProcessingResult

    service = HorizonPipelineService(runs_root=DATA)
    items = [ContentItem.model_validate(i) for i in service.run_store.load_items(key, "raw")]
    snap = service.run_store.read_json(key, "snapshots.json")
    report = report_path(key, snap["date"])
    if report.exists() and not force:
        raise SystemExit(f"{report} 已存在；要覆盖加 --force")

    preset = {n for n, it in enumerate(items, 1) if it.processing}
    scores = parse_scores((DATA / key / "scores.txt").read_text(encoding="utf-8"), len(items), preset)
    kept = []
    for n, it in enumerate(items, 1):
        s = scores.get(n)
        if s:
            if s["duplicate"]:
                continue
            it.processing = ProcessingResult.model_validate({
                "classification": {"profile": "tech-news", "method": "source_override"},
                "analysis": {"score": s["score"], "reason": s["reason"], "summary": ""}})
        kept.append(it.model_dump(mode="json"))
    service.run_store.save_items(key, "scored", kept)
    config = write_config(DATA / key, kind_of(key))  # 改过门槛或配额，重新 select 就生效
    await service.filter_items(run_id=key, topic_dedup=False, horizon_path=str(HORIZON), config_path=str(config))
    chosen = [ContentItem.model_validate(i) for i in service.run_store.load_items(key, "filtered")]
    chosen.sort(key=lambda i: -i.processing.analysis.score)

    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(draft(key, snap, chosen, len(items), previous(key)), encoding="utf-8")
    detail = [f"## [{i.processing.analysis.score}] {title_of(i)}\n{i.url}\n{heat(i)}\n理由：{i.processing.analysis.reason}\n\n{snippet(i.content, 3000)}\n" for i in chosen]
    (DATA / key / "selected.md").write_text("\n".join(detail), encoding="utf-8")
    print(f"{len(items)} 条选出 {len(chosen)} 条 → 草稿 {report}；入选原文摘录 {DATA / key / 'selected.md'}")


def report_path(key: str, made: str) -> Path:
    return REPORTS / "weekly" / f"{key}-{made[5:]}.md" if kind_of(key) == "week" else REPORTS / "monthly" / f"{key}.md"


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def price(value: float) -> str:
    return "不定" if value < 0 else f"${value:g}"


def draft(key: str, snap: dict, chosen: list, total: int, before) -> str:
    kind = kind_of(key)
    label, title = ("周报", key) if kind == "week" else ("月报", f"{key}月")
    must, rest = chosen[:MUST_READ[kind]], chosen[MUST_READ[kind]:]
    base = {name: {r["id"]: n for n, r in enumerate(before[1][name], 1)} for name in ("github", "huggingface")} if before else None
    against = f"对比 {before[0]}（{before[1]['date']} 抓取）" if before else "没有上期快照，不做对比"

    def change(name: str, ident: str, rank: int | None = None) -> str:
        if not base: return "-"
        old = base[name].get(ident)
        if old is None: return "新上榜"
        if rank is None: return "上期在榜"
        return "持平" if old == rank else f"{'↑' if old > rank else '↓'}{abs(old - rank)}"

    out = [f"# Agent 调研{label} {title}", "", f"**报告日期**: {snap['date']}", f"**覆盖周期**: {snap['start']} ~ {snap['end']}",
           f"**数据来源**: Horizon（Hacker News、厂商与技术博客、GitHub、arXiv）+ HuggingFace + OpenRouter（抓取日期：{snap['date']}）", "",
           f"> 从 {total} 条候选里按 Horizon 标准打分，选出 7 分以上的 {len(chosen)} 条。分数由 AI 判断，只用来排阅读顺序。", "",
           "## 📌 本期要点", "", f"{FILL}：3 条，每条一句话 -->", "", "## 🔥 必读", ""]
    for n, it in enumerate(must, 1):
        talk = it.metadata.get("discussion_url")
        links = f"[原文]({it.url})" + (f" · [HN 讨论]({talk})" if talk and talk != str(it.url) else "")
        out += [f"### {n}. {title_of(it)}〔{it.processing.analysis.score:g}〕", "",
                f"{FILL}：发生了什么；为什么重要；和我们的关系（没有就不写） -->", "",
                " · ".join(x for x in (CATEGORY[it.metadata["category"]], links, heat(it)) if x), ""]
    if rest:
        out += ["## 👀 值得一看", "", "| 分数 | 类别 | 内容 | 一句话 |", "|---|---|---|---|"]
        out += [f"| {i.processing.analysis.score:g} | {CATEGORY[i.metadata['category']]} | [{cell(title_of(i))}]({i.url}) | {FILL} --> |" for i in rest] + [""]

    out += ["## 📊 榜单快照", "", f"> {snap['date']} 抓取的滚动榜单，{against}。", "", "### GitHub Trending（按增量前 8）", "",
            "| 项目 | Stars | 增量 | 语言 | 变化 |", "|---|---|---|---|---|"]
    out += [f"| [{r['id']}](https://github.com/{r['id']}) | {r['stars']} | +{r['gain']:,} | {r['language']} | {change('github', r['id'])} |"
            for r in sorted(snap["github"], key=lambda r: -r["gain"])[:8]]
    out += ["", "### HuggingFace 热门模型（前 10）", "", "| 排名 | 模型 | 类型 | 下载量 | Likes | 变化 |", "|---|---|---|---|---|---|"]
    out += [f"| {n} | [{m['id']}](https://huggingface.co/{m['id']}) | {m['type']} | {m['downloads']:,} | {m['likes']:,} | {change('huggingface', m['id'], n)} |"
            for n, m in enumerate(snap["huggingface"][:10], 1)]
    if base:
        gone = [i for i in base["huggingface"] if i not in {m["id"] for m in snap["huggingface"]}]
        out += ["", f"跌出前 {len(snap['huggingface'])}：{'、'.join(gone) or '无'}"]
    out += ["", f"### OpenRouter 本期新增（{len(snap['openrouter'])} 个）", "", "| 模型 | 上下文 | 输入 $/M | 输出 $/M |", "|---|---|---|---|"]
    out += [f"| [{cell(m['name'])}](https://openrouter.ai/{m['id']}) | {m['context']:,} | {price(m['input'])} | {price(m['output'])} |" for m in snap["openrouter"]]
    out += ["", "## 📈 趋势", "", f"{FILL}：2–3 条，每条注明依据；只有一个来源的写「单源观察」 -->", ""]
    if kind == "month":
        out += ["## 🏢 厂商格局", "", f"{FILL}：只写本报告里有证据的厂商 -->", "",
                "## 📅 下月关注", "", f"{FILL}：3 条以内，写要盯什么，不写确定性预测 -->", ""]
    out += ["## 📝 来源与口径", "",
            "- 新闻、博客、发布和论文按发布时间落在覆盖周期内筛选；HF Daily Papers 按上榜时间。",
            "- GitHub Trending 和 HuggingFace 是抓取当天的滚动快照，不能精确对应覆盖周期。",
            "- OpenRouter 按 `created` 筛选，已去掉 `:free`、`:batch` 等变体；价格为抓取时的标价，按次或按首计费的模型会显示 $0。",
            f"- 抓取失败的来源：{'；'.join(snap['failures']) or '无'}", ""]
    return "\n".join(out)


# ---------- check ----------

def check(key: str) -> None:
    snap = json.loads((DATA / key / "snapshots.json").read_text(encoding="utf-8"))
    path = report_path(key, snap["date"])
    text = path.read_text(encoding="utf-8")
    chosen = json.loads((DATA / key / "filtered_items.json").read_text(encoding="utf-8"))
    problems = [f"第 {n} 行还没填" for n, line in enumerate(text.splitlines(), 1) if FILL in line]
    problems += [f"入选条目缺链接：{i['title']}" for i in chosen if i["url"] not in text]
    if f"**覆盖周期**: {snap['start']} ~ {snap['end']}" not in text:
        problems.append("覆盖周期和抓取窗口不一致")
    if problems:
        raise SystemExit(f"{path}\n" + "\n".join(problems))
    print(f"通过：{path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("fetch"); p.add_argument("kind", choices=["week", "month"]); p.add_argument("--force", action="store_true")
    p = sub.add_parser("select"); p.add_argument("key"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("check"); p.add_argument("key")
    args = parser.parse_args()
    if args.command == "check":
        return check(args.key)
    enter_horizon()
    if args.command == "fetch":
        asyncio.run(fetch(args.kind, date.today(), args.force))
    else:
        asyncio.run(select(args.key, args.force))


if __name__ == "__main__":
    main()
