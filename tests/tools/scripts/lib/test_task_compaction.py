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
from tools.scripts.lib.task_compaction import build_light_compaction_summary


def test_build_light_compaction_summary_from_completion() -> None:
    task = create_task_record(
        goal="Draft compaction design",
        crystallization_targets=["playbook"],
    )
    task = transition_task_status(task, "running")
    task = append_task_output(task, "compaction-design.md")
    task = append_task_decision(task, "Keep light and deep compaction separate")
    task = append_task_signal(task, {"kind": "observed", "value": "repeatable compaction workflow"})
    task = transition_task_status(task, "completed")

    completion = build_task_completion_record(task)
    summary = build_light_compaction_summary(completion)

    assert summary == {
        "goal": "Draft compaction design",
        "status": "compacted",
        "summary_kind": "light_compaction",
        "outputs": ["compaction-design.md"],
        "decisions": ["Keep light and deep compaction separate"],
        "signal_candidates": [
            {
                "kind": "observed",
                "value": "repeatable compaction workflow",
                "source": "task_completion",
                "status": "candidate",
            }
        ],
        "crystallization_targets": ["playbook"],
        "is_asset": False,
    }


def test_light_compaction_requires_completed_input() -> None:
    incomplete = {
        "goal": "Draft compaction design",
        "status": "running",
        "outputs": [],
        "decisions": [],
        "signals": [],
        "crystallization_targets": [],
        "is_asset": False,
    }

    with pytest.raises(ValueError):
        build_light_compaction_summary(incomplete)


def test_light_compaction_summary_marks_draft_summary_not_asset() -> None:
    completion = {
        "goal": "Draft compaction design",
        "status": "completed",
        "outputs": [],
        "decisions": [],
        "signals": [],
        "crystallization_targets": ["memory"],
        "is_asset": False,
    }

    summary = build_light_compaction_summary(completion)

    assert summary["summary_kind"] == "light_compaction"
    assert summary["is_asset"] is False


def test_task_runtime_cli_builds_light_compaction_summary(tmp_path: Path) -> None:
    input_path = tmp_path / "completion.json"
    output_path = tmp_path / "summary.json"
    input_path.write_text(
        json.dumps(
            {
                "goal": "Draft roadmap",
                "status": "completed",
                "outputs": ["roadmap.md"],
                "decisions": ["Keep compaction light first"],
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
            "compact-light",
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
    assert json.loads(output_path.read_text(encoding="utf-8"))["summary_kind"] == "light_compaction"
