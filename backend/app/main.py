import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.core.config import get_settings
from app.core.logging import configure_logging


settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""

    configure_logging()

    logger.info("Starting %s", settings.app_name)
    logger.info("Environment: %s", settings.app_env)
    logger.info("Version: %s", settings.app_version)

    try:
        yield
    finally:
        logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "An end-to-end Retrieval-Augmented Generation "
        "system for technical documentation."
    ),
    debug=settings.app_debug,
    lifespan=lifespan
)


# Allow requests from the configured frontend origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)


app.include_router(health_router)


@app.get("/", tags=["General"])
async def root():

    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version
    }
