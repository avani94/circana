"""Lab results ingestion + biomarker trend endpoints."""
from datetime import date
from fastapi import APIRouter, Depends, UploadFile, File
from app.auth.routes import get_current_user_id
from app.database import get_supabase
from app.models.schemas import LabManualRequest
from app.services import vision_service
from app.services.biomarker_reference import get_flag

router = APIRouter(prefix="/labs", tags=["labs"])


def _store_lab_result(db, user_id: str, test_date: date, source: str, raw_text: str | None, biomarkers: dict):
    lab_row = {
        "user_id": user_id,
        "test_date": test_date.isoformat(),
        "source": source,
        "raw_text": raw_text,
        "biomarkers": biomarkers,
    }
    lab_result = db.table("lab_results").insert(lab_row).execute().data[0]

    history_rows = []
    for name, info in biomarkers.items():
        value = info["value"] if isinstance(info, dict) else info
        unit = info.get("unit") if isinstance(info, dict) else None
        flag = info.get("flag") if isinstance(info, dict) else get_flag(name, value)
        history_rows.append(
            {
                "user_id": user_id,
                "lab_result_id": lab_result["id"],
                "biomarker_name": name,
                "value": value,
                "unit": unit,
                "flag": flag,
            }
        )
    if history_rows:
        db.table("biomarker_history").insert(history_rows).execute()

    return lab_result


@router.post("/upload")
async def upload_lab(file: UploadFile = File(...), user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    file_bytes = await file.read()
    media_type = file.content_type or "image/jpeg"
    extracted = vision_service.extract_lab_biomarkers(file_bytes, media_type=media_type)
    test_date = date.fromisoformat(extracted["test_date"]) if extracted.get("test_date") else date.today()
    return _store_lab_result(db, user_id, test_date, "pdf" if "pdf" in media_type else "photo", None, extracted.get("biomarkers", {}))


@router.post("/manual")
def manual_lab(body: LabManualRequest, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    biomarkers = {name: {"value": value, "unit": None} for name, value in body.biomarkers.items()}
    return _store_lab_result(db, user_id, body.test_date, "manual", None, biomarkers)


@router.get("/history")
def lab_history(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = db.table("lab_results").select("*").eq("user_id", user_id).order("test_date", desc=True).execute()
    return result.data


@router.get("/biomarker/{name}")
def biomarker_trend(name: str, user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    result = (
        db.table("biomarker_history")
        .select("*")
        .eq("user_id", user_id)
        .eq("biomarker_name", name)
        .order("created_at")
        .execute()
    )
    return result.data
