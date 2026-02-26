#!/usr/bin/env python3
"""
scripts/lib/messages.py - JSONL 消息读写模块

处理 Agent inbox/outbox JSONL 文件的读写操作。
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Iterator


# ── 读操作 ──────────────────────────────────────────────────────────────────

def read_messages(jsonl_file: str | Path, unread_only: bool = False) -> list[dict]:
    """读取 JSONL 消息文件，可选只返回未读消息"""
    p = Path(jsonl_file)
    if not p.exists():
        return []

    messages = []
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
                if unread_only and msg.get("read", True):
                    continue
                messages.append(msg)
            except json.JSONDecodeError:
                pass
    return messages


def get_last_write_time(jsonl_file: str | Path) -> float | None:
    """返回 JSONL 文件的最后修改时间（Unix timestamp），文件不存在返回 None"""
    p = Path(jsonl_file)
    if not p.exists():
        return None
    return p.stat().st_mtime


def get_unread_count(jsonl_file: str | Path) -> int:
    """快速统计未读消息数量"""
    return len(read_messages(jsonl_file, unread_only=True))


# ── 写操作 ──────────────────────────────────────────────────────────────────

def append_message(jsonl_file: str | Path, msg: dict) -> None:
    """向 JSONL 文件追加一条消息（原子 append）"""
    p = Path(jsonl_file)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(msg, ensure_ascii=False) + "\n")


def mark_all_read(jsonl_file: str | Path) -> int:
    """将 JSONL 文件中所有未读消息标记为已读，返回标记数量。
    使用临时文件 + rename 保证原子性，崩溃不会损坏原文件。
    """
    import tempfile
    p = Path(jsonl_file)
    if not p.exists():
        return 0

    lines = []
    marked = 0
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
                if not msg.get("read", True):
                    msg["read"] = True
                    marked += 1
                lines.append(json.dumps(msg, ensure_ascii=False))
            except json.JSONDecodeError:
                lines.append(line)

    # 写临时文件再 rename，保证原子性
    tmp_fd, tmp_path = tempfile.mkstemp(dir=p.parent, suffix=".tmp")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            if lines:
                f.write("\n".join(lines) + "\n")
        os.replace(tmp_path, p)  # atomic on POSIX; best-effort on Windows
    except Exception:
        os.unlink(tmp_path)
        raise

    return marked


# ── CLI 接口 ─────────────────────────────────────────────────────────────────

def main() -> None:
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="JSONL message operations")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # append
    p_append = subparsers.add_parser("append")
    p_append.add_argument("--file", required=True)
    p_append.add_argument("--msg-json", default="-",
                          help="消息 JSON 字符串，或 '-' 从 CA_MSG_JSON 环境变量读取")

    # list-unread
    p_unread = subparsers.add_parser("list-unread")
    p_unread.add_argument("--file", required=True)

    # mark-read
    p_mark = subparsers.add_parser("mark-read")
    p_mark.add_argument("--file", required=True)

    # last-write-time
    p_lwt = subparsers.add_parser("last-write-time")
    p_lwt.add_argument("--file", required=True)

    args = parser.parse_args()

    if args.command == "append":
        json_str = (
            os.environ.get("CA_MSG_JSON", "")
            if args.msg_json == "-"
            else args.msg_json
        )
        try:
            msg = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"❌ 无效 JSON: {e}", file=sys.stderr)
            sys.exit(1)
        append_message(args.file, msg)

    elif args.command == "list-unread":
        msgs = read_messages(args.file, unread_only=True)
        print(json.dumps(msgs, ensure_ascii=False, indent=2))

    elif args.command == "mark-read":
        count = mark_all_read(args.file)
        print(f"✅ 标记 {count} 条消息为已读")

    elif args.command == "last-write-time":
        t = get_last_write_time(args.file)
        if t is None:
            print("null")
        else:
            print(t)


if __name__ == "__main__":
    main()
