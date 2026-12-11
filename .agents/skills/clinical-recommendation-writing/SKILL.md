---
name: clinical-recommendation-writing
description: Generates structured, evidence-informed clinical recommendations and monitoring plans based on patient-specific clinical risk assessments for pharmacist review.
---

# Skill Name: Clinical Recommendation Writing Skill


## Description

This skill generates structured, evidence-informed clinical recommendations based on the findings from the Clinical Risk Assessment Skill.

It is used when medication discrepancies, potential drug interactions, or other medication-related problems require further assessment and recommendations for pharmacist review.

The skill supports pharmacists by organizing clinical problems, explaining their potential consequences, proposing appropriate interventions, and developing monitoring plans.

This skill is a clinical decision-support component. It must not independently prescribe, discontinue, or modify medications, or replace the clinical judgment of a pharmacist or physician.

## Required Input

1. Patient Information:
   - Patient identifier (use a de-identified identifier whenever possible).
   - Age and relevant demographic information.
   - Medical conditions and relevant medical history.
   - Known drug allergies and previous adverse drug reactions.
   - Relevant clinical symptoms and examination findings.

2. Medication Information:
   - Standardized medication lists from the Medication Data Standardization Skill.
   - Medication changes identified by the Medication Reconciliation Skill.
   - Discrepancy classifications from the Discrepancy Assessment Skill.
   - Medication details, including drug name, strength, dose, route, frequency, and indication when available.

3. Clinical Assessment:
   - Findings from the Clinical Risk Assessment Skill.
   - Identified medication-related problems.
   - Clinical risk level and prioritization.
   - Relevant laboratory results and patient-specific risk factors.

4. Drug Interaction Information:
   - Potential drug interactions from the Drug Interaction Assessment Skill.
   - Interaction severity, mechanism, potential clinical consequences, and suggested monitoring when available.

5. Supporting Evidence:
   - Relevant clinical guidelines.
   - Reliable drug information references.
   - Evidence supporting the proposed interventions.

## Step-by-step Instructions

### Step 1: Review Clinical Assessment Findings

1. Review the patient information and clinical findings received from the Clinical Risk Assessment Skill.
2. Review identified medication discrepancies and potential drug interactions.
3. Identify the medication-related problems requiring intervention.
4. Check whether sufficient patient-specific information is available to develop recommendations.
5. Identify missing, conflicting, or uncertain information that may affect clinical decisions.

### Step 2: Define Clinical Problems

1. Summarize each identified medication-related problem clearly.
2. Identify the medication or medication combination involved.
3. Explain the possible cause of the problem based on available evidence.
4. Describe its potential clinical consequences.
5. Link each problem to the corresponding clinical risk assessment.
6. Distinguish confirmed problems from suspected problems and issues requiring further verification.

### Step 3: Develop Clinical Recommendations

Develop recommendations according to the nature and severity of each identified problem.

Consider the following intervention categories:

1. Medication Verification:
   - Verify medication history and current medication use.
   - Confirm unclear medication orders, doses, or administration instructions.
   - Request clarification when medication information is incomplete or conflicting.

2. Medication Review:
   - Evaluate the appropriateness of the medication regimen.
   - Identify potential medication-related risks.
   - Consider whether further medication review by a pharmacist or physician is required.

3. Drug Interaction Management:
   - Explain the potential clinical consequences of identified interactions.
   - Suggest appropriate monitoring or further clinical evaluation.
   - Identify situations requiring prompt review by a healthcare professional.

4. Medication Discrepancy Management:
   - Recommend verification of intentional or potentially unintentional medication changes.
   - Suggest contacting the prescribing physician or responsible healthcare professional when clarification is needed.
   - Do not assume that an undocumented medication change is intentional or unintentional.

5. Patient Counseling:
   - Provide recommendations for medication-use education.
   - Identify important administration instructions and precautions.
   - Explain medication changes only when they have been confirmed by the responsible healthcare professional.

### Step 4: Establish Recommendation Priorities

1. Prioritize recommendations according to the clinical risk assessment.
2. Consider potential severity, likelihood of harm, urgency, and patient-specific risk factors.
3. Highlight problems that may require immediate clinical attention.
4. Distinguish urgent issues from routine medication review and follow-up.
5. Do not assign a priority level without supporting clinical information.

### Step 5: Develop a Monitoring Plan

For each recommendation, specify:

1. Monitoring parameters:
   - Clinical symptoms and signs.
   - Relevant laboratory results.
   - Potential adverse drug reactions.
   - Treatment response and medication effectiveness.

2. Monitoring purpose:
   - Explain what the monitoring is intended to detect or evaluate.

3. Monitoring frequency or timing:
   - Specify the timing only when supported by clinical guidelines, reliable references, or an established treatment plan.
   - If the timing cannot be determined, state that further clinical assessment is required.

4. Responsible healthcare professional:
   - Identify the pharmacist, physician, or healthcare team responsible for follow-up when known.

### Step 6: Provide Evidence and Clinical Rationale

1. Explain the clinical rationale behind each recommendation.
2. Support recommendations with reliable clinical references or guidelines when available.
3. Include the source name, publication year, and relevant section or URL when available.
4. Ensure that the evidence is relevant to the patient's clinical condition.
5. Do not fabricate references, guideline recommendations, or clinical evidence.
6. Clearly identify recommendations that require further evidence or professional verification.

### Step 7: Structure the Recommendations

Organize the recommendations into a structured format containing:

- Clinical Problem
- Medication Involved
- Clinical Rationale
- Recommended Intervention
- Priority Level
- Monitoring Parameters
- Monitoring Plan
- Responsible Healthcare Professional
- Supporting Evidence
- Verification Requirements

Ensure that each recommendation is specific, understandable, and traceable to the original clinical finding.

### Step 8: Prepare Output for Verification

1. Review all recommendations for completeness and consistency.
2. Check that every recommendation corresponds to an identified clinical problem.
3. Confirm that recommendations do not contradict the available medication records or clinical findings.
4. Highlight missing information, uncertain conclusions, and unresolved issues.
5. Separate proposed interventions from confirmed medication changes.
6. Forward the structured recommendations and supporting information to the Output Verification Skill for further quality control.

## Required Resources

1. Clinical Risk Assessment Skill:
   - Provides clinical risk findings and prioritized medication-related problems.

2. Discrepancy Assessment Skill:
   - Provides medication discrepancy classifications and unresolved issues.

3. Drug Interaction Assessment Skill:
   - Provides potential drug interactions and associated clinical risks.

4. Clinical Reference Retrieval:
   - Retrieves relevant clinical guidelines and reliable drug information.

5. Clinical Recommendation Support Tool:
   - Supports the organization of clinical recommendations and monitoring plans.

6. Reliable Clinical References:
   - Official prescribing information.
   - Evidence-based clinical practice guidelines.
   - Recognized drug information databases.

Note: External tools and references must be available and configured before they can be used. Their availability must not be assumed.

## Expected Output

A structured Clinical Recommendations and Monitoring Plan containing:

1. Patient-related clinical problems.
2. Medication or medication combinations involved.
3. Clinical rationale and potential consequences.
4. Recommended interventions.
5. Priority levels for intervention.
6. Monitoring parameters and follow-up plans.
7. Supporting clinical evidence and references.
8. Issues requiring confirmation by a pharmacist or physician.

The output must clearly distinguish proposed recommendations from confirmed clinical decisions.

The structured output must be forwarded to the Output Verification Skill (Skill 9) for quality control before final report generation.

## Quality Criteria

1. Clinical Accuracy:
   - Recommendations must be clinically reasonable and consistent with available patient information.

2. Patient-Specific Assessment:
   - Recommendations must consider medical conditions, allergies, age, laboratory results, and relevant clinical findings.

3. Evidence-Based Recommendations:
   - Clinical recommendations must be supported by reliable references whenever available.

4. Completeness:
   - Each identified problem must have an appropriate recommendation or an explicit statement that further assessment is required.

5. Risk Prioritization:
   - Recommendations must reflect the severity and urgency of the identified clinical problems.

6. Monitoring Plan:
   - Monitoring parameters and follow-up responsibilities must be clearly specified when sufficient information is available.

7. Traceability:
   - Every recommendation must be linked to its corresponding clinical finding and supporting evidence.

8. Patient Safety:
   - The skill must not independently authorize medication initiation, discontinuation, or dose modification.

9. Uncertainty Management:
   - Missing or conflicting information must be explicitly documented rather than assumed.

10. Handoff Integrity:
   - The output must be structured and sufficiently complete for review by the Output Verification Skill (Skill 9).


## 9. Implementation Handoff and Operational Limits

The Stage 8 implementation consumes these validated upstream outputs:
- Stage 4 `reconciliation`
- Stage 5 `discrepancy_assessment`
- Stage 6 `drug_interaction_assessment`
- Stage 7 `clinical_assessment`

The deterministic implementation creates traceable draft recommendations:
- Medication discrepancies produce verification and prescriber-clarification recommendations; a difference between records is not automatically classified as an unintentional error.
- Interaction findings that are not verified remain `requires_verification`; the system does not invent severity or recommend stopping/changing a medication based only on an interaction candidate.
- Explicit Stage 7 risk assessments can be carried into a recommendation, but an `unassessable` risk is routed for further professional assessment.
- Recommendations link to source discrepancy, interaction, and clinical-risk identifiers where available.
- Complete evidence records may be supplied through the initial input field `clinical_evidence_records`; only supplied records are attached. The system does not fabricate references or retrieve external references unless a connector is configured.
- Monitoring parameters may be carried forward from upstream assessments. Monitoring timing and thresholds remain unspecified unless supported by supplied evidence or a documented care plan.
- All recommendations are marked `requires_review` and require professional approval. No medication orders are created, changed, or discontinued.

The Stage 8 handler expects the Stage 4-7 output keys listed above and accepts optional `recommendation_set_id` and `clinical_evidence_records` in the initial input.
