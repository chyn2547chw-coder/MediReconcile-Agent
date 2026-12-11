#!/usr/bin/env python3
"""Validate MediReconcile-Agent JSON Schemas and key cross-schema handoffs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / ".agents" / "schemas"

EXPECTED_FILES = {
    "medication-data.schema.json",
    "reconciliation.schema.json",
    "discrepancy.schema.json",
    "clinical-assessment.schema.json",
    "drug-interaction.schema.json",
    "clinical-recommendation.schema.json",
}


def load_schemas() -> dict[str, dict]:
    found = {path.name for path in SCHEMA_DIR.glob("*.schema.json")}
    missing = EXPECTED_FILES - found
    if missing:
        raise AssertionError(f"Missing required schema files: {sorted(missing)}")

    schemas = {}
    for name in sorted(EXPECTED_FILES):
        path = SCHEMA_DIR / name
        with path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        Draft202012Validator.check_schema(schema)
        schemas[name] = schema
        print(f"PASS schema syntax and Draft 2020-12 meta-schema: {name}")
    return schemas


def resolve_local_ref(node: dict, root: dict) -> dict:
    """Resolve local JSON Pointer references used by these schemas."""
    while isinstance(node, dict) and "$ref" in node:
        ref = node["$ref"]
        if not ref.startswith("#/"):
            raise AssertionError(f"Unsupported non-local schema reference: {ref}")
        target = root
        for part in ref[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            target = target[part]
        node = target
    return node


def get_schema_path(root: dict, path: tuple[str, ...]) -> dict:
    """Follow schema keywords and transparently resolve local $ref values."""
    node = root
    for key in path:
        node = resolve_local_ref(node, root)
        if key in ("properties", "$defs"):
            node = node.get(key, {})
        elif key == "items":
            node = node.get("items", {})
        else:
            node = node.get(key, {})
        if not node:
            return {}
    return resolve_local_ref(node, root)


def validate_handoffs(s: dict[str, dict]) -> None:
    medication = s["medication-data.schema.json"]
    reconciliation = s["reconciliation.schema.json"]
    discrepancy = s["discrepancy.schema.json"]
    clinical = s["clinical-assessment.schema.json"]
    interaction = s["drug-interaction.schema.json"]
    recommendation = s["clinical-recommendation.schema.json"]

    checks = [
        (medication, ("properties", "patient", "properties", "patient_id"), "medication-data.patient.patient_id"),
        (medication, ("properties", "encounter", "properties", "encounter_id"), "medication-data.encounter.encounter_id"),
        (medication, ("properties", "medication_records", "items", "properties", "record_id"), "medication-data.medication_records[].record_id"),
        (reconciliation, ("properties", "patient_id"), "reconciliation.patient_id"),
        (reconciliation, ("properties", "encounter_id"), "reconciliation.encounter_id"),
        (reconciliation, ("$defs", "source_record", "properties", "record_id"), "reconciliation.source_records[].record_id"),
        (discrepancy, ("properties", "patient_id"), "discrepancy.patient_id"),
        (discrepancy, ("properties", "reconciliation_id"), "discrepancy.reconciliation_id"),
        (discrepancy, ("$defs", "discrepancy", "properties", "medication_record_id"), "discrepancy.discrepancies[].medication_record_id"),
        (clinical, ("properties", "discrepancy_assessment_id"), "clinical-assessment.discrepancy_assessment_id"),
        (interaction, ("properties", "reconciliation_id"), "drug-interaction.reconciliation_id"),
        (interaction, ("$defs", "interaction_agent", "properties", "medication_record_id"), "drug-interaction.interacting_agents[].medication_record_id"),
        (recommendation, ("properties", "clinical_assessment_id"), "clinical-recommendation.clinical_assessment_id"),
        (recommendation, ("properties", "drug_interaction_assessment_id"), "clinical-recommendation.drug_interaction_assessment_id"),
        (recommendation, ("$defs", "recommendation", "properties", "related_interaction_ids"), "clinical-recommendation.recommendations[].related_interaction_ids"),
    ]

    for schema, path, label in checks:
        if not get_schema_path(schema, path):
            raise AssertionError(f"Missing handoff field: {label}")
        print(f"PASS handoff field: {label}")

def main() -> int:
    try:
        schemas = load_schemas()
        validate_handoffs(schemas)
    except (OSError, json.JSONDecodeError, AssertionError, Exception) as exc:
        print(f"SCHEMA VALIDATION FAILED: {exc}", file=sys.stderr)
        return 1

    print(f"\nAll {len(schemas)} schemas passed structural and handoff checks.")
    print("Note: runtime validation of patient-specific payload values is a separate test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
