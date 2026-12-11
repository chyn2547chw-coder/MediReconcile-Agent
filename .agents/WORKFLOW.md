# MediReconcile-Agent Workflow

This document defines the end-to-end workflow, Skill invocation, and structured handoff between stages. The root `AGENTS.md` contains the governing instructions and safety constraints.

## 1. Workflow Overview

Run the stages in order unless a documented dependency requires a controlled return to an earlier stage:

1. Document Processing
2. Medication Data Extraction
3. Medication Data Standardization
4. Medication Reconciliation
5. Discrepancy Assessment
6. Drug Interaction Assessment
7. Clinical Risk Assessment
8. Clinical Recommendation Writing
9. Output Verification
10. Medication Reconciliation Reporting

Do not treat the existence of a Skill or Tool as proof that it has run. Record execution status and tool availability for each stage.

## 2. Stage Instructions and Handoffs

### Stage 1 — Document Processing

Skill: `.agents/skills/document-processing/SKILL.md`

- Receive the supplied patient documents.
- Identify document types, source, date, care period, readability, and completeness.
- Preserve original documents and source identifiers.
- Flag missing pages, illegible sections, duplicate documents, and conflicting dates.

Output: organized document/source inventory for extraction.

### Stage 2 — Medication Data Extraction

Skill: `.agents/skills/medication-data-extraction/SKILL.md`

- Extract patient demographics, medical conditions, allergies, medication records, relevant clinical information, and laboratory results when present.
- Capture medication name, strength, dosage form, dose, dose unit, route, frequency, duration, indication, dates, PRN status, and instructions when available.
- Preserve verbatim/original values and link every extracted item to its source and page/location.
- Do not infer missing values. Mark unreadable, absent, or ambiguous information explicitly.

Output: data conforming to `.agents/schemas/medication-data.schema.json`.

### Stage 3 — Medication Data Standardization

Skill: `.agents/skills/medication-data-standardization/SKILL.md`

- Standardize medication identity and terminology only when supported by reliable references.
- Normalize strength, dose units, dosage forms, routes, and frequencies without changing the original values.
- Preserve brand/generic information and the mapping to the original record.
- Flag uncertain matches, non-equivalent formulations, and incomplete instructions for review.

Output: standardized medication records while retaining original values and provenance.

### Stage 4 — Medication Reconciliation

Skill: `.agents/skills/medication-reconciliation/SKILL.md`

- Compare medication records across pre-admission, inpatient, and discharge care stages, where available.
- Identify additions, omissions, discontinuations, dose/strength changes, route/frequency changes, dosage-form changes, and duplicate therapy.
- Distinguish intentional, unintentional, and unclear changes based on documented evidence.
- Do not assume that a difference is an error merely because two lists differ.
- Link reconciled medications to all contributing source record IDs.

Output: data conforming to `.agents/schemas/reconciliation.schema.json`.

### Stage 5 — Discrepancy Assessment

Skill: `.agents/skills/discrepancy-assessment/SKILL.md`

- Assess each identified discrepancy and its clinical context.
- Classify potential drug-related problems using the categories defined in the Skill.
- Assign severity and priority only when supported by available information.
- Record rationale, potential consequences, supporting evidence, recommended action, monitoring, and need for pharmacist review.
- Keep uncertain assessments explicitly unassessable or pending review.

Output: data conforming to `.agents/schemas/discrepancy.schema.json`.

### Stage 6 — Drug Interaction Assessment

Skill: `.agents/skills/drug-interaction-assessment/SKILL.md`

- Screen relevant concurrent medication combinations using an available, identified interaction resource.
- Record the interacting agents, evidence/source, severity, mechanism, clinical effects, management considerations, and monitoring when supported.
- Consider patient-specific modifiers such as dose, route, duration, renal/hepatic function, and relevant diagnoses.
- Distinguish a database alert from a clinically confirmed interaction.
- If no interaction tool or reliable data source is configured, state that screening was not performed; do not fabricate a result.

Output: structured interaction findings with traceable medication identifiers and evidence.

### Stage 7 — Clinical Risk Assessment

Skill: `.agents/skills/clinical-risk-assessment/SKILL.md`

- Integrate relevant medication discrepancies, interaction findings, patient context, and available clinical/laboratory data.
- Assess patient-specific likelihood, severity, and priority using the Skill's definitions.
- Document the rationale, recommended action, and monitoring parameters.
- Identify missing information that could materially change the assessment.

Output: data conforming to `.agents/schemas/clinical-assessment.schema.json`.

### Stage 8 — Clinical Recommendation Writing

Skill: `.agents/skills/clinical-recommendation-writing/SKILL.md`

- Draft recommendations for pharmacist/physician consideration, not autonomous medication orders.
- Link each recommendation to the relevant discrepancy, interaction, or clinical risk.
- Include clinical rationale, supporting evidence, verification needs, monitoring, counseling, and follow-up when appropriate.
- State uncertainty and limitations.

Output: structured recommendations ready for verification.

### Stage 9 — Output Verification

Skill: `.agents/skills/output-verification/SKILL.md`

- Verify extracted values against original source documents.
- Check identifiers, medication names, strengths, doses, units, routes, frequencies, and dates.
- Check consistency between reconciliation, discrepancy, interaction, risk, and recommendation outputs.
- Verify that evidence references resolve to the cited sources.
- Mark each output PASS, NEEDS REVIEW, or FAIL according to the verification Skill.
- Return failed items to the responsible stage and preserve an audit trail.

Output: verified findings and explicit unresolved issues.

### Stage 10 — Medication Reconciliation Reporting

Skill: `.agents/skills/medication-reconciliation-reporting/SKILL.md`

- Compile only available and appropriately verified upstream results.
- Preserve traceability to source documents and assessment records.
- Clearly separate documented facts, system analysis, and recommendations.
- Include limitations, missing information, unresolved issues, and professional review requirements.

Output: final Medication Reconciliation Report following `.agents/REPORT-SPEC.md`.

## 3. Skill and Tool Mapping

| Stage | Skill | Intended tool capability |
|---|---|---|
| Document Processing | document-processing | Document reader and OCR |
| Medication Data Extraction | medication-data-extraction | Medication data extractor |
| Medication Data Standardization | medication-data-standardization | Drug name normalizer |
| Medication Reconciliation | medication-reconciliation | Medication comparison |
| Discrepancy Assessment | discrepancy-assessment | Discrepancy classification |
| Drug Interaction Assessment | drug-interaction-assessment | Drug interaction checker |
| Clinical Risk Assessment | clinical-risk-assessment | Clinical reference retrieval |
| Clinical Recommendation Writing | clinical-recommendation-writing | Recommendation support |
| Output Verification | output-verification | Evidence and output verification |
| Reporting | medication-reconciliation-reporting | Report generator |

These are intended capabilities, not claims that integrations currently exist. Before use, confirm that the specific tool is configured, available, and has returned a result.

## 4. Inter-Skill Data Handoff

Every stage handoff must preserve:

- `patient_id` and, when available, `encounter_id`.
- The producing stage and output status.
- Stable record/assessment identifiers.
- Source document identifiers, dates, and page/location references.
- Original values alongside standardized or interpreted values.
- Missing information, uncertainty, conflicts, and unresolved issues.
- Evidence supporting clinically meaningful findings.

### Identifier conventions

- `patient.patient_id` in medication data maps to root `patient_id` in downstream schemas.
- `encounter.encounter_id` maps to downstream `encounter_id`.
- `medication_records[].record_id` identifies an extracted medication record.
- `source.source_id` identifies a source document or source item.
- `reconciliation_id` identifies one reconciliation output.
- `assessment_id` identifies one discrepancy assessment or clinical assessment within its respective output type; do not assume IDs are globally unique across assessment types.
- `discrepancies[].discrepancy_id` identifies an assessed discrepancy.
- `reconciled_medications[].reconciled_record_id` identifies a consolidated medication in the reconciliation output.

When a downstream field refers to a medication, use the identifier type explicitly defined by that receiving schema/Skill. If the intended identifier is ambiguous, do not silently substitute a source record ID for a reconciled record ID; flag it for resolution.

### Required handoff sequence

1. Document inventory → extraction: documents, source IDs, document dates, care stage, and page/location references.
2. Extraction → standardization: extracted records, original values, patient/encounter identifiers, and source provenance.
3. Standardization → reconciliation: standardized records plus preserved original values and record/source identifiers.
4. Reconciliation → discrepancy assessment: reconciled medication records, source record links, medication changes, intentionality evidence, and unresolved issues.
5. Discrepancy assessment → interaction assessment: relevant medication identifiers, active/concurrent medication list, discrepancy findings, and patient context.
6. Interaction assessment → clinical risk assessment: interaction findings and evidence, together with discrepancy findings and patient-specific clinical data.
7. Clinical risk assessment → recommendation writing: prioritized risks, rationales, missing information, and monitoring needs.
8. Recommendation writing → verification: recommendations and their evidence/source links, plus all upstream findings required for cross-checking.
9. Verification → reporting: verified outputs, verification status, unresolved issues, and any items returned for correction.

### Cross-schema validation

The JSON Schemas define each payload's local structure. They do not, by themselves, guarantee that an ID in one file exists in another payload. The application/orchestrator must validate cross-file references and reject or flag broken links. Do not claim cross-schema referential integrity unless runtime validation is implemented and tested.

## 5. Failure, Retry, and Escalation

- If a required Skill or Tool is unavailable, record the stage as not executed or blocked.
- If extraction is incomplete, preserve partial results and mark the affected fields for review.
- If stages produce conflicting values, preserve both values and their sources; do not silently choose one.
- If validation fails, return the affected data to the responsible stage and re-validate after correction.
- Do not continue using materially invalid data as if it were verified.
- Escalate clinically significant, ambiguous, or unresolved findings to a qualified pharmacist or physician.
