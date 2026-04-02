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
    transition_task_status,
)
from tools.scripts.lib.task_trace import (
    build_task_trace_record,
    create_signal_record,
    extract_signal_candidates,
    resolve_trace_level,
    transition_signal_status,
)


def test_build_task_trace_record_from_completed_task() -> None:
    task = create_task_record(goal="Draft phase 2 plan")
    task = transition_task_status(task, "running")
    task = append_task_output(task, "phase2-plan.md")
    task = append_task_decision(task, "Use task-level trace by default")
    task = append_task_signal(task, {"kind": "candidate", "value": "repeated planning flow"})
    task = transition_task_status(task, "completed")

    trace = build_task_trace_record(task)

    assert trace == {
        "goal": "Draft phase 2 plan",
        "status": "completed",
        "trace_level": "task",
        "outputs": ["phase2-plan.md"],
        "decisions": ["Use task-level trace by default"],
        "signals": [{"kind": "candidate", "value": "repeated planning flow"}],
    }


def test_create_signal_record_starts_at_observed() -> None:
    signal = create_signal_record(
        kind="preference",
        value="user prefers architecture-first rollout",
        source="task_trace",
    )

    assert signal == {
        "kind": "preference",
        "value": "user prefers architecture-first rollout",
        "source": "task_trace",
        "status": "observed",
    }


def test_signal_status_transitions_follow_phase2_lifecycle() -> None:
    signal = create_signal_record(
        kind="workflow",
        value="same compact flow appears again",
        source="task_trace",
    )

    candidate = transition_signal_status(signal, "candidate")
    confirmed = transition_signal_status(candidate, "confirmed")

    assert candidate["status"] == "candidate"
    assert confirmed["status"] == "confirmed"


def test_signal_status_rejects_invalid_transition() -> None:
    signal = create_signal_record(
        kind="workflow",
        value="same compact flow appears again",
        source="task_trace",
    )

    with pytest.raises(ValueError):
        transition_signal_status(signal, "crystallized")


def test_extract_signal_candidates_preserves_phase1_boundary() -> None:
    task = create_task_record(goal="Document planning workflow")
    task = transition_task_status(task, "running")
    task = append_task_decision(task, "Keep runtime and assets separate")
    task = append_task_signal(task, {"kind": "observed", "value": "repeatable planning workflow"})
    task = transition_task_status(task, "completed")

    completion = build_task_completion_record(task)
    candidates = extract_signal_candidates(completion)

    assert candidates == [
        {
            "kind": "observed",
            "value": "repeatable planning workflow",
            "source": "task_completion",
            "status": "candidate",
        }
    ]


def test_resolve_trace_level_defaults_to_task() -> None:
    level = resolve_trace_level(
        status="running",
        has_decisions=False,
        has_signals=False,
    )

    assert level == "task"



def test_resolve_trace_level_escalates_when_signal_work_exists() -> None:
    level = resolve_trace_level(
        status="awaiting_confirmation",
        has_decisions=True,
        has_signals=True,
    )

    assert level == "step"


def test_task_runtime_cli_builds_trace_from_completion_file(tmp_path: Path) -> None:
    input_path = tmp_path / "completion.json"
    output_path = tmp_path / "trace.json"
    input_path.write_text(
        json.dumps(
            {
                "goal": "Draft roadmap",
                "status": "completed",
                "outputs": ["roadmap.md"],
                "decisions": ["Use runtime spine first"],
                "signals": [{"kind": "observed", "value": "repeatable planning workflow"}],
                "crystallization_targets": ["playbook"],
                "is_asset": False,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            "agent-trace/tools/scripts/task-runtime.py",
            "build-trace",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[5],
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8"))["trace_level"] == "task"
