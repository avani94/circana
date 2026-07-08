"""Signup / login / current-profile endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from app.auth.routes import get_current_user_id
from app.auth.utils import hash_password, verify_password, create_access_token
from app.database import get_supabase
from app.models.schemas import SignupRequest, LoginRequest, TokenResponse, UserProfile

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse)
def signup(body: SignupRequest):
    db = get_supabase()
    existing = db.table("users").select("id").eq("email", body.email).execute()
    if existing.data:
        raise HTTPException(400, "Email already registered")

    row = {
        "email": body.email,
        "password_hash": hash_password(body.password),
        "avg_cycle_length": body.avg_cycle_length,
        "timezone": body.timezone,
    }
    user = db.table("users").insert(row).execute().data[0]
    return TokenResponse(access_token=create_access_token(user["id"]))


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest):
    db = get_supabase()
    user = db.table("users").select("*").eq("email", body.email).execute()
    if not user.data or not verify_password(body.password, user.data[0]["password_hash"]):
        raise HTTPException(401, "Invalid email or password")
    return TokenResponse(access_token=create_access_token(user.data[0]["id"]))


@router.get("/me", response_model=UserProfile)
def me(user_id: str = Depends(get_current_user_id)):
    db = get_supabase()
    user = db.table("users").select("id, email, avg_cycle_length, timezone").eq("id", user_id).single().execute()
    if not user.data:
        raise HTTPException(404, "User not found")
    return user.data
