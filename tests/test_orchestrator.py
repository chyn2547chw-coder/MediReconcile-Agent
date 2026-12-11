"""Unit tests for the fail-safe pipeline coordinator."""
from __future__ import annotations

import unittest

from src.medireconcile.orchestrator import (
    BLOCKED,
    FAIL,
    NEEDS_REVIEW,
    NOT_RUN,
    PASS,
    STAGES,
    StageOutput,
    run_pipeline,
)


class OrchestratorTests(unittest.TestCase):
    @staticmethod
    def valid_document_inventory():
        return {
            "document_inventory_id": "inventory-test",
            "patient_id": None,
            "encounter_id": None,
            "processed_at": "2026-12-11T00:00:00+00:00",
            "documents": [],
            "overall_status": "no_documents",
            "summary": "No documents supplied for test.",
        }

    def test_missing_handler_blocks_pipeline_without_fabricating_output(self):
        result = run_pipeline({"documents": []}, {}, run_id="test-no-handlers")

        self.assertEqual(result.status, FAIL)
        self.assertEqual(result.stages[0].status, NEEDS_REVIEW)
        self.assertEqual(result.stages[1].status, FAIL)
        self.assertTrue(all(stage.status == NOT_RUN for stage in result.stages[2:]))
        self.assertIn("document_inventory", result.outputs)

    def test_stops_after_first_unconfigured_stage(self):
        handlers = {
            "stage_01": lambda context: StageOutput(
                payload=self.valid_document_inventory(), status=NEEDS_REVIEW,
                notes=["No documents supplied in this unit test."],
            )
        }
        result = run_pipeline({"documents": []}, handlers, run_id="test-blocked-stage-two")

        self.assertEqual(result.status, FAIL)
        self.assertEqual(result.stages[0].status, NEEDS_REVIEW)
        self.assertEqual(result.stages[1].status, FAIL)
        self.assertEqual(result.stages[2].status, NOT_RUN)
        self.assertIn("document_inventory", result.outputs)

    def test_invalid_schema_output_fails_and_stops_downstream(self):
        handlers = {
            "stage_01": lambda context: StageOutput(payload=self.valid_document_inventory()),
            "stage_02": lambda context: StageOutput(payload={"not_a_medication_data_payload": True}),
        }
        result = run_pipeline({"documents": ["synthetic"]}, handlers, run_id="test-invalid-schema")

        self.assertEqual(result.status, FAIL)
        self.assertEqual(result.stages[0].status, PASS)
        self.assertEqual(result.stages[1].status, FAIL)
        self.assertTrue(result.stages[1].errors)
        self.assertEqual(result.stages[2].status, NOT_RUN)
        self.assertNotIn("medication_data", result.outputs)

    def test_handler_exception_is_captured_as_failure(self):
        def broken_handler(context):
            raise RuntimeError("simulated tool outage")

        result = run_pipeline({"documents": []}, {"stage_01": broken_handler}, run_id="test-exception")

        self.assertEqual(result.status, FAIL)
        self.assertEqual(result.stages[0].status, FAIL)
        self.assertIn("simulated tool outage", result.stages[0].errors[0])
        self.assertEqual(result.stages[1].status, NOT_RUN)


    def test_default_pipeline_runs_all_ten_stages_and_builds_final_report(self):
        initial_input = {
            "patient_id": "patient-e2e-001",
            "encounter_id": "encounter-e2e-001",
            "documents": [],
            "medication_candidates": [{
                "record_id": "med-e2e-001",
                "medication": {
                    "medication_name": "Metformin",
                    "strength": "500 mg",
                    "dosage_form": "tablet",
                    "dose": 1,
                    "dose_unit": "tablet",
                    "route": "oral",
                    "frequency": "twice daily",
                },
                "source": {
                    "source_id": "source-e2e-001",
                    "source_type": "prescription",
                    "document_name": "Synthetic prescription",
                    "page_number": 1,
                },
            }],
            "care_stage_by_source_id": {"source-e2e-001": "pre_admission"},
        }

        result = run_pipeline(initial_input, run_id="synthetic-e2e-all-ten-stages")

        self.assertEqual(len(result.stages), 10)
        self.assertEqual([stage.stage_id for stage in result.stages],
                         [f"stage_{index:02d}" for index in range(1, 11)])
        self.assertTrue(all(stage.status not in {FAIL, BLOCKED, NOT_RUN} for stage in result.stages), msg=str({"stages": [(stage.stage_id, stage.status, stage.errors, stage.notes) for stage in result.stages], "verification_findings": result.outputs.get("verification_report", {}).get("findings", [])}))
        self.assertIn("verification_report", result.outputs)
        self.assertIn("final_report", result.outputs)
        report = result.outputs["final_report"]
        self.assertEqual(report["patient_id"], "patient-e2e-001")
        self.assertEqual(report["approval_status"], "not_approved")
        self.assertTrue(report["requires_pharmacist_review"])
        self.assertEqual(report["verification_status"], result.outputs["verification_report"]["overall_status"])
        self.assertEqual(result.status, NEEDS_REVIEW)

    def test_all_ten_stages_are_declared_in_workflow_order(self):
        self.assertEqual(len(STAGES), 10)
        self.assertEqual([stage.stage_id for stage in STAGES], [f"stage_{i:02d}" for i in range(1, 11)])
        self.assertEqual(STAGES[-1].output_key, "final_report")


if __name__ == "__main__":
    unittest.main()
