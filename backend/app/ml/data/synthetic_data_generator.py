"""Generates synthetic cycle/symptom/biomarker data for local model development
and testing before real user data accumulates."""
import numpy as np
import pandas as pd


def generate_cycle_history(n_cycles: int = 24, base_length: int = 28, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    lengths = np.clip(rng.normal(base_length, 2.5, n_cycles).round().astype(int), 21, 35)
    energy = rng.normal(6, 1.5, n_cycles * base_length).clip(1, 10)
    sleep = rng.normal(7, 1.0, n_cycles * base_length).clip(3, 10)
    return pd.DataFrame({
        "cycle_index": np.arange(n_cycles),
        "cycle_length": lengths,
    })


def generate_biomarker_series(n_points: int = 12, biomarker: str = "FSH", trend: str = "rising", seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    base = {"FSH": 6, "AMH": 2.0, "Estradiol": 50}.get(biomarker, 10)
    slope = {"rising": 0.4, "declining": -0.15, "flat": 0.0}.get(trend, 0.0)
    values = base + slope * np.arange(n_points) + rng.normal(0, base * 0.05, n_points)
    dates = pd.date_range(end=pd.Timestamp.today(), periods=n_points, freq="90D")
    return pd.DataFrame({"test_date": dates, "value": values})
