"""Application settings, loaded from environment variables (.env)."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    supabase_url: str = ""
    supabase_service_key: str = ""
    supabase_anon_key: str = ""

    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 10080  # 7 days

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    elevenlabs_api_key: str = ""

    langsmith_api_key: str = ""
    langsmith_project: str = "circana"
    sentry_dsn: str = ""

    environment: str = "development"
    cors_origins: str = "http://localhost:19006"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
