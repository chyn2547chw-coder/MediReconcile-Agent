"""Stage 9: structural, traceability, and cross-stage output verification.

Checks consistency and provenance of supplied workflow outputs. It cannot prove
clinical correctness or independently validate external evidence.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from jsonschema import Draft202012Validator

from .orchestrator import StageOutput, SCHEMA_DIR


UPSTREAM_KEYS = (
    "reconciliation", "discrepancy_assessment",
    "drug_interaction_assessment", "clinical_assessment",
    "clinical_recommendations",
)


def _unique_ids(items: Any, key: str, label: str, findings: list[dict[str, Any]]) -> set[str]:
    found: set[str] = set()
    if not isinstance(items, list):
        findings.append({"finding_id": f"{label}-not-list", "severity": "critical", "section": label,
                         "description": f"{label} must be a list.", "required_action": "Correct the upstream payload."})
        return found
    for index, item in enumerate(items):
        value = item.get(key) if isinstance(item, Mapping) else None
        if not isinstance(value, str) or not value:
            findings.append({"finding_id": f"{label}-missing-id-{index}", "severity": "major", "section": label,
                             "description": f"{label}[{index}] has no valid {key}.", "required_action": "Add or correct the source identifier."})
        elif value in found:
            findings.append({"finding_id": f"{label}-duplicate-{index}", "severity": "critical", "section": label,
                             "description": f"Duplicate {key}: {value}.", "required_action": "Resolve duplicate identifiers and references."})
        else:
            found.add(value)
    return found


def verify_workflow_outputs(
    reconciliation: Mapping[str, Any],
    discrepancy_assessment: Mapping[str, Any],
    drug_interaction_assessment: Mapping[str, Any],
    clinical_assessment: Mapping[str, Any],
    clinical_recommendations: Mapping[str, Any],
    *,
    upstream_statuses: Mapping[str, str] | None = None,
    verification_report_id: str = "output-verification-auto",
) -> dict[str, Any]:
    """Verify schemas, identifiers, cross-references, and approval-state safety."""
    payloads = {
        "reconciliation": reconciliation,
        "discrepancy_assessment": discrepancy_assessment,
        "drug_interaction_assessment": drug_interaction_assessment,
        "clinical_assessment": clinical_assessment,
        "clinical_recommendations": clinical_recommendations,
    }
    findings: list[dict[str, Any]] = []
    sections: list[dict[str, Any]] = []

    schemas = {
        "reconciliation": "reconciliation.schema.json",
        "discrepancy_assessment": "discrepancy.schema.json",
        "drug_interaction_assessment": "drug-interaction.schema.json",
        "clinical_assessment": "clinical-assessment.schema.json",
        "clinical_recommendations": "clinical-recommendation.schema.json",
    }
    for name, payload in payloads.items():
        schema_path = SCHEMA_DIR / schemas[name]
        section_findings: list[str] = []
        try:
            import json
            with schema_path.open(encoding="utf-8") as stream:
                schema = json.load(stream)
            errors = sorted(Draft202012Validator(schema).iter_errors(payload), key=lambda err: list(err.path))
            section_findings = [f"{'/'.join(str(p) for p in error.path) or '<root>'}: {error.message}" for error in errors]
        except (OSError, ValueError) as exc:
            section_findings = [f"Could not load {schemas[name]}: {exc}"]
        for index, message in enumerate(section_findings):
            findings.append({"finding_id": f"schema-{name}-{index}", "severity": "critical", "section": name,
                             "description": message, "required_action": "Correct the payload or schema loading issue."})
        sections.append({"section": name, "status": "FAIL" if section_findings else "PASS",
                         "checks_performed": ["JSON Schema structural validation"],
                         "issues": section_findings})

    reconciled = reconciliation.get("reconciled_medications", [])
    med_ids = _unique_ids(reconciled, "reconciled_record_id", "reconciled_medications", findings)
    discrepancy_ids = _unique_ids(discrepancy_assessment.get("discrepancies", []), "discrepancy_id", "discrepancies", findings)
    interaction_ids = _unique_ids(drug_interaction_assessment.get("interactions", []), "interaction_id", "interactions", findings)
    risks = clinical_assessment.get("medication_related_risks", [])
    risk_ids = _unique_ids(risks, "risk_id", "clinical_risks", findings)
    recommendations = clinical_recommendations.get("recommendations", [])
    recommendation_ids = _unique_ids(recommendations, "recommendation_id", "recommendations", findings)

    def check_refs(items: Any, field: str, valid: set[str], section: str) -> None:
        if not isinstance(items, list):
            return
        for index, item in enumerate(items):
            if not isinstance(item, Mapping):
                continue
            refs = item.get(field, [])
            if not isinstance(refs, list):
                continue
            for ref in refs:
                if ref not in valid:
                    findings.append({"finding_id": f"broken-{section}-{field}-{index}-{len(findings)}",
                                     "severity": "critical", "section": section,
                                     "description": f"{field} references unknown identifier {ref!r}.",
                                     "required_action": "Correct the reference or restore the missing upstream finding."})

    check_refs(recommendations, "related_discrepancy_ids", discrepancy_ids, "recommendations")
    check_refs(recommendations, "related_interaction_ids", interaction_ids, "recommendations")
    check_refs(recommendations, "related_clinical_risk_ids", risk_ids, "recommendations")

    def check_medication_objects(items: Any, section: str) -> None:
        if not isinstance(items, list):
            return
        for index, item in enumerate(items):
            if not isinstance(item, Mapping):
                continue
            reference = item.get("reconciled_record_id")
            if reference is not None and reference not in med_ids:
                findings.append({"finding_id": f"broken-medication-reference-{section}-{index}",
                                 "severity": "critical", "section": section,
                                 "description": f"Unknown reconciled medication identifier {reference!r}.",
                                 "required_action": "Correct the medication reference or restore the missing reconciled record."})

    for index, recommendation in enumerate(recommendations if isinstance(recommendations, list) else []):
        if isinstance(recommendation, Mapping):
            check_medication_objects(recommendation.get("medications_involved", []), f"recommendation-{index}")
    for index, interaction in enumerate(drug_interaction_assessment.get("interactions", [])):
        if isinstance(interaction, Mapping):
            check_medication_objects(interaction.get("interacting_agents", []), f"interaction-{index}")
    for index, risk in enumerate(risks):
        if isinstance(risk, Mapping):
            check_refs([{"related_medication_ids": risk.get("related_medication_ids", [])}],
                       "related_medication_ids", med_ids, f"clinical-risk-{index}")

    # A draft recommendation cannot be elevated to approved/implemented without
    # a separate, explicit authorization workflow (not accepted by this stage).
    for index, item in enumerate(recommendations if isinstance(recommendations, list) else []):
        if isinstance(item, Mapping) and str(item.get("recommendation_status", "")).lower() in {"approved", "implemented", "authorized", "completed"}:
            findings.append({"finding_id": f"unauthorized-approval-{index}", "severity": "critical",
                             "section": "clinical_recommendations",
                             "description": "Recommendation is marked approved/implemented without an authorization record in this workflow.",
                             "required_action": "Restore draft/review status and obtain documented professional approval outside this automated stage."})

    statuses = dict(upstream_statuses or {})
    for stage, status in statuses.items():
        if status in {"NEEDS_REVIEW", "BLOCKED", "FAIL", "NOT_RUN"}:
            findings.append({"finding_id": f"upstream-status-{stage}", "severity": "major" if status == "NEEDS_REVIEW" else "critical",
                             "section": stage, "description": f"Upstream stage status is {status}.",
                             "required_action": "Resolve or explicitly retain the upstream review requirement before final reporting."})

    critical = any(item["severity"] == "critical" for item in findings)
    overall = "FAIL" if critical else ("NEEDS_REVIEW" if findings else "PASS")
    for section in sections:
        relevant = [item for item in findings if item["section"] == section["section"]]
        if relevant and section["status"] != "FAIL":
            section["status"] = "NEEDS_REVIEW"
            section["issues"].extend(item["description"] for item in relevant)
        elif relevant:
            section["issues"].extend(item["description"] for item in relevant)
    return {
        "verification_report_id": verification_report_id,
        "patient_id": reconciliation.get("patient_id", ""),
        "encounter_id": reconciliation.get("encounter_id"),
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "sections": sections,
        "findings": findings,
        "overall_status": overall,
        "handoff_ready": overall != "FAIL",
        "requires_pharmacist_review": True,
        "limitations": [
            "Structural validity and identifier traceability do not establish clinical correctness.",
            "External evidence sources have not been independently checked by this verification stage.",
            "PASS does not replace pharmacist review or professional approval.",
            "No medication orders are created, changed, approved, or implemented."
        ],
        "summary": f"ตรวจสอบผลลัพธ์ 5 ส่วน พบประเด็น {len(findings)} รายการ; สถานะ {overall}",
    }


def output_verification_handler(context: Mapping[str, Any]) -> StageOutput:
    outputs = context.get("outputs", {})
    if not isinstance(outputs, Mapping):
        outputs = {}
    absent = [key for key in UPSTREAM_KEYS if not isinstance(outputs.get(key), Mapping)]
    if absent:
        return StageOutput(payload={}, status="FAIL",
                           notes=[f"Required upstream output(s) missing: {', '.join(absent)}."])
    initial = context.get("input", {})
    if not isinstance(initial, Mapping):
        initial = {}
    report = verify_workflow_outputs(
        *(outputs[key] for key in UPSTREAM_KEYS),
        upstream_statuses=context.get("stage_statuses", {}),
        verification_report_id=initial.get("verification_report_id", "output-verification-auto"),
    )
    return StageOutput(payload=report, status=report["overall_status"],
                       notes=[report["summary"], "Automated checks do not constitute clinical approval."])
