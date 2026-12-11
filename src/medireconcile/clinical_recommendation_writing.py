"""Stage 8: traceable clinical recommendation drafting for professional review.

Recommendations are conservative proposals generated from explicit upstream
findings. This module does not prescribe, alter orders, or invent evidence.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from .orchestrator import StageOutput


def _medication_ref(name: str, generic: str | None = None, reconciled_id: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"medication_name": name}
    if generic is not None:
        result["generic_name"] = generic
    if reconciled_id is not None:
        result["reconciled_record_id"] = reconciled_id
    return result


def _priority(value: Any) -> str:
    return value if value in {"urgent", "timely", "routine"} else "undetermined"


def generate_clinical_recommendations(
    reconciliation: Mapping[str, Any],
    discrepancy_assessment: Mapping[str, Any],
    drug_interaction_assessment: Mapping[str, Any],
    clinical_assessment: Mapping[str, Any],
    *,
    recommendation_set_id: str = "clinical-recommendations-auto",
    evidence_records: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Create recommendations from Stage 4-7 outputs without clinical overreach."""
    inputs = {
        "reconciliation": reconciliation,
        "discrepancy_assessment": discrepancy_assessment,
        "drug_interaction_assessment": drug_interaction_assessment,
        "clinical_assessment": clinical_assessment,
    }
    for label, value in inputs.items():
        if not isinstance(value, Mapping):
            raise TypeError(f"{label} must be an object.")
    for label, key in (
        ("reconciliation", "reconciled_medications"),
        ("discrepancy_assessment", "discrepancies"),
        ("drug_interaction_assessment", "interactions"),
        ("clinical_assessment", "clinical_findings"),
    ):
        if not isinstance(inputs[label].get(key), list):
            raise ValueError(f"{label}.{key} must be a list.")
    if evidence_records is not None and not isinstance(evidence_records, list):
        raise TypeError("evidence_records must be a list.")

    medication_by_id: dict[str, Mapping[str, Any]] = {}
    source_record_to_reconciled_id: dict[str, str] = {}
    for med in reconciliation["reconciled_medications"]:
        if not isinstance(med, Mapping) or not isinstance(med.get("reconciled_record_id"), str):
            continue
        reconciled_id = med["reconciled_record_id"]
        medication_by_id[reconciled_id] = med
        source_record_ids = med.get("source_record_ids", [])
        if isinstance(source_record_ids, list):
            for source_record_id in source_record_ids:
                if isinstance(source_record_id, str):
                    source_record_to_reconciled_id[source_record_id] = reconciled_id

    evidence_by_id: dict[str, Mapping[str, Any]] = {}
    for item in evidence_records or []:
        if isinstance(item, Mapping) and isinstance(item.get("evidence_id"), str):
            evidence_by_id[item["evidence_id"]] = item

    recommendations: list[dict[str, Any]] = []
    missing: list[str] = []

    def add_recommendation(
        *,
        problem: str,
        intervention: str,
        category: str,
        rationale: str,
        priority: str = "undetermined",
        problem_status: str = "requires_verification",
        medication_refs: list[dict[str, Any]] | None = None,
        discrepancy_ids: list[str] | None = None,
        interaction_ids: list[str] | None = None,
        risk_ids: list[str] | None = None,
        consequences: list[str] | None = None,
        monitoring: list[dict[str, Any]] | None = None,
        evidence_ids: list[str] | None = None,
        verification: list[str] | None = None,
    ) -> None:
        index = len(recommendations) + 1
        supporting = []
        for evidence_id in evidence_ids or []:
            evidence = evidence_by_id.get(evidence_id)
            if evidence is not None:
                supporting.append({
                    "evidence_id": evidence_id,
                    "source_name": evidence.get("source_name", "Unspecified source"),
                    "source_type": evidence.get("source_type"),
                    "publication_year": evidence.get("publication_year"),
                    "section_or_page": evidence.get("section_or_page"),
                    "url": evidence.get("url"),
                    "accessed_date": evidence.get("accessed_date"),
                    "evidence_description": evidence.get("evidence_description", ""),
                })
        if evidence_ids and len(supporting) != len(evidence_ids):
            missing.append(f"Some evidence references for recommendation REC-{index:04d} were not supplied as complete evidence records.")
        recommendations.append({
            "recommendation_id": f"REC-{index:04d}",
            "clinical_problem": problem,
            "medications_involved": medication_refs or [],
            "related_discrepancy_ids": discrepancy_ids or [],
            "related_interaction_ids": interaction_ids or [],
            "related_clinical_risk_ids": risk_ids or [],
            "problem_status": problem_status,
            "potential_consequences": consequences or [],
            "recommended_intervention": intervention,
            "intervention_category": category,
            "priority": _priority(priority),
            "clinical_rationale": rationale,
            "monitoring_plan": monitoring or [],
            "patient_counseling": [],
            "supporting_evidence": supporting,
            "verification_requirements": verification or [
                "ให้เภสัชกรตรวจสอบข้อมูลผู้ป่วยและหลักฐานก่อนดำเนินการ",
                "ข้อเสนอนี้ไม่ใช่คำสั่งเริ่ม หยุด หรือปรับขนาดยา",
            ],
            "responsible_healthcare_professional": "เภสัชกร/แพทย์ผู้รับผิดชอบ",
            "recommendation_status": "requires_review",
            "requires_professional_approval": True,
            "notes": "ยังไม่มีการยืนยันหรือดำเนินการเปลี่ยนแปลงการรักษา",
        })

    for discrepancy in discrepancy_assessment["discrepancies"]:
        if not isinstance(discrepancy, Mapping):
            continue
        discrepancy_id = discrepancy.get("discrepancy_id")
        medication_name = discrepancy.get("medication_name") or "ไม่ระบุชื่อยา"
        discrepancy_type = discrepancy.get("discrepancy_type", "other")
        source_record_id = discrepancy.get("medication_record_id")
        reconciled_record_id = source_record_to_reconciled_id.get(source_record_id) if isinstance(source_record_id, str) else None
        if isinstance(source_record_id, str) and reconciled_record_id is None:
            missing.append(f"Discrepancy {discrepancy_id or 'without ID'} references source record {source_record_id}, which is not linked to a reconciled medication record.")
        med_refs = [_medication_ref(medication_name, discrepancy.get("generic_name"), reconciled_record_id)]
        add_recommendation(
            problem=f"พบความแตกต่างของรายการยา {medication_name} ({discrepancy_type})",
            intervention=(
                "ตรวจสอบประวัติการใช้ยาและเอกสารต้นทาง เปรียบเทียบขนาดยา วิธีใช้ และช่วงเวลาที่ใช้ "
                "จากนั้นยืนยันความตั้งใจของการเปลี่ยนแปลงกับผู้สั่งใช้ยาหรือทีมรักษาก่อนสรุปหรือแก้ไขรายการยา"
            ),
            category="discrepancy_management",
            rationale=(
                "ข้อมูลจาก Stage 5 ระบุความแตกต่างของรายการยา แต่ความแตกต่างเพียงอย่างเดียว "
                "ยังไม่ยืนยันว่าเป็นความคลาดเคลื่อนที่ไม่ตั้งใจหรือเป็นปัญหาที่ก่ออันตราย"
            ),
            priority=_priority(discrepancy.get("priority")),
            problem_status="requires_verification",
            medication_refs=med_refs,
            discrepancy_ids=[discrepancy_id] if isinstance(discrepancy_id, str) else [],
            consequences=discrepancy.get("potential_clinical_consequences", []),
            verification=[
                "ยืนยันรายการยา ขนาดยา ความถี่ วิธีใช้ และสถานะการใช้จริงกับผู้ป่วย/เอกสารต้นทาง",
                "ยืนยันว่าการเปลี่ยนแปลงเป็นความตั้งใจของผู้สั่งใช้ยาหรือไม่",
                "ห้ามสรุปการเพิ่มหรือหยุดยาโดยอาศัยการไม่พบยาในเอกสารเพียงอย่างเดียว",
            ],
        )
        if discrepancy.get("assessment_status") != "confirmed":
            missing.append(f"Discrepancy {discrepancy_id or 'without ID'} remains unconfirmed; recommendation is limited to verification.")

    for interaction in drug_interaction_assessment["interactions"]:
        if not isinstance(interaction, Mapping):
            continue
        interaction_id = interaction.get("interaction_id")
        agents = interaction.get("interacting_agents", [])
        refs = []
        for agent in agents:
            if not isinstance(agent, Mapping):
                continue
            refs.append(_medication_ref(
                agent.get("agent_name") or "ไม่ระบุชื่อสาร",
                agent.get("generic_name"),
                agent.get("reconciled_record_id"),
            ))
        verified = interaction.get("assessment_status") == "verified"
        add_recommendation(
            problem=f"ประเด็นปฏิกิริยาระหว่างยา/สารที่ต้องตรวจสอบ ({interaction_id or 'ไม่มีรหัส'})",
            intervention=(
                "ตรวจสอบคู่ยาและสถานะการใช้จริงกับฐานข้อมูลปฏิกิริยาระหว่างยาหรือเอกสารอ้างอิงที่เชื่อถือได้ "
                "ประเมินความสำคัญทางคลินิกโดยคำนึงถึงข้อมูลผู้ป่วย และกำหนดการติดตามก่อนเสนอการจัดการยา"
                if not verified else
                "ทบทวนผลปฏิกิริยาที่ผ่านการตรวจสอบแล้วร่วมกับโรคประจำตัว ผลตรวจทางห้องปฏิบัติการ "
                "และอาการของผู้ป่วย เพื่อพิจารณาแนวทางจัดการและการติดตามโดยเภสัชกร/แพทย์"
            ),
            category="interaction_management",
            rationale=(
                "ผล Stage 6 ระบุสถานะปฏิกิริยาว่า "
                f"{interaction.get('assessment_status', 'ไม่ทราบ')}; "
                "ห้ามอนุมานความรุนแรงหรือผลกระทบต่อผู้ป่วยจากชื่อคู่ยาเพียงอย่างเดียว"
            ),
            priority=_priority(interaction.get("priority")),
            problem_status="requires_verification" if not verified else "suspected",
            medication_refs=refs,
            interaction_ids=[interaction_id] if isinstance(interaction_id, str) else [],
            consequences=interaction.get("clinical_consequences", []),
            monitoring=[
                {"parameter": parameter, "purpose": "ติดตามผลตามประเด็นปฏิกิริยาที่ระบุ โดยให้ผู้เชี่ยวชาญกำหนดความเหมาะสม", "timing_or_frequency": None, "responsible_professional": "เภสัชกร/แพทย์ผู้รับผิดชอบ", "target_or_action_threshold": None}
                for parameter in interaction.get("monitoring_parameters", [])
                if isinstance(parameter, str)
            ],
            evidence_ids=[
                item.get("evidence_id") for item in interaction.get("evidence", [])
                if isinstance(item, Mapping) and isinstance(item.get("evidence_id"), str)
            ],
            verification=[
                "ยืนยันว่าผู้ป่วยได้รับหรือใช้สารทั้งสองรายการร่วมกันจริง",
                "ตรวจสอบหลักฐานจากแหล่งอ้างอิงที่เข้าถึงได้และบันทึกเวอร์ชัน/วันที่",
                "ประเมินความเสี่ยงเฉพาะรายก่อนเสนอการเปลี่ยนแปลงการรักษา",
            ],
        )
        if not verified:
            missing.append(f"Interaction {interaction_id or 'without ID'} is not verified; no severity-based management recommendation was generated.")

    for risk in clinical_assessment["medication_related_risks"]:
        if not isinstance(risk, Mapping):
            continue
        severity = risk.get("severity", "unassessable")
        action = risk.get("recommended_action")
        monitoring_parameters = risk.get("monitoring_parameters", [])
        related_ids = risk.get("related_medication_ids", [])
        refs = []
        for med_id in related_ids:
            med = medication_by_id.get(med_id)
            if med:
                refs.append(_medication_ref(med.get("medication_name", "ไม่ระบุชื่อยา"), med.get("generic_name"), med_id))
        intervention = action if isinstance(action, str) and action.strip() else (
            "ส่งให้เภสัชกร/แพทย์ประเมินข้อมูลทางคลินิกเพิ่มเติมเพื่อยืนยันความเสี่ยง "
            "และพิจารณาแนวทางจัดการที่เหมาะสมก่อนดำเนินการใด ๆ"
        )
        monitoring = [
            {"parameter": parameter, "purpose": "ติดตามความเสี่ยงตามที่ระบุในผลประเมินทางคลินิก", "timing_or_frequency": None, "responsible_professional": "เภสัชกร/แพทย์ผู้รับผิดชอบ", "target_or_action_threshold": None}
            for parameter in monitoring_parameters if isinstance(parameter, str)
        ]
        add_recommendation(
            problem=f"ความเสี่ยงทางคลินิก: {risk.get('description', risk.get('risk_type', 'ไม่ระบุ'))}",
            intervention=intervention,
            category="medication_review" if severity != "unassessable" else "referral_or_escalation",
            rationale=risk.get("clinical_rationale") or "ยังไม่มีเหตุผลทางคลินิกที่เพียงพอสำหรับจัดระดับความเสี่ยง ต้องประเมินข้อมูลผู้ป่วยเพิ่มเติม",
            priority=_priority(risk.get("priority")),
            problem_status="suspected" if severity != "unassessable" else "requires_verification",
            medication_refs=refs,
            risk_ids=[risk["risk_id"]] if isinstance(risk.get("risk_id"), str) else [],
            monitoring=monitoring,
            verification=[
                "ตรวจสอบข้อมูลผู้ป่วย ผลตรวจทางห้องปฏิบัติการ และหลักฐานที่ใช้ประเมินความเสี่ยง",
                "ยืนยันความเหมาะสมของข้อเสนอแนะและแผนติดตามโดยเภสัชกร/แพทย์",
            ],
        )
        if severity == "unassessable":
            missing.append(f"Clinical risk {risk.get('risk_id', 'without ID')} is unassessable; further patient-specific assessment is required.")

    if not recommendations:
        missing.append("No actionable discrepancy, interaction, or medication-related risk was provided.")
    if not evidence_by_id:
        missing.append("No complete clinical reference records were supplied; no external evidence has been invented.")

    overall = "completed" if recommendations and not missing else ("needs_review" if recommendations else "not_performed")
    return {
        "recommendation_set_id": recommendation_set_id,
        "patient_id": clinical_assessment.get("patient_id") or reconciliation.get("patient_id", ""),
        "encounter_id": clinical_assessment.get("encounter_id") or reconciliation.get("encounter_id"),
        "clinical_assessment_id": clinical_assessment.get("assessment_id"),
        "discrepancy_assessment_id": discrepancy_assessment.get("assessment_id"),
        "drug_interaction_assessment_id": drug_interaction_assessment.get("assessment_id"),
        "assessment_date": datetime.now(timezone.utc).isoformat(),
        "prepared_by": None,
        "recommendations": recommendations,
        "overall_status": overall,
        "summary": f"จัดทำข้อเสนอแนะ {len(recommendations)} รายการ โดยทุกข้อเสนอแนะต้องผ่านการตรวจสอบจากบุคลากรทางการแพทย์",
        "missing_information": list(dict.fromkeys(missing)),
        "requires_pharmacist_review": True,
        "notes": "ข้อเสนอแนะเป็นเพียง decision support ไม่ใช่คำสั่งใช้ยา และไม่มีการเปลี่ยนแปลงคำสั่งการรักษา",
    }


def clinical_recommendation_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 8 handler consuming validated Stage 4-7 outputs."""
    outputs = context.get("outputs", {})
    if not isinstance(outputs, Mapping):
        outputs = {}
    required = (
        "reconciliation",
        "discrepancy_assessment",
        "drug_interaction_assessment",
        "clinical_assessment",
    )
    absent = [key for key in required if not isinstance(outputs.get(key), Mapping)]
    if absent:
        return StageOutput(payload={}, status="FAIL", notes=[f"Required upstream output(s) missing: {', '.join(absent)}."])
    initial = context.get("input", {})
    if not isinstance(initial, Mapping):
        initial = {}
    try:
        result = generate_clinical_recommendations(
            outputs["reconciliation"],
            outputs["discrepancy_assessment"],
            outputs["drug_interaction_assessment"],
            outputs["clinical_assessment"],
            recommendation_set_id=initial.get("recommendation_set_id", "clinical-recommendations-auto"),
            evidence_records=initial.get("clinical_evidence_records", []),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    status = "NEEDS_REVIEW" if result["overall_status"] in {"needs_review", "not_performed"} else "PASS"
    return StageOutput(
        payload=result,
        status=status,
        notes=[
            f"{len(result['recommendations'])} recommendation(s) drafted.",
            "All recommendations require pharmacist/physician approval; no medication orders were changed.",
        ],
    )
