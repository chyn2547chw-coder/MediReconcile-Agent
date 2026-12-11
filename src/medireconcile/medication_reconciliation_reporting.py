"""Stage 10: assemble a traceable medication reconciliation report.

Outputs remain review-only and retain upstream verification limitations.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Mapping

def _list(payload: Mapping[str, Any], key: str) -> list[Any]:
    value = payload.get(key, [])
    return value if isinstance(value, list) else []

def _noted(value: Any) -> Any:
    return value if value not in (None, "", []) else "Not documented"

def generate_medication_reconciliation_report(document_inventory: Mapping[str, Any], medication_data: Mapping[str, Any], standardized_medication_data: Mapping[str, Any], reconciliation: Mapping[str, Any], discrepancy_assessment: Mapping[str, Any], drug_interaction_assessment: Mapping[str, Any], clinical_assessment: Mapping[str, Any], clinical_recommendations: Mapping[str, Any], verification_report: Mapping[str, Any], *, report_id: str = "medication-reconciliation-report-auto", prepared_by: str | None = None) -> dict[str, Any]:
    """Compile workflow outputs without adding clinical conclusions."""
    payloads = (document_inventory, medication_data, standardized_medication_data, reconciliation, discrepancy_assessment, drug_interaction_assessment, clinical_assessment, clinical_recommendations, verification_report)
    if any(not isinstance(item, Mapping) for item in payloads):
        raise TypeError("Every required workflow output must be an object.")
    patient_id = reconciliation.get("patient_id") or medication_data.get("patient_id") or ""
    pc = clinical_assessment.get("patient_context") or {}
    if not isinstance(pc, Mapping): pc = {}
    sources = _list(reconciliation, "source_records")
    extracted = _list(medication_data, "medication_records")
    standardized = _list(standardized_medication_data, "medication_records")
    reconciled = _list(reconciliation, "reconciled_medications")
    discrepancies = _list(discrepancy_assessment, "discrepancies")
    interactions = _list(drug_interaction_assessment, "interactions")
    risks = _list(clinical_assessment, "medication_related_risks")
    recommendations = _list(clinical_recommendations, "recommendations")
    unresolved = _list(reconciliation, "unresolved_issues")
    verification_status = verification_report.get("overall_status", "unknown")
    warnings = [
        "This report is decision support and is not a medication order or authorization to change therapy.",
        "Missing or uncertain information is shown as not documented; no missing clinical details were inferred.",
        "Structural verification does not establish clinical correctness or independently validate evidence."
    ]
    if verification_status != "PASS":
        warnings.append(f"UNVERIFIED DRAFT: automated verification status is {verification_status}. Correct and re-verify affected outputs before treating this report as verified.")
    return {
        "report_id": report_id, "report_title": "Medication Reconciliation Report", "patient_id": patient_id,
        "encounter_id": reconciliation.get("encounter_id"), "generated_at": datetime.now(timezone.utc).isoformat(), "prepared_by": prepared_by,
        "document_status": "draft_for_professional_review" if verification_status == "PASS" else "unverified_draft",
        "verification_status": verification_status,
        "patient_information": {"patient_id": patient_id, "age_years": _noted(pc.get("age_years")), "weight_kg": _noted(pc.get("weight_kg")), "allergies": _noted(pc.get("allergies")), "medical_conditions": _noted(pc.get("medical_conditions")), "renal_function": _noted(pc.get("renal_function")), "hepatic_function": _noted(pc.get("hepatic_function"))},
        "purpose_and_context": {"purpose": "Consolidate available medication records and assessment outputs for professional review.", "clinical_context": _noted(clinical_assessment.get("clinical_notes"))},
        "document_sources": sources, "document_inventory": document_inventory,
        "medication_history": {"extracted_records": extracted, "standardized_records": standardized, "source_documents": _list(document_inventory, "documents")},
        "reconciled_medication_list": reconciled, "discrepancy_findings": discrepancies, "drug_interaction_findings": interactions,
        "clinical_risk_assessment": {"overall_risk_level": clinical_assessment.get("overall_risk_level", "unassessable"), "assessment_status": clinical_assessment.get("assessment_status", "unknown"), "findings": _list(clinical_assessment, "clinical_findings"), "medication_related_risks": risks, "missing_information": _list(clinical_assessment, "missing_information")},
        "clinical_recommendations": recommendations,
        "monitoring_and_follow_up": [{"recommendation_id": item.get("recommendation_id"), "monitoring_plan": item.get("monitoring_plan", []), "responsible_healthcare_professional": item.get("responsible_healthcare_professional"), "review_status": item.get("recommendation_status")} for item in recommendations if isinstance(item, Mapping)],
        "unresolved_issues": unresolved, "verification_summary": verification_report,
        "references": [e for item in recommendations if isinstance(item, Mapping) for e in _list(item, "supporting_evidence")] + [e for item in interactions if isinstance(item, Mapping) for e in _list(item, "evidence")],
        "final_remarks": {"summary": reconciliation.get("summary") or "No reconciliation summary was supplied.", "outstanding_items": [item.get("description", "Unresolved issue") for item in unresolved if isinstance(item, Mapping)] + _list(verification_report, "limitations") + _list(clinical_assessment, "missing_information") + _list(clinical_recommendations, "missing_information") + _list(medication_data, "missing_information") + _list(standardized_medication_data, "missing_information"), "warnings": warnings},
        "requires_pharmacist_review": True, "approval_status": "not_approved"
    }

def render_report_markdown(report: Mapping[str, Any]) -> str:
    """Render a readable Markdown version of the structured report."""
    import json
    if not isinstance(report, Mapping): raise TypeError("report must be an object.")
    lines = [
        f"# {report.get('report_title', 'Medication Reconciliation Report')}", "",
        f"- Report ID: {report.get('report_id')}", f"- Patient ID: {report.get('patient_id')}",
        f"- Encounter ID: {report.get('encounter_id') or 'Not documented'}",
        f"- Generated: {report.get('generated_at')}", f"- Document status: **{report.get('document_status')}**",
        f"- Automated verification: **{report.get('verification_status')}**", "",
        "> Decision support only; not a medication order or approval.", ""
    ]
    sections = [("Patient Information","patient_information"),("Purpose and Clinical Context","purpose_and_context"),("Document Sources","document_sources"),("Medication History","medication_history"),("Reconciled Medication List","reconciled_medication_list"),("Medication Discrepancies","discrepancy_findings"),("Drug Interaction Assessment","drug_interaction_findings"),("Clinical Risk Assessment","clinical_risk_assessment"),("Clinical Recommendations","clinical_recommendations"),("Monitoring and Follow-up","monitoring_and_follow_up"),("Unresolved Issues","unresolved_issues"),("Output Verification Summary","verification_summary"),("References","references"),("Final Remarks","final_remarks")]
    fence = chr(96) * 3
    for title, key in sections:
        lines.extend([f"## {title}", "", fence + "json", json.dumps(report.get(key), ensure_ascii=False, indent=2, default=str), fence, ""])
    return "\n".join(lines).rstrip() + "\n"

def medication_reconciliation_reporting_handler(context: Mapping[str, Any]):
    """Stage 10 handler; returns a review-only structured report."""
    from .orchestrator import StageOutput
    outputs = context.get("outputs", {})
    required = ("document_inventory","medication_data","standardized_medication_data","reconciliation","discrepancy_assessment","drug_interaction_assessment","clinical_assessment","clinical_recommendations","verification_report")
    if not isinstance(outputs, Mapping): outputs = {}
    absent = [key for key in required if not isinstance(outputs.get(key), Mapping)]
    if absent:
        return StageOutput(payload={}, status="FAIL", notes=["Required upstream output(s) missing: " + ", ".join(absent) + "."])
    initial = context.get("input", {})
    if not isinstance(initial, Mapping): initial = {}
    report = generate_medication_reconciliation_report(*(outputs[key] for key in required), report_id=initial.get("report_id", "medication-reconciliation-report-auto"), prepared_by=initial.get("prepared_by"))
    status = "PASS" if report["verification_status"] == "PASS" else "NEEDS_REVIEW"
    return StageOutput(payload=report, status=status, notes=[
        f"Report assembled with {len(report['reconciled_medication_list'])} reconciled medication record(s).",
        f"Document status: {report['document_status']}; pharmacist review remains mandatory."
    ])
