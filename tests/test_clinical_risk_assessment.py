"""Unit tests for Stage 7 clinical risk assessment."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.clinical_risk_assessment import (
    assess_clinical_risk,
    clinical_risk_assessment_handler,
)


def inputs():
    reconciliation = {
        "reconciliation_id": "REC-7",
        "patient_id": "P-007",
        "encounter_id": "E-007",
        "reconciled_medications": [{"reconciled_record_id": "RM-1", "medication_name": "Drug A"}],
    }
    discrepancy = {
        "assessment_id": "DISC-7",
        "discrepancies": [{
            "discrepancy_id": "D-1",
            "medication_name": "Drug A",
            "discrepancy_type": "incorrect_dose",
            "description": "Dose differs between records.",
            "medication_record_id": "RM-1",
            "supporting_evidence": [{"evidence_id": "EV-D1"}],
        }],
    }
    interaction = {
        "interactions": [{
            "interaction_id": "I-1",
            "assessment_status": "needs_review",
            "interacting_agents": [{"agent_name": "Drug A", "reconciled_record_id": "RM-1"}],
            "evidence": [],
        }],
    }
    return reconciliation, discrepancy, interaction


class ClinicalRiskAssessmentTests(unittest.TestCase):
    def test_upstream_findings_are_integrated_but_not_overgraded(self):
        result = assess_clinical_risk(*inputs())
        self.assertEqual(len(result["clinical_findings"]), 2)
        self.assertEqual(result["overall_risk_level"], "unassessable")
        self.assertEqual(result["assessment_status"], "unable_to_assess")
        self.assertTrue(result["requires_pharmacist_review"])

    def test_explicit_supported_risk_is_preserved(self):
        risk = {
            "risk_type": "electrolyte_disturbance",
            "description": "Clinician-assessed risk based on documented patient data.",
            "severity": "moderate",
            "clinical_rationale": "Synthetic rationale for testing the explicit assessment handoff.",
            "priority": "timely",
            "monitoring_parameters": ["serum potassium"],
        }
        result = assess_clinical_risk(*inputs(), clinical_risk_candidates=[risk])
        self.assertEqual(result["overall_risk_level"], "moderate")
        self.assertEqual(result["medication_related_risks"][0]["severity"], "moderate")

    def test_missing_rationale_rejects_graded_risk(self):
        risk = {"risk_type": "bleeding", "description": "Risk", "severity": "high"}
        with self.assertRaises(ValueError):
            assess_clinical_risk(*inputs(), clinical_risk_candidates=[risk])

    def test_unknown_risk_type_rejected(self):
        risk = {"risk_type": "unknown", "description": "Risk", "severity": "unassessable"}
        with self.assertRaises(ValueError):
            assess_clinical_risk(*inputs(), clinical_risk_candidates=[risk])

    def test_output_matches_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "clinical-assessment.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        result = assess_clinical_risk(*inputs())
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(result)), [])

    def test_handler_requires_all_upstream_outputs(self):
        result = clinical_risk_assessment_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")

    def test_handler_integrates_stage_four_to_six_outputs(self):
        result = clinical_risk_assessment_handler({"input": {}, "outputs": dict(zip(
            ("reconciliation", "discrepancy_assessment", "drug_interaction_assessment"), inputs()
        ))})
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["patient_id"], "P-007")


if __name__ == "__main__":
    unittest.main()
