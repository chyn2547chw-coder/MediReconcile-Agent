
---
name: medication-reconciliation
description: Compares medication lists across transitions of care to identify, classify, and document medication discrepancies and support safe medication reconciliation.
---

# Medication Reconciliation Skill

## 1. Purpose

Perform systematic medication reconciliation by comparing medication records from different stages of patient care to identify medication discrepancies and support medication safety.

## 2. Responsibilities

- Compare medication lists across different stages of care.
- Identify medications that have been added, discontinued, omitted, or modified.
- Detect differences in medication names, strengths, doses, routes, and frequencies.
- Distinguish intentional from unintentional medication discrepancies.
- Identify potential medication omissions and duplications.
- Assess whether medication changes are clinically justified based on available documentation.
- Document discrepancies with supporting evidence.
- Flag unresolved discrepancies for pharmacist or prescriber review.

## 3. Required Input

Receive standardized medication records from the Medication Data Standardization Skill.

Relevant patient information includes:

- Patient identification code.
- Age and sex, when available.
- Relevant medical conditions and diagnoses.
- Medication history before admission.
- Admission medication records.
- Inpatient medication orders and administration records.
- Discharge medication records.
- Relevant laboratory results and clinical information.
- Physician documentation explaining medication changes.

If information is unavailable, explicitly indicate that it is not documented.

## 4. Reconciliation Workflow

### Step 1: Collect Medication Lists

Collect medication records from:

1. Pre-admission medication list.
2. Admission medication list.
3. Inpatient medication list.
4. Discharge medication list.

Record the source and date of each medication list.

### Step 2: Establish a Reference Medication List

Establish the best available medication history based on documented sources.

Consider:
- Patient or caregiver medication history.
- Previous prescriptions.
- Medication containers or medication records.
- Pharmacy dispensing records, if available.
- Clinical documentation.

Do not assume that a prescribed medication was actually taken by the patient.

### Step 3: Compare Medication Records

Compare each medication across different stages of care using:

- Generic medication name.
- Brand name, when available.
- Active ingredients.
- Strength.
- Dosage form.
- Dose.
- Route of administration.
- Frequency.
- Additional administration instructions.

### Step 4: Identify Medication Discrepancies

Identify the following discrepancy categories:

#### 4.1 Medication Omission

A previously used medication is absent from a subsequent medication list without a documented explanation.

#### 4.2 Medication Addition

A new medication appears in a subsequent medication list.

Determine whether the addition is supported by a new clinical indication or treatment plan.

#### 4.3 Medication Discontinuation

A previously used medication is discontinued.

Determine whether discontinuation is documented and clinically justified.

#### 4.4 Dose Discrepancy

The prescribed dose differs between medication records.

#### 4.5 Frequency Discrepancy

The administration frequency differs between medication records.

#### 4.6 Route Discrepancy

The route of administration differs between medication records.

#### 4.7 Strength or Dosage Form Discrepancy

The medication strength or dosage form differs between records.

#### 4.8 Duplicate Therapy

Two or more medications with the same active ingredient or overlapping therapeutic effects are prescribed.

Verify whether the duplication is intentional before classifying it as a discrepancy.

### Step 5: Determine Discrepancy Intent

Classify each discrepancy into:

**Intentional discrepancy**
- Medication changes are supported by physician documentation.
- Changes are consistent with the treatment plan.
- Discontinuation, initiation, or dose adjustment has a documented clinical rationale.

**Unintentional discrepancy**
- Medication changes have no documented clinical explanation.
- A clinically necessary medication may have been unintentionally omitted.
- The prescribed dose, route, or frequency differs without an identifiable reason.
- An unintended medication duplication is identified.

**Unclear discrepancy**
- Available documentation is insufficient to determine whether the change was intentional.

Do not automatically classify undocumented changes as intentional or unintentional without further verification.

### Step 6: Assess Clinical Significance

Evaluate the potential clinical consequences of each discrepancy by considering:

- Underlying diseases and treatment indications.
- Patient-specific risk factors.
- Medication characteristics.
- Dose and administration regimen.
- Renal and hepatic function, when available.
- Relevant laboratory results.
- Potential adverse drug events.
- Risk of treatment failure or disease progression.

Prioritize discrepancies that may cause serious patient harm.

### Step 7: Prepare Reconciliation Findings

Summarize all identified discrepancies in a structured table.

### Step 8: Refer Unresolved Discrepancies

Flag discrepancies requiring clarification by a pharmacist or prescriber.

Do not independently modify medication orders or claim that a discrepancy has been resolved without confirmation.

## 5. Expected Output

### 5.1 Medication Comparison Table

| Medication | Pre-admission | Admission | Inpatient | Discharge |
|---|---|---|---|---|
| Medication name | Record | Record | Record | Record |
| Strength | Record | Record | Record | Record |
| Dose | Record | Record | Record | Record |
| Route | Record | Record | Record | Record |
| Frequency | Record | Record | Record | Record |

### 5.2 Medication Discrepancy Table

Include the following fields:

| Field | Description |
|---|---|
| Medication | Medication involved |
| Discrepancy Type | Omission, addition, discontinuation, dose, route, frequency, strength, dosage form, or duplication |
| Previous Regimen | Previously documented medication regimen |
| Current Regimen | Current documented medication regimen |
| Discrepancy Status | Intentional, unintentional, or unclear |
| Clinical Rationale | Documented reason for the change |
| Potential Clinical Consequence | Possible impact on patient safety |
| Evidence Source | Supporting medical record |
| Recommended Action | Verification or clinical review required |

## 6. Safety Rules

- Never assume that medication discontinuation is intentional.
- Never assume that a newly prescribed medication is inappropriate.
- Distinguish medication discrepancies from clinically appropriate treatment changes.
- Do not infer medication adherence from prescription records alone.
- Preserve original medication information.
- Do not invent undocumented clinical explanations.
- Do not independently prescribe, discontinue, or modify medication orders.
- Clearly identify incomplete or conflicting documentation.
- Escalate clinically significant unresolved discrepancies to a pharmacist or prescriber.

## 7. Quality Control

Before completing medication reconciliation:

- Confirm that all available medication lists have been reviewed.
- Verify medication identities and regimens.
- Confirm the chronology of medication records.
- Review documented reasons for medication changes.
- Check for omissions and unintended duplications.
- Classify discrepancy status appropriately.
- Assess potential clinical consequences.
- Ensure that every finding is traceable to its source.

## 8. Next Workflow

Send identified medication discrepancies and supporting medication records to the Discrepancy Assessment Skill for further clinical evaluation and prioritization.


## 9. Implementation Handoff Requirements

The Stage 4 implementation accepts an explicit `care_stage_by_source_id` mapping from the workflow input. Valid values are `pre_admission`, `during_admission`, `discharge`, `outpatient`, `transfer`, `other`, and `unknown`.

Do not infer a care stage from a generic source type such as `prescription` or `medication_list`. If no mapping is supplied, retain `unknown` and create a clarification issue.

Compare records only when medication identity can be linked using a supplied generic name or an exact normalized medication name. Similar-looking names must not be merged. Differences in dose, strength, dosage form, route, frequency, and duration are recorded as changes; missing or absent records do not by themselves prove that a medication was intentionally discontinued.

Every detected change remains `unclear` unless supporting documentation establishes intentionality. Clinical rationale is not invented. All records remain flagged for review until a pharmacist or prescriber verifies the findings.

The current implementation performs deterministic comparison only. It does not connect to an external medication database, determine therapeutic equivalence, or modify medication orders.
