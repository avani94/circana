"""Cycle phase detection — given a cycle start date and average cycle length,
compute the current cycle day and phase.

Rough phase boundaries (as a fraction of a 28-day cycle, scaled to avg_cycle_length):
- Menstrual:  day 1 - 5
- Follicular: day 6 - 13
- Ovulation:  day 14 - 16
- Luteal:     day 17 - end
"""
from datetime import date


def compute_phase(start_date: date, avg_cycle_length: int, today: date | None = None) -> tuple[int, str]:
    today = today or date.today()
    cycle_day = (today - start_date).days + 1
    if cycle_day < 1:
        cycle_day = 1

    scale = avg_cycle_length / 28
    menstrual_end = round(5 * scale)
    follicular_end = round(13 * scale)
    ovulation_end = round(16 * scale)

    if cycle_day <= menstrual_end:
        phase = "menstrual"
    elif cycle_day <= follicular_end:
        phase = "follicular"
    elif cycle_day <= ovulation_end:
        phase = "ovulation"
    else:
        phase = "luteal"

    return cycle_day, phase
