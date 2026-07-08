"""Text, voice, and photo symptom logging endpoints."""
from datetime import date, datetime
from fastapi import APIRouter, Depends, UploadFile, File
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import TextLogRequest
from app.services.cycle_phase import compute_phase
from app.services import whisper_service, vision_service

router = APIRouter(prefix="/logs", tags=["logs"])


def _current_phase(db, user_id: str) -> tuple[int | None, str | None]:
    cycle = (
        db.table("cycles").select("*").eq("user_id", user_id).order("start_date", desc=True).limit(1).execute()
    )
    if not cycle.data:
        return None, None
    user = db.table("users").select("avg_cycle_length").eq("id", user_id).single().execute()
    start = date.fromisoformat(cycle.data[0]["start_date"])
    avg_len = user.data["avg_cycle_length"] if user.data else 28
    return compute_phase(start, avg_len)


@router.post("/text")
def log_text(body: TextLogRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    cycle_day, phase = _current_phase(db, user_id)
    row = {
        "user_id": user_id,
        "log_type": "text",
        "content": body.content,
        "source": "manual",
        "cycle_day": cycle_day,
        "phase": phase,
    }
    return db.table("logs").insert(row).execute().data[0]


@router.post("/voice")
async def log_voice(audio: UploadFile = File(...), user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    audio_bytes = await audio.read()
    transcript = whisper_service.transcribe(audio_bytes, audio.filename or "audio.m4a")
    structured = whisper_service.extract_symptoms(transcript)
    cycle_day, phase = _current_phase(db, user_id)
    row = {
        "user_id": user_id,
        "log_type": "voice",
        "content": {"transcript": transcript, **structured},
        "source": "whisper",
        "cycle_day": cycle_day,
        "phase": phase,
    }
    return db.table("logs").insert(row).execute().data[0]


@router.post("/photo")
async def log_photo(image: UploadFile = File(...), context: str = "meal", user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    image_bytes = await image.read()
    extracted = vision_service.analyze_photo(image_bytes, context)
    cycle_day, phase = _current_phase(db, user_id)
    row = {
        "user_id": user_id,
        "log_type": "photo",
        "content": extracted,
        "source": "claude_vision",
        "cycle_day": cycle_day,
        "phase": phase,
    }
    return db.table("logs").insert(row).execute().data[0]


@router.get("/today")
def logs_today(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    start_of_day = datetime.combine(date.today(), datetime.min.time()).isoformat()
    result = (
        db.table("logs").select("*").eq("user_id", user_id).gte("logged_at", start_of_day).execute()
    )
    return result.data


@router.get("/range")
def logs_range(start: date, end: date, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("logs")
        .select("*")
        .eq("user_id", user_id)
        .gte("logged_at", start.isoformat())
        .lte("logged_at", end.isoformat())
        .execute()
    )
    return result.data
