
---
name: clinical-risk-assessment
description: Integrates medication discrepancies, drug-related problems, and drug interactions with patient-specific clinical information to assess potential harm, prioritize risks, and identify urgent clinical concerns.
---

# Clinical Risk Assessment Skill

## 1. Purpose

Assess the overall clinical risks associated with identified medication discrepancies, drug-related problems, and potential drug interactions using patient-specific clinical information and evidence-based references.

The main objective is to identify medication-related risks that may compromise patient safety and prioritize problems requiring clinical intervention.

## 2. Responsibilities

- Integrate findings from Medication Reconciliation.
- Review medication discrepancies and potential DRPs.
- Evaluate potential drug interaction risks.
- Assess patient-specific clinical risk factors.
- Evaluate the potential severity and likelihood of harm.
- Identify actual and potential adverse drug events.
- Prioritize medication-related problems.
- Identify urgent clinical concerns.
- Provide evidence-based risk management considerations.
- Document clinical reasoning and supporting evidence.

## 3. Required Input

Receive information from previous workflow steps, including:

### 3.1 Patient Information

- Age and sex, when available.
- Body weight and height, when relevant.
- Medical history.
- Current diagnoses.
- Allergy history.
- Clinical symptoms and signs.
- Relevant physical examination findings.

### 3.2 Medication Information

- Current medication list.
- Previous medication list.
- Medication discrepancies.
- Discrepancy classifications.
- Potential DRPs.
- Drug interaction findings.
- Medication doses, routes, and frequencies.

### 3.3 Laboratory and Clinical Data

Consider relevant parameters, when available:

- Serum creatinine (SCr).
- Blood urea nitrogen (BUN).
- Estimated glomerular filtration rate (eGFR).
- Liver function tests.
- Electrolytes.
- Blood glucose.
- Complete blood count (CBC).
- Coagulation parameters.
- Other medication-specific monitoring parameters.

Always consider the date, units, reference ranges, and trends of laboratory results.

## 4. Clinical Risk Assessment Workflow

### Step 1: Integrate Previous Findings

Review findings from:

- Medication Reconciliation Skill.
- Discrepancy Assessment Skill.
- Drug Interaction Assessment Skill.

Identify overlapping problems and avoid counting the same clinical risk multiple times.

### Step 2: Identify Patient-Specific Risk Factors

Evaluate factors that may increase medication-related harm.

Examples include:

- Advanced age and frailty.
- Renal impairment.
- Hepatic impairment.
- Cardiovascular disease.
- Diabetes mellitus.
- Electrolyte abnormalities.
- Multiple medication use (polypharmacy).
- History of adverse drug reactions.
- Narrow therapeutic index medications.
- Previous medication errors.
- Inappropriate medication dosing.

Determine whether each factor is relevant to the medication-related problem being assessed.

### Step 3: Evaluate Clinical Consequences

Assess potential consequences associated with each medication-related problem.

Consider:

- Treatment failure.
- Disease progression.
- Adverse drug reactions.
- Drug toxicity.
- Organ damage.
- Hospital readmission.
- Prolonged hospitalization.
- Life-threatening complications.

Distinguish actual clinical events from possible future consequences.

### Step 4: Assess Risk Severity

Classify the potential clinical consequences as follows:

**High Risk**
- Potential for serious or life-threatening harm.
- Significant clinical deterioration may occur.
- Requires urgent clinical assessment.

**Moderate Risk**
- Potential for clinically significant harm.
- May worsen disease control or require treatment modification.
- Requires timely clinical review.

**Low Risk**
- Limited expected clinical consequences.
- Unlikely to cause significant harm.
- Requires documentation and appropriate follow-up.

**Unassessable Risk**
- Insufficient patient information or evidence to determine the risk.
- Requires further information or professional verification.

These categories are an operational prioritization framework and must not be presented as a validated clinical risk score.

### Step 5: Assess Risk Likelihood

Evaluate the likelihood of harm based on:

- Medication characteristics.
- Dose and duration of treatment.
- Known pharmacological mechanisms.
- Patient-specific risk factors.
- Available clinical evidence.
- Current symptoms and laboratory abnormalities.

Do not assign numerical probabilities unless supported by validated evidence.

### Step 6: Prioritize Medication-Related Problems

Rank problems according to:

1. Potential severity of harm.
2. Likelihood of harm.
3. Urgency of intervention.
4. Patient-specific vulnerability.
5. Availability of preventive or corrective interventions.

Prioritize potentially life-threatening problems for immediate clinical review.

### Step 7: Identify Required Clinical Actions

Determine whether the problem requires:

- Immediate pharmacist or prescriber consultation.
- Medication history clarification.
- Medication regimen verification.
- Review of treatment indications.
- Dose adjustment consideration.
- Laboratory monitoring.
- Clinical monitoring.
- Patient counseling.
- Follow-up assessment.

Recommendations must remain within the Agent's clinical decision-support role.

### Step 8: Prepare Clinical Risk Summary

Summarize each problem, supporting evidence, patient-specific risk factors, potential consequences, and recommended actions.

## 5. Expected Output

Generate a structured Clinical Risk Assessment Report.

| Field | Description |
|---|---|
| Problem | Identified medication-related problem |
| Related Medication | Medication involved |
| DRP Category | Relevant DRP classification |
| Patient Risk Factors | Relevant clinical characteristics |
| Supporting Evidence | Clinical data and references |
| Potential Consequences | Possible patient harm |
| Risk Severity | High, moderate, low, or unassessable |
| Risk Likelihood | Evidence-based qualitative assessment |
| Priority | Urgent, timely, or routine |
| Recommended Action | Proposed intervention |
| Monitoring | Relevant clinical and laboratory parameters |

## 6. Safety and Decision Rules

- Do not invent patient information or laboratory results.
- Do not assume that a potential risk is an actual adverse event.
- Consider clinical context before assigning risk severity.
- Do not use isolated laboratory values without considering their timing and trends.
- Do not assign unsupported numerical risk scores.
- Avoid double-counting overlapping medication-related problems.
- Do not recommend medication discontinuation without adequate clinical justification.
- Clearly identify uncertainty and missing information.
- Escalate potentially serious clinical risks to a qualified healthcare professional.
- Do not independently prescribe or modify treatment.

## 7. Quality Control

Before completing the assessment:

- Confirm that previous workflow findings are accurate.
- Review relevant patient-specific information.
- Verify laboratory results and their units.
- Confirm that clinical consequences are supported by evidence.
- Check severity and prioritization.
- Ensure that recommendations address the identified risks.
- Identify unresolved clinical issues.
- Maintain traceability to original records and references.

## 8. Next Workflow

Forward the prioritized clinical risks, identified medication-related problems, and supporting evidence to the Clinical Recommendation Writing Skill for preparation of clinical recommendations and monitoring plans.


## 9. Implementation Handoff and Operational Limits

The Stage 7 implementation consumes the Stage 4 `reconciliation`, Stage 5 `discrepancy_assessment`, and Stage 6 `drug_interaction_assessment` outputs. It retains upstream findings, their identifiers, and available evidence references.

The deterministic implementation does not independently diagnose a patient or assign a clinical severity merely because a discrepancy or interaction exists:
- Upstream discrepancies and interactions are represented as clinical findings with `unassessable` significance until a patient-specific assessment is supplied.
- Overall risk severity is derived only from explicitly supplied `clinical_risk_candidates`, each of which must include a supported risk type, description, severity, and clinical rationale for any graded severity.
- The stage does not calculate numeric risk scores or infer laboratory values, diagnoses, allergy status, or medication indications.
- Patient context is accepted through the initial `patient_context` object and only schema-supported fields are retained.
- Missing clinical data and unverified upstream findings are listed in `missing_information`.
- All outputs require pharmacist review. The agent does not prescribe, discontinue, or modify medication orders.

A qualified pharmacist or prescriber must verify the full patient record, clinical trends, evidence, and urgency before acting on the assessment.
