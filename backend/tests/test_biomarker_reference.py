from app.services.biomarker_reference import get_flag


def test_flags_high_fsh():
    assert get_flag("FSH", 15) == "high"


def test_flags_normal_amh():
    assert get_flag("AMH", 2.0) == "normal"


def test_unknown_biomarker_returns_none():
    assert get_flag("Unobtainium", 5) is None
