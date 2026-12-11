"""Sequential, fail-safe orchestration for the MediReconcile-Agent workflow.

This module coordinates configured stage handlers. It does not implement OCR,
drug databases, clinical reasoning, or autonomous prescribing. A stage without
a configured handler is reported as BLOCKED; no output is fabricated.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / ".agents" / "schemas"

PASS = "PASS"
NEEDS_REVIEW = "NEEDS_REVIEW"
FAIL = "FAIL"
BLOCKED = "BLOCKED"
NOT_RUN = "NOT_RUN"


@dataclass(frozen=True)
class Stage:
    """A workflow stage and the schema expected from its output, if any."""

    stage_id: str
    name: str
    skill_path: str
    output_key: str
    schema_file: str | None = None


@dataclass
class StageOutput:
    """The explicit result returned by a configured stage handler."""

    payload: Any
    status: str = PASS
    notes: list[str] = field(default_factory=list)


@dataclass
class StageRecord:
    """Auditable execution record for one stage."""

    stage_id: str
    name: str
    skill_path: str
    status: str
    output_key: str | None = None
    errors: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class PipelineResult:
    """Complete pipeline status and stage records."""

    run_id: str
    status: str
    started_at: str
    completed_at: str
    stages: list[StageRecord]
    outputs: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "status": self.status,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "stages": [
                {
                    "stage_id": item.stage_id,
                    "name": item.name,
                    "skill_path": item.skill_path,
                    "status": item.status,
                    "output_key": item.output_key,
                    "errors": item.errors,
                    "notes": item.notes,
                }
                for item in self.stages
            ],
            "outputs": self.outputs,
        }


STAGES: tuple[Stage, ...] = (
    Stage("stage_01", "Document Processing", ".agents/skills/document-processing/SKILL.md", "document_inventory", "document-inventory.schema.json"),
    Stage("stage_02", "Medication Data Extraction", ".agents/skills/medication-data-extraction/SKILL.md", "medication_data", "medication-data.schema.json"),
    Stage("stage_03", "Medication Data Standardization", ".agents/skills/medication-data-standardization/SKILL.md", "standardized_medication_data", "medication-data.schema.json"),
    Stage("stage_04", "Medication Reconciliation", ".agents/skills/medication-reconciliation/SKILL.md", "reconciliation", "reconciliation.schema.json"),
    Stage("stage_05", "Discrepancy Assessment", ".agents/skills/discrepancy-assessment/SKILL.md", "discrepancy_assessment", "discrepancy.schema.json"),
    Stage("stage_06", "Drug Interaction Assessment", ".agents/skills/drug-interaction-assessment/SKILL.md", "drug_interaction_assessment", "drug-interaction.schema.json"),
    Stage("stage_07", "Clinical Risk Assessment", ".agents/skills/clinical-risk-assessment/SKILL.md", "clinical_assessment", "clinical-assessment.schema.json"),
    Stage("stage_08", "Clinical Recommendation Writing", ".agents/skills/clinical-recommendation-writing/SKILL.md", "clinical_recommendations", "clinical-recommendation.schema.json"),
    Stage("stage_09", "Output Verification", ".agents/skills/output-verification/SKILL.md", "verification_report", "output-verification.schema.json"),
    Stage("stage_10", "Medication Reconciliation Reporting", ".agents/skills/medication-reconciliation-reporting/SKILL.md", "final_report", "final-report.schema.json"),
)

StageHandler = Callable[[Mapping[str, Any]], StageOutput]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _validate_payload(payload: Any, schema_file: str) -> list[str]:
    schema_path = SCHEMA_DIR / schema_file
    if not schema_path.is_file():
        return [f"Required schema file is missing: {schema_path.relative_to(ROOT)}"]
    try:
        import json

        with schema_path.open(encoding="utf-8") as stream:
            schema = json.load(stream)
        validator = Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(payload), key=lambda err: list(err.path))
        return [
            f"{'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in errors
        ]
    except (OSError, ValueError) as exc:
        return [f"Could not load schema {schema_file}: {exc}"]


def run_pipeline(
    initial_input: Mapping[str, Any],
    handlers: Mapping[str, StageHandler] | None = None,
    *,
    run_id: str,
) -> PipelineResult:
    """Run configured stages in order, stopping safely on missing/failed stages.

    Handler contract:
      handler(context) -> StageOutput(payload=..., status="PASS" or "NEEDS_REVIEW")

    The context is a read-only-by-convention snapshot containing the original
    input and outputs from completed stages. Handlers must not mutate source
    documents or perform unapproved medication changes.
    """
    started_at = _utc_now()
    configured_handlers: dict[str, StageHandler] = dict(handlers or {})
    if "stage_01" not in configured_handlers:
        from .document_processing import document_processing_handler

        configured_handlers["stage_01"] = document_processing_handler
    if "stage_02" not in configured_handlers:
        from .medication_extraction import medication_extraction_handler

        configured_handlers["stage_02"] = medication_extraction_handler
    if "stage_03" not in configured_handlers:
        from .medication_standardization import medication_standardization_handler

        configured_handlers["stage_03"] = medication_standardization_handler
    if "stage_04" not in configured_handlers:
        from .medication_reconciliation import medication_reconciliation_handler

        configured_handlers["stage_04"] = medication_reconciliation_handler
    if "stage_05" not in configured_handlers:
        from .discrepancy_assessment import discrepancy_assessment_handler

        configured_handlers["stage_05"] = discrepancy_assessment_handler
    if "stage_06" not in configured_handlers:
        from .drug_interaction_assessment import drug_interaction_assessment_handler

        configured_handlers["stage_06"] = drug_interaction_assessment_handler
    if "stage_07" not in configured_handlers:
        from .clinical_risk_assessment import clinical_risk_assessment_handler

        configured_handlers["stage_07"] = clinical_risk_assessment_handler
    if "stage_08" not in configured_handlers:
        from .clinical_recommendation_writing import clinical_recommendation_handler

        configured_handlers["stage_08"] = clinical_recommendation_handler
    if "stage_09" not in configured_handlers:
        from .output_verification import output_verification_handler

        configured_handlers["stage_09"] = output_verification_handler
    if "stage_10" not in configured_handlers:
        from .medication_reconciliation_reporting import medication_reconciliation_reporting_handler

        configured_handlers["stage_10"] = medication_reconciliation_reporting_handler
    context: dict[str, Any] = {"input": dict(initial_input), "outputs": {}, "stage_statuses": {}}
    records: list[StageRecord] = []
    pipeline_status = PASS

    for stage in STAGES:
        handler = configured_handlers.get(stage.stage_id)
        if handler is None:
            records.append(
                StageRecord(
                    stage_id=stage.stage_id,
                    name=stage.name,
                    skill_path=stage.skill_path,
                    status=BLOCKED,
                    errors=[f"No handler is configured for {stage.name}."],
                    notes=["No Skill or external tool execution is implied."],
                )
            )
            pipeline_status = BLOCKED
            break

        try:
            result = handler(context)
            if not isinstance(result, StageOutput):
                raise TypeError("Stage handler must return a StageOutput instance.")
            if result.status not in (PASS, NEEDS_REVIEW, FAIL):
                raise ValueError(f"Unsupported stage status: {result.status}")
            if stage.schema_file:
                validation_errors = _validate_payload(result.payload, stage.schema_file)
                if validation_errors:
                    records.append(
                        StageRecord(
                            stage_id=stage.stage_id,
                            name=stage.name,
                            skill_path=stage.skill_path,
                            status=FAIL,
                            output_key=stage.output_key,
                            errors=validation_errors,
                            notes=["Output was not passed to downstream stages."],
                        )
                    )
                    pipeline_status = FAIL
                    break

            context["outputs"][stage.output_key] = result.payload
            context["stage_statuses"][stage.stage_id] = result.status
            records.append(
                StageRecord(
                    stage_id=stage.stage_id,
                    name=stage.name,
                    skill_path=stage.skill_path,
                    status=result.status,
                    output_key=stage.output_key,
                    notes=list(result.notes),
                )
            )
            if result.status == FAIL:
                pipeline_status = FAIL
                break
            if result.status == NEEDS_REVIEW:
                pipeline_status = NEEDS_REVIEW

        except Exception as exc:  # stage boundary: capture and stop, never fabricate
            records.append(
                StageRecord(
                    stage_id=stage.stage_id,
                    name=stage.name,
                    skill_path=stage.skill_path,
                    status=FAIL,
                    errors=[f"{type(exc).__name__}: {exc}"],
                )
            )
            pipeline_status = FAIL
            break

    if len(records) < len(STAGES):
        completed_ids = {record.stage_id for record in records}
        for stage in STAGES:
            if stage.stage_id not in completed_ids:
                records.append(
                    StageRecord(
                        stage_id=stage.stage_id,
                        name=stage.name,
                        skill_path=stage.skill_path,
                        status=NOT_RUN,
                        notes=["An upstream stage was blocked or failed."],
                    )
                )

    return PipelineResult(
        run_id=run_id,
        status=pipeline_status,
        started_at=started_at,
        completed_at=_utc_now(),
        stages=records,
        outputs=context["outputs"],
    )
