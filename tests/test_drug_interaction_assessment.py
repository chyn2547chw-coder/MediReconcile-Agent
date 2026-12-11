"""Unit tests for Stage 6 drug interaction assessment."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.drug_interaction_assessment import (
    assess_drug_interactions,
    drug_interaction_assessment_handler,
)


def reconciliation():
    return {
        "reconciliation_id": "REC-6",
        "patient_id": "P-006",
        "encounter_id": "E-006",
        "reconciled_medications": [
            {"reconciled_record_id": "RM-1", "medication_name": "Drug A", "generic_name": "drug a"},
            {"reconciled_record_id": "RM-2", "medication_name": "Drug B", "generic_name": "drug b"},
        ],
    }


class DrugInteractionAssessmentTests(unittest.TestCase):
    def test_no_database_results_means_no_invented_interactions(self):
        result = assess_drug_interactions(reconciliation())
        self.assertEqual(result["interactions"], [])
        self.assertEqual(result["overall_assessment_status"], "not_performed")
        self.assertEqual(result["screening_resources"][0]["access_status"], "not_accessed")
        self.assertTrue(result["missing_information"])

    def test_unverified_candidate_is_not_clinically_graded(self):
        candidate = {
            "interacting_agents": [
                {"agent_name": "Drug A", "agent_type": "medication"},
                {"agent_name": "Drug B", "agent_type": "medication"},
            ],
            "severity": "major",
            "clinical_significance": "clinically_significant",
            "assessment_status": "verified",
        }
        result = assess_drug_interactions(reconciliation(), interaction_candidates=[candidate])
        interaction = result["interactions"][0]
        self.assertEqual(interaction["assessment_status"], "needs_review")
        self.assertEqual(interaction["severity"], "unknown_unclassified")
        self.assertEqual(interaction["clinical_significance"], "unknown_unclassified")

    def test_verified_candidate_requires_evidence_and_accessed_resource(self):
        candidate = {
            "interaction_id": "DDI-1",
            "interacting_agents": [
                {"agent_name": "Drug A", "agent_type": "medication"},
                {"agent_name": "Drug B", "agent_type": "medication"},
            ],
            "severity": "moderate",
            "clinical_significance": "potentially_significant",
            "mechanism_category": "pharmacodynamic",
            "assessment_status": "verified",
            "evidence": [{
                "evidence_id": "EV-1",
                "source_name": "Test interaction database",
                "source_type": "interaction_database",
                "evidence_description": "Synthetic verified evidence for unit testing.",
            }],
        }
        resource = [{
            "resource_name": "Test interaction database",
            "resource_type": "interaction_database",
            "access_status": "accessed",
        }]
        result = assess_drug_interactions(reconciliation(), interaction_candidates=[candidate], screening_resources=resource)
        self.assertEqual(result["interactions"][0]["assessment_status"], "verified")
        self.assertEqual(result["interactions"][0]["severity"], "moderate")
        self.assertEqual(result["overall_assessment_status"], "completed")

    def test_schema_validity(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "drug-interaction.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        result = assess_drug_interactions(reconciliation())
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(result)), [])

    def test_invalid_candidate_pair_fails(self):
        with self.assertRaises(ValueError):
            assess_drug_interactions(reconciliation(), interaction_candidates=[{"interacting_agents": []}])

    def test_handler_requires_reconciliation(self):
        result = drug_interaction_assessment_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")

    def test_handler_records_no_database_connection(self):
        result = drug_interaction_assessment_handler({"input": {}, "outputs": {"reconciliation": reconciliation()}})
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["overall_assessment_status"], "not_performed")


if __name__ == "__main__":
    unittest.main()
