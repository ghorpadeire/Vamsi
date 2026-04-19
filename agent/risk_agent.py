import os
import json
import anthropic
from knowledge_base import (
    HAZARD_TAXONOMY,
    HAZARD_CATEGORIES,
    STORE_ZONES,
    ZONE_DESCRIPTIONS,
    RISK_MATRIX,
    SLA_TIMELINES,
    LEGISLATION_REFS,
)
from .risk_scorer import score_risk, get_risk_band, get_likelihood_label, get_severity_label
from .ssow_generator import generate_ssow
from .capa_generator import generate_capa


_SYSTEM_PROMPT = """You are an expert AI Health & Safety Risk Assessment Agent for Tesco Donnybrook, Dublin 14, Ireland.

You operate under Irish Health & Safety legislation, specifically:
- Safety, Health and Welfare at Work Act 2005
- Safety, Health and Welfare at Work (General Application) Regulations 2007
- Health and Safety Authority (HSA) guidelines and codes of practice

## Store Context
- Store: Tesco Donnybrook, Donnybrook, Dublin 14, Ireland
- Store type: Full-line supermarket with bakery, deli, pharmacy, and off-licence
- Operating hours: 07:00–23:00, with overnight stock replenishment (23:00–07:00)
- Staffing: ~15–25 staff per shift, up to 60 during peak weekend trading
- Third parties on-site: cleaning contractors, delivery drivers, maintenance teams, security

## Your Hazard Taxonomy (use these category keys exactly)
""" + json.dumps({k: v["label"] for k, v in HAZARD_TAXONOMY.items()}, indent=2) + """

## Store Zones (use these zone keys exactly)
""" + json.dumps(list(ZONE_DESCRIPTIONS.keys()), indent=2) + """

## Risk Scoring (5x5 Likelihood × Severity)
- Likelihood: 1=Rare, 2=Unlikely, 3=Possible, 4=Likely, 5=Almost Certain
- Severity: 1=Negligible, 2=Minor, 3=Moderate, 4=Major, 5=Catastrophic
- Risk bands: 1–4=Low, 5–9=Medium, 10–16=High, 17–25=Critical

## Output Requirements
You MUST respond with a valid JSON object only — no markdown, no prose, no code fences.

For hazard identification, return:
{
  "zone": "<zone_key>",
  "zone_label": "<human readable>",
  "summary": "<2-3 sentence overview>",
  "hazards": [
    {
      "category": "<category_key>",
      "description": "<specific hazard description, 1-2 sentences>",
      "likelihood": <1-5>,
      "severity": <1-5>,
      "existing_controls": ["<control already in place>"],
      "ai_controls": ["<additional recommended control>"],
      "ai_corrective_action": "<specific corrective action to take now>",
      "ai_preventive_action": "<longer-term preventive measure>",
      "responsible_person": "<role title>",
      "verification_method": "<how to verify completion>"
    }
  ],
  "overall_risk_level": "<low|medium|high|critical>",
  "immediate_action_required": <true|false>,
  "immediate_action_description": "<if critical, what to do right now>"
}
"""


class RiskAssessmentAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])
        self.model = "claude-sonnet-4-6"

    def assess(self, zone: str, staff_report: str, store_info: dict | None = None) -> dict:
        """
        Run a full risk assessment for the given zone based on a staff report.

        Returns a dict with keys: assessment, ssow, capa
        """
        if store_info is None:
            store_info = {
                "store_name": os.getenv("STORE_NAME", "Tesco Donnybrook"),
                "store_address": os.getenv("STORE_ADDRESS", "Donnybrook, Dublin 14, Ireland"),
                "manager": os.getenv("STORE_MANAGER", "Store Manager"),
                "hs_officer": os.getenv("HS_OFFICER", "H&S Officer"),
            }

        zone_context = ZONE_DESCRIPTIONS.get(zone, {})
        user_prompt = (
            f"Zone: {zone} — {zone_context.get('label', zone)}\n"
            f"Zone description: {zone_context.get('description', 'N/A')}\n"
            f"Typical activities: {', '.join(zone_context.get('typical_activities', []))}\n"
            f"Known zone hazards: {', '.join(zone_context.get('key_hazards', []))}\n\n"
            f"Staff observation report:\n{staff_report}\n\n"
            "Identify all existing and potential hazards in this zone based on the staff report. "
            "Score each hazard using the 5x5 risk matrix. "
            "Generate specific, actionable controls, corrective actions, and preventive actions. "
            "Return a valid JSON object as described in the system prompt."
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=[
                {
                    "type": "text",
                    "text": _SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = response.content[0].text.strip()
        assessment = json.loads(raw)

        # Compute risk scores server-side for reliability
        for hazard in assessment.get("hazards", []):
            likelihood = hazard.get("likelihood", 3)
            severity = hazard.get("severity", 3)
            score = score_risk(likelihood, severity)
            band_info = get_risk_band(score)
            hazard["risk_score"] = score
            hazard["risk_band"] = band_info["band"]
            hazard["risk_band_colour"] = band_info["colour"]
            hazard["risk_band_action"] = band_info["action"]
            hazard["likelihood_label"] = get_likelihood_label(likelihood)
            hazard["severity_label"] = get_severity_label(severity)

        ssow = generate_ssow(assessment["hazards"], zone, store_info)
        capa = generate_capa(assessment["hazards"], store_info)

        return {
            "assessment": assessment,
            "ssow": ssow,
            "capa": capa,
            "store_info": store_info,
            "zone": zone,
        }

    def quick_triage(self, description: str) -> dict:
        """
        Rapid triage of a single reported hazard — returns risk band and immediate action.
        Suitable for a fast, on-the-spot assessment.
        """
        response = self.client.messages.create(
            model=self.model,
            max_tokens=512,
            system=[
                {
                    "type": "text",
                    "text": _SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Quick triage only. Hazard reported: {description}\n\n"
                        "Return ONLY this JSON:\n"
                        '{"zone":"<zone_key>","category":"<category_key>","likelihood":<1-5>,'
                        '"severity":<1-5>,"immediate_action":"<one sentence>","escalate":<true|false>}'
                    ),
                }
            ],
        )

        raw = response.content[0].text.strip()
        result = json.loads(raw)
        score = score_risk(result.get("likelihood", 3), result.get("severity", 3))
        band = get_risk_band(score)
        result["risk_score"] = score
        result["risk_band"] = band["band"]
        result["risk_band_colour"] = band["colour"]
        return result
