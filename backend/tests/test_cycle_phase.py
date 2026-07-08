from datetime import date, timedelta
from app.services.cycle_phase import compute_phase


def test_menstrual_phase_on_day_one():
    start = date.today()
    day, phase = compute_phase(start, 28, today=start)
    assert day == 1
    assert phase == "menstrual"


def test_luteal_phase_late_in_cycle():
    start = date.today() - timedelta(days=25)
    day, phase = compute_phase(start, 28)
    assert day == 26
    assert phase == "luteal"


def test_scales_with_avg_cycle_length():
    start = date.today() - timedelta(days=10)
    day, phase = compute_phase(start, 35)
    assert day == 11
    assert phase in ("follicular", "menstrual")
