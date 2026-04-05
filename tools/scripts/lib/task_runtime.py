from __future__ import annotations

from copy import deepcopy

ALLOWED_STATUSES = (
    "formed",
    "running",
    "blocked",
    "awaiting_confirmation",
    "completed",
    "crystallized",
)

ALLOWED_TRANSITIONS = {
    "formed": {"running", "blocked"},
    "running": {"blocked", "awaiting_confirmation", "completed"},
    "blocked": {"running", "awaiting_confirmation"},
    "awaiting_confirmation": {"running", "completed"},
    "completed": {"crystallized"},
    "crystallized": set(),
}

ALLOWED_CONTEXT_FEEDBACK = (
    "used",
    "reinforced",
    "ignored",
)

PRIORITY_BUCKET_ORDER = {
    "reinforced": 0,
    "used": 1,
    "neutral": 2,
    "ignored": 3,
}


def create_task_record(goal: str, crystallization_targets: list[str] | None = None) -> dict:
    return {
        "goal": goal,
        "status": "formed",
        "outputs": [],
        "decisions": [],
        "signals": [],
        "crystallization_targets": crystallization_targets or [],
    }


def transition_task_status(task: dict, next_status: str) -> dict:
    current_status = task["status"]
    if next_status not in ALLOWED_STATUSES:
        raise ValueError(f"Unknown status: {next_status}")
    if next_status not in ALLOWED_TRANSITIONS[current_status]:
        raise ValueError(f"Invalid transition: {current_status} -> {next_status}")

    updated = deepcopy(task)
    updated["status"] = next_status
    return updated


def append_task_output(task: dict, output: str) -> dict:
    updated = deepcopy(task)
    updated["outputs"] = [*updated["outputs"], output]
    return updated


def append_task_decision(task: dict, decision: str) -> dict:
    updated = deepcopy(task)
    updated["decisions"] = [*updated["decisions"], decision]
    return updated


def append_task_signal(task: dict, signal: dict) -> dict:
    updated = deepcopy(task)
    updated["signals"] = [*updated["signals"], signal]
    return updated


def build_task_completion_record(task: dict) -> dict:
    if task["status"] != "completed":
        raise ValueError("Task must be completed before building handoff record")

    return {
        "goal": task["goal"],
        "status": task["status"],
        "outputs": deepcopy(task["outputs"]),
        "decisions": deepcopy(task["decisions"]),
        "signals": deepcopy(task["signals"]),
        "crystallization_targets": deepcopy(task["crystallization_targets"]),
        "is_asset": False,
    }


def resolve_priority_bucket(record: dict) -> str:
    feedback_state = record.get("feedback_state")
    if not feedback_state:
        return "neutral"

    last_feedback = feedback_state.get("last_feedback")
    if last_feedback in PRIORITY_BUCKET_ORDER:
        return last_feedback
    return "neutral"



def resolve_bucket_count(record: dict, bucket: str) -> int:
    if bucket == "neutral":
        return 0
    feedback_state = record.get("feedback_state") or {}
    return feedback_state.get(bucket, 0)



def select_registry_context(registry_view: dict) -> dict:
    selected = {}
    for family in ("memory", "playbook", "skill"):
        ordered_records = []
        for index, record in enumerate(registry_view.get(family, [])):
            bucket = resolve_priority_bucket(record)
            ordered_records = [
                *ordered_records,
                (
                    PRIORITY_BUCKET_ORDER[bucket],
                    -resolve_bucket_count(record, bucket),
                    index,
                    {
                        **deepcopy(record),
                        "selection_metadata": {
                            "priority_bucket": bucket,
                        },
                    },
                ),
            ]
        ordered_records.sort(key=lambda item: (item[0], item[1], item[2]))
        selected[family] = [item[3] for item in ordered_records]
    return selected



def attach_registry_context(task: dict, registry_view: dict) -> dict:
    updated = deepcopy(task)
    selected_context = select_registry_context(registry_view)
    updated["context"] = {
        "memory": deepcopy(selected_context.get("memory", [])),
        "playbook": deepcopy(selected_context.get("playbook", [])),
        "skill": deepcopy(selected_context.get("skill", [])),
    }
    return updated


def build_context_feedback_signals(task: dict, feedback_items: list[dict]) -> list[dict]:
    signals = []
    for item in feedback_items:
        if item["feedback"] not in ALLOWED_CONTEXT_FEEDBACK:
            raise ValueError(f"Unknown context feedback: {item['feedback']}")
        signals = [
            *signals,
            {
                "kind": "context_feedback",
                "value": {
                    "asset_family": item["asset_family"],
                    "asset_key": item["asset_key"],
                    "feedback": item["feedback"],
                },
                "source": "task_context_consumption",
                "status": "observed",
            },
        ]
    return signals


def get_task_runtime_hooks() -> dict[str, str]:
    return {
        "on_task_formed": "reserved",
        "on_task_decision": "reserved",
        "on_task_completed": "reserved",
    }
