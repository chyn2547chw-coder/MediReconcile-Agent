"""Tests for Stage 2 medication candidate mapping and validation."""
from __future__ import annotations

import unittest

from src.medireconcile.medication_extraction import (
    extract_medication_data,
    medication_extraction_handler,
)


class MedicationExtractionTests(unittest.TestCase):
    def test_maps_candidate_and_preserves_source_and_original_values(self):
        payload, issues = extract_medication_data(
            patient_id="patient-001",
            encounter_id="encounter-001",
            medication_candidates=[{
                "record_id": "med-001",
                "medication": {
                    "medication_name": "Amoxicillin",
                    "strength": "500 mg",
                    "dose": 1,
                    "dose_unit": "capsule",
                    "route": "oral",
                    "frequency": "three times daily",
                },
                "source": {
                    "source_id": "source-001",
                    "source_type": "prescription",
                    "document_name": "Prescription",
                    "page_number": 1,
                },
            }],
        )
        record = payload["medication_records"][0]
        self.assertEqual(record["medication"]["medication_name"], "Amoxicillin")
        self.assertEqual(record["source"]["source_id"], "source-001")
        self.assertEqual(record["original_values"]["strength"], "500 mg")
        self.assertEqual(record["verification"]["status"], "unverified")
        self.assertEqual(issues, [])

    def test_missing_dose_fields_are_flagged_not_guessed(self):
        payload, issues = extract_medication_data(
            patient_id="patient-001",
            encounter_id="encounter-001",
            medication_candidates=[{
                "medication": {"medication_name": "Drug X"},
                "source": {"source_id": "source-001", "source_type": "medication_chart"},
            }],
        )
        self.assertEqual(payload["medication_records"][0]["medication"], {"medication_name": "Drug X"})
        self.assertTrue(any("dose is not available" in issue for issue in issues))
        self.assertEqual(payload["medication_records"][0]["verification"]["status"], "unverified")

    def test_missing_source_is_not_accepted(self):
        payload, issues = extract_medication_data(
            patient_id="patient-001",
            encounter_id="encounter-001",
            medication_candidates=[{"medication": {"medication_name": "Drug Y"}}],
        )
        self.assertEqual(payload["medication_records"], [])
        self.assertTrue(any("source_id and source_type are required" in issue for issue in issues))

    def test_missing_patient_or_encounter_id_fails(self):
        with self.assertRaises(ValueError):
            extract_medication_data(
                patient_id="",
                encounter_id="encounter-001",
                medication_candidates=[],
            )

    def test_handler_without_candidates_requires_review(self):
        result = medication_extraction_handler({
            "input": {"patient_id": "patient-001", "encounter_id": "encounter-001"},
            "outputs": {},
        })
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["medication_records"], [])


if __name__ == "__main__":
    unittest.main()
