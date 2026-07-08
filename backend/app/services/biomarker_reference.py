"""Reference ranges for key biomarkers Circana tracks, used to auto-flag lab values."""

BIOMARKER_RANGES = {
    "FSH": (3, 10, "mIU/mL"),
    "AMH": (1.0, 3.0, "ng/mL"),
    "Estradiol": (25, 75, "pg/mL"),
    "LH": (2, 15, "mIU/mL"),
    "Progesterone": (5, 20, "ng/mL"),
    "Ferritin": (12, 150, "ng/mL"),
    "TSH": (0.4, 4.0, "mIU/L"),
    "Vitamin D": (30, 80, "ng/mL"),
    "Testosterone": (15, 70, "ng/dL"),
    "HbA1c": (0, 5.7, "%"),
}


def get_flag(name: str, value: float) -> str | None:
    ref = BIOMARKER_RANGES.get(name)
    if not ref or value is None:
        return None
    low, high, _ = ref
    if value < low:
        return "low"
    if value > high:
        return "high"
    return "normal"
