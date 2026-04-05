import json
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
WORKSPACE_ROOT = PROJECT_ROOT.parent.parent

import pytest

from tools.scripts.lib.task_assets import (
    apply_feedback_writeback_to_registry,
    build_feedback_writeback_signals,
)
from tools.scripts.lib.schedule_report import build_schedule_rows
from tools.scripts.lib.task_runtime import (
    append_task_decision,
    append_task_output,
    append_task_signal,
    attach_registry_context,
    build_context_feedback_signals,
    build_task_completion_record,
    create_task_record,
    get_task_runtime_hooks,
    select_registry_context,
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


def test_attach_registry_context_adds_stable_context_projection() -> None:
    task = create_task_record(goal="Plan next phase")
    registry_view = {
        "memory": [{"asset_key": "按推荐默认推进", "content": "按推荐默认推进"}],
        "playbook": [{"asset_key": "先补 memory 再开下一 phase", "content": "先补 memory 再开下一 phase"}],
        "skill": [{"asset_key": "weekly-report", "content": "weekly-report"}],
    }

    enriched = attach_registry_context(task, registry_view)

    assert enriched["context"] == {
        "memory": [{"asset_key": "按推荐默认推进", "content": "按推荐默认推进", "selection_metadata": {"priority_bucket": "neutral"}}],
        "playbook": [{"asset_key": "先补 memory 再开下一 phase", "content": "先补 memory 再开下一 phase", "selection_metadata": {"priority_bucket": "neutral"}}],
        "skill": [{"asset_key": "weekly-report", "content": "weekly-report", "selection_metadata": {"priority_bucket": "neutral"}}],
    }


def test_attach_registry_context_fills_missing_families_with_empty_lists() -> None:
    task = create_task_record(goal="Use registry context")

    enriched = attach_registry_context(task, {"memory": [{"asset_key": "pref", "content": "pref"}]})

    assert enriched["context"] == {
        "memory": [{"asset_key": "pref", "content": "pref", "selection_metadata": {"priority_bucket": "neutral"}}],
        "playbook": [],
        "skill": [],
    }


def test_attach_registry_context_does_not_mutate_inputs() -> None:
    task = create_task_record(goal="Use registry context")
    registry_view = {
        "memory": [{"asset_key": "pref", "content": "pref"}],
        "playbook": [],
        "skill": [],
    }

    enriched = attach_registry_context(task, registry_view)

    assert "context" not in task
    assert registry_view == {
        "memory": [{"asset_key": "pref", "content": "pref"}],
        "playbook": [],
        "skill": [],
    }
    assert enriched is not task



def test_attach_registry_context_preserves_feedback_state() -> None:
    task = create_task_record(goal="Use registry context")
    registry_view = {
        "memory": [
            {
                "asset_key": "pref",
                "content": "pref",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }

    enriched = attach_registry_context(task, registry_view)

    assert enriched["context"] == {
        "memory": [
            {
                "asset_key": "pref",
                "content": "pref",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
                "selection_metadata": {
                    "priority_bucket": "used",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }
    assert enriched["context"]["memory"][0] is not registry_view["memory"][0]



def test_select_registry_context_orders_by_feedback_bucket() -> None:
    registry_view = {
        "memory": [
            {
                "asset_key": "neutral-item",
                "content": "neutral-item",
            },
            {
                "asset_key": "ignored-item",
                "content": "ignored-item",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 0,
                    "ignored": 1,
                    "last_feedback": "ignored",
                },
            },
            {
                "asset_key": "reinforced-item",
                "content": "reinforced-item",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 2,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            },
            {
                "asset_key": "used-item",
                "content": "used-item",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            },
        ],
        "playbook": [],
        "skill": [],
    }

    selected = select_registry_context(registry_view)

    assert [item["asset_key"] for item in selected["memory"]] == [
        "reinforced-item",
        "used-item",
        "neutral-item",
        "ignored-item",
    ]
    assert [item["selection_metadata"]["priority_bucket"] for item in selected["memory"]] == [
        "reinforced",
        "used",
        "neutral",
        "ignored",
    ]



def test_select_registry_context_breaks_ties_by_count_then_original_order() -> None:
    registry_view = {
        "memory": [
            {
                "asset_key": "used-low",
                "content": "used-low",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            },
            {
                "asset_key": "used-high",
                "content": "used-high",
                "feedback_state": {
                    "used": 3,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            },
            {
                "asset_key": "used-high-later",
                "content": "used-high-later",
                "feedback_state": {
                    "used": 3,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            },
        ],
        "playbook": [],
        "skill": [],
    }

    selected = select_registry_context(registry_view)

    assert [item["asset_key"] for item in selected["memory"]] == [
        "used-high",
        "used-high-later",
        "used-low",
    ]



def test_select_registry_context_does_not_mutate_inputs() -> None:
    registry_view = {
        "memory": [
            {
                "asset_key": "pref",
                "content": "pref",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 1,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }

    selected = select_registry_context(registry_view)

    assert registry_view == {
        "memory": [
            {
                "asset_key": "pref",
                "content": "pref",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 1,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }
    assert selected["memory"][0] is not registry_view["memory"][0]



def test_attach_registry_context_orders_memory_family_by_feedback_state() -> None:
    task = create_task_record(goal="Use ordered context")
    registry_view = {
        "memory": [
            {
                "asset_key": "neutral-item",
                "content": "neutral-item",
            },
            {
                "asset_key": "reinforced-item",
                "content": "reinforced-item",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 1,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            },
            {
                "asset_key": "ignored-item",
                "content": "ignored-item",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 0,
                    "ignored": 1,
                    "last_feedback": "ignored",
                },
            },
        ],
        "playbook": [],
        "skill": [],
    }

    enriched = attach_registry_context(task, registry_view)

    assert [item["asset_key"] for item in enriched["context"]["memory"]] == [
        "reinforced-item",
        "neutral-item",
        "ignored-item",
    ]



def test_attach_registry_context_adds_priority_bucket_metadata() -> None:
    task = create_task_record(goal="Use ordered context")
    registry_view = {
        "memory": [
            {
                "asset_key": "pref",
                "content": "pref",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }

    enriched = attach_registry_context(task, registry_view)

    assert enriched["context"]["memory"] == [
        {
            "asset_key": "pref",
            "content": "pref",
            "feedback_state": {
                "used": 1,
                "reinforced": 0,
                "ignored": 0,
                "last_feedback": "used",
            },
            "selection_metadata": {
                "priority_bucket": "used",
            },
        }
    ]



def test_attach_registry_context_preserves_family_shape_without_filtering() -> None:
    task = create_task_record(goal="Use ordered context")
    registry_view = {
        "memory": [{"asset_key": "m1", "content": "m1"}],
        "playbook": [{"asset_key": "p1", "content": "p1"}],
        "skill": [{"asset_key": "s1", "content": "s1"}],
    }

    enriched = attach_registry_context(task, registry_view)

    assert enriched["context"] == {
        "memory": [
            {
                "asset_key": "m1",
                "content": "m1",
                "selection_metadata": {"priority_bucket": "neutral"},
            }
        ],
        "playbook": [
            {
                "asset_key": "p1",
                "content": "p1",
                "selection_metadata": {"priority_bucket": "neutral"},
            }
        ],
        "skill": [
            {
                "asset_key": "s1",
                "content": "s1",
                "selection_metadata": {"priority_bucket": "neutral"},
            }
        ],
    }


def test_build_context_feedback_signals_emits_standard_signal_shape() -> None:
    task = create_task_record(goal="Use context feedback")
    feedback_items = [
        {
            "asset_family": "memory",
            "asset_key": "按推荐默认推进",
            "feedback": "reinforced",
        }
    ]

    signals = build_context_feedback_signals(task, feedback_items)

    assert signals == [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "feedback": "reinforced",
            },
            "source": "task_context_consumption",
            "status": "observed",
        }
    ]



def test_build_context_feedback_signals_supports_multiple_feedback_items() -> None:
    task = create_task_record(goal="Use context feedback")
    feedback_items = [
        {"asset_family": "memory", "asset_key": "pref", "feedback": "used"},
        {"asset_family": "skill", "asset_key": "weekly-report", "feedback": "ignored"},
    ]

    signals = build_context_feedback_signals(task, feedback_items)

    assert len(signals) == 2
    assert signals[0]["kind"] == "context_feedback"
    assert signals[1]["value"]["feedback"] == "ignored"



def test_build_context_feedback_signals_rejects_unknown_feedback_type() -> None:
    task = create_task_record(goal="Use context feedback")

    with pytest.raises(ValueError):
        build_context_feedback_signals(
            task,
            [{"asset_family": "memory", "asset_key": "pref", "feedback": "stale"}],
        )



def test_build_context_feedback_signals_does_not_mutate_inputs() -> None:
    task = create_task_record(goal="Use context feedback")
    feedback_items = [{"asset_family": "memory", "asset_key": "pref", "feedback": "used"}]

    signals = build_context_feedback_signals(task, feedback_items)

    assert task == create_task_record(goal="Use context feedback")
    assert feedback_items == [{"asset_family": "memory", "asset_key": "pref", "feedback": "used"}]
    assert signals[0]["value"] is not feedback_items[0]



def test_task_runtime_cli_creates_task_record(tmp_path: Path) -> None:
    output_path = tmp_path / "task.json"

    result = subprocess.run(
        [
            "python3",
            str(PROJECT_ROOT / "tools/scripts/task-runtime.py"),
            "create",
            "--goal",
            "Draft implementation plan",
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8"))["status"] == "formed"


def test_task_runtime_cli_consumes_registry_assets(tmp_path: Path) -> None:
    task_path = tmp_path / "task.json"
    registry_path = tmp_path / "registry.json"
    output_path = tmp_path / "enriched-task.json"

    task_path.write_text(
        json.dumps(create_task_record(goal="Plan next phase"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    registry_path.write_text(
        json.dumps(
            {
                "memory": [{"asset_key": "pref", "content": "pref"}],
                "playbook": [],
                "skill": [{"asset_key": "weekly-report", "content": "weekly-report"}],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            str(PROJECT_ROOT / "tools/scripts/task-runtime.py"),
            "consume-assets",
            "--task",
            str(task_path),
            "--registry",
            str(registry_path),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8"))["context"] == {
        "memory": [{"asset_key": "pref", "content": "pref", "selection_metadata": {"priority_bucket": "neutral"}}],
        "playbook": [],
        "skill": [{"asset_key": "weekly-report", "content": "weekly-report", "selection_metadata": {"priority_bucket": "neutral"}}],
    }


def test_task_runtime_cli_emits_context_feedback_signals(tmp_path: Path) -> None:
    task_path = tmp_path / "task.json"
    feedback_path = tmp_path / "feedback.json"
    output_path = tmp_path / "feedback-signals.json"

    task = create_task_record(goal="Use context feedback")
    task["context"] = {
        "memory": [{"asset_key": "pref", "content": "pref"}],
        "playbook": [],
        "skill": [],
    }
    task_path.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    feedback_path.write_text(
        json.dumps(
            [{"asset_family": "memory", "asset_key": "pref", "feedback": "reinforced"}],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            str(PROJECT_ROOT / "tools/scripts/task-runtime.py"),
            "emit-feedback",
            "--task",
            str(task_path),
            "--feedback",
            str(feedback_path),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8")) == [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "reinforced",
            },
            "source": "task_context_consumption",
            "status": "observed",
        }
    ]



def test_task_runtime_cli_applies_feedback_policy(tmp_path: Path) -> None:
    feedback_signals_path = tmp_path / "feedback-signals.json"
    registry_path = tmp_path / "registry.json"
    signals_output_path = tmp_path / "writeback-signals.json"
    registry_output_path = tmp_path / "updated-registry.json"

    feedback_signals_path.write_text(
        json.dumps(
            [
                {
                    "kind": "context_feedback",
                    "value": {
                        "asset_family": "memory",
                        "asset_key": "pref",
                        "feedback": "reinforced",
                    },
                    "source": "task_context_consumption",
                    "status": "observed",
                }
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    registry_path.write_text(
        json.dumps(
            {
                "memory": [
                    {
                        "asset_family": "memory",
                        "asset_key": "pref",
                        "status": "active",
                        "source_kind": "preference",
                        "content": "pref",
                    }
                ],
                "playbook": [],
                "skill": [],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            str(PROJECT_ROOT / "tools/scripts/task-runtime.py"),
            "apply-feedback-policy",
            "--feedback-signals",
            str(feedback_signals_path),
            "--registry",
            str(registry_path),
            "--signals-output",
            str(signals_output_path),
            "--registry-output",
            str(registry_output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    assert result.returncode == 0
    assert json.loads(signals_output_path.read_text(encoding="utf-8")) == [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "reinforced",
                "action": "reinforce",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        }
    ]
    assert json.loads(registry_output_path.read_text(encoding="utf-8")) == {
        "memory": [
            {
                "asset_family": "memory",
                "asset_key": "pref",
                "status": "active",
                "source_kind": "preference",
                "content": "pref",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 1,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            }
        ],
        "playbook": [],
        "skill": [],
    }



def test_phase7_writeback_changes_next_attached_context_order() -> None:
    registry_view = {
        "memory": [
            {
                "asset_family": "memory",
                "asset_key": "neutral-item",
                "status": "active",
                "source_kind": "preference",
                "content": "neutral-item",
            },
            {
                "asset_family": "memory",
                "asset_key": "promoted-item",
                "status": "active",
                "source_kind": "preference",
                "content": "promoted-item",
            },
            {
                "asset_family": "memory",
                "asset_key": "demoted-item",
                "status": "active",
                "source_kind": "preference",
                "content": "demoted-item",
            },
        ],
        "playbook": [],
        "skill": [],
    }
    feedback_signals = [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "promoted-item",
                "feedback": "reinforced",
            },
            "source": "task_context_consumption",
            "status": "observed",
        },
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "demoted-item",
                "feedback": "ignored",
            },
            "source": "task_context_consumption",
            "status": "observed",
        },
    ]

    writeback_signals = build_feedback_writeback_signals(feedback_signals)
    updated_registry = apply_feedback_writeback_to_registry(registry_view, writeback_signals)
    next_task = attach_registry_context(create_task_record(goal="Next task"), updated_registry)

    assert [item["asset_key"] for item in next_task["context"]["memory"]] == [
        "promoted-item",
        "neutral-item",
        "demoted-item",
    ]
    assert [item["selection_metadata"]["priority_bucket"] for item in next_task["context"]["memory"]] == [
        "reinforced",
        "neutral",
        "ignored",
    ]


def test_task_sh_usage_mentions_consume_assets_helper() -> None:
    result = subprocess.run(
        ["bash", str(PROJECT_ROOT / "tools/scripts/task.sh")],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    combined = result.stdout + result.stderr

    assert "consume helper" in combined
    assert "task-runtime.py consume-assets" in combined



def test_task_sh_usage_mentions_emit_feedback_helper() -> None:
    result = subprocess.run(
        ["bash", str(PROJECT_ROOT / "tools/scripts/task.sh")],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    combined = result.stdout + result.stderr

    assert "feedback helper" in combined
    assert "task-runtime.py emit-feedback" in combined



def test_build_schedule_rows_keeps_datetime_range_and_notes_columns() -> None:
    schedule_lines = [
        "| 日期 | 事件 | 地点 | 提醒日 | 状态 | 备注 |",
        "|------|------|------|--------|------|------|",
        "| 2026-03-24 15:00 | 取设备（联系人：alex） | 示例大学 | 2026-03-24 | ⏭ 已过 | — |",
        "| 2026-04-07~11 | 外地出差 | 示例城市 | 2026-04-06 | 待 | 确认行程/住宿 |",
    ]

    rows = build_schedule_rows(schedule_lines, today="2026-04-03", days_back=14)

    assert rows == [
        ("2026-03-24 15:00", "取设备（联系人：alex）", "示例大学", "2026-03-24", "⏭ 已过", "—"),
        ("2026-04-07~11", "外地出差", "示例城市", "2026-04-06", "待", "确认行程/住宿"),
    ]



def test_build_schedule_rows_marks_today_on_reminder_date() -> None:
    schedule_lines = [
        "| 日期 | 事件 | 地点 | 提醒日 | 状态 | 备注 |",
        "|------|------|------|--------|------|------|",
        "| 2026-04-07~11 | 外地出差 | 示例城市 | 2026-04-03 | 待 | 确认行程/住宿 |",
    ]

    rows = build_schedule_rows(schedule_lines, today="2026-04-03", days_back=14)

    assert rows == [
        ("2026-04-07~11", "外地出差", "示例城市", "⚠️ 今日", "待", "确认行程/住宿"),
    ]



def test_task_sh_usage_mentions_feedback_policy_helper() -> None:
    result = subprocess.run(
        ["bash", str(PROJECT_ROOT / "tools/scripts/task.sh")],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(WORKSPACE_ROOT),
    )

    combined = result.stdout + result.stderr

    assert "policy helper" in combined
    assert "task-runtime.py apply-feedback-policy" in combined
