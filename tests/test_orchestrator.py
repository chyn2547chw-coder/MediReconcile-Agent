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

        self.assertEqual(result.status, BLOCKED)
        self.assertEqual(result.stages[0].status, NEEDS_REVIEW)
        self.assertEqual(result.stages[1].status, BLOCKED)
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

        self.assertEqual(result.status, BLOCKED)
        self.assertEqual(result.stages[0].status, NEEDS_REVIEW)
        self.assertEqual(result.stages[1].status, BLOCKED)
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

    def test_all_ten_stages_are_declared_in_workflow_order(self):
        self.assertEqual(len(STAGES), 10)
        self.assertEqual([stage.stage_id for stage in STAGES], [f"stage_{i:02d}" for i in range(1, 11)])
        self.assertEqual(STAGES[-1].output_key, "final_report")


if __name__ == "__main__":
    unittest.main()
