import json
import subprocess
from pathlib import Path

import pytest

from tools.scripts.lib.task_runtime import (
    append_task_decision,
    append_task_output,
    append_task_signal,
    build_task_completion_record,
    create_task_record,
    get_task_runtime_hooks,
    transition_task_status,
)


def test_create_task_record_uses_phase1_core_fields() -> None:
    task = create_task_record(
        goal="Draft target architecture spec",
        crystallization_targets=["memory"],
    )

    assert task["goal"] == "Draft target architecture spec"
    assert task["status"] == "formed"
    assert task["outputs"] == []
    assert task["decisions"] == []
    assert task["signals"] == []
    assert task["crystallization_targets"] == ["memory"]


def test_transition_task_status_enforces_completed_not_crystallized() -> None:
    task = create_task_record(goal="Finish report")
    running = transition_task_status(task, "running")
    completed = transition_task_status(running, "completed")

    assert completed["status"] == "completed"
    assert completed["status"] != "crystallized"


def test_transition_rejects_unknown_status() -> None:
    task = create_task_record(goal="Plan roadmap")

    with pytest.raises(ValueError):
        transition_task_status(task, "unknown")


def test_transition_rejects_skip_from_formed_to_completed() -> None:
    task = create_task_record(goal="Plan roadmap")

    with pytest.raises(ValueError):
        transition_task_status(task, "completed")


def test_runtime_record_accumulates_outputs_decisions_and_signals() -> None:
    task = create_task_record(goal="Write implementation plan")
    task = transition_task_status(task, "running")
    task = append_task_output(task, "plan.md")
    task = append_task_decision(task, "Use architecture-first rollout")
    task = append_task_signal(task, {"kind": "candidate", "value": "user prefers terse approval loop"})

    assert task["outputs"] == ["plan.md"]
    assert task["decisions"] == ["Use architecture-first rollout"]
    assert task["signals"] == [{"kind": "candidate", "value": "user prefers terse approval loop"}]


def test_build_completion_record_exposes_phase1_handoff_contract() -> None:
    task = create_task_record(
        goal="Draft roadmap",
        crystallization_targets=["playbook"],
    )
    task = transition_task_status(task, "running")
    task = append_task_output(task, "roadmap.md")
    task = append_task_decision(task, "Phase 1 focuses on runtime spine")
    task = append_task_signal(task, {"kind": "observed", "value": "repeatable planning workflow"})
    task = transition_task_status(task, "completed")

    completion = build_task_completion_record(task)

    assert completion == {
        "goal": "Draft roadmap",
        "status": "completed",
        "outputs": ["roadmap.md"],
        "decisions": ["Phase 1 focuses on runtime spine"],
        "signals": [{"kind": "observed", "value": "repeatable planning workflow"}],
        "crystallization_targets": ["playbook"],
        "is_asset": False,
    }


def test_task_runtime_exposes_phase2_and_phase3_hook_points() -> None:
    hooks = get_task_runtime_hooks()

    assert hooks == {
        "on_task_formed": "reserved",
        "on_task_decision": "reserved",
        "on_task_completed": "reserved",
    }


def test_task_runtime_cli_creates_task_record(tmp_path: Path) -> None:
    output_path = tmp_path / "task.json"

    result = subprocess.run(
        [
            "python3",
            "agent-trace/tools/scripts/task-runtime.py",
            "create",
            "--goal",
            "Draft implementation plan",
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[5],
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8"))["status"] == "formed"
