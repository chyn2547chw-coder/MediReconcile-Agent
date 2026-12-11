"""Unit tests for Stage 5 discrepancy assessment."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.discrepancy_assessment import (
    assess_discrepancies,
    discrepancy_assessment_handler,
)


def reconciliation():
    return {
        "reconciliation_id": "REC-1",
        "patient_id": "P-001",
        "encounter_id": "E-001",
        "source_records": [
            {"record_id": "R-1", "source_id": "S-1", "care_stage": "pre_admission", "source_date": "2026-01-01"},
            {"record_id": "R-2", "source_id": "S-2", "care_stage": "during_admission", "source_date": "2026-01-02"},
        ],
        "reconciled_medications": [{
            "reconciled_record_id": "RM-1",
            "medication_name": "Metformin",
            "generic_name": "metformin",
            "source_record_ids": ["R-1", "R-2"],
            "reconciliation_status": "modified",
            "identified_changes": [{
                "change_type": "dose_changed",
                "previous_value": "1",
                "new_value": "2",
                "description": "dose differs between supplied care-stage records.",
                "intentionality": "unclear",
                "supporting_source_ids": ["S-1", "S-2"],
            }],
        }],
        "unresolved_issues": [],
    }


class DiscrepancyAssessmentTests(unittest.TestCase):
    def test_structures_change_without_inventing_drp_or_severity(self):
        result = assess_discrepancies(reconciliation())
        item = result["discrepancies"][0]
        self.assertEqual(item["discrepancy_type"], "incorrect_dose")
        self.assertEqual(item["potential_drp"], [])
        self.assertEqual(item["severity"], "unassessable")
        self.assertEqual(item["priority"], "timely")
        self.assertEqual(item["intentionality"], "unclear")
        self.assertEqual(len(item["supporting_evidence"]), 2)

    def test_empty_changes_do_not_create_discrepancy(self):
        data = reconciliation()
        data["reconciled_medications"][0]["identified_changes"] = []
        result = assess_discrepancies(data)
        self.assertEqual(result["discrepancies"], [])
        self.assertEqual(result["overall_assessment_status"], "partially_completed")

    def test_upstream_unresolved_issues_keep_review_status(self):
        data = reconciliation()
        data["reconciled_medications"][0]["identified_changes"] = []
        data["unresolved_issues"] = [{"issue_id": "I-1"}]
        self.assertEqual(assess_discrepancies(data)["overall_assessment_status"], "needs_review")

    def test_output_matches_discrepancy_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "discrepancy.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        errors = list(Draft202012Validator(schema).iter_errors(assess_discrepancies(reconciliation())))
        self.assertEqual(errors, [])

    def test_handler_requires_stage_four_output(self):
        result = discrepancy_assessment_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")

    def test_handler_consumes_stage_four_output(self):
        result = discrepancy_assessment_handler({"input": {}, "outputs": {"reconciliation": reconciliation()}})
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["patient_id"], "P-001")


if __name__ == "__main__":
    unittest.main()
