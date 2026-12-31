def calculate_risk(likelihood: int, impact: int, control_effectiveness: int):
    """Transparent portfolio method: inherent=L×I; residual reduces by control effectiveness."""
    if not 1 <= likelihood <= 5 or not 1 <= impact <= 5:
        raise ValueError("Likelihood and impact must be between 1 and 5.")
    if not 0 <= control_effectiveness <= 100:
        raise ValueError("Control effectiveness must be between 0 and 100.")
    inherent = likelihood * impact
    residual = max(1, round(inherent * (1 - control_effectiveness/100)))
    return {"inherent_score": inherent, "residual_score": residual,
            "inherent_band": risk_band(inherent), "residual_band": risk_band(residual)}

def risk_band(score):
    if score >= 20: return "Critical"
    if score >= 15: return "High"
    if score >= 8: return "Moderate"
    return "Low"

def classify_ai_risk(impact, exposure, autonomy, data_sensitivity):
    autonomy_weight={"Human-supervised":1,"Semi-autonomous":2,"Autonomous":3}[autonomy]
    data_weight={"Public":1,"Internal":2,"Confidential":3,"Highly sensitive":4}[data_sensitivity]
    score = min(100, round((impact*8 + exposure*7 + autonomy_weight*8 + data_weight*6)))
    tier = "High" if score >= 75 else "Elevated" if score >= 55 else "Moderate" if score >= 35 else "Low"
    return score, tier
