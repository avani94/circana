"""Node 4: Reasoning Engine — Claude call with full user context.
Prompt enforces: cite cycle phase, reference lab values, name the pattern,
avoid generic advice, stay under 150 words."""
from anthropic import Anthropic
from app.config import settings
from app.agent.state import AgentState

_client: Anthropic | None = None


def _anthropic() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


SYSTEM_PROMPT = """You are Circana, an AI women's health companion. You reason across the
user's cycle phase, recent logs, lab biomarkers, and known personal patterns to give
specific, grounded answers — never generic advice.

Rules:
- Always cite the current cycle phase/day if relevant.
- Reference specific lab biomarker values and trends if relevant.
- Name any known pattern that applies (e.g. "your migraines occur 87% of the time on day 19-21...").
- Stay under 150 words.
- You are not a medical device. For anything concerning, suggest discussing with a healthcare provider.
"""


def reason(state: AgentState) -> AgentState:
    context = state["context"]
    context_summary = (
        f"Cycle day {context.get('cycle_day')}, phase: {context.get('phase')}. "
        f"Recent logs: {len(context.get('recent_logs') or [])} in last 7 days. "
        f"Latest lab: {context.get('latest_lab')}. "
        f"Menopause status: {context.get('menopause')}. "
        f"Known patterns: {context.get('known_patterns')}."
    )

    message = _anthropic().messages.create(
        model="claude-sonnet-4-5",
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"User context: {context_summary}\n\nUser message: {state['message']}"}
        ],
    )
    state["response"] = message.content[0].text
    return state
