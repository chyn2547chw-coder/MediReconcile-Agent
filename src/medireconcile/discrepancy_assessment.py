"""Stage 5: conservative assessment of medication reconciliation findings.

The engine structures documented changes and flags review needs. It does not
infer a DRP, clinical severity, or treatment recommendation without patient-
specific evidence and professional assessment.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from .orchestrator import StageOutput

CHANGE_TO_DISCREPANCY = {
    "medication_added": "medication_addition",
    "medication_discontinued": "medication_discontinuation",
    "dose_changed": "incorrect_dose",
    "frequency_changed": "incorrect_frequency",
    "route_changed": "incorrect_route",
    "dosage_form_changed": "incorrect_dosage_form",
    "duration_changed": "incorrect_duration",
    "other": "other",
}


def assess_discrepancies(
    reconciliation: Mapping[str, Any],
    *,
    patient_context: Mapping[str, Any] | None = None,
    assessment_id: str = "discrepancy-assessment-auto",
) -> dict[str, Any]:
    """Convert documented Stage 4 changes into reviewable, schema-shaped findings."""
    if not isinstance(reconciliation, Mapping):
        raise TypeError("reconciliation output must be an object.")
    medications = reconciliation.get("reconciled_medications")
    sources = reconciliation.get("source_records")
    if not isinstance(medications, list) or not isinstance(sources, list):
        raise ValueError("Stage 4 reconciled_medications and source_records are required.")

    source_by_record = {
        item.get("record_id"): item
        for item in sources
        if isinstance(item, Mapping) and isinstance(item.get("record_id"), str)
    }
    findings = []
    finding_number = 0

    for medication in medications:
        if not isinstance(medication, Mapping):
            continue
        changes = medication.get("identified_changes", [])
        if not isinstance(changes, list):
            continue
        record_ids = medication.get("source_record_ids", [])
        if not isinstance(record_ids, list):
            record_ids = []
        evidence = []
        for record_id in record_ids:
            source = source_by_record.get(record_id)
            if not source:
                continue
            evidence.append({
                "evidence_id": f"evidence-{record_id}",
                "source_id": source["source_id"],
                "evidence_description": (
                    f"Medication record {record_id} from care stage "
                    f"{source.get('care_stage', 'unknown')} was included in Stage 4 comparison."
                ),
                "page_number": None,
                "document_date": source.get("source_date"),
            })

        for change in changes:
            if not isinstance(change, Mapping):
                continue
            finding_number += 1
            change_type = change.get("change_type", "other")
            discrepancy_type = CHANGE_TO_DISCREPANCY.get(change_type, "other")
            name = medication.get("medication_name") or "Unspecified medication"
            previous = change.get("previous_value")
            actual = change.get("new_value")
            description = change.get("description") or "A medication regimen difference was recorded."
            intentionality = change.get("intentionality", "not_assessed")
            if intentionality not in {"intentional", "unintentional", "unclear", "not_assessed"}:
                intentionality = "not_assessed"

            findings.append({
                "discrepancy_id": f"discrepancy-{finding_number:04d}",
                "medication_record_id": record_ids[0] if record_ids else None,
                "medication_name": name,
                "generic_name": medication.get("generic_name"),
                "discrepancy_type": discrepancy_type,
                "description": description,
                "clinical_assessment": (
                    "A documented regimen difference was detected. Available input does not establish "
                    "whether it is clinically inappropriate or harmful; verify the intended regimen and "
                    "clinical rationale with the source documentation and responsible clinician."
                ),
                "potential_drp": [],
                "previous_value": previous,
                "expected_value": None,
                "actual_value": actual,
                "intentionality": intentionality,
                "intentionality_rationale": (
                    "Intentionality has not been independently established from prescriber documentation."
                ),
                "severity": "unassessable",
                "severity_rationale": (
                    "Patient-specific indication, clinical status, duration of exposure, and outcome "
                    "information were not supplied in a form sufficient to grade potential harm."
                ),
                "priority": "timely",
                "potential_clinical_consequences": [],
                "supporting_evidence": evidence,
                "assessment_status": "unable_to_determine",
                "recommended_action": (
                    "Pharmacist/prescriber: verify the actual regimen, confirm whether the change was "
                    "intentional, and assess patient-specific clinical significance before any order change."
                ),
                "monitoring_parameters": [],
                "requires_pharmacist_review": True,
                "related_drug_interaction_ids": [],
                "notes": "No DRP, severity, or clinical consequence was inferred without supporting patient-specific evidence.",
            })

    context = patient_context or {}
    patient_id = reconciliation.get("patient_id") or context.get("patient_id") or ""
    encounter_id = reconciliation.get("encounter_id")
    has_upstream_issues = bool(reconciliation.get("unresolved_issues"))
    status = "needs_review" if findings or has_upstream_issues else "partially_completed"
    now = datetime.now(timezone.utc).isoformat()
    return {
        "assessment_id": assessment_id,
        "patient_id": patient_id,
        "encounter_id": encounter_id,
        "reconciliation_id": reconciliation.get("reconciliation_id"),
        "assessment_date": now,
        "assessed_by": None,
        "discrepancies": findings,
        "overall_assessment_status": status,
        "summary": (
            f"Structured {len(findings)} documented regimen difference(s) for professional review. "
            "No DRP or clinical severity was assigned without adequate patient-specific evidence."
        ),
    }


def discrepancy_assessment_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 5 handler consuming the validated Stage 4 reconciliation output."""
    outputs = context.get("outputs", {})
    reconciliation = outputs.get("reconciliation") if isinstance(outputs, Mapping) else None
    if not isinstance(reconciliation, Mapping):
        return StageOutput(payload={}, status="FAIL", notes=["Stage 4 reconciliation output is required."])
    initial = context.get("input", {})
    patient_context = initial.get("patient_context", {}) if isinstance(initial, Mapping) else {}
    try:
        result = assess_discrepancies(
            reconciliation,
            patient_context=patient_context if isinstance(patient_context, Mapping) else {},
            assessment_id=initial.get("assessment_id", "discrepancy-assessment-auto"),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    return StageOutput(
        payload=result,
        status="NEEDS_REVIEW",
        notes=[
            f"{len(result['discrepancies'])} finding(s) structured for pharmacist/prescriber review.",
            "DRP and severity are not inferred without patient-specific clinical evidence.",
        ],
    )
