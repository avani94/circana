"""Inference for menopause stage classification. Uses a lightweight rule-based
estimate when a trained XGBoost model isn't loaded yet, so the API endpoint
stays functional from day one (Week 3 replaces this with the real model)."""
from datetime import date


def _latest_value(biomarker_history: list[dict], name: str) -> float | None:
    matches = [b for b in biomarker_history if b.get("biomarker_name") == name]
    if not matches:
        return None
    matches.sort(key=lambda b: b.get("created_at", ""))
    return matches[-1]["value"]


def _cycle_variability(cycles: list[dict]) -> float:
    lengths = [c["cycle_length"] for c in cycles if c.get("cycle_length")]
    if len(lengths) < 2:
        return 0.0
    mean = sum(lengths) / len(lengths)
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    return variance ** 0.5


def predict_stage(biomarker_history: list[dict], cycles: list[dict], logs: list[dict]) -> dict:
    fsh = _latest_value(biomarker_history, "FSH")
    amh = _latest_value(biomarker_history, "AMH")
    variability = _cycle_variability(cycles)

    key_signals = {"fsh": fsh, "amh": amh, "cycle_variability_days": round(variability, 1)}

    if fsh is None and amh is None:
        return {
            "stage": "premenopause",
            "estimated_year_low": None,
            "estimated_year_high": None,
            "stage_confidence": 0.2,
            "key_signals": key_signals,
        }

    score = 0
    if fsh is not None and fsh > 25:
        score += 2
    elif fsh is not None and fsh > 10:
        score += 1
    if amh is not None and amh < 0.5:
        score += 2
    elif amh is not None and amh < 1.0:
        score += 1
    if variability > 7:
        score += 1

    stage_map = {
        0: ("premenopause", None, None, 0.6),
        1: ("early_peri", 3, 6, 0.55),
        2: ("early_peri", 2, 5, 0.6),
        3: ("late_peri", 1, 3, 0.6),
        4: ("late_peri", 0, 2, 0.65),
        5: ("menopause", 0, 1, 0.6),
    }
    stage, low, high, confidence = stage_map.get(min(score, 5), stage_map[5])

    return {
        "stage": stage,
        "estimated_year_low": (date.today().year + low) if low is not None else None,
        "estimated_year_high": (date.today().year + high) if high is not None else None,
        "stage_confidence": confidence,
        "key_signals": key_signals,
    }
