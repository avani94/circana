"""Node 2: Intent Classifier — routes to log_request | health_question |
symptom_report | general_chat."""
from anthropic import Anthropic
from app.config import settings
from app.agent.state import AgentState

_client: Anthropic | None = None


def _anthropic() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


VALID_INTENTS = {"log_request", "health_question", "symptom_report", "general_chat"}

PROMPT = """Classify this user message into exactly one intent:
log_request | health_question | symptom_report | general_chat

Message: "{message}"

Respond with just the intent label, nothing else."""


def classify_intent(state: AgentState) -> AgentState:
    message = _anthropic().messages.create(
        model="claude-haiku-4-5",
        max_tokens=20,
        messages=[{"role": "user", "content": PROMPT.format(message=state["message"])}],
    )
    intent = message.content[0].text.strip().lower()
    state["intent"] = intent if intent in VALID_INTENTS else "general_chat"
    return state
