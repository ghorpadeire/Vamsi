from knowledge_base import RISK_MATRIX


def score_risk(likelihood: int, severity: int) -> int:
    """Return raw risk score from 5x5 matrix."""
    likelihood = max(1, min(5, likelihood))
    severity = max(1, min(5, severity))
    return RISK_MATRIX["matrix"][likelihood][severity]


def get_risk_band(score: int) -> dict:
    """Return risk band metadata for a given score."""
    bands = RISK_MATRIX["risk_bands"]
    for band_name, band in bands.items():
        low, high = band["range"]
        if low <= score <= high:
            return {"band": band_name, **band}
    return {"band": "critical", **bands["critical"]}


def get_likelihood_label(value: int) -> str:
    scale = RISK_MATRIX["likelihood_scale"]
    return scale.get(value, {}).get("label", str(value))


def get_severity_label(value: int) -> str:
    scale = RISK_MATRIX["severity_scale"]
    return scale.get(value, {}).get("label", str(value))
