from __future__ import annotations

from copy import deepcopy

ASSET_FAMILY_BY_SIGNAL_KIND = {
    "preference": "memory",
    "habit": "memory",
    "workflow": "playbook",
    "capability": "skill",
}

FEEDBACK_WRITEBACK_ACTIONS = {
    "used": "retain",
    "reinforced": "reinforce",
    "ignored": "keep_visible",
}

DEFAULT_FEEDBACK_STATE = {
    "used": 0,
    "reinforced": 0,
    "ignored": 0,
    "last_feedback": None,
}


def resolve_asset_family(signal_kind: str) -> str:
    return ASSET_FAMILY_BY_SIGNAL_KIND[signal_kind]


def build_promotion_draft(signal: dict) -> dict:
    if signal["status"] != "confirmed":
        raise ValueError("Promotion draft requires a confirmed signal")

    return {
        "asset_family": resolve_asset_family(signal["kind"]),
        "status": "draft",
        "source_signal": deepcopy(signal),
        "content": signal["value"],
        "is_asset": False,
    }


def crystallize_promotion_draft(draft: dict) -> dict:
    if draft["status"] != "draft":
        raise ValueError("Only draft promotion records can be crystallized")

    asset = deepcopy(draft)
    asset["status"] = "crystallized"
    asset["is_asset"] = True
    return asset


def build_asset_registry_record(asset: dict) -> dict:
    if asset["status"] != "crystallized" or asset["is_asset"] is not True:
        raise ValueError("Registry records require a crystallized asset")

    return {
        "asset_family": asset["asset_family"],
        "asset_key": asset["content"],
        "status": "active",
        "source_kind": asset["source_signal"]["kind"],
        "content": asset["content"],
    }


def build_registry_view(assets: list[dict]) -> dict[str, list[dict]]:
    view = {
        "memory": [],
        "playbook": [],
        "skill": [],
    }
    for asset in assets:
        record = build_asset_registry_record(asset)
        family = record["asset_family"]
        view[family] = [*view[family], record]
    return view



def build_feedback_writeback_signals(feedback_signals: list[dict]) -> list[dict]:
    results = []
    for signal in feedback_signals:
        feedback = signal["value"]["feedback"]
        if feedback not in FEEDBACK_WRITEBACK_ACTIONS:
            raise ValueError(f"Unknown context feedback: {feedback}")
        results = [
            *results,
            {
                "kind": "feedback_writeback",
                "value": {
                    "asset_family": signal["value"]["asset_family"],
                    "asset_key": signal["value"]["asset_key"],
                    "feedback": feedback,
                    "action": FEEDBACK_WRITEBACK_ACTIONS[feedback],
                },
                "source": "context_feedback_policy",
                "status": "observed",
            },
        ]
    return results



def apply_feedback_writeback_to_registry(registry_view: dict, writeback_signals: list[dict]) -> dict:
    updated_view = deepcopy(registry_view)

    for signal in writeback_signals:
        feedback = signal["value"]["feedback"]
        if feedback not in FEEDBACK_WRITEBACK_ACTIONS:
            raise ValueError(f"Unknown context feedback: {feedback}")

        family = signal["value"]["asset_family"]
        asset_key = signal["value"]["asset_key"]
        records = updated_view[family]

        match_index = next(
            (index for index, record in enumerate(records) if record["asset_key"] == asset_key),
            None,
        )
        if match_index is None:
            raise ValueError(f"Missing registry record for {family}:{asset_key}")

        record = records[match_index]
        feedback_state = {
            **DEFAULT_FEEDBACK_STATE,
            **deepcopy(record.get("feedback_state", {})),
        }
        feedback_state[feedback] = feedback_state[feedback] + 1
        feedback_state["last_feedback"] = feedback

        records[match_index] = {
            **record,
            "feedback_state": feedback_state,
        }

    return updated_view
