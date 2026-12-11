"""Tests for Stage 10 reporting."""
import unittest
from src.medireconcile import generate_medication_reconciliation_report, render_report_markdown, verify_workflow_outputs

def payloads():
    return [
      {"document_inventory_id":"di-1","documents":[],"overall_status":"no_documents","summary":"No documents."},
      {"patient_id":"p1","encounter_id":"e1","medication_records":[],"extraction_status":"needs_review"},
      {"patient_id":"p1","encounter_id":"e1","medication_records":[],"standardization_status":"needs_review"},
      {"reconciliation_id":"rec-1","patient_id":"p1","encounter_id":"e1","reconciliation_date":"2026-12-11T00:00:00+00:00","source_records":[],"reconciled_medications":[],"overall_status":"needs_review","unresolved_issues":[]},
      {"assessment_id":"da-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00","discrepancies":[],"overall_assessment_status":"partially_completed"},
      {"assessment_id":"ia-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00","interactions":[],"overall_assessment_status":"not_performed"},
      {"assessment_id":"ca-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00","clinical_findings":[],"medication_related_risks":[],"overall_risk_level":"unassessable","assessment_status":"unable_to_assess","missing_information":["Patient context missing"]},
      {"recommendation_set_id":"rs-1","patient_id":"p1","assessment_date":"2026-12-11T00:00:00+00:00","recommendations":[],"overall_status":"not_performed","missing_information":["No recommendations"]},
      {"verification_report_id":"vr-1","patient_id":"p1","verified_at":"2026-12-11T00:00:00+00:00","sections":[],"findings":[],"overall_status":"NEEDS_REVIEW","handoff_ready":True,"requires_pharmacist_review":True,"limitations":["Structural validation only"],"summary":"Review required"}
    ]

class ReportingTests(unittest.TestCase):
    def test_preserves_review_and_missing_info(self):
        report = generate_medication_reconciliation_report(*payloads())
        self.assertEqual(report["document_status"], "unverified_draft")
        self.assertEqual(report["verification_status"], "NEEDS_REVIEW")
        self.assertTrue(report["requires_pharmacist_review"])
        self.assertEqual(report["approval_status"], "not_approved")
        self.assertIn("Patient context missing", report["final_remarks"]["outstanding_items"])
    def test_pass_is_still_not_approved(self):
        values = payloads(); values[-1]["overall_status"] = "PASS"
        report = generate_medication_reconciliation_report(*values)
        self.assertEqual(report["document_status"], "draft_for_professional_review")
        self.assertEqual(report["approval_status"], "not_approved")
    def test_stage_9_and_10_functions_are_exported(self):
        self.assertTrue(callable(generate_medication_reconciliation_report))
        self.assertTrue(callable(render_report_markdown))
        self.assertTrue(callable(verify_workflow_outputs))
    def test_markdown_renderer(self):
        markdown = render_report_markdown(generate_medication_reconciliation_report(*payloads()))
        self.assertIn("# Medication Reconciliation Report", markdown)
        self.assertIn("decision support", markdown.lower())

if __name__ == "__main__": unittest.main()
