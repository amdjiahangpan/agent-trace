from __future__ import annotations

from copy import deepcopy

from tools.scripts.lib.task_trace import extract_signal_candidates


def build_light_compaction_summary(completion: dict) -> dict:
    if completion["status"] != "completed":
        raise ValueError("Light compaction requires a completed task record")

    return {
        "goal": completion["goal"],
        "status": "compacted",
        "summary_kind": "light_compaction",
        "outputs": deepcopy(completion["outputs"]),
        "decisions": deepcopy(completion["decisions"]),
        "signal_candidates": extract_signal_candidates(completion),
        "crystallization_targets": deepcopy(completion["crystallization_targets"]),
        "is_asset": False,
    }
