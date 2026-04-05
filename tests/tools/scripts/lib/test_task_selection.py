from copy import deepcopy

from tools.scripts.lib.task_selection import select_registry_context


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
    assert [item["selection_metadata"] for item in selected["memory"]] == [
        {
            "priority_bucket": "used",
            "bucket_count": 3,
            "original_index": 1,
        },
        {
            "priority_bucket": "used",
            "bucket_count": 3,
            "original_index": 2,
        },
        {
            "priority_bucket": "used",
            "bucket_count": 1,
            "original_index": 0,
        },
    ]


def test_select_registry_context_exposes_bucket_count_and_original_index() -> None:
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
                    "reinforced": 2,
                    "ignored": 0,
                    "last_feedback": "reinforced",
                },
            },
            {
                "asset_key": "used-item",
                "content": "used-item",
                "feedback_state": {
                    "used": 3,
                    "reinforced": 0,
                    "ignored": 0,
                    "last_feedback": "used",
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

    selected = select_registry_context(registry_view)

    assert [item["selection_metadata"] for item in selected["memory"]] == [
        {
            "priority_bucket": "reinforced",
            "bucket_count": 2,
            "original_index": 1,
        },
        {
            "priority_bucket": "used",
            "bucket_count": 3,
            "original_index": 2,
        },
        {
            "priority_bucket": "neutral",
            "bucket_count": 0,
            "original_index": 0,
        },
        {
            "priority_bucket": "ignored",
            "bucket_count": 1,
            "original_index": 3,
        },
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
    original = deepcopy(registry_view)

    selected = select_registry_context(registry_view)

    assert registry_view == original
    assert selected["memory"][0] is not registry_view["memory"][0]
