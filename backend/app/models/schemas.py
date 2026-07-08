"""Pydantic request/response models."""
from datetime import date, datetime
from typing import Any, Literal
from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    avg_cycle_length: int = 28
    timezone: str = "UTC"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserProfile(BaseModel):
    id: str
    email: EmailStr
    avg_cycle_length: int
    timezone: str


class CycleStartRequest(BaseModel):
    start_date: date


class CycleEndRequest(BaseModel):
    end_date: date


class CycleOut(BaseModel):
    id: str
    start_date: date
    end_date: date | None
    phase: str | None
    cycle_length: int | None


class TextLogRequest(BaseModel):
    content: dict[str, Any]


class LogOut(BaseModel):
    id: str
    logged_at: datetime
    log_type: Literal["text", "voice", "photo"]
    content: dict[str, Any]
    cycle_day: int | None
    phase: str | None


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class LabManualRequest(BaseModel):
    test_date: date
    biomarkers: dict[str, float]


class BiomarkerTrendPoint(BaseModel):
    test_date: date
    value: float
    flag: str | None


class MenopauseAssessmentOut(BaseModel):
    stage: str
    estimated_year_low: int | None
    estimated_year_high: int | None
    stage_confidence: float
    key_signals: dict[str, Any]


class MenopauseSymptomRequest(BaseModel):
    symptom: str
    severity: int


class InsightOut(BaseModel):
    id: str
    insight_type: str
    title: str
    body: str
    data_points: dict[str, Any]
    dismissed: bool


class PredictionFeedbackRequest(BaseModel):
    prediction_id: str
    was_accurate: bool
