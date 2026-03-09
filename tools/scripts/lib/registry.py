#!/usr/bin/env python3
"""
scripts/lib/registry.py - 注册表读写模块（带文件锁）

所有注册表操作通过此模块进行，防止并发写入竞态条件。
使用 fcntl.flock 实现独占锁，确保原子性读-改-写。
"""
from __future__ import annotations

import fcntl
import json
import os
import sys
from pathlib import Path
from typing import Any


# ── 锁定上下文管理器 ────────────────────────────────────────────────────────

class RegistryLock:
    """对注册表文件加独占锁，防止并发写入竞态条件"""

    def __init__(self, registry_file: str | Path):
        self.lock_file = str(registry_file) + ".lock"
        self._fd: int | None = None

    def __enter__(self) -> "RegistryLock":
        self._fd = os.open(self.lock_file, os.O_CREAT | os.O_WRONLY, 0o644)
        fcntl.flock(self._fd, fcntl.LOCK_EX)
        return self

    def __exit__(self, *args: Any) -> None:
        if self._fd is not None:
            fcntl.flock(self._fd, fcntl.LOCK_UN)
            os.close(self._fd)
            self._fd = None


# ── 注册表读写函数 ──────────────────────────────────────────────────────────

def load_registry(path: str | Path, default_key: str) -> dict:
    """安全读取注册表 JSON，文件不存在或损坏时返回空结构"""
    p = Path(path)
    if not p.exists():
        return {default_key: []}
    try:
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {default_key: []}


def save_registry(path: str | Path, data: dict) -> None:
    """原子写入注册表 JSON（先写临时文件再 rename）"""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = str(p) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)


# ── agents.json 操作 ────────────────────────────────────────────────────────

def add_agent(registry_file: str, agent: dict) -> None:
    """向 agents.json 追加新 Agent 记录（带锁）"""
    with RegistryLock(registry_file):
        data = load_registry(registry_file, "agents")
        data["agents"].append(agent)
        save_registry(registry_file, data)


def update_agent_status(registry_file: str, agent_id: str, status: str) -> bool:
    """更新指定 Agent 状态（带锁），返回是否找到"""
    with RegistryLock(registry_file):
        data = load_registry(registry_file, "agents")
        found = False
        for a in data.get("agents", []):
            if a["agent_id"] == agent_id:
                a["status"] = status
                found = True
        if found:
            save_registry(registry_file, data)
        return found


def get_all_agents(registry_file: str) -> list[dict]:
    """读取所有 Agent 记录（不加锁，只读安全）"""
    data = load_registry(registry_file, "agents")
    return data.get("agents", [])


# ── tasks.json 操作 ─────────────────────────────────────────────────────────

def add_task(registry_file: str, task: dict) -> None:
    """向 tasks.json 追加新任务记录（带锁）"""
    with RegistryLock(registry_file):
        data = load_registry(registry_file, "tasks")
        data["tasks"].append(task)
        save_registry(registry_file, data)


def assign_task_to_agent(registry_file: str, task_id: str, agent_id: str) -> bool:
    """将任务标记为已分配给 Agent（带锁），返回是否找到"""
    with RegistryLock(registry_file):
        data = load_registry(registry_file, "tasks")
        found = False
        for t in data.get("tasks", []):
            if t["task_id"] == task_id:
                t["agent_id"] = agent_id
                t["status"] = "assigned"
                found = True
        if found:
            save_registry(registry_file, data)
        return found


def get_all_tasks(registry_file: str) -> list[dict]:
    """读取所有任务记录（不加锁，只读安全）"""
    data = load_registry(registry_file, "tasks")
    return data.get("tasks", [])


# ── CLI 接口（供 shell 脚本调用）─────────────────────────────────────────────

def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Registry operations with file locking")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add-agent
    p_add_agent = subparsers.add_parser("add-agent")
    p_add_agent.add_argument("--registry", required=True)
    p_add_agent.add_argument("--agent-json", required=True,
                             help="Agent JSON string (from CA_AGENT_JSON env var if '-')")

    # update-agent-status
    p_upd_agent = subparsers.add_parser("update-agent-status")
    p_upd_agent.add_argument("--registry", required=True)
    p_upd_agent.add_argument("--agent-id", required=True)
    p_upd_agent.add_argument("--status", required=True)

    # add-task
    p_add_task = subparsers.add_parser("add-task")
    p_add_task.add_argument("--registry", required=True)
    p_add_task.add_argument("--task-json", required=True)

    # assign-task
    p_assign = subparsers.add_parser("assign-task")
    p_assign.add_argument("--registry", required=True)
    p_assign.add_argument("--task-id", required=True)
    p_assign.add_argument("--agent-id", required=True)

    # list-agents
    p_list = subparsers.add_parser("list-agents")
    p_list.add_argument("--registry", required=True)

    # list-tasks
    p_list_tasks = subparsers.add_parser("list-tasks")
    p_list_tasks.add_argument("--registry", required=True)

    args = parser.parse_args()

    if args.command == "add-agent":
        agent_str = os.environ.get("CA_AGENT_JSON", "") if args.agent_json == "-" else args.agent_json
        agent = json.loads(agent_str)
        add_agent(args.registry, agent)

    elif args.command == "update-agent-status":
        found = update_agent_status(args.registry, args.agent_id, args.status)
        if not found:
            print(f"⚠️  Agent not found: {args.agent_id}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "add-task":
        task_str = os.environ.get("CA_TASK_JSON", "") if args.task_json == "-" else args.task_json
        task = json.loads(task_str)
        add_task(args.registry, task)

    elif args.command == "assign-task":
        found = assign_task_to_agent(args.registry, args.task_id, args.agent_id)
        if not found:
            print(f"⚠️  Task not found: {args.task_id}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "list-agents":
        agents = get_all_agents(args.registry)
        print(json.dumps(agents, ensure_ascii=False))

    elif args.command == "list-tasks":
        tasks = get_all_tasks(args.registry)
        print(json.dumps(tasks, ensure_ascii=False))


if __name__ == "__main__":
    main()
