#!/usr/bin/env python3
"""Run the ten-stage MediReconcile-Agent pipeline from a JSON input file.

This runner accepts already extracted medication candidates. It does not perform
PDF/image OCR or connect to a drug-interaction database.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.medireconcile import render_report_markdown, run_pipeline  # noqa: E402
from src.medireconcile.orchestrator import BLOCKED, FAIL, NOT_RUN  # noqa: E402


def load_input(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        payload = json.load(stream)
    if not isinstance(payload, dict):
        raise ValueError("Input JSON root must be an object.")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run MediReconcile-Agent with a JSON file containing supplied metadata and medication candidates."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "examples" / "synthetic_input.json",
        help="Path to input JSON (default: examples/synthetic_input.json).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "output",
        help="Directory for pipeline_result.json, final_report.json, and final_report.md.",
    )
    parser.add_argument(
        "--run-id",
        default=None,
        help="Optional run ID; defaults to run_id in the input or a demo identifier.",
    )
    args = parser.parse_args()

    input_path = args.input if args.input.is_absolute() else (Path.cwd() / args.input).resolve()
    output_dir = args.output_dir if args.output_dir.is_absolute() else (Path.cwd() / args.output_dir).resolve()

    try:
        initial_input = load_input(input_path)
        run_id = args.run_id or initial_input.get("run_id") or "medireconcile-manual-run"
        result = run_pipeline(initial_input, run_id=str(run_id))
        output_dir.mkdir(parents=True, exist_ok=True)

        pipeline_path = output_dir / "pipeline_result.json"
        pipeline_path.write_text(
            json.dumps(result.to_dict(), ensure_ascii=False, indent=2, default=str) + "\\n",
            encoding="utf-8",
        )
        print(f"Pipeline status: {result.status}")
        for stage in result.stages:
            print(f"{stage.stage_id} | {stage.status} | {stage.name}")
            for error in stage.errors:
                print(f"  ERROR: {error}")
            for note in stage.notes:
                print(f"  NOTE: {note}")

        report = result.outputs.get("final_report")
        if isinstance(report, dict):
            report_json_path = output_dir / "final_report.json"
            report_md_path = output_dir / "final_report.md"
            report_json_path.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\\n",
                encoding="utf-8",
            )
            report_md_path.write_text(render_report_markdown(report), encoding="utf-8")
            print(f"Final report JSON: {report_json_path}")
            print(f"Final report Markdown: {report_md_path}")
            print(f"Report status: {report.get('document_status')}")
            print(f"Verification status: {report.get('verification_status')}")
            print("Approval status: not_approved (pharmacist review required)")
        print(f"Full pipeline result: {pipeline_path}")
        print("Reminder: successful execution is not clinical validation. Review all findings with a pharmacist.")

        if any(stage.status in {FAIL, BLOCKED, NOT_RUN} for stage in result.stages):
            return 1
        return 0
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"Could not run pipeline: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
