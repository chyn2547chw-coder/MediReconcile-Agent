"""Stage 3: conservative, traceable medication data normalization.

Only deterministic spelling/format aliases are normalized. Drug identity,
brand/generic equivalence, formulation equivalence, and clinical dose
appropriateness are never inferred without a trusted reference source.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

from .orchestrator import StageOutput

_ROUTE_ALIASES = {
    "po": "oral",
    "p.o.": "oral",
    "by mouth": "oral",
    "per oral": "oral",
    "iv": "intravenous",
    "i.v.": "intravenous",
    "im": "intramuscular",
    "i.m.": "intramuscular",
    "sc": "subcutaneous",
    "s.c.": "subcutaneous",
    "sq": "subcutaneous",
    "topical": "topical",
    "inhaled": "inhalation",
    "inh": "inhalation",
    "ophthalmic": "ophthalmic",
    "otic": "otic",
}

_FREQUENCY_ALIASES = {
    "od": "once daily",
    "qd": "once daily",
    "once a day": "once daily",
    "bd": "twice daily",
    "bid": "twice daily",
    "twice a day": "twice daily",
    "tds": "three times daily",
    "tid": "three times daily",
    "three times a day": "three times daily",
    "qds": "four times daily",
    "qid": "four times daily",
    "four times a day": "four times daily",
    "prn": "as needed",
    "q6h": "every 6 hours",
    "q8h": "every 8 hours",
    "q12h": "every 12 hours",
}

_FORM_ALIASES = {
    "tab": "tablet",
    "tabs": "tablet",
    "cap": "capsule",
    "caps": "capsule",
    "oral soln": "oral solution",
    "susp": "oral suspension",
    "inj": "injection",
    "oint": "ointment",
    "crm": "cream",
    "eye drops": "ophthalmic solution",
    "ear drops": "otic solution",
}

_UNIT_ALIASES = {
    "mcg": "microgram",
    "ug": "microgram",
    "µg": "microgram",
    "gm": "g",
    "gram": "g",
    "grams": "g",
    "iu": "international unit",
    "i.u.": "international unit",
    "units": "unit",
    "unit(s)": "unit",
    "tab": "tablet",
    "tabs": "tablet",
}


def _normalize_alias(value: Any, aliases: Mapping[str, str]) -> Any:
    if not isinstance(value, str):
        return value
    cleaned = " ".join(value.strip().split())
    return aliases.get(cleaned.casefold(), cleaned)


def _normalize_strength(value: Any) -> Any:
    """Normalize spacing only; never convert strength units or concentrations."""
    if not isinstance(value, str):
        return value
    return " ".join(value.strip().split())


def standardize_medication_data(payload: Mapping[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Return a copied medication-data payload with conservative field cleanup."""
    if not isinstance(payload, Mapping):
        raise TypeError("medication_data must be an object.")
    result = deepcopy(dict(payload))
    records = result.get("medication_records")
    if not isinstance(records, list):
        raise ValueError("medication_records must be a list.")

    issues: list[str] = []
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict) or not isinstance(record.get("medication"), dict):
            issues.append(f"Record {index}: medication record structure is invalid.")
            continue

        medication = record["medication"]
        original_name = medication.get("medication_name")
        if not isinstance(original_name, str) or not original_name.strip():
            issues.append(f"Record {index}: medication name is missing.")
        else:
            medication["medication_name"] = " ".join(original_name.strip().split())

        changes: list[str] = []
        for field, aliases in (
            ("route", _ROUTE_ALIASES),
            ("frequency", _FREQUENCY_ALIASES),
            ("dosage_form", _FORM_ALIASES),
            ("dose_unit", _UNIT_ALIASES),
        ):
            before = medication.get(field)
            after = _normalize_alias(before, aliases)
            if after != before:
                medication[field] = after
                changes.append(field)

        before_strength = medication.get("strength")
        after_strength = _normalize_strength(before_strength)
        if after_strength != before_strength:
            medication["strength"] = after_strength
            changes.append("strength")

        # Preserve source and original_values exactly; no drug reference lookup is connected.
        record["standardization_status"] = "partially_standardized"
        verification = record.setdefault("verification", {})
        verification["status"] = "needs_review"
        note = (
            "Deterministic terminology/format normalization only. Drug identity, "
            "active ingredient, brand equivalence, formulation, and clinical "
            "appropriateness have not been independently verified."
        )
        verification["notes"] = note
        if changes:
            issues.append(
                f"{record.get('record_id', f'record-{index}')}: normalized "
                + ", ".join(changes)
                + "; pharmacist/reference verification remains required."
            )
        else:
            issues.append(
                f"{record.get('record_id', f'record-{index}')}: no safe alias matched; "
                "record retained and requires verification."
            )

    metadata = result.setdefault("processing_metadata", {})
    metadata["workflow_stage"] = "stage_03"
    metadata["overall_status"] = "NEEDS_REVIEW"
    prior_issues = metadata.get("unresolved_issues", [])
    if not isinstance(prior_issues, list):
        prior_issues = [str(prior_issues)]
    metadata["unresolved_issues"] = prior_issues + issues
    return result, issues


def medication_standardization_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 3 handler consuming the validated Stage 2 medication payload."""
    outputs = context.get("outputs", {})
    medication_data = outputs.get("medication_data") if isinstance(outputs, Mapping) else None
    if not isinstance(medication_data, Mapping):
        return StageOutput(
            payload={},
            status="FAIL",
            notes=["Stage 2 medication_data output is missing or invalid."],
        )
    try:
        standardized, issues = standardize_medication_data(medication_data)
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    return StageOutput(
        payload=standardized,
        status="NEEDS_REVIEW",
        notes=issues or ["No medication records were supplied; pharmacist review is required."],
    )
