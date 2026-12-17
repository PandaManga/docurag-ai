from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import get_settings


router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Response returned by the liveness endpoint."""
    status: str
    service: str
    version: str


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Application health check"
)
async def health_check() -> HealthResponse:

    settings = get_settings()

    # This endpoint only checks application liveness.
    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version
    )
