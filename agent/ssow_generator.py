from datetime import date
from knowledge_base import HAZARD_TAXONOMY, STORE_ZONES, ZONE_DESCRIPTIONS, LEGISLATION_REFS


def generate_ssow(hazards: list[dict], zone: str, store_info: dict) -> dict:
    """
    Build a Safe System of Work (SSOW) document from identified hazards.

    hazards: list of dicts with keys — category, description, likelihood, severity,
             risk_score, risk_band, ai_controls (list of strings)
    zone: store zone key
    store_info: dict with store_name, store_address, manager, hs_officer
    """
    zone_meta = ZONE_DESCRIPTIONS.get(zone, {"label": zone, "description": "", "typical_activities": []})

    steps = []
    for i, hazard in enumerate(hazards, 1):
        cat_key = hazard.get("category", "")
        taxonomy = HAZARD_TAXONOMY.get(cat_key, {})

        # Merge standard controls with AI-generated controls
        standard_controls = taxonomy.get("controls", [])
        ai_controls = hazard.get("ai_controls", [])
        all_controls = list(dict.fromkeys(standard_controls + ai_controls))  # deduplicate preserving order

        steps.append({
            "step": i,
            "hazard_label": taxonomy.get("label", hazard.get("category", "Unknown")),
            "hazard_description": hazard.get("description", ""),
            "risk_band": hazard.get("risk_band", "medium"),
            "risk_score": hazard.get("risk_score", 0),
            "ppe_required": taxonomy.get("ppe", []),
            "safe_procedures": all_controls,
            "responsible_person": hazard.get("responsible_person", store_info.get("manager", "Store Manager")),
            "legislation": taxonomy.get("legislation", []),
        })

    legislation_list = LEGISLATION_REFS["primary"]["key_sections"]

    return {
        "document_type": "Safe System of Work (SSOW)",
        "store_name": store_info.get("store_name", "Tesco Donnybrook"),
        "store_address": store_info.get("store_address", "Donnybrook, Dublin 14, Ireland"),
        "zone": zone,
        "zone_label": zone_meta.get("label", zone),
        "zone_description": zone_meta.get("description", ""),
        "typical_activities": zone_meta.get("typical_activities", []),
        "prepared_by": store_info.get("hs_officer", "H&S Officer"),
        "approved_by": store_info.get("manager", "Store Manager"),
        "date_created": date.today().isoformat(),
        "review_date": str(date.today().replace(year=date.today().year + 1)),
        "version": "1.0",
        "hazard_steps": steps,
        "primary_legislation": legislation_list,
        "emergency_contacts": {
            "emergency_services": "999 or 112",
            "hsa_infoline": "1890 289 389",
            "store_manager": store_info.get("manager_phone", ""),
            "first_aid_location": "First aid room adjacent to staff canteen",
        },
    }
