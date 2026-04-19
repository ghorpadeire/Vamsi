LEGISLATION_REFS = {
    "primary": {
        "name": "Safety, Health and Welfare at Work Act 2005",
        "authority": "Health and Safety Authority (HSA)",
        "url_text": "www.hsa.ie",
        "key_sections": [
            "s.8 — General duties of employer",
            "s.11 — Emergency plans",
            "s.19 — Hazard identification and risk assessment",
            "s.20 — Safety statement",
            "s.25 — Notification of accidents and dangerous occurrences",
        ],
    },
    "regulations": [
        "Safety, Health and Welfare at Work (General Application) Regulations 2007 (S.I. No. 299 of 2007)",
        "Safety, Health and Welfare at Work (Chemical Agents) Regulations 2001",
        "Safety, Health and Welfare at Work (Control of Noise at Work) Regulations 2006",
        "Safety, Health and Welfare at Work (Biological Agents) Regulations 2013",
        "European Communities (Machinery) Regulations 2008",
        "European Communities (Hygiene of Foodstuffs) Regulations 2006",
    ],
    "hsa_guidance": [
        "HSA Manual Handling Risk Assessment Guidelines",
        "HSA Work at Height Code of Practice",
        "HSA COSHH Assessment Guidelines",
        "HSA DSE Guidelines",
        "HSA Lone Working Guidelines",
        "HSA Work Positive II — Psychosocial Risk Assessment Tool",
        "HSA Guidelines on Workplace Violence and Aggression",
    ],
    "notifiable_events": [
        "Fatality — notify HSA immediately by phone, written report within 5 working days",
        "Dangerous occurrence — notify HSA immediately",
        "Injury causing more than 3 calendar days absence — PWRI form to HSA within 10 working days",
    ],
}

RISK_MATRIX = {
    "description": "5x5 Likelihood × Severity Matrix (ISO 31000 aligned)",
    "likelihood_scale": {
        1: {"label": "Rare", "description": "May occur in exceptional circumstances (less than once in 5 years)"},
        2: {"label": "Unlikely", "description": "Could occur in some circumstances (once in 1–5 years)"},
        3: {"label": "Possible", "description": "Might occur at some time (once per year)"},
        4: {"label": "Likely", "description": "Will probably occur in most circumstances (monthly)"},
        5: {"label": "Almost Certain", "description": "Expected to occur frequently (weekly or more)"},
    },
    "severity_scale": {
        1: {"label": "Negligible", "description": "No injury or very minor first aid only"},
        2: {"label": "Minor", "description": "Minor injury requiring first aid, no lost time"},
        3: {"label": "Moderate", "description": "Injury requiring medical treatment, possible short-term absence"},
        4: {"label": "Major", "description": "Serious injury, significant lost time or disability"},
        5: {"label": "Catastrophic", "description": "Fatality or permanent severe disability"},
    },
    "risk_bands": {
        "low": {"range": (1, 4), "colour": "green", "action": "Acceptable risk — monitor and review annually"},
        "medium": {"range": (5, 9), "colour": "yellow", "action": "Tolerable — reduce risk where reasonably practicable"},
        "high": {"range": (10, 16), "colour": "orange", "action": "Substantial risk — prioritise corrective action within 24 hours"},
        "critical": {"range": (17, 25), "colour": "red", "action": "Intolerable — STOP the activity immediately, escalate to management"},
    },
    "matrix": {
        # [likelihood][severity] = risk_score
        1: {1: 1, 2: 2, 3: 3, 4: 4, 5: 5},
        2: {1: 2, 2: 4, 3: 6, 4: 8, 5: 10},
        3: {1: 3, 2: 6, 3: 9, 4: 12, 5: 15},
        4: {1: 4, 2: 8, 3: 12, 4: 16, 5: 20},
        5: {1: 5, 2: 10, 3: 15, 4: 20, 5: 25},
    },
}

SLA_TIMELINES = {
    "critical": {
        "label": "Critical",
        "timeframe": "Immediate — within 1 hour",
        "hours": 1,
        "escalation": "Store Manager + H&S Officer + Regional H&S Manager",
        "hsa_notify": True,
    },
    "high": {
        "label": "High",
        "timeframe": "Within 24 hours",
        "hours": 24,
        "escalation": "Store Manager + H&S Officer",
        "hsa_notify": False,
    },
    "medium": {
        "label": "Medium",
        "timeframe": "Within 7 days",
        "hours": 168,
        "escalation": "Department Manager",
        "hsa_notify": False,
    },
    "low": {
        "label": "Low",
        "timeframe": "Within 30 days",
        "hours": 720,
        "escalation": "Responsible staff member",
        "hsa_notify": False,
    },
}
