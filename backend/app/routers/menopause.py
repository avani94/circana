"""Menopause stage assessment + symptom logging endpoints."""
from fastapi import APIRouter, Depends
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import MenopauseSymptomRequest
from app.ml.menopause_model.predict import predict_stage

router = APIRouter(prefix="/menopause", tags=["menopause"])


@router.get("/assessment")
def current_assessment(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    biomarkers = db.table("biomarker_history").select("*").eq("user_id", user_id).execute()
    cycles = db.table("cycles").select("*").eq("user_id", user_id).execute()
    logs = db.table("logs").select("*").eq("user_id", user_id).execute()

    assessment = predict_stage(biomarkers.data, cycles.data, logs.data)

    db.table("menopause_assessments").insert(
        {
            "user_id": user_id,
            "stage": assessment["stage"],
            "estimated_year_low": assessment["estimated_year_low"],
            "estimated_year_high": assessment["estimated_year_high"],
            "stage_confidence": assessment["stage_confidence"],
            "key_signals": assessment["key_signals"],
        }
    ).execute()

    return assessment


@router.get("/timeline")
def assessment_timeline(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("menopause_assessments")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at")
        .execute()
    )
    return result.data


@router.post("/symptoms")
def log_symptom(body: MenopauseSymptomRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    row = {
        "user_id": user_id,
        "log_type": "text",
        "content": {"menopause_symptom": body.symptom, "severity": body.severity},
        "source": "menopause_tracker",
    }
    return db.table("logs").insert(row).execute().data[0]


@router.get("/insights")
def menopause_insights(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("insights")
        .select("*")
        .eq("user_id", user_id)
        .eq("insight_type", "menopause")
        .eq("dismissed", False)
        .execute()
    )
    return result.data
