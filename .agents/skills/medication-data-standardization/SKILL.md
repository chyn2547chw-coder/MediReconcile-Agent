
---
name: medication-data-standardization
description: Standardizes medication names, strengths, dosage forms, doses, routes, frequencies, and units while preserving original source information for accurate medication reconciliation.
---

# Medication Data Standardization Skill

## 1. Purpose

Standardize extracted medication information into a consistent and structured format to support accurate medication comparison and reconciliation.

## 2. Responsibilities

- Standardize generic and brand medication names.
- Identify medication name variations.
- Verify active ingredients when reliable references are available.
- Standardize medication strengths and dosage forms.
- Standardize doses and units.
- Standardize routes of administration.
- Standardize dosing frequencies and instructions.
- Identify duplicate or potentially equivalent medication entries.
- Preserve original medication information.
- Flag uncertain or incomplete medication records.

## 3. Medication Standardization

### 3.1 Medication Names

- Use generic names as the preferred standardized medication name.
- Record brand names separately when available.
- Identify equivalent brand and generic names only when the active ingredient and formulation are confirmed.
- Do not assume that similar medication names represent the same drug.

### 3.2 Medication Strength

Standardize medication strength using appropriate units, such as:

- mg
- mcg
- g
- mg/mL
- units/mL
- %

Preserve the original strength and identify unclear or missing values.

### 3.3 Dosage Forms

Standardize dosage forms, including:

- Tablet
- Capsule
- Oral solution
- Suspension
- Injection
- Cream
- Ointment
- Inhaler
- Eye drops
- Ear drops

Do not assume that different dosage forms are interchangeable.

### 3.4 Dose and Units

- Standardize dose expressions.
- Preserve clinically meaningful units.
- Distinguish drug strength from administered dose.
- Identify incomplete or ambiguous dose instructions.
- Do not calculate or infer missing doses without sufficient information.

### 3.5 Route of Administration

Use standardized route terminology, including:

- Oral (PO)
- Intravenous (IV)
- Intramuscular (IM)
- Subcutaneous (SC)
- Topical
- Inhalation
- Ophthalmic
- Otic

### 3.6 Frequency

Standardize frequency expressions, such as:

- Once daily
- Twice daily
- Three times daily
- Every 6 hours
- Every 8 hours
- As needed (PRN)

Preserve timing instructions and PRN indications when documented.

## 4. Workflow

### Step 1: Receive Extracted Data

Receive medication records from the Medication Data Extraction Skill.

### Step 2: Identify Medication Entries

Review medication names, strengths, dosage forms, doses, routes, and frequencies.

### Step 3: Normalize Medication Names

Identify generic names, brand names, and potential equivalent medications using reliable drug references.

### Step 4: Standardize Medication Attributes

Standardize strength, dosage form, dose, units, route, and frequency.

### Step 5: Check for Duplicates

Identify potential duplicate medication entries while distinguishing genuine duplicates from different formulations or treatment regimens.

### Step 6: Validate Standardized Data

Compare standardized information with the original source documents.

### Step 7: Prepare Standardized Medication Records

Generate a structured medication list for the Medication Reconciliation Skill.

## 5. Rules and Constraints

- Never change the original documented medication information.
- Preserve both original and standardized medication names.
- Do not assume two products are equivalent based on name similarity alone.
- Do not interchange immediate-release and extended-release formulations without verification.
- Do not convert units when conversion could introduce uncertainty.
- Do not infer missing doses or administration frequencies.
- Flag uncertain medication identities for pharmacist verification.
- Maintain source traceability.

## 6. Expected Output

Generate a standardized medication table containing:

| Field | Description |
|---|---|
| Original Medication Name | Name as documented |
| Standardized Generic Name | Verified generic name |
| Brand Name | Brand name, if available |
| Strength | Standardized drug strength |
| Dosage Form | Standardized dosage form |
| Dose | Administered dose |
| Route | Standardized administration route |
| Frequency | Standardized frequency |
| Instructions | Additional instructions |
| Source | Original document |
| Verification Status | Verified, uncertain, or incomplete |

## 7. Quality Control

Before completing standardization:

- Verify medication identity.
- Confirm active ingredients and formulation.
- Check medication strengths and units.
- Verify dosage forms and administration routes.
- Confirm dosing frequencies.
- Identify possible duplicates.
- Preserve original medication records.
- Flag all unresolved uncertainties.

## 8. Next Workflow

Pass the standardized medication records to the Medication Reconciliation Skill for comparison across different stages of care.
