from __future__ import annotations

from copy import deepcopy

ALLOWED_SIGNAL_STATUSES = (
    "observed",
    "candidate",
    "confirmed",
    "crystallized",
)

ALLOWED_SIGNAL_TRANSITIONS = {
    "observed": {"candidate"},
    "candidate": {"confirmed"},
    "confirmed": {"crystallized"},
    "crystallized": set(),
}


def build_task_trace_record(task: dict) -> dict:
    return {
        "goal": task["goal"],
        "status": task["status"],
        "trace_level": "task",
        "outputs": deepcopy(task["outputs"]),
        "decisions": deepcopy(task["decisions"]),
        "signals": deepcopy(task["signals"]),
    }


def create_signal_record(kind: str, value: str, source: str) -> dict:
    return {
        "kind": kind,
        "value": value,
        "source": source,
        "status": "observed",
    }


def transition_signal_status(signal: dict, next_status: str) -> dict:
    current_status = signal["status"]
    if next_status not in ALLOWED_SIGNAL_STATUSES:
        raise ValueError(f"Unknown signal status: {next_status}")
    if next_status not in ALLOWED_SIGNAL_TRANSITIONS[current_status]:
        raise ValueError(f"Invalid signal transition: {current_status} -> {next_status}")

    updated = deepcopy(signal)
    updated["status"] = next_status
    return updated


def extract_signal_candidates(completion: dict) -> list[dict]:
    return [
        {
            "kind": signal["kind"],
            "value": signal["value"],
            "source": "task_completion",
            "status": "candidate",
        }
        for signal in completion["signals"]
    ]


def resolve_trace_level(status: str, has_decisions: bool, has_signals: bool) -> str:
    if status in {"blocked", "awaiting_confirmation"}:
        return "step"
    if has_decisions and has_signals:
        return "step"
    return "task"


def build_trace_from_completion_record(completion: dict) -> dict:
    return {
        "goal": completion["goal"],
        "status": completion["status"],
        "trace_level": "task",
        "outputs": deepcopy(completion["outputs"]),
        "decisions": deepcopy(completion["decisions"]),
        "signals": deepcopy(completion["signals"]),
    }
