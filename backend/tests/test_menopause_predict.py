from app.ml.menopause_model.predict import predict_stage


def test_no_data_defaults_to_premenopause():
    result = predict_stage([], [], [])
    assert result["stage"] == "premenopause"
    assert result["stage_confidence"] < 0.5


def test_high_fsh_low_amh_signals_later_stage():
    biomarkers = [
        {"biomarker_name": "FSH", "value": 30, "created_at": "2026-01-01"},
        {"biomarker_name": "AMH", "value": 0.3, "created_at": "2026-01-01"},
    ]
    result = predict_stage(biomarkers, [], [])
    assert result["stage"] in ("late_peri", "menopause")
