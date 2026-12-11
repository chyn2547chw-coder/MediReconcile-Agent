"""Stage 7: conservative, traceable patient-specific clinical risk assessment.

This deterministic layer integrates upstream findings and explicitly supplied
clinical risk assessments. It does not diagnose, calculate unsupported scores,
or autonomously change medication therapy.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from .orchestrator import StageOutput

SEVERITY_ORDER = {"unassessable": 0, "low": 1, "moderate": 2, "high": 3}
RISK_TYPES = {
    "bleeding", "hypoglycemia", "hyperglycemia", "nephrotoxicity",
    "hepatotoxicity", "cardiovascular_event", "infection", "sedation",
    "fall", "electrolyte_disturbance", "treatment_failure", "other",
}
FINDING_TYPES = {
    "abnormal_laboratory_result", "contraindication", "precaution",
    "dose_adjustment_concern", "adverse_drug_reaction", "drug_interaction",
    "therapeutic_duplication", "untreated_indication", "treatment_failure", "other",
}


def _patient_context(source: Mapping[str, Any]) -> dict[str, Any]:
    """Copy only fields allowed by the clinical-assessment patient_context schema."""
    allowed = {"age_years", "weight_kg", "height_cm", "allergies", "medical_conditions",
               "renal_function", "hepatic_function", "pregnancy_status"}
    result = {key: source[key] for key in allowed if key in source}
    if "allergies" in result and not isinstance(result["allergies"], list):
        result.pop("allergies")
    if "medical_conditions" in result and not isinstance(result["medical_conditions"], list):
        result.pop("medical_conditions")
    renal = result.get("renal_function")
    if isinstance(renal, Mapping):
        result["renal_function"] = {key: renal[key] for key in ("scr_mg_dl", "egfr_ml_min_1_73m2", "assessment_date") if key in renal}
    hepatic = result.get("hepatic_function")
    if isinstance(hepatic, Mapping):
        result["hepatic_function"] = {key: hepatic[key] for key in ("clinical_status", "relevant_lab_results") if key in hepatic}
    return result


def assess_clinical_risk(
    reconciliation: Mapping[str, Any],
    discrepancy_assessment: Mapping[str, Any],
    drug_interaction_assessment: Mapping[str, Any],
    *,
    patient_context: Mapping[str, Any] | None = None,
    clinical_risk_candidates: list[Mapping[str, Any]] | None = None,
    assessment_id: str = "clinical-risk-assessment-auto",
) -> dict[str, Any]:
    """Integrate upstream findings and preserve only explicitly supported risk grading.

    clinical_risk_candidates are clinician/reference-assessed records. Each must
    contain risk_type, description, severity, and clinical_rationale. For a
    graded severity (high/moderate/low), a non-empty rationale is mandatory.
    """
    for name, value in (
        ("reconciliation", reconciliation),
        ("discrepancy_assessment", discrepancy_assessment),
        ("drug_interaction_assessment", drug_interaction_assessment),
    ):
        if not isinstance(value, Mapping):
            raise TypeError(f"{name} must be an object.")
    if not isinstance(reconciliation.get("reconciled_medications"), list):
        raise ValueError("Stage 4 reconciled_medications is required.")
    discrepancies = discrepancy_assessment.get("discrepancies")
    interactions = drug_interaction_assessment.get("interactions")
    if not isinstance(discrepancies, list) or not isinstance(interactions, list):
        raise ValueError("Stage 5 discrepancies and Stage 6 interactions must be lists.")
    if clinical_risk_candidates is not None and not isinstance(clinical_risk_candidates, list):
        raise TypeError("clinical_risk_candidates must be a list.")

    findings: list[dict[str, Any]] = []
    missing: list[str] = []
    finding_index = 0

    for item in discrepancies:
        if not isinstance(item, Mapping):
            continue
        finding_index += 1
        findings.append({
            "finding_id": f"risk-finding-{finding_index:04d}",
            "finding_type": "dose_adjustment_concern" if item.get("discrepancy_type") in {
                "incorrect_dose", "incorrect_strength", "incorrect_frequency", "incorrect_route",
                "incorrect_duration", "incorrect_instructions"
            } else "other",
            "description": (
                f"Upstream discrepancy {item.get('discrepancy_id', 'without ID')} for "
                f"{item.get('medication_name', 'unspecified medication')}: "
                f"{item.get('description') or 'documented regimen difference'}"
            ),
            "clinical_significance": "unassessable",
            "related_medication_ids": [item["medication_record_id"]] if item.get("medication_record_id") else [],
            "related_discrepancy_ids": [item["discrepancy_id"]] if item.get("discrepancy_id") else [],
            "evidence": [
                evidence.get("evidence_id")
                for evidence in item.get("supporting_evidence", [])
                if isinstance(evidence, Mapping) and isinstance(evidence.get("evidence_id"), str)
            ],
        })
        missing.append(
            f"Clinical significance for discrepancy {item.get('discrepancy_id', finding_index)} "
            "requires patient-specific pharmacist assessment."
        )

    for item in interactions:
        if not isinstance(item, Mapping):
            continue
        finding_index += 1
        agents = item.get("interacting_agents", [])
        agent_names = [
            agent.get("agent_name") for agent in agents
            if isinstance(agent, Mapping) and isinstance(agent.get("agent_name"), str)
        ]
        findings.append({
            "finding_id": f"risk-finding-{finding_index:04d}",
            "finding_type": "drug_interaction",
            "description": (
                f"Upstream interaction {item.get('interaction_id', 'without ID')} involving "
                f"{', '.join(agent_names) if agent_names else 'unspecified agents'}; "
                f"upstream status: {item.get('assessment_status', 'unknown')}."
            ),
            "clinical_significance": "unassessable",
            "related_medication_ids": [
                agent["reconciled_record_id"] for agent in agents
                if isinstance(agent, Mapping) and isinstance(agent.get("reconciled_record_id"), str)
            ],
            "related_discrepancy_ids": [],
            "evidence": [
                evidence.get("evidence_id")
                for evidence in item.get("evidence", [])
                if isinstance(evidence, Mapping) and isinstance(evidence.get("evidence_id"), str)
            ],
        })
        if item.get("assessment_status") != "verified":
            missing.append(
                f"Interaction {item.get('interaction_id', finding_index)} is not verified against an accessed reference."
            )
        else:
            missing.append(
                f"Patient-specific clinical impact of interaction {item.get('interaction_id', finding_index)} "
                "requires review."
            )

    risks: list[dict[str, Any]] = []
    for index, candidate in enumerate(clinical_risk_candidates or [], start=1):
        if not isinstance(candidate, Mapping):
            raise ValueError(f"clinical_risk_candidates[{index - 1}] must be an object.")
        risk_type = candidate.get("risk_type")
        severity = candidate.get("severity")
        description = candidate.get("description")
        rationale = candidate.get("clinical_rationale")
        if risk_type not in RISK_TYPES:
            raise ValueError(f"clinical_risk_candidates[{index - 1}] has unsupported risk_type.")
        if severity not in SEVERITY_ORDER:
            raise ValueError(f"clinical_risk_candidates[{index - 1}] has unsupported severity.")
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"clinical_risk_candidates[{index - 1}] requires a description.")
        if severity != "unassessable" and (not isinstance(rationale, str) or not rationale.strip()):
            raise ValueError("A clinical_rationale is required for any graded risk severity.")
        priority = candidate.get("priority")
        if priority not in {"urgent", "timely", "routine", None}:
            raise ValueError(f"clinical_risk_candidates[{index - 1}] has unsupported priority.")
        risk = {
            "risk_id": str(candidate.get("risk_id") or f"clinical-risk-{index:04d}"),
            "risk_type": risk_type,
            "description": description,
            "severity": severity,
            "related_medication_ids": list(candidate.get("related_medication_ids", [])),
            "related_discrepancy_ids": list(candidate.get("related_discrepancy_ids", [])),
            "monitoring_parameters": list(candidate.get("monitoring_parameters", [])),
            "clinical_rationale": rationale,
            "risk_likelihood": candidate.get("risk_likelihood"),
            "priority": priority,
            "recommended_action": candidate.get("recommended_action"),
        }
        risks.append(risk)
        finding_index += 1
        findings.append({
            "finding_id": f"risk-finding-{finding_index:04d}",
            "finding_type": candidate.get("finding_type", "other") if candidate.get("finding_type", "other") in FINDING_TYPES else "other",
            "description": description,
            "clinical_significance": severity,
            "related_medication_ids": risk["related_medication_ids"],
            "related_discrepancy_ids": risk["related_discrepancy_ids"],
            "evidence": list(candidate.get("evidence_ids", [])),
        })

    if not findings:
        missing.append("No patient-specific clinical findings or validated risk assessments were supplied.")
    if not patient_context:
        missing.append("Patient-specific context (diagnoses, allergies, renal/hepatic function, and relevant laboratory data) is missing.")
    if not clinical_risk_candidates:
        missing.append("No clinician/reference-assessed clinical_risk_candidates were supplied; risk severity remains unassessable.")

    graded = [risk["severity"] for risk in risks]
    overall = max(graded, key=lambda level: SEVERITY_ORDER[level]) if graded else "unassessable"
    if overall == "unassessable":
        status = "unable_to_assess"
    elif missing or any(f["clinical_significance"] == "unassessable" for f in findings):
        status = "needs_review"
    else:
        status = "completed"

    context = _patient_context(patient_context or {})
    patient_id = reconciliation.get("patient_id") or (patient_context or {}).get("patient_id") or ""
    return {
        "assessment_id": assessment_id,
        "patient_id": patient_id,
        "encounter_id": reconciliation.get("encounter_id"),
        "discrepancy_assessment_id": discrepancy_assessment.get("assessment_id"),
        "assessment_date": datetime.now(timezone.utc).isoformat(),
        "assessed_by": None,
        "patient_context": context,
        "clinical_findings": findings,
        "medication_related_risks": risks,
        "overall_risk_level": overall,
        "risk_rationale": (
            "Overall risk reflects only explicitly supplied clinical risk assessments. "
            "Upstream discrepancy and interaction findings are retained for review but are not independently severity-graded."
        ),
        "missing_information": missing,
        "assessment_status": status,
        "requires_pharmacist_review": True,
        "clinical_notes": "Decision-support output only; requires qualified pharmacist/prescriber review. No medication orders were changed.",
    }


def clinical_risk_assessment_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 7 handler integrating validated Stage 4-6 outputs."""
    outputs = context.get("outputs", {})
    if not isinstance(outputs, Mapping):
        outputs = {}
    required = ("reconciliation", "discrepancy_assessment", "drug_interaction_assessment")
    absent = [key for key in required if not isinstance(outputs.get(key), Mapping)]
    if absent:
        return StageOutput(payload={}, status="FAIL", notes=[f"Required upstream output(s) missing: {', '.join(absent)}."])
    initial = context.get("input", {})
    if not isinstance(initial, Mapping):
        initial = {}
    try:
        result = assess_clinical_risk(
            outputs["reconciliation"],
            outputs["discrepancy_assessment"],
            outputs["drug_interaction_assessment"],
            patient_context=initial.get("patient_context", {}),
            clinical_risk_candidates=initial.get("clinical_risk_candidates", []),
            assessment_id=initial.get("clinical_risk_assessment_id", "clinical-risk-assessment-auto"),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    return StageOutput(
        payload=result,
        status="NEEDS_REVIEW",
        notes=[
            f"{len(result['clinical_findings'])} upstream clinical finding(s) integrated.",
            f"Overall risk level: {result['overall_risk_level']}; pharmacist review is required.",
        ],
    )
