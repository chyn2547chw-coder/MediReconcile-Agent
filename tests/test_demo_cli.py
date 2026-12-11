"""Integration test for the local synthetic-demo command."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DemoCliTests(unittest.TestCase):
    def test_default_synthetic_input_runs_and_writes_final_report(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory) / "demo-output"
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
            self.assertIn("Pipeline status:", completed.stdout)
            self.assertTrue((output_dir / "pipeline_result.json").is_file())
            self.assertTrue((output_dir / "final_report.json").is_file())
            self.assertTrue((output_dir / "final_report.md").is_file())

            result = json.loads(
                (output_dir / "pipeline_result.json").read_text(encoding="utf-8")
            )
            report = json.loads(
                (output_dir / "final_report.json").read_text(encoding="utf-8")
            )
            self.assertEqual(len(result["stages"]), 10)
            self.assertTrue(
                all(stage["status"] not in {"FAIL", "BLOCKED", "NOT_RUN"}
                    for stage in result["stages"]),
                msg=str(result["stages"]),
            )
            self.assertEqual(report["approval_status"], "not_approved")
            self.assertTrue(report["requires_pharmacist_review"])
            self.assertIn("Medication Reconciliation Report",
                          (output_dir / "final_report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
