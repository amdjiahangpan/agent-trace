import json
import subprocess
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[4]

from tools.scripts.lib.task_assets import (
    apply_feedback_writeback_to_registry,
    build_asset_registry_record,
    build_feedback_writeback_signals,
    build_promotion_draft,
    build_registry_view,
    crystallize_promotion_draft,
    resolve_asset_family,
)


def test_build_promotion_draft_routes_confirmed_signal_to_asset_family() -> None:
    signal = {
        "kind": "preference",
        "value": "设计与规划阶段按推荐默认推进",
        "source": "task_completion",
        "status": "confirmed",
    }

    draft = build_promotion_draft(signal)

    assert draft == {
        "asset_family": "memory",
        "status": "draft",
        "source_signal": signal,
        "content": "设计与规划阶段按推荐默认推进",
        "is_asset": False,
    }


def test_resolve_asset_family_maps_supported_signal_kinds() -> None:
    assert resolve_asset_family("preference") == "memory"
    assert resolve_asset_family("workflow") == "playbook"
    assert resolve_asset_family("capability") == "skill"


def test_build_promotion_draft_requires_confirmed_signal() -> None:
    signal = {
        "kind": "workflow",
        "value": "先补 memory 再开下一 phase",
        "source": "task_completion",
        "status": "candidate",
    }

    with pytest.raises(ValueError):
        build_promotion_draft(signal)


def test_crystallize_promotion_draft_marks_asset_boundary() -> None:
    draft = {
        "asset_family": "playbook",
        "status": "draft",
        "source_signal": {
            "kind": "workflow",
            "value": "先补 memory 再开下一 phase",
            "source": "task_completion",
            "status": "confirmed",
        },
        "content": "先补 memory 再开下一 phase",
        "is_asset": False,
    }

    asset = crystallize_promotion_draft(draft)

    assert asset["status"] == "crystallized"
    assert asset["is_asset"] is True
    assert asset["asset_family"] == "playbook"


def test_build_asset_registry_record_from_crystallized_asset() -> None:
    asset = {
        "asset_family": "skill",
        "status": "crystallized",
        "source_signal": {
            "kind": "capability",
            "value": "weekly-report",
            "source": "task_completion",
            "status": "confirmed",
        },
        "content": "weekly-report",
        "is_asset": True,
    }

    record = build_asset_registry_record(asset)

    assert record == {
        "asset_family": "skill",
        "asset_key": "weekly-report",
        "status": "active",
        "source_kind": "capability",
        "content": "weekly-report",
    }


def test_build_registry_view_groups_assets_by_family() -> None:
    assets = [
        {
            "asset_family": "memory",
            "status": "crystallized",
            "source_signal": {
                "kind": "preference",
                "value": "按推荐默认推进",
                "source": "task_completion",
                "status": "confirmed",
            },
            "content": "按推荐默认推进",
            "is_asset": True,
        },
        {
            "asset_family": "skill",
            "status": "crystallized",
            "source_signal": {
                "kind": "capability",
                "value": "weekly-report",
                "source": "task_completion",
                "status": "confirmed",
            },
            "content": "weekly-report",
            "is_asset": True,
        },
    ]

    view = build_registry_view(assets)

    assert view == {
        "memory": [
            {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "status": "active",
                "source_kind": "preference",
                "content": "按推荐默认推进",
            }
        ],
        "playbook": [],
        "skill": [
            {
                "asset_family": "skill",
                "asset_key": "weekly-report",
                "status": "active",
                "source_kind": "capability",
                "content": "weekly-report",
            }
        ],
    }


def test_task_runtime_cli_promotes_confirmed_signal_to_registry_record(tmp_path: Path) -> None:
    input_path = tmp_path / "signal.json"
    output_path = tmp_path / "registry.json"
    input_path.write_text(
        json.dumps(
            {
                "kind": "workflow",
                "value": "先补 memory 再开下一 phase",
                "source": "task_completion",
                "status": "confirmed",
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
            "promote-asset",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT.parent.parent),
    )

    assert result.returncode == 0
    assert json.loads(output_path.read_text(encoding="utf-8")) == {
        "asset_family": "playbook",
        "asset_key": "先补 memory 再开下一 phase",
        "status": "active",
        "source_kind": "workflow",
        "content": "先补 memory 再开下一 phase",
    }



def test_build_feedback_writeback_signals_maps_feedback_to_actions() -> None:
    feedback_signals = [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "feedback": "reinforced",
            },
            "source": "task_context_consumption",
            "status": "observed",
        },
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "skill",
                "asset_key": "weekly-report",
                "feedback": "used",
            },
            "source": "task_context_consumption",
            "status": "observed",
        },
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "playbook",
                "asset_key": "先补 memory 再开下一 phase",
                "feedback": "ignored",
            },
            "source": "task_context_consumption",
            "status": "observed",
        },
    ]

    results = build_feedback_writeback_signals(feedback_signals)

    assert results == [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "feedback": "reinforced",
                "action": "reinforce",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        },
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "skill",
                "asset_key": "weekly-report",
                "feedback": "used",
                "action": "retain",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        },
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "playbook",
                "asset_key": "先补 memory 再开下一 phase",
                "feedback": "ignored",
                "action": "keep_visible",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        },
    ]



def test_build_feedback_writeback_signals_rejects_unknown_feedback_type() -> None:
    with pytest.raises(ValueError):
        build_feedback_writeback_signals(
            [
                {
                    "kind": "context_feedback",
                    "value": {
                        "asset_family": "memory",
                        "asset_key": "pref",
                        "feedback": "stale",
                    },
                    "source": "task_context_consumption",
                    "status": "observed",
                }
            ]
        )



def test_build_feedback_writeback_signals_does_not_mutate_inputs() -> None:
    feedback_signals = [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "used",
            },
            "source": "task_context_consumption",
            "status": "observed",
        }
    ]

    results = build_feedback_writeback_signals(feedback_signals)

    assert feedback_signals == [
        {
            "kind": "context_feedback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "used",
            },
            "source": "task_context_consumption",
            "status": "observed",
        }
    ]
    assert results[0]["value"] is not feedback_signals[0]["value"]



def test_apply_feedback_writeback_to_registry_updates_feedback_state() -> None:
    registry_view = {
        "memory": [
            {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "status": "active",
                "source_kind": "preference",
                "content": "按推荐默认推进",
            }
        ],
        "playbook": [
            {
                "asset_family": "playbook",
                "asset_key": "先补 memory 再开下一 phase",
                "status": "active",
                "source_kind": "workflow",
                "content": "先补 memory 再开下一 phase",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
                },
            }
        ],
        "skill": [],
    }
    writeback_signals = [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "feedback": "reinforced",
                "action": "reinforce",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        },
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "playbook",
                "asset_key": "先补 memory 再开下一 phase",
                "feedback": "ignored",
                "action": "keep_visible",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        },
    ]

    updated = apply_feedback_writeback_to_registry(registry_view, writeback_signals)

    assert updated == {
        "memory": [
            {
                "asset_family": "memory",
                "asset_key": "按推荐默认推进",
                "status": "active",
                "source_kind": "preference",
                "content": "按推荐默认推进",
                "feedback_state": {
                    "used": 0,
                    "reinforced": 1,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            }
        ],
        "playbook": [
            {
                "asset_family": "playbook",
                "asset_key": "先补 memory 再开下一 phase",
                "status": "active",
                "source_kind": "workflow",
                "content": "先补 memory 再开下一 phase",
                "feedback_state": {
                    "used": 1,
                    "reinforced": 0,
                    "ignored": 1,
                    "last_feedback": "ignored",
                },
            }
        ],
        "skill": [],
    }



def test_apply_feedback_writeback_to_registry_rejects_missing_registry_record() -> None:
    registry_view = {
        "memory": [],
        "playbook": [],
        "skill": [],
    }
    writeback_signals = [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "missing",
                "feedback": "used",
                "action": "retain",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        }
    ]

    with pytest.raises(ValueError):
        apply_feedback_writeback_to_registry(registry_view, writeback_signals)



def test_apply_feedback_writeback_to_registry_rejects_unknown_feedback_type() -> None:
    registry_view = {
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
    }
    writeback_signals = [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "stale",
                "action": "retain",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        }
    ]

    with pytest.raises(ValueError):
        apply_feedback_writeback_to_registry(registry_view, writeback_signals)



def test_apply_feedback_writeback_to_registry_does_not_mutate_inputs() -> None:
    registry_view = {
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
    }
    writeback_signals = [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "used",
                "action": "retain",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        }
    ]

    updated = apply_feedback_writeback_to_registry(registry_view, writeback_signals)

    assert registry_view == {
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
    }
    assert writeback_signals == [
        {
            "kind": "feedback_writeback",
            "value": {
                "asset_family": "memory",
                "asset_key": "pref",
                "feedback": "used",
                "action": "retain",
            },
            "source": "context_feedback_policy",
            "status": "observed",
        }
    ]
    assert updated["memory"][0] is not registry_view["memory"][0]
