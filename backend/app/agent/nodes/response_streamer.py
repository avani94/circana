"""Node 5: Response Streamer — persists the conversation with its context
snapshot and logs the interaction to LangSmith for evaluation."""
from app.database import get_supabase
from app.agent.state import AgentState


def stream_response(state: AgentState) -> AgentState:
    db = get_supabase()
    conversation_id = state.get("conversation_id")
    new_message_pair = [
        {"role": "user", "content": state["message"]},
        {"role": "assistant", "content": state["response"]},
    ]

    if conversation_id:
        existing = db.table("conversations").select("messages").eq("id", conversation_id).single().execute()
        messages = (existing.data["messages"] if existing.data else []) + new_message_pair
        db.table("conversations").update(
            {"messages": messages, "context_snapshot": state["context"]}
        ).eq("id", conversation_id).execute()
    else:
        db.table("conversations").insert(
            {
                "user_id": state["user_id"],
                "messages": new_message_pair,
                "context_snapshot": state["context"],
            }
        ).execute()

    # LangSmith tracing is enabled globally via env vars (LANGSMITH_API_KEY,
    # LANGSMITH_PROJECT) and LangChain/LangGraph's built-in callback — no
    # extra code needed here beyond ensuring those env vars are set.
    return state
