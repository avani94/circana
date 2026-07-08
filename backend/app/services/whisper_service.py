"""Voice logging: Whisper transcription + Claude-based structured symptom extraction."""
import json
import io
from openai import OpenAI
from anthropic import Anthropic
from app.config import settings

_openai_client: OpenAI | None = None
_anthropic_client: Anthropic | None = None


def _openai() -> OpenAI:
    global _openai_client
    if _openai_client is None:
        _openai_client = OpenAI(api_key=settings.openai_api_key)
    return _openai_client


def _anthropic() -> Anthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = Anthropic(api_key=settings.anthropic_api_key)
    return _anthropic_client


def transcribe(audio_bytes: bytes, filename: str) -> str:
    """Send audio to OpenAI Whisper and return the transcript."""
    file_tuple = (filename, io.BytesIO(audio_bytes))
    result = _openai().audio.transcriptions.create(model="whisper-1", file=file_tuple)
    return result.text


EXTRACTION_PROMPT = """Extract structured symptom data from this voice log transcript.
Return ONLY valid JSON with keys: symptoms (list of strings), mood (string or null),
energy_level (int 1-10 or null), sleep_hours (float or null), notes (string).

Transcript: {transcript}"""


def extract_symptoms(transcript: str) -> dict:
    """Use Claude to turn a free-text transcript into structured symptom JSON."""
    message = _anthropic().messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        messages=[{"role": "user", "content": EXTRACTION_PROMPT.format(transcript=transcript)}],
    )
    text = message.content[0].text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"symptoms": [], "mood": None, "energy_level": None, "sleep_hours": None, "notes": text}
