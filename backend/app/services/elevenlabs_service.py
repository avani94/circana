"""ElevenLabs text-to-speech wrapper for hands-free voice responses."""
import httpx
from app.config import settings

TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # ElevenLabs default "Rachel" voice


async def synthesize_speech(text: str, voice_id: str = DEFAULT_VOICE_ID) -> bytes:
    """Returns MP3 audio bytes for the given text."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            TTS_URL.format(voice_id=voice_id),
            headers={"xi-api-key": settings.elevenlabs_api_key, "Content-Type": "application/json"},
            json={"text": text, "model_id": "eleven_monolingual_v1"},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.content
