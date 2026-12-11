
---
name: drug-interaction-assessment
description: Identifies, verifies, and clinically evaluates potential drug-drug interactions, including mechanisms, severity, clinical consequences, risk factors, and management recommendations.
---

# Drug Interaction Assessment Skill

## 1. Purpose

Systematically identify and assess potential drug interactions in a patient's medication regimen to prevent adverse drug events, improve medication safety, and support clinical decision-making.

## 2. Responsibilities

- Review the patient's complete medication list.
- Identify potential drug-drug interactions.
- Verify interactions using reliable drug information resources.
- Classify interaction severity and clinical significance.
- Explain pharmacokinetic and pharmacodynamic mechanisms.
- Evaluate patient-specific risk factors.
- Identify potential clinical consequences.
- Recommend appropriate management and monitoring.
- Prioritize clinically significant interactions.
- Document evidence and references supporting each assessment.

## 3. Required Input

Receive the following information:

- Standardized medication list.
- Generic medication names.
- Medication strengths and dosage forms.
- Doses and administration frequencies.
- Routes of administration.
- Medication indications.
- Patient age and relevant demographic information.
- Medical history and current diagnoses.
- Renal and hepatic function, when available.
- Relevant laboratory results.
- Allergy history.
- Clinical symptoms and adverse events.
- Other substances, including herbal products and supplements, when documented.

Do not assume that missing information is normal or absent.

## 4. Drug Interaction Assessment Workflow

### Step 1: Collect Medication Information

Review all medications currently used by the patient, including:

- Prescription medications.
- Non-prescription medications.
- Herbal medicines.
- Dietary supplements.
- Other relevant substances.

Distinguish current medications from discontinued or historical medications.

### Step 2: Screen for Potential Drug Interactions

Evaluate clinically relevant medication pairs and combinations.

Consider:

- Drug-drug interactions.
- Drug-food interactions.
- Drug-herb interactions.
- Drug-disease interactions.
- Drug-laboratory test interactions, when relevant.

Identify interactions involving the same therapeutic class, overlapping pharmacological effects, or shared metabolic pathways.

### Step 3: Verify Interaction Information

Use reliable drug information references and interaction databases when available.

Preferred references include:

- Lexicomp Drug Interactions.
- Micromedex.
- Stockley's Drug Interactions.
- Drugs.com Drug Interactions, as a supplementary reference.
- Official prescribing information and product labels.
- Peer-reviewed clinical literature.
- Relevant clinical practice guidelines.

For each identified interaction:

- Confirm the interacting substances.
- Verify the clinical significance.
- Review the evidence and supporting references.
- Check whether the interaction depends on dose, duration, route, or patient characteristics.

Do not claim that an interaction has been verified in a database if the database was not actually accessed.

### Step 4: Classify Interaction Mechanisms

#### 4.1 Pharmacokinetic Interactions

Evaluate whether one medication changes the absorption, distribution, metabolism, or excretion of another medication.

A. Absorption

Examples:
- Reduced absorption due to chelation.
- Changes in gastrointestinal pH.
- Altered gastrointestinal motility.

B. Distribution

Examples:
- Changes in plasma protein binding.
- Changes in drug distribution.

C. Metabolism

Examples:
- Enzyme inhibition.
- Enzyme induction.
- Alterations in CYP450 metabolic pathways.

D. Excretion

Examples:
- Competition for renal tubular secretion.
- Changes in renal drug clearance.
- Alterations in urinary pH.

#### 4.2 Pharmacodynamic Interactions

Evaluate interactions involving combined or opposing pharmacological effects.

Examples:
- Additive therapeutic effects.
- Synergistic toxicity.
- Antagonistic effects.
- Increased bleeding risk.
- Increased sedation or respiratory depression.
- Increased risk of QT interval prolongation.
- Increased risk of hyperkalemia.

Explain the mechanism responsible for each clinically significant interaction.

### Step 5: Classify Interaction Severity

Classify interactions using the terminology of the reference database whenever possible.

If a common clinical severity framework is required, use:

**Major**
- Interaction may result in serious or life-threatening clinical consequences.
- Usually requires avoidance, an alternative medication, or urgent risk management.

**Moderate**
- Interaction may worsen the patient's clinical condition or require treatment modification.
- May require dose adjustment, additional monitoring, or alternative therapy.

**Minor**
- Interaction is expected to have limited clinical consequences.
- Usually requires routine monitoring or counseling.

**Unknown / Unclassified**
- Available evidence is insufficient to determine clinical significance.

Do not assume that severity categories from different databases are directly interchangeable.

### Step 6: Evaluate Patient-Specific Risk Factors

Consider:

- Advanced age.
- Renal impairment.
- Hepatic impairment.
- Cardiovascular disease.
- Electrolyte abnormalities.
- Pregnancy or breastfeeding, when relevant.
- History of adverse drug reactions.
- Multiple medications.
- High doses or prolonged treatment.
- Narrow therapeutic index medications.
- Relevant clinical symptoms and laboratory abnormalities.

Determine whether patient-specific factors increase the likelihood or severity of harm.

### Step 7: Assess Clinical Consequences

For each interaction, evaluate possible consequences such as:

- Increased drug concentrations.
- Reduced therapeutic effectiveness.
- Bleeding.
- Hypoglycemia.
- Hyperkalemia.
- Hypotension.
- Bradycardia.
- QT prolongation and arrhythmias.
- Nephrotoxicity.
- Hepatotoxicity.
- CNS depression.
- Other clinically relevant adverse effects.

Distinguish potential risks from adverse events that have actually occurred.

### Step 8: Develop Management Recommendations

Recommend appropriate actions based on the interaction and patient-specific circumstances.

Possible management strategies include:

- Avoid the combination when clinically appropriate.
- Consider an alternative medication.
- Adjust the dose when supported by evidence.
- Separate administration times when this addresses the interaction.
- Monitor relevant laboratory parameters.
- Monitor clinical signs and symptoms.
- Educate the patient about warning signs.
- Consult a pharmacist or prescriber.

Do not automatically recommend discontinuing a medication solely because an interaction is detected.

### Step 9: Prioritize Clinical Interactions

Prioritize interactions according to:

1. Potential severity of harm.
2. Probability of occurrence.
3. Patient-specific risk factors.
4. Clinical evidence.
5. Availability of management strategies.

Escalate potentially life-threatening interactions for urgent clinical review.

## 5. Expected Output

Generate a structured drug interaction assessment table.

| Field | Description |
|---|---|
| Drug A | First interacting medication |
| Drug B | Second interacting medication |
| Interaction Mechanism | Pharmacokinetic or pharmacodynamic |
| Detailed Mechanism | Explanation of the interaction |
| Severity | Major, moderate, minor, or unknown |
| Clinical Consequences | Potential adverse effects |
| Patient Risk Factors | Relevant patient-specific factors |
| Clinical Significance | Interpretation for this patient |
| Management | Recommended intervention |
| Monitoring | Clinical and laboratory parameters |
| Evidence Source | Verified references |

## 6. Safety Rules

- Do not invent drug interactions.
- Do not rely exclusively on medication name similarity.
- Verify active ingredients and formulations.
- Distinguish theoretical interactions from clinically established interactions.
- Do not assume that every database alert is clinically significant.
- Consider dose, duration, route, and patient characteristics.
- Do not confuse potential adverse effects with confirmed adverse events.
- Do not recommend unnecessary discontinuation of essential medications.
- Do not modify prescriptions independently.
- Clearly state limitations when interaction references are unavailable.
- Provide traceable references for clinically significant findings.

## 7. Quality Control

Before completing the assessment:

- Confirm all current medications.
- Verify the interacting drug pairs.
- Confirm the interaction mechanism.
- Review the supporting evidence.
- Assess severity and clinical significance.
- Evaluate patient-specific risk factors.
- Provide appropriate management recommendations.
- Specify relevant monitoring parameters.
- Ensure that references support the conclusions.

## 8. Next Workflow

Forward verified drug interactions, mechanisms, severity classifications, patient-specific risk factors, and management recommendations to the Clinical Risk Assessment Skill for integrated evaluation of overall medication-related risks.


## 9. Implementation Handoff and Integration Limitations

The Stage 6 implementation consumes the Stage 4 `reconciliation` output and accepts optional `interaction_candidates` and `interaction_screening_resources` supplied by an explicitly connected screening service.

Until an interaction database or verified reference adapter is connected:
- Do not generate drug pairs by name matching or claim that a drug-interaction check was performed.
- An empty candidate list produces `not_performed`, an empty interaction list, and explicit missing-information notes.
- A candidate is not marked `verified` unless it includes evidence and a screening resource is explicitly recorded as `accessed`.
- Unverified candidates retain unknown mechanism, severity, and clinical significance.
- The medication inventory derived from reconciliation is contextual only; the current/active status of each medication must be confirmed before a complete screen.
- All findings require pharmacist review. No prescription is stopped, changed, or replaced automatically.

The current implementation does not connect to Lexicomp, Micromedex, Stockley's, or another interaction database. It does not autonomously screen drug-food, drug-herb, drug-disease, or drug-laboratory interactions. These capabilities require a verified external data source and an adapter that records the actual source, access status, evidence, and date.
