"""Stage 2: map extracted medication candidates into the medication-data contract.

This stage deliberately does not claim to perform OCR or infer drug details.
Candidates must come from a human-reviewed input or a future document-reader /
LLM extraction adapter. Original values and source locations are preserved.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from jsonschema import Draft202012Validator

from .orchestrator import StageOutput

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / ".agents" / "schemas" / "medication-data.schema.json"


def _text(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open(encoding="utf-8") as stream:
        schema = json.load(stream)
    Draft202012Validator.check_schema(schema)
    return schema


def extract_medication_data(
    *,
    patient_id: str,
    encounter_id: str,
    medication_candidates: Sequence[Mapping[str, Any]],
    patient_data: Mapping[str, Any] | None = None,
    encounter_data: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Build medication-data payload from explicit candidates without guessing."""
    if not _text(patient_id) or not _text(encounter_id):
        raise ValueError("patient_id and encounter_id are required; do not invent identifiers.")

    patient_data = dict(patient_data or {})
    encounter_data = dict(encounter_data or {})
    issues: list[str] = []
    records: list[dict[str, Any]] = []

    for index, candidate in enumerate(medication_candidates, start=1):
        medication_input = candidate.get("medication", candidate)
        if not isinstance(medication_input, Mapping):
            issues.append(f"Candidate {index}: medication details are not a structured object.")
            continue

        name = _text(medication_input.get("medication_name"))
        if not name:
            issues.append(f"Candidate {index}: medication name is missing or unclear.")
            continue

        source_input = candidate.get("source", {})
        if not isinstance(source_input, Mapping):
            source_input = {}
        source_id = _text(source_input.get("source_id")) or _text(candidate.get("source_id"))
        source_type = _text(source_input.get("source_type")) or _text(candidate.get("source_type"))
        if not source_id or not source_type:
            issues.append(f"Candidate {index} ({name}): source_id and source_type are required for traceability.")
            continue

        record_id = _text(candidate.get("record_id")) or f"med-record-{index:04d}"
        medication = {
            "medication_name": name,
            "generic_name": _text(medication_input.get("generic_name")),
            "brand_name": _text(medication_input.get("brand_name")),
            "strength": _text(medication_input.get("strength")),
            "dosage_form": _text(medication_input.get("dosage_form")),
            "dose": medication_input.get("dose"),
            "dose_unit": _text(medication_input.get("dose_unit")),
            "route": _text(medication_input.get("route")),
            "frequency": _text(medication_input.get("frequency")),
            "indication": _text(medication_input.get("indication")),
            "duration": _text(medication_input.get("duration")),
            "start_date": medication_input.get("start_date"),
            "end_date": medication_input.get("end_date"),
            "prn": medication_input.get("prn"),
            "prn_indication": _text(medication_input.get("prn_indication")),
            "administration_instructions": _text(medication_input.get("administration_instructions")),
        }
        medication = {key: value for key, value in medication.items() if value is not None}

        source = {
            "source_id": source_id,
            "source_type": source_type,
            "document_name": _text(source_input.get("document_name")),
            "document_date": source_input.get("document_date"),
            "page_number": source_input.get("page_number"),
            "location_in_document": _text(source_input.get("location_in_document")),
        }
        source = {key: value for key, value in source.items() if value is not None}

        record: dict[str, Any] = {
            "record_id": record_id,
            "medication": medication,
            "source": source,
            "original_values": dict(medication_input),
            "standardization_status": "unverified",
            "verification": {
                "status": "unverified",
                "notes": "Extracted candidate has not yet been independently verified against the original document.",
            },
        }
        for optional_key in ("medication_status", "reconciliation_status", "clinical_notes"):
            if optional_key in candidate:
                record[optional_key] = candidate[optional_key]
        records.append(record)

        for field in ("strength", "dose", "dose_unit", "route", "frequency"):
            if medication.get(field) is None:
                issues.append(f"{record_id} ({name}): {field} is not available in the supplied extraction.")

    patient = {
        "patient_id": _text(patient_id),
        "age": patient_data.get("age"),
        "sex": patient_data.get("sex"),
        "weight_kg": patient_data.get("weight_kg"),
        "height_cm": patient_data.get("height_cm"),
        "allergies": patient_data.get("allergies", []),
        "medical_conditions": patient_data.get("medical_conditions", []),
    }
    patient = {key: value for key, value in patient.items() if value is not None}

    encounter = {
        "encounter_id": _text(encounter_id),
        "encounter_type": encounter_data.get("encounter_type"),
        "admission_date": encounter_data.get("admission_date"),
        "discharge_date": encounter_data.get("discharge_date"),
        "reconciliation_date": encounter_data.get("reconciliation_date"),
        "clinical_context": encounter_data.get("clinical_context"),
    }
    encounter = {key: value for key, value in encounter.items() if value is not None}

    payload = {
        "schema_version": "1.0.0",
        "patient": patient,
        "encounter": encounter,
        "medication_records": records,
        "processing_metadata": {
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "processed_by": "medication-data-extraction-stage",
            "workflow_stage": "stage_02",
            "overall_status": "NEEDS_REVIEW" if issues or not records else "PASS",
            "unresolved_issues": issues,
        },
    }

    validator = Draft202012Validator(_load_schema())
    errors = sorted(validator.iter_errors(payload), key=lambda error: list(error.path))
    if errors:
        detail = "; ".join(
            f"{'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ValueError(f"Medication data payload does not satisfy schema: {detail}")
    return payload, issues


def medication_extraction_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 2 adapter: consumes explicit candidates, not raw PDF/image bytes."""
    initial_input = context.get("input", {})
    candidates = initial_input.get("medication_candidates", [])
    if not isinstance(candidates, list):
        return StageOutput(
            payload={},
            status="FAIL",
            notes=["medication_candidates must be a list."],
        )

    patient_id = initial_input.get("patient_id")
    encounter_id = initial_input.get("encounter_id")
    if not _text(patient_id) or not _text(encounter_id):
        return StageOutput(
            payload={},
            status="FAIL",
            notes=["patient_id and encounter_id are required before medication extraction."],
        )

    try:
        payload, issues = extract_medication_data(
            patient_id=patient_id,
            encounter_id=encounter_id,
            medication_candidates=candidates,
            patient_data=initial_input.get("patient_data"),
            encounter_data=initial_input.get("encounter_data"),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])

    if not candidates:
        status = "NEEDS_REVIEW"
        issues = issues + ["No medication candidates were supplied; OCR / extraction adapter is not connected."]
        payload["processing_metadata"]["overall_status"] = "NEEDS_REVIEW"
        payload["processing_metadata"]["unresolved_issues"] = issues
    else:
        status = "NEEDS_REVIEW" if issues else "PASS"

    return StageOutput(payload=payload, status=status, notes=issues or ["Medication candidates mapped and schema-validated."])
