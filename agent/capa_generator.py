from datetime import date, timedelta
from knowledge_base import SLA_TIMELINES


def generate_capa(hazards: list[dict], store_info: dict) -> dict:
    """
    Generate a CAPA (Corrective Action & Preventive Action) plan.

    hazards: list of dicts with risk_band, category, description, ai_corrective_action,
             ai_preventive_action, responsible_person
    store_info: dict with store_name, manager, hs_officer
    """
    actions = []
    today = date.today()

    for i, hazard in enumerate(hazards, 1):
        band = hazard.get("risk_band", "medium")
        sla = SLA_TIMELINES.get(band, SLA_TIMELINES["medium"])

        deadline = today + timedelta(hours=sla["hours"])
        escalation = sla["escalation"]
        hsa_notify = sla.get("hsa_notify", False)

        corrective = hazard.get("ai_corrective_action", "Implement immediate control measures per SSOW.")
        preventive = hazard.get("ai_preventive_action", "Review procedures and update training.")

        actions.append({
            "ref": f"CAPA-{today.strftime('%Y%m%d')}-{i:03d}",
            "hazard_category": hazard.get("category", ""),
            "hazard_description": hazard.get("description", ""),
            "risk_band": band,
            "risk_score": hazard.get("risk_score", 0),
            "corrective_action": corrective,
            "preventive_action": preventive,
            "responsible_person": hazard.get("responsible_person", store_info.get("manager", "Store Manager")),
            "deadline": deadline.isoformat(),
            "sla_label": sla["label"],
            "sla_timeframe": sla["timeframe"],
            "escalation_path": escalation,
            "hsa_notification_required": hsa_notify,
            "status": "open",
            "verification_method": hazard.get("verification_method", "Manager sign-off and photographic evidence"),
            "completion_date": None,
            "verified_by": None,
        })

    # Sort by risk score descending (most critical first)
    actions.sort(key=lambda x: x["risk_score"], reverse=True)

    summary = _build_summary(actions)

    return {
        "document_type": "Corrective Action & Preventive Action (CAPA) Plan",
        "store_name": store_info.get("store_name", "Tesco Donnybrook"),
        "store_address": store_info.get("store_address", "Donnybrook, Dublin 14, Ireland"),
        "prepared_by": store_info.get("hs_officer", "H&S Officer"),
        "approved_by": store_info.get("manager", "Store Manager"),
        "date_created": today.isoformat(),
        "version": "1.0",
        "actions": actions,
        "summary": summary,
        "review_cadence": "Weekly review of open CAPA items by H&S Officer",
        "escalation_policy": (
            "Critical items not closed within 1 hour to be escalated to Regional H&S Manager. "
            "High items not closed within 24 hours to be escalated to Store Manager."
        ),
    }


def _build_summary(actions: list[dict]) -> dict:
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    hsa_required = 0
    for a in actions:
        band = a.get("risk_band", "low")
        if band in counts:
            counts[band] += 1
        if a.get("hsa_notification_required"):
            hsa_required += 1

    return {
        "total_actions": len(actions),
        "by_risk_band": counts,
        "hsa_notification_required": hsa_required,
        "immediate_actions_required": counts["critical"] > 0,
    }
