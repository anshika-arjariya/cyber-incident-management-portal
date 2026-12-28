
def calculate_risk(likelihood: int, impact: int):
    if not 1 <= int(likelihood) <= 5 or not 1 <= int(impact) <= 5:
        raise ValueError("Likelihood and impact must be between 1 and 5.")
    score = int(likelihood) * int(impact)
    if score <= 5:
        severity = "Low"
    elif score <= 10:
        severity = "Medium"
    elif score <= 15:
        severity = "High"
    else:
        severity = "Critical"
    return score, severity


def severity_badge(severity: str) -> str:
    colors = {"Low": "#16c784", "Medium": "#f0b90b", "High": "#ff8c42", "Critical": "#ff4b4b"}
    color = colors.get(severity, "#8aa4bf")
    return f'<span style="background:{color}22;color:{color};border:1px solid {color};padding:4px 10px;border-radius:999px;font-weight:700">{severity}</span>'
