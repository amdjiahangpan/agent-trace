#!/usr/bin/env python3
"""
scripts/lib/agent_status.py - Agent 状态检测模块

集中管理 tmux 存活检测、Stalled 超时检测、未读消息统计。
供 agent-monitor.sh 和 status.sh 调用，消除重复逻辑。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

# 将 lib/ 目录加入 path，以便 import messages
_LIB_DIR = Path(__file__).parent
if str(_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(_LIB_DIR))

from messages import get_unread_count, read_messages  # noqa: E402


# ── 存活检测 ─────────────────────────────────────────────────────────────────

def is_agent_alive(session_name: str) -> bool:
    """检查 tmux session 是否存活。tmux 不存在时返回 False。"""
    try:
        result = subprocess.run(
            ["tmux", "has-session", "-t", session_name],
            capture_output=True,
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


# ── Stalled 检测 ─────────────────────────────────────────────────────────────

def is_agent_stalled(outbox_file: str | Path, timeout_seconds: int) -> bool:
    """
    Agent 存活但 outbox 超过 timeout_seconds 没有更新时，认为 Stalled。
    outbox 文件不存在时返回 False（可能 Agent 刚启动还未写入）。
    """
    p = Path(outbox_file)
    if not p.exists():
        return False
    silent_seconds = time.time() - p.stat().st_mtime
    return silent_seconds > timeout_seconds


# ── 综合状态 ─────────────────────────────────────────────────────────────────

def get_agent_status(
    agent: dict,
    stall_timeout: int,
) -> dict:
    """
    返回单个 Agent 的完整状态字典：
      - is_alive      : bool
      - is_stalled    : bool
      - unread_count  : int
      - unread_msgs   : list[dict]
      - outbox_mtime  : float | None
    """
    session_name = agent.get("session_name", f'ca-{agent["agent_id"]}')
    outbox_file  = agent.get("outbox_file", "")

    alive   = is_agent_alive(session_name)
    stalled = False
    unread_msgs: list[dict] = []
    mtime: float | None = None

    if outbox_file:
        p = Path(outbox_file)
        if p.exists():
            mtime = p.stat().st_mtime
        unread_msgs = read_messages(outbox_file, unread_only=True)
        if alive:
            stalled = is_agent_stalled(outbox_file, stall_timeout)

    return {
        "is_alive":     alive,
        "is_stalled":   stalled,
        "unread_count": len(unread_msgs),
        "unread_msgs":  unread_msgs,
        "outbox_mtime": mtime,
    }


# ── CLI 接口 ─────────────────────────────────────────────────────────────────

def main() -> None:
    """
    CLI 接口，供 Shell 脚本调用：

    agent_status.py is-alive   SESSION_NAME
    agent_status.py is-stalled OUTBOX_FILE  [TIMEOUT_SECONDS]
    agent_status.py status-json AGENT_JSON_STRING [TIMEOUT_SECONDS]

    退出码：0 = True/OK，1 = False/Error
    """
    import argparse

    parser = argparse.ArgumentParser(description="Agent status utilities")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_alive = subparsers.add_parser("is-alive")
    p_alive.add_argument("session_name")

    p_stalled = subparsers.add_parser("is-stalled")
    p_stalled.add_argument("outbox_file")
    p_stalled.add_argument("timeout_seconds", nargs="?", type=int, default=600)

    p_status = subparsers.add_parser("status-json")
    p_status.add_argument("agent_json")
    p_status.add_argument("timeout_seconds", nargs="?", type=int, default=600)

    args = parser.parse_args()

    if args.command == "is-alive":
        sys.exit(0 if is_agent_alive(args.session_name) else 1)

    elif args.command == "is-stalled":
        sys.exit(0 if is_agent_stalled(args.outbox_file, args.timeout_seconds) else 1)

    elif args.command == "status-json":
        try:
            agent = json.loads(args.agent_json)
        except json.JSONDecodeError as e:
            print(f"Invalid agent JSON: {e}", file=sys.stderr)
            sys.exit(2)
        result = get_agent_status(agent, args.timeout_seconds)
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
