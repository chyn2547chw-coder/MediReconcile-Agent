"""Stage 1: deterministic document intake and quality assessment.

This module inventories supplied document metadata. It does not read PDF/image
bytes or perform OCR. A future document-reader adapter may supply extracted
text and page metadata; unknown information remains explicitly unknown.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from jsonschema import Draft202012Validator

from .orchestrator import StageOutput


DOCUMENT_TYPES = {
    "prescription_record",
    "medication_history",
    "inpatient_medication_chart",
    "discharge_summary",
    "laboratory_report",
    "clinical_note",
    "other",
    "unknown",
}
TREATMENT_PERIODS = {
    "pre_admission",
    "during_hospitalization",
    "at_discharge",
    "other",
    "unknown",
}


def _clean_string(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def process_documents(
    documents: Sequence[Mapping[str, Any]],
    *,
    document_inventory_id: str,
    patient_id: str | None = None,
    encounter_id: str | None = None,
) -> dict[str, Any]:
    """Build a traceable inventory without guessing missing document facts."""
    inventory: list[dict[str, Any]] = []

    for index, raw in enumerate(documents, start=1):
        document_id = _clean_string(raw.get("document_id")) or f"document-{index}"
        document_name = _clean_string(raw.get("document_name"))
        if not document_name:
            document_name = _clean_string(raw.get("filename")) or document_id

        document_type = raw.get("document_type", "unknown")
        if document_type not in DOCUMENT_TYPES:
            document_type = "unknown"

        treatment_period = raw.get("treatment_period", "unknown")
        if treatment_period not in TREATMENT_PERIODS:
            treatment_period = "unknown"

        page_count = raw.get("page_count")
        if not isinstance(page_count, int) or isinstance(page_count, bool) or page_count < 1:
            page_count = None

        pages_received = raw.get("pages_received", [])
        if not isinstance(pages_received, list):
            pages_received = []
        pages_received = sorted({
            page for page in pages_received
            if isinstance(page, int) and not isinstance(page, bool) and page > 0
        })

        missing_pages = raw.get("missing_pages", [])
        if not isinstance(missing_pages, list):
            missing_pages = []
        missing_pages = sorted({
            page for page in missing_pages
            if isinstance(page, int) and not isinstance(page, bool) and page > 0
        })

        if page_count is not None and pages_received:
            missing_pages = sorted(set(missing_pages) | (set(range(1, page_count + 1)) - set(pages_received)))
        if page_count is not None and any(page > page_count for page in pages_received):
            # Invalid page references are surfaced rather than silently accepted.
            invalid_pages = sorted(page for page in pages_received if page > page_count)
        else:
            invalid_pages = []

        unclear = raw.get("unclear_information", [])
        unclear = [str(item) for item in unclear if item is not None] if isinstance(unclear, list) else []
        conflicts = raw.get("conflicting_information", [])
        conflicts = [str(item) for item in conflicts if item is not None] if isinstance(conflicts, list) else []

        readability = raw.get("readability_status", "not_assessed")
        if readability not in {"readable", "partially_readable", "unreadable", "not_assessed"}:
            readability = "not_assessed"

        if page_count is not None and (missing_pages or invalid_pages):
            completeness = "incomplete"
        else:
            completeness = raw.get("completeness_status", "unknown")
            if completeness not in {"complete", "incomplete", "unknown"}:
                completeness = "unknown"

        reasons: list[str] = []
        if document_type == "unknown":
            reasons.append("Document type has not been identified.")
        if treatment_period == "unknown":
            reasons.append("Treatment period has not been identified.")
        if readability in {"partially_readable", "unreadable", "not_assessed"}:
            reasons.append(f"Readability status is {readability}.")
        if completeness != "complete":
            reasons.append(f"Completeness status is {completeness}.")
        if unclear:
            reasons.append("Document contains unclear information.")
        if conflicts:
            reasons.append("Document contains conflicting information.")
        if invalid_pages:
            reasons.append(f"Page numbers exceed declared page_count: {invalid_pages}.")

        inventory.append({
            "document_id": document_id,
            "source_id": _clean_string(raw.get("source_id")) or None,
            "document_name": document_name,
            "document_type": document_type,
            "information_source": _clean_string(raw.get("information_source")) or "not_recorded",
            "treatment_period": treatment_period,
            "readability_status": readability,
            "completeness_status": completeness,
            "page_count": page_count,
            "pages_received": pages_received,
            "missing_pages": missing_pages,
            "unclear_information": unclear,
            "conflicting_information": conflicts,
            "review_required": bool(reasons),
            "review_reasons": reasons,
            "extraction_input_available": bool(_clean_string(raw.get("extracted_text"))),
        })

    if not inventory:
        overall_status = "no_documents"
        summary = "No documents were supplied; medication extraction cannot start."
    elif any(item["readability_status"] == "unreadable" for item in inventory):
        overall_status = "blocked"
        summary = "At least one document is unreadable; resolve document access or readability before extraction."
    elif any(item["review_required"] for item in inventory):
        overall_status = "needs_review"
        summary = "Document inventory completed with unresolved quality or classification items."
    else:
        overall_status = "ready_for_extraction"
        summary = "All supplied documents passed the configured intake checks."

    result = {
        "document_inventory_id": document_inventory_id,
        "patient_id": patient_id,
        "encounter_id": encounter_id,
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "documents": inventory,
        "overall_status": overall_status,
        "summary": summary,
    }
    return result


def document_processing_handler(context: Mapping[str, Any]) -> StageOutput:
    """Default Stage 1 handler used by the pipeline when no override is given."""
    initial_input = context.get("input", {})
    documents = initial_input.get("documents", [])
    if not isinstance(documents, list):
        return StageOutput(
            payload=process_documents([], document_inventory_id="invalid-input"),
            status="NEEDS_REVIEW",
            notes=["Input field 'documents' must be a list."],
        )

    inventory = process_documents(
        documents,
        document_inventory_id=str(initial_input.get("document_inventory_id") or "document-inventory-001"),
        patient_id=initial_input.get("patient_id"),
        encounter_id=initial_input.get("encounter_id"),
    )
    if inventory["overall_status"] == "blocked":
        status = "FAIL"
    elif inventory["overall_status"] in {"needs_review", "no_documents"}:
        status = "NEEDS_REVIEW"
    else:
        status = "PASS"

    return StageOutput(
        payload=inventory,
        status=status,
        notes=[inventory["summary"]],
    )


def validate_document_inventory(payload: Mapping[str, Any], schema: Mapping[str, Any]) -> list[str]:
    """Expose schema validation for callers and focused tests."""
    validator = Draft202012Validator(schema)
    return [error.message for error in validator.iter_errors(payload)]
