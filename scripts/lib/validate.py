#!/usr/bin/env python3
"""
scripts/lib/validate.py - Schema 校验模块

对消息和任务 JSON 进行写入前校验，防止格式错误静默写入。
"""
from __future__ import annotations

import json
import sys
from typing import Any

# ── 合法值集合 ──────────────────────────────────────────────────────────────

VALID_MESSAGE_TYPES = {
    "task_assignment",
    "task_complete",
    "blocked",
    "progress_update",
    "needs_input",
    "feedback",
}

VALID_TASK_STATUSES = {
    "pending",
    "assigned",
    "in_progress",
    "done",
    "blocked_by_dependency",
    "cancelled",
}

VALID_ROLES = {
    "planner",
    "developer",
    "reviewer",
    "tester",
    "architect",
    "devops",
    "researcher",
    "writer",
    "analyst",
    "bg-planner",
    "bg-architect",
}

# ── 校验函数 ────────────────────────────────────────────────────────────────

def validate_message(msg: dict) -> list[str]:
    """校验消息 JSON，返回错误列表（空列表 = 合法）"""
    errors: list[str] = []

    if not isinstance(msg, dict):
        return ["消息必须是 JSON 对象"]

    if msg.get("schema") != "message/v1":
        errors.append(f"schema 必须是 'message/v1'，当前: {msg.get('schema')!r}")

    msg_type = msg.get("type")
    if msg_type not in VALID_MESSAGE_TYPES:
        errors.append(
            f"type 必须是以下之一: {sorted(VALID_MESSAGE_TYPES)}，当前: {msg_type!r}"
        )

    for required_field in ("msg_id", "timestamp", "from", "to", "task_id"):
        if required_field not in msg:
            errors.append(f"缺少必要字段: {required_field!r}")

    if not isinstance(msg.get("payload"), dict):
        errors.append("payload 必须是 JSON 对象")

    return errors


def validate_task(task: dict) -> list[str]:
    """校验任务 JSON，返回错误列表（空列表 = 合法）"""
    errors: list[str] = []

    if not isinstance(task, dict):
        return ["任务必须是 JSON 对象"]

    if task.get("schema") != "task/v1":
        errors.append(f"schema 必须是 'task/v1'，当前: {task.get('schema')!r}")

    for required_field in ("task_id", "title", "role_required", "status"):
        if required_field not in task:
            errors.append(f"缺少必要字段: {required_field!r}")

    role = task.get("role_required")
    if role and role not in VALID_ROLES:
        errors.append(f"role_required 必须是以下之一: {sorted(VALID_ROLES)}，当前: {role!r}")

    status = task.get("status")
    if status and status not in VALID_TASK_STATUSES:
        errors.append(f"status 必须是以下之一: {sorted(VALID_TASK_STATUSES)}，当前: {status!r}")

    return errors


# ── CLI 接口 ─────────────────────────────────────────────────────────────────

def main() -> None:
    import argparse
    import os

    parser = argparse.ArgumentParser(description="Schema validation")
    parser.add_argument("schema_type", choices=["message", "task"],
                        help="要校验的 schema 类型")
    parser.add_argument("--json", dest="json_str",
                        help="JSON 字符串，或 '-' 从 CA_VALIDATE_JSON 环境变量读取")
    args = parser.parse_args()

    json_str = (
        os.environ.get("CA_VALIDATE_JSON", "")
        if args.json_str == "-"
        else args.json_str or ""
    )

    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"❌ 无效 JSON: {e}", file=sys.stderr)
        sys.exit(1)

    if args.schema_type == "message":
        errors = validate_message(data)
    else:
        errors = validate_task(data)

    if errors:
        for err in errors:
            print(f"❌ {err}", file=sys.stderr)
        sys.exit(1)
    else:
        print("✅ Schema 校验通过")


if __name__ == "__main__":
    main()
