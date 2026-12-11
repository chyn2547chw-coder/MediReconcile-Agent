# MediReconcile-Agent

AI-powered Medication Reconciliation Assistant for identifying medication discrepancies and preparing a traceable report for pharmacist review.

## Run the synthetic demo locally

The repository includes a fictional example at `examples/synthetic_input.json`. It is software test data only and must never be used for patient care.

### 1. Requirements

- Python 3.10 or newer (CI currently tests Python 3.12).
- Install the JSON Schema dependency:

```bash
python -m pip install "jsonschema==4.23.0"
```

### 2. Run all ten stages

Run these commands from the repository root:

```bash
python scripts/run_pipeline.py
```

The default command reads `examples/synthetic_input.json` and writes:

- `output/pipeline_result.json` — stage-by-stage execution result and all stage outputs.
- `output/final_report.json` — structured final report.
- `output/final_report.md` — readable Markdown report.

You can provide another JSON input and output folder:

```bash
python scripts/run_pipeline.py --input path/to/input.json --output-dir path/to/output
```

Windows PowerShell uses the same commands. If the `python` command is unavailable, try `py` instead.

### 3. Understand the status

A run may complete all ten stages and still return `NEEDS_REVIEW`. This is expected for the sample: the data is synthetic, medication changes are not clinically adjudicated, and no live drug-interaction database or OCR service is connected. The generated report remains a draft and is never automatically approved.

Exit code `0` means the stages executed without a pipeline-level FAIL/BLOCKED/NOT_RUN status; it does not mean the clinical content is verified. Exit code `1` indicates a stage failure or blocked/unrun stage. Exit code `2` indicates an input or runtime error.

## Current integration limits

- Stage 1 inventories supplied document metadata; it does not read PDF/image files or perform OCR.
- Stage 2 accepts medication candidates already supplied in the JSON; it does not extract them from documents.
- Stage 6 does not query Lexicomp, Micromedex, Stockley's, or another live interaction database unless a connector is implemented and configured.
- The workflow does not prescribe, discontinue, or modify medication orders.
- Every report requires pharmacist review and approval outside this software.
