"""Unit tests for Stage 8 clinical recommendation writing."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from src.medireconcile.clinical_recommendation_writing import (
    clinical_recommendation_handler,
    generate_clinical_recommendations,
)


def inputs():
    reconciliation = {
        "reconciliation_id": "REC-8", "patient_id": "P-008", "encounter_id": "E-008",
        "reconciled_medications": [{"reconciled_record_id": "RM-8", "medication_name": "Drug X", "generic_name": "drug x", "source_record_ids": ["SRC-8"]}],
    }
    discrepancy = {
        "assessment_id": "DISC-8",
        "discrepancies": [{
            "discrepancy_id": "D-8", "medication_name": "Drug X", "generic_name": "drug x",
            "discrepancy_type": "incorrect_dose", "description": "Dose differs between sources.",
            "medication_record_id": "SRC-8", "priority": "timely", "assessment_status": "identified",
            "potential_clinical_consequences": [],
        }],
    }
    interaction = {
        "assessment_id": "INT-8",
        "interactions": [{
            "interaction_id": "I-8", "assessment_status": "needs_review",
            "interacting_agents": [{"agent_name": "Drug X", "reconciled_record_id": "RM-8"}],
            "clinical_consequences": [], "monitoring_parameters": [],
        }],
    }
    clinical = {
        "assessment_id": "RISK-8", "patient_id": "P-008", "encounter_id": "E-008",
        "medication_related_risks": [{
            "risk_id": "R-8", "risk_type": "other", "description": "Risk awaiting assessment.",
            "severity": "unassessable", "related_medication_ids": ["RM-8"],
            "monitoring_parameters": [],
        }],
        "clinical_findings": [],
    }
    return reconciliation, discrepancy, interaction, clinical


class ClinicalRecommendationWritingTests(unittest.TestCase):
    def test_builds_traceable_verification_recommendations(self):
        result = generate_clinical_recommendations(*inputs())
        self.assertEqual(len(result["recommendations"]), 3)
        self.assertEqual(result["overall_status"], "needs_review")
        self.assertTrue(result["requires_pharmacist_review"])
        self.assertEqual(result["recommendations"][0]["related_discrepancy_ids"], ["D-8"])
        self.assertEqual(result["recommendations"][0]["medications_involved"][0]["reconciled_record_id"], "RM-8")
        self.assertEqual(result["recommendations"][1]["related_interaction_ids"], ["I-8"])
        self.assertEqual(result["recommendations"][2]["related_clinical_risk_ids"], ["R-8"])

    def test_no_unverified_interaction_is_presented_as_confirmed(self):
        result = generate_clinical_recommendations(*inputs())
        recommendation = result["recommendations"][1]
        self.assertEqual(recommendation["problem_status"], "requires_verification")
        self.assertEqual(recommendation["recommendation_status"], "requires_review")
        self.assertEqual(recommendation["priority"], "undetermined")

    def test_supplied_evidence_is_copied_with_traceability(self):
        data = list(inputs())
        data[2]["interactions"][0]["evidence"] = [{"evidence_id": "EV-8"}]
        evidence = [{
            "evidence_id": "EV-8", "source_name": "Synthetic guideline",
            "source_type": "clinical_guideline", "publication_year": 2025,
            "evidence_description": "Synthetic test evidence.",
        }]
        result = generate_clinical_recommendations(*data, evidence_records=evidence)
        self.assertEqual(result["recommendations"][1]["supporting_evidence"][0]["evidence_id"], "EV-8")

    def test_missing_upstream_outputs_fail_handler(self):
        result = clinical_recommendation_handler({"input": {}, "outputs": {}})
        self.assertEqual(result.status, "FAIL")

    def test_handler_integrates_stage_four_to_seven(self):
        result = clinical_recommendation_handler({
            "input": {},
            "outputs": dict(zip(
                ("reconciliation", "discrepancy_assessment", "drug_interaction_assessment", "clinical_assessment"),
                inputs(),
            )),
        })
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.payload["patient_id"], "P-008")

    def test_output_matches_json_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / ".agents" / "schemas" / "clinical-recommendation.schema.json"
        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        result = generate_clinical_recommendations(*inputs())
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(result)), [])


if __name__ == "__main__":
    unittest.main()
