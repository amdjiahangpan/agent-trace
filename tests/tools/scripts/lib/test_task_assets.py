import json
import subprocess
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[4]

from tools.scripts.lib.task_assets import (
    build_asset_registry_record,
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
