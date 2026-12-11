"""Tests for Stage 3 conservative medication standardization."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.medication_standardization import (
    medication_standardization_handler,
    standardize_medication_data,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / ".agents" / "schemas" / "medication-data.schema.json"


def sample_payload():
    return {
        "schema_version": "1.0.0",
        "patient": {"patient_id": "patient-001"},
        "encounter": {"encounter_id": "encounter-001"},
        "medication_records": [{
            "record_id": "med-001",
            "medication": {
                "medication_name": "  Metformin   ",
                "strength": " 500   mg ",
                "dosage_form": "tab",
                "dose": 1,
                "dose_unit": "tabs",
                "route": "PO",
                "frequency": "BID",
            },
            "source": {"source_id": "source-001", "source_type": "prescription"},
            "original_values": {
                "medication_name": "  Metformin   ",
                "strength": " 500   mg ",
                "route": "PO",
                "frequency": "BID",
            },
            "standardization_status": "unverified",
            "verification": {"status": "unverified"},
        }],
        "processing_metadata": {
            "workflow_stage": "stage_02",
            "overall_status": "PASS",
            "unresolved_issues": [],
        },
    }


class MedicationStandardizationTests(unittest.TestCase):
    def test_normalizes_only_explicit_aliases_and_preserves_traceability(self):
        source = sample_payload()
        original = copy.deepcopy(source)
        standardized, issues = standardize_medication_data(source)
        medication = standardized["medication_records"][0]["medication"]

        self.assertEqual(medication["medication_name"], "Metformin")
        self.assertEqual(medication["strength"], "500 mg")
        self.assertEqual(medication["dosage_form"], "tablet")
        self.assertEqual(medication["dose_unit"], "tablet")
        self.assertEqual(medication["route"], "oral")
        self.assertEqual(medication["frequency"], "twice daily")
        self.assertEqual(standardized["medication_records"][0]["source"], source["medication_records"][0]["source"])
        self.assertEqual(standardized["medication_records"][0]["original_values"], source["medication_records"][0]["original_values"])
        self.assertEqual(source, original, "Input payload must not be mutated.")
        self.assertEqual(standardized["medication_records"][0]["standardization_status"], "partially_standardized")
        self.assertEqual(standardized["medication_records"][0]["verification"]["status"], "needs_review")
        self.assertTrue(issues)
        self.assertEqual(standardized["processing_metadata"]["workflow_stage"], "stage_03")
        self.assertEqual(standardized["processing_metadata"]["overall_status"], "NEEDS_REVIEW")

    def test_does_not_infer_unknown_route_or_generic_name(self):
        payload = sample_payload()
        medication = payload["medication_records"][0]["medication"]
        medication["medication_name"] = "Brand Z"
        medication["route"] = "route not stated"
        medication.pop("generic_name", None)
        standardized, _ = standardize_medication_data(payload)
        result = standardized["medication_records"][0]["medication"]
        self.assertEqual(result["route"], "route not stated")
        self.assertNotIn("generic_name", result)

    def test_empty_medication_list_is_valid_but_requires_review(self):
        payload = sample_payload()
        payload["medication_records"] = []
        standardized, issues = standardize_medication_data(payload)
        self.assertEqual(standardized["medication_records"], [])
        self.assertEqual(issues, [])
        self.assertEqual(standardized["processing_metadata"]["overall_status"], "NEEDS_REVIEW")

    def test_output_satisfies_medication_schema(self):
        with SCHEMA_PATH.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        standardized, _ = standardize_medication_data(sample_payload())
        errors = list(Draft202012Validator(schema).iter_errors(standardized))
        self.assertEqual(errors, [])

    def test_handler_requires_stage_two_output(self):
        result = medication_standardization_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")
        self.assertIn("Stage 2 medication_data output is missing", result.notes[0])

    def test_handler_consumes_stage_two_output(self):
        result = medication_standardization_handler({
            "input": {},
            "outputs": {"medication_data": sample_payload()},
        })
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(
            result.payload["medication_records"][0]["medication"]["frequency"],
            "twice daily",
        )


if __name__ == "__main__":
    unittest.main()
