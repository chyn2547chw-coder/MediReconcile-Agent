
---
name: document-processing
description: Processes uploaded patient documents and medication records, identifies document types and sources, and checks document readability and completeness for medication reconciliation.
---

# Document Processing Skill

## 1. Purpose

Process patient documents and medication records to prepare structured inputs for the Medication Reconciliation workflow.

## 2. Responsibilities

- Receive uploaded patient documents.
- Identify document types and information sources.
- Categorize documents according to treatment periods.
- Check document readability and completeness.
- Identify missing pages, unclear text, and incomplete records.
- Preserve the original document information.
- Maintain document traceability.

## 3. Workflow

### Step 1: Receive Documents
Accept available patient documents, such as:
- Prescription records
- Medication history
- Inpatient medication charts
- Discharge summaries
- Laboratory reports

### Step 2: Identify Document Types
Determine the type and source of each document.

### Step 3: Categorize Documents
Organize documents into:
- Pre-admission
- During hospitalization
- At discharge
- Other relevant clinical records

### Step 4: Check Document Quality
Evaluate:
- Readability
- Completeness
- Missing pages
- Unclear or illegible information
- Conflicting document information

### Step 5: Prepare Documents
Organize the documents and pass them to the Medication Data Extraction Skill.

## 4. Rules and Constraints

- Never invent missing patient information.
- Do not assume unclear medication names or instructions.
- Preserve the original document content.
- Report unreadable or incomplete documents.
- Maintain patient confidentiality.
- Identify the source of every document.

## 5. Expected Output

Provide:
1. Document name or identifier
2. Document type
3. Information source
4. Treatment period
5. Readability status
6. Completeness status
7. Missing or unclear information

## 6. Quality Control

Before completing the task:
- Confirm that all available documents have been reviewed.
- Verify document categorization.
- Identify unreadable or incomplete records.
- Ensure source traceability.

## 7. Next Workflow

Pass the organized documents to the Medication Data Extraction Skill.
