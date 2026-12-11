#!/usr/bin/env python3
"""Validate synthetic end-to-end payloads and cross-stage identifier handoffs.

The fixture contains fictional placeholders only. It is not clinical test data.
"""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / ".agents" / "schemas"
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "valid_pipeline.json"

SCHEMA_FILES = {
    "medication_data": "medication-data.schema.json",
    "reconciliation": "reconciliation.schema.json",
    "discrepancy": "discrepancy.schema.json",
    "clinical_assessment": "clinical-assessment.schema.json",
    "drug_interaction": "drug-interaction.schema.json",
    "clinical_recommendation": "clinical-recommendation.schema.json",
}


def load_json(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def require_subset(actual, expected, label: str) -> None:
    missing = set(actual) - set(expected)
    if missing:
        raise AssertionError(f"{label} references missing IDs: {sorted(missing)}")


def main() -> int:
    payloads = load_json(FIXTURE_PATH)
    schemas = {key: load_json(SCHEMA_DIR / name) for key, name in SCHEMA_FILES.items()}

    for key, schema in schemas.items():
        Draft202012Validator(schema).validate(payloads[key])
        print(f"PASS sample payload conforms to {SCHEMA_FILES[key]}")

    med = payloads["medication_data"]
    rec = payloads["reconciliation"]
    disc = payloads["discrepancy"]
    clinical = payloads["clinical_assessment"]
    ddi = payloads["drug_interaction"]
    recommendation = payloads["clinical_recommendation"]

    patient_id = med["patient"]["patient_id"]
    encounter_id = med["encounter"]["encounter_id"]
    for key, data in payloads.items():
        if key == "medication_data":
            continue
        if data.get("patient_id") != patient_id:
            raise AssertionError(f"{key}.patient_id does not match medication data")
        if data.get("encounter_id") not in (None, encounter_id):
            raise AssertionError(f"{key}.encounter_id does not match medication data")
    print("PASS patient_id and encounter_id continuity")

    medication_ids = {x["record_id"] for x in med["medication_records"]}
    source_ids = {x["source"]["source_id"] for x in med["medication_records"]}
    reconciled_ids = {x["reconciled_record_id"] for x in rec["reconciled_medications"]}
    discrepancy_ids = {x["discrepancy_id"] for x in disc["discrepancies"]}
    interaction_ids = {x["interaction_id"] for x in ddi["interactions"]}
    risk_ids = {x["risk_id"] for x in clinical.get("medication_related_risks", [])}

    require_subset({x["record_id"] for x in rec["source_records"]}, medication_ids, "reconciliation.source_records.record_id")
    require_subset({x["source_id"] for x in rec["source_records"]}, source_ids, "reconciliation.source_records.source_id")
    for item in rec["reconciled_medications"]:
        require_subset(set(item["source_record_ids"]), medication_ids, f"reconciled medication {item['reconciled_record_id']}.source_record_ids")
        require_subset(set(item.get("discrepancy_ids", [])), discrepancy_ids, f"reconciled medication {item['reconciled_record_id']}.discrepancy_ids")
    for item in disc["discrepancies"]:
        if item.get("medication_record_id"):
            require_subset({item["medication_record_id"]}, medication_ids, f"discrepancy {item['discrepancy_id']}.medication_record_id")
        for evidence in item.get("supporting_evidence", []):
            require_subset({evidence["source_id"]}, source_ids, f"evidence {evidence['evidence_id']}.source_id")
    if clinical.get("discrepancy_assessment_id") != disc["assessment_id"]:
        raise AssertionError("clinical_assessment.discrepancy_assessment_id does not match discrepancy assessment_id")
    for group_name in ("clinical_findings", "medication_related_risks"):
        for item in clinical.get(group_name, []):
            require_subset(set(item.get("related_medication_ids", [])), medication_ids, f"{group_name}.{item.get('finding_id', item.get('risk_id'))}.related_medication_ids")
            require_subset(set(item.get("related_discrepancy_ids", [])), discrepancy_ids, f"{group_name}.{item.get('finding_id', item.get('risk_id'))}.related_discrepancy_ids")
    if ddi.get("reconciliation_id") != rec["reconciliation_id"]:
        raise AssertionError("drug_interaction.reconciliation_id does not match reconciliation_id")
    for interaction in ddi["interactions"]:
        for agent in interaction["interacting_agents"]:
            if agent.get("medication_record_id"):
                require_subset({agent["medication_record_id"]}, medication_ids, "interaction agent medication_record_id")
            if agent.get("reconciled_record_id"):
                require_subset({agent["reconciled_record_id"]}, reconciled_ids, "interaction agent reconciled_record_id")
    if recommendation.get("clinical_assessment_id") != clinical["assessment_id"]:
        raise AssertionError("recommendation clinical_assessment_id mismatch")
    if recommendation.get("discrepancy_assessment_id") != disc["assessment_id"]:
        raise AssertionError("recommendation discrepancy_assessment_id mismatch")
    if recommendation.get("drug_interaction_assessment_id") != ddi["assessment_id"]:
        raise AssertionError("recommendation drug_interaction_assessment_id mismatch")
    for item in recommendation["recommendations"]:
        require_subset(set(item.get("related_discrepancy_ids", [])), discrepancy_ids, "recommendation related_discrepancy_ids")
        require_subset(set(item.get("related_interaction_ids", [])), interaction_ids, "recommendation related_interaction_ids")
        require_subset(set(item.get("related_clinical_risk_ids", [])), risk_ids, "recommendation related_clinical_risk_ids")
        for med_ref in item.get("medications_involved", []):
            if med_ref.get("medication_record_id"):
                require_subset({med_ref["medication_record_id"]}, medication_ids, "recommendation medication_record_id")
            if med_ref.get("reconciled_record_id"):
                require_subset({med_ref["reconciled_record_id"]}, reconciled_ids, "recommendation reconciled_record_id")

    print("PASS cross-stage identifiers and references")
    print("All six synthetic pipeline payloads passed schema and handoff tests.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
