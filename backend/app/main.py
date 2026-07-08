"""Circana FastAPI application entrypoint."""
import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth_router, cycles, logs, chat, labs, menopause, insights

if settings.sentry_dsn:
    sentry_sdk.init(dsn=settings.sentry_dsn, environment=settings.environment, traces_sample_rate=0.2)

app = FastAPI(title="Circana API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(cycles.router)
app.include_router(logs.router)
app.include_router(chat.router)
app.include_router(labs.router)
app.include_router(menopause.router)
app.include_router(insights.router)


@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.environment}
