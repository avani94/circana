"""Pattern intelligence + predictions endpoints."""
from fastapi import APIRouter, Depends
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import PredictionFeedbackRequest

router = APIRouter(tags=["insights"])


@router.get("/insights")
def list_insights(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = db.table("insights").select("*").eq("user_id", user_id).eq("dismissed", False).execute()
    return result.data


@router.get("/predictions/upcoming")
def upcoming_predictions(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("predictions")
        .select("*")
        .eq("user_id", user_id)
        .order("predicted_date")
        .execute()
    )
    return result.data


@router.post("/predictions/feedback")
def prediction_feedback(body: PredictionFeedbackRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("predictions")
        .update({"was_accurate": body.was_accurate})
        .eq("id", body.prediction_id)
        .eq("user_id", user_id)
        .execute()
    )
    return result.data[0] if result.data else {}
