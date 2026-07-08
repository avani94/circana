"""Claude Vision wrapper for photo logging (meals, skin, supplements) and lab
PDF/photo biomarker extraction."""
import base64
import json
from anthropic import Anthropic
from app.config import settings

_client: Anthropic | None = None


def _anthropic() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


PHOTO_PROMPT = """This is a photo logged in a women's health app, context: "{context}".
Analyse it and return ONLY valid JSON with keys: category (meal|skin|supplement|other),
description (string), relevant_tags (list of strings)."""

LAB_PROMPT = """This image or document is a lab test report. Extract every biomarker you can
find. Return ONLY valid JSON: {{"test_date": "YYYY-MM-DD or null",
"biomarkers": {{"<name>": {{"value": number, "unit": "string", "flag": "high|low|normal|null"}}}}}}"""


def _encode(image_bytes: bytes) -> str:
    return base64.standard_b64encode(image_bytes).decode("utf-8")


def _vision_call(image_bytes: bytes, prompt: str, media_type: str = "image/jpeg") -> dict:
    message = _anthropic().messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": _encode(image_bytes)}},
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )
    text = message.content[0].text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_response": text}


def analyze_photo(image_bytes: bytes, context: str) -> dict:
    return _vision_call(image_bytes, PHOTO_PROMPT.format(context=context))


def extract_lab_biomarkers(image_bytes: bytes, media_type: str = "image/jpeg") -> dict:
    return _vision_call(image_bytes, LAB_PROMPT, media_type=media_type)
