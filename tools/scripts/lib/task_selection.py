from __future__ import annotations

from copy import deepcopy

PRIORITY_BUCKET_ORDER = {
    "reinforced": 0,
    "used": 1,
    "neutral": 2,
    "ignored": 3,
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
                            "bucket_count": resolve_bucket_count(record, bucket),
                            "original_index": index,
                        },
                    },
                ),
            ]
        ordered_records.sort(key=lambda item: (item[0], item[1], item[2]))
        selected[family] = [item[3] for item in ordered_records]
    return selected
