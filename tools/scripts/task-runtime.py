#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.scripts.lib.task_assets import (
    apply_feedback_writeback_to_registry,
    build_asset_registry_record,
    build_feedback_writeback_signals,
    build_promotion_draft,
    crystallize_promotion_draft,
)
from tools.scripts.lib.task_compaction import build_light_compaction_summary
from tools.scripts.lib.task_runtime import (
    attach_registry_context,
    build_context_feedback_signals,
    create_task_record,
)
from tools.scripts.lib.task_trace import build_trace_from_completion_record


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    create_parser = subparsers.add_parser("create")
    create_parser.add_argument("--goal", required=True)
    create_parser.add_argument("--output", required=True)

    build_trace_parser = subparsers.add_parser("build-trace")
    build_trace_parser.add_argument("--input", required=True)
    build_trace_parser.add_argument("--output", required=True)

    compact_light_parser = subparsers.add_parser("compact-light")
    compact_light_parser.add_argument("--input", required=True)
    compact_light_parser.add_argument("--output", required=True)

    promote_asset_parser = subparsers.add_parser("promote-asset")
    promote_asset_parser.add_argument("--input", required=True)
    promote_asset_parser.add_argument("--output", required=True)

    consume_assets_parser = subparsers.add_parser("consume-assets")
    consume_assets_parser.add_argument("--task", required=True)
    consume_assets_parser.add_argument("--registry", required=True)
    consume_assets_parser.add_argument("--output", required=True)

    emit_feedback_parser = subparsers.add_parser("emit-feedback")
    emit_feedback_parser.add_argument("--task", required=True)
    emit_feedback_parser.add_argument("--feedback", required=True)
    emit_feedback_parser.add_argument("--output", required=True)

    apply_feedback_policy_parser = subparsers.add_parser("apply-feedback-policy")
    apply_feedback_policy_parser.add_argument("--feedback-signals", required=True)
    apply_feedback_policy_parser.add_argument("--registry", required=True)
    apply_feedback_policy_parser.add_argument("--signals-output", required=True)
    apply_feedback_policy_parser.add_argument("--registry-output", required=True)

    args = parser.parse_args()
    if args.command == "create":
        task = create_task_record(goal=args.goal)
        Path(args.output).write_text(
            json.dumps(task, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "build-trace":
        completion = json.loads(Path(args.input).read_text(encoding="utf-8"))
        trace = build_trace_from_completion_record(completion)
        Path(args.output).write_text(
            json.dumps(trace, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "compact-light":
        completion = json.loads(Path(args.input).read_text(encoding="utf-8"))
        summary = build_light_compaction_summary(completion)
        Path(args.output).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "promote-asset":
        signal = json.loads(Path(args.input).read_text(encoding="utf-8"))
        draft = build_promotion_draft(signal)
        asset = crystallize_promotion_draft(draft)
        record = build_asset_registry_record(asset)
        Path(args.output).write_text(
            json.dumps(record, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "consume-assets":
        task = json.loads(Path(args.task).read_text(encoding="utf-8"))
        registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
        enriched = attach_registry_context(task, registry)
        Path(args.output).write_text(
            json.dumps(enriched, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "emit-feedback":
        task = json.loads(Path(args.task).read_text(encoding="utf-8"))
        feedback_items = json.loads(Path(args.feedback).read_text(encoding="utf-8"))
        signals = build_context_feedback_signals(task, feedback_items)
        Path(args.output).write_text(
            json.dumps(signals, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.command == "apply-feedback-policy":
        feedback_signals = json.loads(Path(args.feedback_signals).read_text(encoding="utf-8"))
        registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
        writeback_signals = build_feedback_writeback_signals(feedback_signals)
        updated_registry = apply_feedback_writeback_to_registry(registry, writeback_signals)
        Path(args.signals_output).write_text(
            json.dumps(writeback_signals, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        Path(args.registry_output).write_text(
            json.dumps(updated_registry, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
