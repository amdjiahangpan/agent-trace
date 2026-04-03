from __future__ import annotations

from datetime import date, datetime, timedelta


def _parse_schedule_anchor(raw_date: str) -> date | None:
    raw_date = raw_date.strip()
    if not raw_date:
        return None

    first_token = raw_date.split()[0]
    if "~" in first_token:
        first_token = first_token.split("~", 1)[0]

    try:
        return datetime.strptime(first_token, "%Y-%m-%d").date()
    except ValueError:
        return None



def build_schedule_rows(
    schedule_lines: list[str],
    *,
    today: str,
    days_back: int = 14,
) -> list[tuple[str, str, str, str, str, str]]:
    today_date = datetime.strptime(today, "%Y-%m-%d").date()
    start_date = today_date - timedelta(days=days_back)
    rows: list[tuple[str, str, str, str, str, str]] = []

    for line in schedule_lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue

        parts = [part.strip() for part in stripped.strip("|").split("|")]
        if len(parts) < 6:
            continue
        if parts[0] in {"日期", "------"}:
            continue

        anchor = _parse_schedule_anchor(parts[0])
        if anchor is None or anchor < start_date:
            continue

        reminder = "⚠️ 今日" if parts[3] == today else parts[3]
        rows.append((parts[0], parts[1], parts[2], reminder, parts[4], parts[5]))

    return rows
