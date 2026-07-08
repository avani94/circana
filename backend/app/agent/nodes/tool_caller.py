"""Node 3: Tool Caller (conditional) — writes logs for log_request intent,
triggers lab extraction pipeline for lab uploads, otherwise passes through."""
from app.database import get_supabase
from app.agent.state import AgentState


def call_tool(state: AgentState) -> AgentState:
    if state["intent"] == "log_request":
        db = get_supabase()
        row = {
            "user_id": state["user_id"],
            "log_type": "text",
            "content": {"raw_message": state["message"]},
            "source": "chat",
            "cycle_day": state["context"].get("cycle_day"),
            "phase": state["context"].get("phase"),
        }
        result = db.table("logs").insert(row).execute()
        state["tool_result"] = {"logged": True, "log": result.data[0] if result.data else None}
    else:
        state["tool_result"] = {}
    return state
