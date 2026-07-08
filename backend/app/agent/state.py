"""Shared state object threaded through the LangGraph agent."""
from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    user_id: str
    message: str
    conversation_id: str | None
    context: dict[str, Any]
    intent: str
    tool_result: dict[str, Any]
    response: str
