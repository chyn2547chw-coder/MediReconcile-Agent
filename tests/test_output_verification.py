"""Tests for Stage 9 output verification."""
from __future__ import annotations

import unittest

from src.medireconcile.output_verification import verify_workflow_outputs


def fixtures():
    reconciliation = {"reconciliation_id":"rec-1","patient_id":"p1","encounter_id":"e1",
        "reconciliation_date":"2026-12-11T00:00:00+00:00","source_records":[],
        "reconciled_medications":[{"reconciled_record_id":"med-1","medication_name":"Drug A",
            "source_record_ids":["src-1"],"reconciliation_status":"continued"}],
        "overall_status":"completed","verification_status":"not_verified"}
    discrepancy = {"assessment_id":"da-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00",
        "discrepancies":[],"overall_assessment_status":"completed"}
    interactions = {"assessment_id":"ia-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00",
        "interactions":[],"overall_assessment_status":"not_performed"}
    clinical = {"assessment_id":"ca-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00",
        "clinical_findings":[],"medication_related_risks":[],"overall_risk_level":"unassessable","assessment_status":"needs_review"}
    recommendations = {"recommendation_set_id":"rs-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00",
        "recommendations":[],"overall_status":"not_performed","requires_pharmacist_review":True}
    return [reconciliation, discrepancy, interactions, clinical, recommendations]


class OutputVerificationTests(unittest.TestCase):
    def test_clean_structural_payload_passes_but_still_requires_pharmacist_review(self):
        report = verify_workflow_outputs(*fixtures())
        self.assertEqual(report["overall_status"], "PASS")
        self.assertTrue(report["requires_pharmacist_review"])
        self.assertTrue(report["handoff_ready"])

    def test_broken_recommendation_reference_fails(self):
        values = fixtures()
        values[4]["recommendations"] = [{
            "recommendation_id":"r1","clinical_problem":"Problem","recommended_intervention":"Review",
            "priority":"undetermined","recommendation_status":"requires_review","clinical_rationale":"Insufficient information",
            "related_discrepancy_ids":["missing-discrepancy"],"requires_professional_approval":True
        }]
        report = verify_workflow_outputs(*values)
        self.assertEqual(report["overall_status"], "FAIL")
        self.assertFalse(report["handoff_ready"])
        self.assertTrue(any("unknown identifier" in item["description"] for item in report["findings"]))

    def test_duplicate_ids_are_rejected(self):
        values = fixtures()
        values[0]["reconciled_medications"].append(dict(values[0]["reconciled_medications"][0]))
        report = verify_workflow_outputs(*values)
        self.assertEqual(report["overall_status"], "FAIL")

    def test_approved_recommendation_without_authorization_is_rejected(self):
        values = fixtures()
        values[4]["recommendations"] = [{
            "recommendation_id":"r1","clinical_problem":"Problem","recommended_intervention":"Review",
            "priority":"undetermined","recommendation_status":"approved","clinical_rationale":"Rationale",
            "requires_professional_approval":True
        }]
        report = verify_workflow_outputs(*values)
        self.assertEqual(report["overall_status"], "FAIL")

    def test_upstream_review_status_propagates(self):
        report = verify_workflow_outputs(*fixtures(), upstream_statuses={"stage_06":"NEEDS_REVIEW"})
        self.assertEqual(report["overall_status"], "NEEDS_REVIEW")
        self.assertTrue(report["handoff_ready"])
        self.assertTrue(report["findings"])


    def test_recommendation_with_unknown_reconciled_medication_fails(self):
        values = fixtures()
        values[4]["recommendations"] = [{
            "recommendation_id":"r-med","clinical_problem":"Problem","recommended_intervention":"Review",
            "priority":"undetermined","recommendation_status":"requires_review","clinical_rationale":"Rationale",
            "medications_involved":[{"medication_name":"Drug X","reconciled_record_id":"missing-med"}],
            "requires_professional_approval":True
        }]
        report = verify_workflow_outputs(*values)
        self.assertEqual(report["overall_status"], "FAIL")
        self.assertTrue(any("Unknown reconciled medication identifier" in item["description"] for item in report["findings"]))

    def test_invalid_schema_payload_fails(self):
        values = fixtures()
        values[0]["patient_id"] = None
        report = verify_workflow_outputs(*values)
        self.assertEqual(report["overall_status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
