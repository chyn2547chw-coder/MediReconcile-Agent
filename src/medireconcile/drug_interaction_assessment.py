"""Stage 6: evidence-aware drug interaction assessment.

No interaction database is bundled. This module records explicit results supplied
by a connected screening source and never invents interaction pairs or claims a
database lookup that did not occur.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Mapping

from .orchestrator import StageOutput


def _medication_agents(reconciliation: Mapping[str, Any]) -> list[dict[str, Any]]:
    agents = []
    for item in reconciliation.get("reconciled_medications", []):
        if not isinstance(item, Mapping):
            continue
        agents.append({
            "agent_name": item.get("medication_name") or "Unspecified medication",
            "generic_name": item.get("generic_name"),
            "agent_type": "medication",
            "medication_record_id": None,
            "reconciled_record_id": item.get("reconciled_record_id"),
            "strength": None,
            "dose": None,
            "route": None,
            "frequency": None,
        })
    return agents


def assess_drug_interactions(
    reconciliation: Mapping[str, Any],
    *,
    interaction_candidates: list[Mapping[str, Any]] | None = None,
    screening_resources: list[Mapping[str, Any]] | None = None,
    patient_context: Mapping[str, Any] | None = None,
    assessment_id: str = "interaction-assessment-auto",
) -> dict[str, Any]:
    """Structure supplied interaction-screening results without fabricating them.

    Each candidate must provide at least two interacting_agents. Evidence and
    database-access claims are preserved only when explicitly supplied.
    """
    if not isinstance(reconciliation, Mapping):
        raise TypeError("reconciliation output must be an object.")
    if not isinstance(reconciliation.get("reconciled_medications"), list):
        raise ValueError("Stage 4 reconciled_medications is required.")
    if interaction_candidates is not None and not isinstance(interaction_candidates, list):
        raise TypeError("interaction_candidates must be a list.")

    resources = [deepcopy(dict(x)) for x in (screening_resources or []) if isinstance(x, Mapping)]
    candidates = interaction_candidates or []
    interactions = []
    missing = []
    if not resources:
        resources.append({
            "resource_name": "External drug-interaction database connector",
            "resource_type": "other",
            "access_status": "not_accessed",
            "version_or_access_date": None,
            "notes": "No interaction database connector is configured in this implementation.",
        })
    resource_accessed = any(x.get("access_status") == "accessed" for x in resources)
    if not candidates:
        missing.append("No interaction database result or verified interaction candidates were supplied.")
        missing.append("Current medication status must be confirmed before a complete interaction screen.")
    for index, candidate in enumerate(candidates, start=1):
        if not isinstance(candidate, Mapping):
            raise ValueError(f"interaction_candidates[{index - 1}] must be an object.")
        agents = candidate.get("interacting_agents")
        if not isinstance(agents, list) or len(agents) < 2:
            raise ValueError(f"interaction_candidates[{index - 1}] requires at least two interacting_agents.")
        clean_agents = []
        for agent in agents:
            if not isinstance(agent, Mapping) or not isinstance(agent.get("agent_name"), str) or not agent["agent_name"].strip():
                raise ValueError("Each interacting agent requires a non-empty agent_name.")
            agent_type = agent.get("agent_type", "medication")
            if agent_type not in {"medication", "food", "herb", "supplement", "disease", "laboratory_test", "other"}:
                raise ValueError(f"Unsupported interacting agent type: {agent_type}")
            clean_agents.append({
                key: agent.get(key)
                for key in ("agent_name", "generic_name", "agent_type", "medication_record_id",
                            "reconciled_record_id", "strength", "dose", "route", "frequency")
                if key in agent
            })
            clean_agents[-1].setdefault("agent_type", agent_type)

        evidence = deepcopy(candidate.get("evidence", []))
        if not isinstance(evidence, list):
            raise ValueError("Candidate evidence must be a list.")
        has_evidence = bool(evidence)
        # Do not permit an unreferenced candidate to appear verified or clinically graded.
        requested_status = candidate.get("assessment_status", "needs_review")
        if requested_status not in {"identified", "verified", "needs_review", "not_verified", "unable_to_assess"}:
            requested_status = "needs_review"
        verified = requested_status == "verified" and has_evidence and resource_accessed
        interactions.append({
            "interaction_id": str(candidate.get("interaction_id") or f"interaction-{index:04d}"),
            "interaction_type": candidate.get("interaction_type", "drug_drug"),
            "interacting_agents": clean_agents,
            "mechanism_category": candidate.get("mechanism_category", "unknown") if verified else "unknown",
            "mechanism_details": candidate.get("mechanism_details") if verified else None,
            "severity": candidate.get("severity", "unknown_unclassified") if verified else "unknown_unclassified",
            "clinical_significance": candidate.get("clinical_significance", "unknown_unclassified") if verified else "unknown_unclassified",
            "clinical_consequences": list(candidate.get("clinical_consequences", [])) if verified else [],
            "patient_risk_factors": list(candidate.get("patient_risk_factors", [])) if verified else [],
            "risk_likelihood": candidate.get("risk_likelihood") if verified else None,
            "management_recommendations": list(candidate.get("management_recommendations", [])) if verified else [],
            "monitoring_parameters": list(candidate.get("monitoring_parameters", [])) if verified else [],
            "priority": candidate.get("priority") if verified else None,
            "evidence": evidence,
            "assessment_status": "verified" if verified else "needs_review",
            "verification_notes": (
                candidate.get("verification_notes") if verified
                else "Candidate requires verification against an accessible, reliable interaction reference."
            ),
            "requires_pharmacist_review": True,
            "notes": candidate.get("notes"),
        })
        if not verified:
            missing.append(f"Interaction candidate {index} lacks verified reference evidence or a verified status.")

    context = patient_context or {}
    patient_id = reconciliation.get("patient_id") or context.get("patient_id") or ""
    encounter_id = reconciliation.get("encounter_id")
    has_accessed_resource = any(x.get("access_status") == "accessed" for x in resources)
    complete = bool(has_accessed_resource) and all(x["assessment_status"] == "verified" for x in interactions)
    status = "completed" if complete else ("needs_review" if interactions else "not_performed")
    return {
        "assessment_id": assessment_id,
        "patient_id": patient_id,
        "encounter_id": encounter_id,
        "reconciliation_id": reconciliation.get("reconciliation_id"),
        "assessed_by": None,
        "assessment_date": datetime.now(timezone.utc).isoformat(),
        "screening_scope": ["drug_drug"],
        "screening_resources": resources,
        "interactions": interactions,
        "overall_assessment_status": status,
        "summary": (
            f"Recorded {len(interactions)} supplied interaction candidate(s). "
            "No unsupplied drug pairs were inferred."
        ),
        "missing_information": missing,
        "requires_pharmacist_review": True,
    }


def drug_interaction_assessment_handler(context: Mapping[str, Any]) -> StageOutput:
    """Stage 6 handler; external interaction screening must be explicitly supplied."""
    outputs = context.get("outputs", {})
    reconciliation = outputs.get("reconciliation") if isinstance(outputs, Mapping) else None
    if not isinstance(reconciliation, Mapping):
        return StageOutput(payload={}, status="FAIL", notes=["Stage 4 reconciliation output is required."])
    initial = context.get("input", {})
    try:
        result = assess_drug_interactions(
            reconciliation,
            interaction_candidates=initial.get("interaction_candidates", []),
            screening_resources=initial.get("interaction_screening_resources", []),
            patient_context=initial.get("patient_context", {}),
            assessment_id=initial.get("interaction_assessment_id", "interaction-assessment-auto"),
        )
    except (TypeError, ValueError) as exc:
        return StageOutput(payload={}, status="FAIL", notes=[str(exc)])
    return StageOutput(
        payload=result,
        status="NEEDS_REVIEW",
        notes=[
            f"{len(result['interactions'])} supplied interaction candidate(s) recorded.",
            "No external interaction database is connected; no interaction pairs are inferred.",
        ],
    )
