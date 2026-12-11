# Stage 10 Implementation Handoff: Medication Reconciliation Reporting

## Implemented interface
- Module: src/medireconcile/medication_reconciliation_reporting.py
- Public function: generate_medication_reconciliation_report(...)
- Markdown renderer: render_report_markdown(report)
- Orchestrator handler: medication_reconciliation_reporting_handler(context)
- Output schema: .agents/schemas/final-report.schema.json

## Required inputs
Stage 1 document inventory; Stage 2 extracted medication data; Stage 3 standardized medication data; Stage 4 reconciliation; Stage 5 discrepancy assessment; Stage 6 interaction assessment; Stage 7 clinical risk assessment; Stage 8 recommendations; Stage 9 output verification.

## Report sections
1. Patient information and clinical context.
2. Document sources and inventory.
3. Extracted and standardized medication history.
4. Reconciled medication list.
5. Medication discrepancies and interaction findings.
6. Clinical risk assessment and missing information.
7. Clinical recommendations and monitoring/follow-up.
8. Unresolved issues and verification summary.
9. Traceable supporting references and final remarks.

## Status and safety
- PASS verification produces draft_for_professional_review, never approved.
- NEEDS_REVIEW or FAIL produces unverified_draft with an explicit warning.
- Missing information is carried through; no patient or medication facts are invented.
- Report records and evidence are copied from supplied outputs; references are not fabricated.
- Structured JSON and Markdown are supported. PDF/DOCX generation is not claimed without a configured document adapter.
- No prescription, discontinuation, dose change, or clinical approval is performed. Pharmacist review is mandatory.

## Tests
See tests/test_medication_reconciliation_reporting.py for status handling, missing-information preservation, approval safety, and Markdown rendering.
