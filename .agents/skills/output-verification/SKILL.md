# Stage 9 Implementation Handoff: Output Verification

## Implemented interface
- Module: `src/medireconcile/output_verification.py`
- Public function: `verify_workflow_outputs(reconciliation, discrepancy_assessment, drug_interaction_assessment, clinical_assessment, clinical_recommendations, *, upstream_statuses=None, verification_report_id=...)`
- Orchestrator handler: `output_verification_handler(context)`
- Output schema: `.agents/schemas/output-verification.schema.json`

## Automated checks
1. Validate the five upstream payloads against their existing JSON Schemas.
2. Detect missing and duplicate identifiers for reconciled medications, discrepancies, interactions, clinical risks, and recommendations.
3. Validate recommendation links to discrepancy, interaction, clinical-risk, and reconciled-medication IDs.
4. Validate interaction-agent and clinical-risk medication references where reconciled IDs are supplied.
5. Reject recommendations marked approved, implemented, authorized, or completed because this workflow has no separate professional authorization record.
6. Propagate upstream NEEDS_REVIEW, BLOCKED, FAIL, and NOT_RUN statuses.
7. Return a structured report with section results, findings, required actions, overall status, and handoff flag.

## Status rules
- FAIL: schema errors, broken/duplicate identifiers, or unauthorized approval/implementation state.
- NEEDS_REVIEW: upstream review/block/failure state or other unresolved review conditions.
- PASS: structural and reference checks pass and no upstream review flags are supplied.
- PASS is strictly structural; it does not mean clinical correctness or independent evidence verification.

## Safety boundaries
- Does not compare source documents with extracted values unless source content is explicitly made available to a separate verified process.
- Does not independently validate external guidelines, drug databases, or evidence quality.
- Does not infer clinical plausibility from the presence of schema-valid fields.
- Does not alter medication records or orders, and cannot approve recommendations.
- Pharmacist/physician review remains mandatory.

## Test coverage
See `tests/test_output_verification.py` for schema validity, broken references, duplicate IDs, unauthorized approval, upstream status propagation, and structural failure.
