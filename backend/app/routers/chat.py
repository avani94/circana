"""AI chat endpoint — runs the LangGraph agent and streams the response via SSE."""
import asyncio
import json
from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import ChatRequest
from app.agent.graph import get_agent

router = APIRouter(tags=["chat"])


@router.post("/chat")
async def chat(body: ChatRequest, user_id: str = Depends(get_current_user_id)):
    agent = get_agent()
    result = agent.invoke(
        {"user_id": user_id, "message": body.message, "conversation_id": body.conversation_id}
    )

    async def event_stream():
        response_text = result["response"]
        # Chunk the response to simulate token streaming over SSE.
        for i in range(0, len(response_text), 20):
            chunk = response_text[i : i + 20]
            yield {"event": "token", "data": json.dumps({"text": chunk})}
            await asyncio.sleep(0.02)
        yield {"event": "done", "data": json.dumps({"full_response": response_text})}

    return EventSourceResponse(event_stream())


@router.get("/chat/history")
def chat_history(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("conversations").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
    )
    return result.data
