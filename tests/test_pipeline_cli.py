"""CLI smoke test for the documented synthetic demo command."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PipelineCliTests(unittest.TestCase):
    def test_default_synthetic_input_generates_final_report_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "pipeline-output"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "run_pipeline.py"),
                    "--input",
                    str(ROOT / "examples" / "synthetic_input.json"),
                    "--output-dir",
                    str(output_dir),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(
                completed.returncode,
                0,
                msg=f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}",
            )
            pipeline_path = output_dir / "pipeline_result.json"
            report_json_path = output_dir / "final_report.json"
            report_md_path = output_dir / "final_report.md"
            self.assertTrue(pipeline_path.is_file())
            self.assertTrue(report_json_path.is_file())
            self.assertTrue(report_md_path.is_file())

            pipeline = json.loads(pipeline_path.read_text(encoding="utf-8"))
            report = json.loads(report_json_path.read_text(encoding="utf-8"))
            self.assertEqual(len(pipeline["stages"]), 10)
            self.assertEqual(report["patient_id"], "SYNTHETIC-PATIENT-001")
            self.assertEqual(report["approval_status"], "not_approved")
            self.assertTrue(report["requires_pharmacist_review"])
            self.assertIn("Medication Reconciliation Report", report_md_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
