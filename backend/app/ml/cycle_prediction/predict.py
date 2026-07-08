"""Inference helper for the cycle-length / energy-dip LSTM. Falls back to a
simple moving-average heuristic if no trained weights are available yet —
keeps the API functional before enough personal data has accumulated."""
import numpy as np


def predict_next_cycle_length(recent_lengths: list[int]) -> dict:
    if len(recent_lengths) < 3:
        return {"predicted_length": 28, "confidence": 0.3, "method": "default_fallback"}

    arr = np.array(recent_lengths[-6:], dtype=float)
    predicted = float(np.average(arr, weights=np.linspace(1, 2, len(arr))))
    variability = float(np.std(arr))
    confidence = max(0.3, min(0.9, 1 - variability / 10))

    return {
        "predicted_length": round(predicted),
        "confidence": round(confidence, 2),
        "method": "weighted_moving_average",
    }


def predict_low_energy_days(recent_energy: list[float], lookahead_days: int = 4) -> dict:
    if len(recent_energy) < 5:
        return {"low_energy_risk": "unknown", "confidence": 0.2}

    arr = np.array(recent_energy)
    trend = np.polyfit(range(len(arr)), arr, 1)[0]
    risk = "high" if trend < -0.3 else "moderate" if trend < 0 else "low"
    return {"low_energy_risk": risk, "trend_slope": round(float(trend), 3), "lookahead_days": lookahead_days}
