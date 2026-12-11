"""Stage 4: compare standardized medication records across care transitions.

This stage detects documented differences only. It does not decide that a
change is clinically appropriate or intentional; undocumented intent remains
unclear and requires pharmacist/prescriber confirmation.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Mapping
import re

from .orchestrator import StageOutput

CARE_STAGES = {
    "pre_admission", "during_admission", "discharge",
    "outpatient", "transfer", "other", "unknown",
}


def _identity(medication: Mapping[str, Any]) -> str:
    generic = medication.get("generic_name")
    name = generic if isinstance(generic, str) and generic.strip() else medication.get("medication_name", "")
    return re.sub(r"\s+", " ", str(name).strip()).casefold()


def _regimen(medication: Mapping[str, Any]) -> dict[str, Any]:
    return {
        key: medication.get(key)
        for key in (
            "dose", "dose_unit", "strength", "dosage_form", "route",
            "frequency", "duration", "prn", "administration_instructions",
        )
        if key in medication
    }


def _changes(previous: Mapping[str, Any] | None, current: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    if previous is None and current is None:
        return []
    if previous is None:
        return [{
            "change_type": "medication_added",
            "previous_value": None,
            "new_value": "Medication record present",
            "description": "Medication appears in this care stage but no earlier-stage record was supplied.",
            "intentionality": "unclear",
            "supporting_source_ids": [],
        }]
    if current is None:
        return [{
            "change_type": "medication_discontinued",
            "previous_value": "Medication record present",
            "new_value": None,
            "description": "Medication is absent from this care stage; absence alone does not prove discontinuation.",
            "intentionality": "unclear",
            "supporting_source_ids": [],
        }]

    field_types = {
        "dose": "dose_changed",
        "dose_unit": "other",
        "strength": "other",
        "dosage_form": "dosage_form_changed",
        "route": "route_changed",
        "frequency": "frequency_changed",
        "duration": "duration_changed",
    }
    changes = []
    for field, change_type in field_types.items():
        old, new = previous.get(field), current.get(field)
        if old != new and (old is not None or new is not None):
            changes.append({
                "change_type": change_type,
                "previous_value": None if old is None else str(old),
                "new_value": None if new is None else str(new),
                "description": f"{field} differs between supplied care-stage records.",
                "intentionality": "unclear",
                "supporting_source_ids": [],
            })
    return changes


def reconcile_medication_data(
    payload: Mapping[str, Any],
    *,
    care_stage_by_source_id: Mapping[str, str] | None = None,
    reconciliation_id: str = "reconciliation-auto",
) -> dict[str, Any]:
    """Build a schema-shaped comparison; stage assignment must be explicit."""
    if not isinstance(payload, Mapping):
        raise TypeError("standardized_medication_data must be an object.")
    patient = payload.get("patient", {})
    encounter = payload.get("encounter", {})
    records = payload.get("medication_records")
    if not isinstance(patient, Mapping) or not isinstance(encounter, Mapping):
        raise ValueError("Patient and encounter objects are required.")
    if not isinstance(records, list):
        raise ValueError("medication_records must be a list.")

    stage_map = dict(care_stage_by_source_id or {})
    source_records = []
    groups: dict[str, list[tuple[dict[str, Any], str, str]]] = defaultdict(list)
    unresolved = []
    record_ids = set()
    source_ids = set()

    for index, record in enumerate(records, start=1):
        if not isinstance(record, Mapping) or not isinstance(record.get("medication"), Mapping) or not isinstance(record.get("source"), Mapping):
            unresolved.append({
                "issue_id": f"issue-invalid-{index}",
                "related_record_ids": [],
                "description": "Medication record is missing a valid medication or source object.",
                "reason": "Required Stage 3 record structure is incomplete.",
                "status": "clarification_required",
                "recommended_action": "Review the source record before reconciliation.",
            })
            continue
        record_id = record.get("record_id")
        source = record["source"]
        source_id = source.get("source_id")
        if not isinstance(record_id, str) or not record_id or not isinstance(source_id, str) or not source_id:
            unresolved.append({
                "issue_id": f"issue-identifiers-{index}",
                "related_record_ids": [],
                "description": "Medication record or source identifier is missing.",
                "reason": "Traceability cannot be established.",
                "status": "clarification_required",
                "recommended_action": "Correct source identifiers before reconciliation.",
            })
            continue
        if record_id in record_ids or source_id in source_ids:
            unresolved.append({
                "issue_id": f"issue-duplicate-id-{index}",
                "related_record_ids": [record_id],
                "description": "Duplicate record_id or source_id detected.",
                "reason": "Record references must be unique for auditable reconciliation.",
                "status": "clarification_required",
                "recommended_action": "Resolve duplicate identifiers before downstream assessment.",
            })
            continue
        record_ids.add(record_id)
        source_ids.add(source_id)
        care_stage = stage_map.get(source_id, "unknown")
        if care_stage not in CARE_STAGES:
            care_stage = "unknown"
        source_records.append({
            "record_id": record_id,
            "source_id": source_id,
            "care_stage": care_stage,
            "source_date": source.get("document_date"),
            "source_description": source.get("document_name") or source.get("source_type"),
        })
        med = dict(record["medication"])
        groups[_identity(med)].append((med, record_id, source_id))

    reconciled = []
    for number, (identity, items) in enumerate(sorted(groups.items()), start=1):
        by_stage: dict[str, list[tuple[dict[str, Any], str, str]]] = defaultdict(list)
        for med, record_id, source_id in items:
            stage = stage_map.get(source_id, "unknown")
            if stage not in CARE_STAGES:
                stage = "unknown"
            by_stage[stage].append((med, record_id, source_id))

        # For a stage with multiple entries, retain all source references and flag ambiguity.
        selected = {}
        for stage, stage_items in by_stage.items():
            selected[stage] = stage_items[0]
            if len(stage_items) > 1:
                unresolved.append({
                    "issue_id": f"issue-multiple-{number}-{stage}",
                    "related_record_ids": [x[1] for x in stage_items],
                    "description": f"Multiple records for the same medication identity occur in {stage}.",
                    "reason": "The records may represent duplicates or separate regimens.",
                    "status": "clarification_required",
                    "recommended_action": "Review all records and determine whether they represent intentional concurrent therapy.",
                })

        pre = selected.get("pre_admission")
        during = selected.get("during_admission")
        discharge = selected.get("discharge")
        baseline = pre or during or discharge or next(iter(items))
        medication_name = baseline[0].get("medication_name") or identity
        changes = []
        if pre and during:
            changes.extend(_changes(pre[0], during[0]))
        elif pre and not during and discharge:
            changes.extend(_changes(pre[0], None))
        if during and discharge:
            changes.extend(_changes(during[0], discharge[0]))
        elif pre and not discharge and during:
            changes.extend(_changes(during[0], None))
        if not pre and during:
            changes.extend(_changes(None, during[0]))
        elif not pre and not during and discharge:
            changes.extend(_changes(None, discharge[0]))

        # Add source IDs to change records conservatively.
        for change in changes:
            change["supporting_source_ids"] = sorted({x[2] for x in items})

        if changes:
            status = "modified"
        elif pre and during or during and discharge or pre and discharge:
            status = "continued"
        elif not pre and not during and discharge:
            status = "added"
        else:
            status = "unresolved"

        def regimen(item):
            return _regimen(item[0]) if item else None

        if any(stage == "unknown" for stage in by_stage):
            unresolved.append({
                "issue_id": f"issue-care-stage-{number}",
                "related_record_ids": [x[1] for x in items if stage_map.get(x[2], "unknown") == "unknown"],
                "description": f"Care stage is unknown for {medication_name}.",
                "reason": "Source type alone is not sufficient to infer when the medication was used.",
                "status": "clarification_required",
                "recommended_action": "Assign the source to a documented care stage before finalizing comparison.",
            })

        reconciled.append({
            "reconciled_record_id": f"reconciled-{number:04d}",
            "medication_name": medication_name,
            "generic_name": baseline[0].get("generic_name"),
            "source_record_ids": sorted({x[1] for x in items}),
            "reconciliation_status": status,
            "pre_admission_regimen": regimen(pre),
            "during_admission_regimen": regimen(during),
            "discharge_regimen": regimen(discharge),
            "identified_changes": changes,
            "discrepancy_ids": [],
            "clinical_rationale": None,
            "review_required": True,
            "notes": "Change intentionality and clinical rationale are not inferred; pharmacist/prescriber review is required.",
        })

    all_stages_known = bool(source_records) and all(x["care_stage"] != "unknown" for x in source_records)
    now = datetime.now(timezone.utc).isoformat()
    return {
        "reconciliation_id": reconciliation_id,
        "patient_id": patient.get("patient_id", ""),
        "encounter_id": encounter.get("encounter_id", ""),
        "reconciliation_date": now,
        "reconciliation_performed_by": None,
        "source_records": source_records,
        "reconciled_medications": reconciled,
        "overall_status": "needs_review",
        "unresolved_issues": unresolved,
        "summary": (
            f"Compared {len(records)} medication records across supplied sources. "
            "All detected changes remain unconfirmed until clinical documentation is reviewed."
        ),
        "verification_status": "needs_review",
    }


def medication_reconciliation_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 4 handler; care-stage mapping is supplied explicitly by the caller."""
    outputs = context.get("outputs", {})
    standardized = outputs.get("standardized_medication_data") if isinstance(outputs, Mapping) else None
    if not isinstance(standardized, Mapping):
        return StageOutput(payload={}, status="FAIL",
                           notes=["Validated Stage 3 standardized_medication_data output is required."])
    care_stage_map = context.get("input", {}).get("care_stage_by_source_id", {})
    try:
        result = reconcile_medication_data(
            standardized,
            care_stage_by_source_id=care_stage_map if isinstance(care_stage_map, Mapping) else {},
            reconciliation_id=context.get("input", {}).get("reconciliation_id", "reconciliation-auto"),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    notes = [f"{len(result['reconciled_medications'])} medication identity group(s) compared."]
    notes.append("Care-stage assignment and change intent require documented evidence; no medication orders were changed.")
    return StageOutput(payload=result, status="NEEDS_REVIEW", notes=notes)
