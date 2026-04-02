from __future__ import annotations

from copy import deepcopy

ASSET_FAMILY_BY_SIGNAL_KIND = {
    "preference": "memory",
    "habit": "memory",
    "workflow": "playbook",
    "capability": "skill",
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
