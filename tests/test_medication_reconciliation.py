"""Unit tests for Stage 4 medication reconciliation."""
from __future__ import annotations

import unittest
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.medication_reconciliation import (
    medication_reconciliation_handler,
    reconcile_medication_data,
)


def payload():
    def rec(rid, sid, name, dose, freq, date):
        return {
            "record_id": rid,
            "medication": {
                "medication_name": name, "generic_name": name.lower(),
                "strength": "500 mg", "dosage_form": "tablet",
                "dose": dose, "dose_unit": "tablet", "route": "oral",
                "frequency": freq,
            },
            "source": {"source_id": sid, "source_type": "medication_list", "document_date": date},
        }
    return {
        "patient": {"patient_id": "P-001"},
        "encounter": {"encounter_id": "E-001"},
        "medication_records": [
            rec("R-1", "S-1", "Metformin", 1, "twice daily", "2026-01-01"),
            rec("R-2", "S-2", "Metformin", 2, "twice daily", "2026-01-03"),
            rec("R-3", "S-3", "Amlodipine", 1, "once daily", "2026-01-03"),
        ],
    }


class MedicationReconciliationTests(unittest.TestCase):
    def test_compares_records_and_detects_documented_dose_difference(self):
        result = reconcile_medication_data(
            payload(),
            care_stage_by_source_id={"S-1": "pre_admission", "S-2": "during_admission", "S-3": "discharge"},
            reconciliation_id="REC-1",
        )
        metformin = next(x for x in result["reconciled_medications"] if x["medication_name"] == "Metformin")
        self.assertEqual(metformin["reconciliation_status"], "modified")
        self.assertEqual(metformin["pre_admission_regimen"]["dose"], 1)
        self.assertEqual(metformin["during_admission_regimen"]["dose"], 2)
        self.assertEqual(metformin["identified_changes"][0]["change_type"], "dose_changed")
        self.assertEqual(metformin["identified_changes"][0]["intentionality"], "unclear")
        self.assertEqual(result["overall_status"], "needs_review")

    def test_unknown_care_stage_is_not_inferred_from_source_type(self):
        result = reconcile_medication_data(payload())
        self.assertTrue(any("Care stage is unknown" in x["description"] for x in result["unresolved_issues"]))
        self.assertTrue(all(x["care_stage"] == "unknown" for x in result["source_records"]))

    def test_preserves_source_record_traceability(self):
        result = reconcile_medication_data(
            payload(), care_stage_by_source_id={"S-1": "pre_admission", "S-2": "during_admission", "S-3": "discharge"}
        )
        source_ids = {x["record_id"] for x in result["source_records"]}
        for medication in result["reconciled_medications"]:
            self.assertTrue(set(medication["source_record_ids"]).issubset(source_ids))

    def test_empty_medication_records_is_schema_shaped_and_review_required(self):
        data = payload()
        data["medication_records"] = []
        result = reconcile_medication_data(data)
        self.assertEqual(result["reconciled_medications"], [])
        self.assertEqual(result["overall_status"], "needs_review")

    def test_output_satisfies_reconciliation_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "reconciliation.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        result = reconcile_medication_data(
            payload(),
            care_stage_by_source_id={"S-1": "pre_admission", "S-2": "during_admission", "S-3": "discharge"},
        )
        errors = list(Draft202012Validator(schema).iter_errors(result))
        self.assertEqual(errors, [])

    def test_empty_result_satisfies_schema_without_fabricating_sources(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "reconciliation.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        data = payload()
        data["medication_records"] = []
        result = reconcile_medication_data(data)
        self.assertEqual(result["source_records"], [])
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(result)), [])

    def test_handler_requires_stage_three_output(self):
        result = medication_reconciliation_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")

    def test_handler_consumes_stage_three_output(self):
        result = medication_reconciliation_handler({
            "input": {"care_stage_by_source_id": {"S-1": "pre_admission", "S-2": "during_admission", "S-3": "discharge"}},
            "outputs": {"standardized_medication_data": payload()},
        })
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["patient_id"], "P-001")


if __name__ == "__main__":
    unittest.main()
