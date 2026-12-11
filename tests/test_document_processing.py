"""Tests for Stage 1 document intake and quality assessment."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.medireconcile.document_processing import (
    document_processing_handler,
    process_documents,
    validate_document_inventory,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / ".agents" / "schemas" / "document-inventory.schema.json"


class DocumentProcessingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with SCHEMA_PATH.open(encoding="utf-8") as stream:
            cls.schema = json.load(stream)

    def test_complete_document_is_ready_for_extraction(self):
        result = process_documents(
            [{
                "document_id": "doc-001",
                "source_id": "src-001",
                "document_name": "Discharge summary",
                "document_type": "discharge_summary",
                "information_source": "hospital record",
                "treatment_period": "at_discharge",
                "readability_status": "readable",
                "completeness_status": "complete",
                "page_count": 2,
                "pages_received": [1, 2],
                "extracted_text": "Medication list",
            }],
            document_inventory_id="inventory-001",
            patient_id="patient-001",
            encounter_id="encounter-001",
        )
        self.assertEqual(result["overall_status"], "ready_for_extraction")
        self.assertTrue(result["documents"][0]["extraction_input_available"])
        self.assertEqual(validate_document_inventory(result, self.schema), [])

    def test_missing_page_is_detected(self):
        result = process_documents(
            [{
                "document_id": "doc-002",
                "document_name": "Medication history",
                "document_type": "medication_history",
                "information_source": "patient",
                "treatment_period": "pre_admission",
                "readability_status": "readable",
                "page_count": 3,
                "pages_received": [1, 3],
            }],
            document_inventory_id="inventory-002",
        )
        doc = result["documents"][0]
        self.assertEqual(doc["missing_pages"], [2])
        self.assertEqual(doc["completeness_status"], "incomplete")
        self.assertTrue(doc["review_required"])
        self.assertEqual(result["overall_status"], "needs_review")

    def test_unknown_fields_are_not_guessed(self):
        result = process_documents(
            [{"filename": "unknown.pdf", "information_source": "uploaded file"}],
            document_inventory_id="inventory-003",
        )
        doc = result["documents"][0]
        self.assertEqual(doc["document_type"], "unknown")
        self.assertEqual(doc["treatment_period"], "unknown")
        self.assertEqual(doc["readability_status"], "not_assessed")
        self.assertEqual(result["overall_status"], "needs_review")

    def test_unreadable_document_blocks_extraction(self):
        result = process_documents(
            [{
                "document_id": "doc-004",
                "document_name": "Scanned chart",
                "document_type": "inpatient_medication_chart",
                "information_source": "hospital",
                "treatment_period": "during_hospitalization",
                "readability_status": "unreadable",
                "completeness_status": "unknown",
            }],
            document_inventory_id="inventory-004",
        )
        self.assertEqual(result["overall_status"], "blocked")

    def test_empty_input_requires_review(self):
        result = document_processing_handler({"input": {"documents": []}, "outputs": {}})
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["overall_status"], "no_documents")


if __name__ == "__main__":
    unittest.main()
