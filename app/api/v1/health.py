from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.config import get_settings

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str = Field(examples=["ok"])
    service: str = Field(examples=["CV RAG Backend"])
    version: str = Field(examples=["0.1.0"])
    environment: str = Field(examples=["development"])


@router.get("/health", response_model=HealthResponse)
def read_health() -> HealthResponse:
    """Report whether the API process is running and which build is serving it."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
    )
