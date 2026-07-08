"""Node 1: Context Loader — fetches cycle phase/day, last 7 days of logs,
latest lab panel, biomarker trends, current menopause stage, known patterns."""
from datetime import date, timedelta
from app.database import get_supabase
from app.services.cycle_phase import compute_phase
from app.agent.state import AgentState


def load_context(state: AgentState) -> AgentState:
    db = get_supabase()
    user_id = state["user_id"]

    user = db.table("users").select("avg_cycle_length").eq("id", user_id).single().execute()
    avg_len = user.data["avg_cycle_length"] if user.data else 28

    cycle = (
        db.table("cycles").select("*").eq("user_id", user_id).order("start_date", desc=True).limit(1).execute()
    )
    cycle_day, phase = (None, None)
    if cycle.data:
        start = date.fromisoformat(cycle.data[0]["start_date"])
        cycle_day, phase = compute_phase(start, avg_len)

    week_ago = (date.today() - timedelta(days=7)).isoformat()
    recent_logs = db.table("logs").select("*").eq("user_id", user_id).gte("logged_at", week_ago).execute()

    latest_lab = (
        db.table("lab_results").select("*").eq("user_id", user_id).order("test_date", desc=True).limit(1).execute()
    )

    menopause = (
        db.table("menopause_assessments").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(1).execute()
    )

    insights = db.table("insights").select("*").eq("user_id", user_id).eq("dismissed", False).limit(5).execute()

    state["context"] = {
        "cycle_day": cycle_day,
        "phase": phase,
        "recent_logs": recent_logs.data,
        "latest_lab": latest_lab.data[0] if latest_lab.data else None,
        "menopause": menopause.data[0] if menopause.data else None,
        "known_patterns": insights.data,
    }
    return state
