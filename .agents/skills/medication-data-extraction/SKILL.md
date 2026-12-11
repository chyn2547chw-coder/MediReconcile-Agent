
---
name: medication-data-extraction
description: Extracts patient information, medication details, and relevant clinical data from medical documents for medication reconciliation.
---

# Medication Data Extraction Skill

## 1. Purpose

Extract accurate and structured patient information and medication data from uploaded medical documents to support the Medication Reconciliation process.

## 2. Responsibilities

- Extract patient demographic information.
- Extract medical history and relevant clinical conditions.
- Extract medication names and dosage information.
- Extract medication strength and dosage forms.
- Extract routes of administration.
- Extract dosing frequency and administration instructions.
- Extract medication start and stop dates when available.
- Extract allergy information.
- Extract relevant laboratory results and clinical parameters.
- Identify missing, unclear, or conflicting information.

## 3. Medication Data Extraction

For each medication, extract the following information:

| Field | Description |
|---|---|
| Medication Name | Generic or brand name as documented |
| Strength | Drug strength |
| Dosage Form | Tablet, capsule, injection, etc. |
| Dose | Amount administered per dose |
| Route | Oral, intravenous, topical, etc. |
| Frequency | Administration frequency |
| Instructions | Additional administration instructions |
| Start Date | Medication start date, if available |
| Stop Date | Medication stop date, if available |
| Source | Original document source |

## 4. Patient Data Extraction

Extract relevant patient information, including:

- Patient identifier
- Age and sex, if available
- Weight and height, if available
- Medical history
- Current diagnoses
- Known drug allergies
- Renal function
- Hepatic function
- Relevant laboratory results

## 5. Workflow

### Step 1: Review Documents

Review all documents provided by the Document Processing Skill.

### Step 2: Extract Patient Information

Identify demographic information, medical conditions, allergies, and relevant clinical data.

### Step 3: Extract Medication Information

Extract all available medication details from prescriptions, medication charts, medication histories, and discharge summaries.

### Step 4: Extract Clinical Parameters

Collect relevant laboratory results, particularly renal function, hepatic function, and other clinically important parameters.

### Step 5: Validate Extracted Information

Check the extracted information against the original documents.

### Step 6: Identify Missing Information

Flag incomplete prescriptions, unclear medication names, missing doses, and conflicting instructions.

### Step 7: Prepare Structured Output

Organize the extracted data into a structured format for the Medication Data Standardization Skill.

## 6. Rules and Constraints

- Never invent missing medication information.
- Do not assume an unclear medication name or dose.
- Preserve the original documented medication instructions.
- Do not convert uncertain information into confirmed data.
- Maintain the original source of each extracted item.
- Clearly distinguish missing information from information that is not applicable.
- Flag conflicting medication records for further verification.
- Maintain patient confidentiality.

## 7. Expected Output

Generate structured patient and medication data containing:

1. Patient information
2. Medical history
3. Allergy information
4. Extracted medication list
5. Relevant laboratory results
6. Source documents
7. Missing or unclear information
8. Data extraction verification status

## 8. Quality Control

Before completing the extraction:

- Verify medication names against the original documents.
- Check doses, strengths, routes, and frequencies.
- Confirm that units are preserved correctly.
- Verify laboratory values and their units.
- Identify missing or conflicting information.
- Ensure that extracted information is traceable to its source.

## 9. Next Workflow

Pass the extracted patient information and medication data to the Medication Data Standardization Skill for further processing.
