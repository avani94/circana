"""Cycle logging + phase lookup endpoints."""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import CycleStartRequest, CycleEndRequest, CycleOut
from app.services.cycle_phase import compute_phase

router = APIRouter(prefix="/cycles", tags=["cycles"])


@router.post("/start", response_model=CycleOut)
def start_cycle(body: CycleStartRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    row = {"user_id": user_id, "start_date": body.start_date.isoformat()}
    result = db.table("cycles").insert(row).execute()
    return result.data[0]


@router.post("/end", response_model=CycleOut)
def end_cycle(body: CycleEndRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    current = (
        db.table("cycles")
        .select("*")
        .eq("user_id", user_id)
        .is_("end_date", "null")
        .order("start_date", desc=True)
        .limit(1)
        .execute()
    )
    if not current.data:
        raise HTTPException(404, "No active cycle to end")
    cycle = current.data[0]
    start = date.fromisoformat(cycle["start_date"])
    cycle_length = (body.end_date - start).days
    updated = (
        db.table("cycles")
        .update({"end_date": body.end_date.isoformat(), "cycle_length": cycle_length})
        .eq("id", cycle["id"])
        .execute()
    )
    return updated.data[0]


@router.get("/current", response_model=CycleOut)
def current_cycle(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    user = db.table("users").select("avg_cycle_length").eq("id", user_id).single().execute()
    current = (
        db.table("cycles")
        .select("*")
        .eq("user_id", user_id)
        .order("start_date", desc=True)
        .limit(1)
        .execute()
    )
    if not current.data:
        raise HTTPException(404, "No cycle logged yet")
    cycle = current.data[0]
    start = date.fromisoformat(cycle["start_date"])
    avg_len = user.data["avg_cycle_length"] if user.data else 28
    cycle_day, phase = compute_phase(start, avg_len)
    cycle["phase"] = phase
    return cycle


@router.get("/history")
def cycle_history(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = db.table("cycles").select("*").eq("user_id", user_id).order("start_date", desc=True).execute()
    return result.data
