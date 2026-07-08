"""Trains a 12-feature XGBoost classifier for perimenopause stage detection.

Features: FSH level + trend, AMH level + trend, Estradiol level + trend,
cycle length mean + variability, symptom frequency (hot flashes, sleep
disruption, mood swings), age.

Run: python -m app.ml.menopause_model.train_xgboost
"""
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split

STAGES = ["premenopause", "early_peri", "late_peri", "menopause", "postmenopause"]

FEATURE_NAMES = [
    "fsh_level", "fsh_trend", "amh_level", "amh_trend", "estradiol_level", "estradiol_trend",
    "cycle_length_mean", "cycle_length_variability", "hot_flash_freq", "sleep_disruption_freq",
    "mood_swing_freq", "age",
]


def generate_synthetic_training_data(n_samples: int = 2000, seed: int = 11):
    rng = np.random.default_rng(seed)
    stage_idx = rng.integers(0, len(STAGES), n_samples)

    # Feature means shift progressively with stage index to create learnable structure.
    X = np.zeros((n_samples, len(FEATURE_NAMES)))
    for i, s in enumerate(stage_idx):
        X[i, 0] = rng.normal(5 + s * 8, 3)       # fsh_level rises with stage
        X[i, 1] = rng.normal(s * 0.3, 0.5)        # fsh_trend
        X[i, 2] = rng.normal(2.5 - s * 0.5, 0.4)  # amh_level falls with stage
        X[i, 3] = rng.normal(-s * 0.1, 0.2)       # amh_trend
        X[i, 4] = rng.normal(60 - s * 10, 10)     # estradiol_level falls
        X[i, 5] = rng.normal(-s * 2, 3)           # estradiol_trend
        X[i, 6] = rng.normal(28 + s * 2, 3)       # cycle_length_mean rises then irregular
        X[i, 7] = rng.normal(s * 3, 2)            # cycle_length_variability rises
        X[i, 8] = rng.poisson(s * 2)              # hot_flash_freq
        X[i, 9] = rng.poisson(s * 1.5)            # sleep_disruption_freq
        X[i, 10] = rng.poisson(s * 1.2)           # mood_swing_freq
        X[i, 11] = rng.normal(35 + s * 5, 4)      # age

    return X, stage_idx


def train():
    X, y = generate_synthetic_training_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=11)

    model = xgb.XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        objective="multi:softprob", num_class=len(STAGES),
    )
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test)
    print(f"Test accuracy on synthetic data: {accuracy:.3f}")
    return model


if __name__ == "__main__":
    trained = train()
    trained.save_model("menopause_xgb.json")
    print("Saved menopause_xgb.json")
