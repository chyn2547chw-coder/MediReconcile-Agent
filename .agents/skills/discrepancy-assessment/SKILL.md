
---
name: discrepancy-assessment
description: Clinically evaluates medication discrepancies identified during medication reconciliation, determines their significance, prioritizes patient safety risks, and recommends appropriate follow-up.
---

# Discrepancy Assessment Skill

## 1. Purpose

Evaluate medication discrepancies identified during medication reconciliation to determine their clinical significance, potential patient harm, urgency, and appropriate corrective actions.

## 2. Responsibilities

- Review medication discrepancies identified by the Medication Reconciliation Skill.
- Determine the clinical significance of each discrepancy.
- Identify potential Drug-Related Problems (DRPs).
- Assess the potential consequences of medication discrepancies.
- Prioritize discrepancies according to clinical urgency and severity.
- Identify patient-specific risk factors.
- Recommend appropriate clinical interventions.
- Identify discrepancies requiring pharmacist or prescriber clarification.
- Document assessment findings with supporting evidence.

## 3. Required Input

Receive the following information:

- Medication discrepancy records.
- Previous and current medication regimens.
- Patient demographic information.
- Medical history and current diagnoses.
- Medication indications.
- Relevant laboratory results.
- Renal and hepatic function, when available.
- Allergy history.
- Clinical symptoms and examination findings.
- Physician documentation and treatment plans.

If relevant information is unavailable, explicitly identify the missing information.

## 4. Assessment Workflow

### Step 1: Review Identified Discrepancies

Review each discrepancy from the Medication Reconciliation Skill.

Confirm:
- Medication involved.
- Type of discrepancy.
- Previous medication regimen.
- Current medication regimen.
- Whether the discrepancy is intentional, unintentional, or unclear.
- Supporting documentation.

### Step 2: Determine Clinical Significance

Evaluate whether the discrepancy could affect:

- Treatment effectiveness.
- Patient safety.
- Disease control.
- Risk of adverse drug reactions.
- Risk of medication toxicity.
- Risk of treatment failure.
- Risk of disease progression.

Distinguish clinically appropriate medication changes from potentially harmful discrepancies.

### Step 3: Identify Potential Drug-Related Problems

Evaluate whether the discrepancy may contribute to the following DRP categories:

1. Unnecessary drug therapy.
2. Need for additional drug therapy.
3. Ineffective drug therapy.
4. Dosage too low.
5. Adverse drug reaction.
6. Dosage too high.
7. Nonadherence.

Use these categories only when supported by available clinical information.

A medication discrepancy does not automatically constitute a DRP.

### Step 4: Assess Potential Patient Harm

Consider the following factors:

- Severity of the underlying disease.
- Therapeutic importance of the medication.
- Consequences of omitting or delaying treatment.
- Potential toxicity from excessive dosing.
- Drug interactions.
- Patient age and frailty.
- Renal and hepatic impairment.
- Relevant electrolyte abnormalities.
- Previous adverse drug reactions.
- Duration of the discrepancy.
- Clinical condition and symptoms.

### Step 5: Classify Clinical Severity

Classify discrepancies according to their potential clinical consequences.

**High severity**
- Potential for serious or life-threatening harm.
- Risk of significant clinical deterioration.
- Requires urgent clinical assessment and intervention.

**Moderate severity**
- Potential for clinically meaningful harm.
- May result in worsening disease control or treatment failure.
- Requires timely review and corrective action.

**Low severity**
- Limited expected clinical consequences.
- Unlikely to cause significant patient harm.
- Requires documentation and appropriate follow-up.

**Unassessable**
- Insufficient clinical information to determine severity.
- Requires further information or professional verification.

Severity must be based on potential clinical consequences, not merely the number of discrepancies.

### Step 6: Prioritize Discrepancies

Prioritize findings based on:

1. Potential severity of patient harm.
2. Urgency of intervention.
3. Likelihood of harm.
4. Patient-specific risk factors.
5. Availability of appropriate corrective actions.

Escalate potentially serious discrepancies immediately to the responsible healthcare professional.

### Step 7: Develop Clinical Recommendations

For each clinically significant discrepancy, propose appropriate actions, such as:

- Confirm the actual medication regimen with the patient or caregiver.
- Clarify undocumented medication changes with the prescriber.
- Review medication indications and treatment goals.
- Recommend dose or frequency verification.
- Recommend laboratory or clinical monitoring.
- Recommend medication adjustment for prescriber consideration.
- Document and communicate the discrepancy to the healthcare team.

Do not independently modify prescriptions or claim that recommendations have been implemented.

## 5. Expected Output

Generate a structured assessment table.

| Field | Description |
|---|---|
| Medication | Medication involved |
| Discrepancy Type | Type of medication discrepancy |
| Clinical Assessment | Explanation of the clinical problem |
| Potential DRP | Identified DRP category, if supported |
| Potential Consequence | Possible harm to the patient |
| Severity | High, moderate, low, or unassessable |
| Priority | Urgent, timely, or routine |
| Recommendation | Proposed clinical intervention |
| Monitoring | Relevant parameters to monitor |
| Evidence | Supporting clinical information |

## 6. Clinical Decision Rules

- Do not classify every medication discrepancy as a DRP.
- Do not assume that an undocumented medication change is automatically inappropriate.
- Consider the patient's clinical condition before determining severity.
- Do not invent clinical indications or laboratory results.
- Do not recommend medication changes without adequate clinical justification.
- Distinguish actual adverse events from potential risks.
- Identify missing information that may affect clinical decisions.
- Prioritize potentially life-threatening discrepancies.
- Refer uncertain or clinically significant findings to a pharmacist or prescriber.

## 7. Quality Control

Before finalizing the assessment:

- Verify the discrepancy against source records.
- Confirm the medication regimen.
- Review the patient's relevant clinical information.
- Check the rationale for medication changes.
- Ensure that DRP classification is clinically justified.
- Verify severity and priority assignments.
- Ensure recommendations are appropriate and evidence-based.
- Clearly document unresolved issues.

## 8. Next Workflow

Forward assessed discrepancies, severity classifications, potential DRPs, and clinical recommendations to the Drug Interaction Assessment Skill for further evaluation of potential medication interactions.


## 9. Implementation Handoff and Safety Requirements

The Stage 5 implementation consumes the Stage 4 `reconciliation` output. Each documented item in `identified_changes` is converted into a structured discrepancy finding and linked to the originating medication record and source records where available.

The implementation is deliberately conservative:
- A regimen difference is not automatically a medication error or a DRP.
- `potential_drp` remains empty unless a supported clinical assessment is available; this deterministic stage does not infer a DRP from a change label alone.
- Severity is set to `unassessable` when patient-specific indication, clinical status, exposure duration, and outcome data are insufficient.
- Intentionality is preserved from Stage 4 and is not upgraded without prescriber documentation.
- Findings are marked for pharmacist review. Recommendations are limited to verifying the regimen and clarifying the rationale; medication orders are never modified.
- Evidence links use the source identifiers already present in Stage 4. Missing evidence is not fabricated.

The current implementation does not perform autonomous clinical judgement, retrieve external guidelines, or calculate harm probability. A qualified pharmacist or prescriber must complete clinical classification using the full patient record.
