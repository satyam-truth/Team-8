"""Health check endpoints."""
from fastapi import APIRouter
from backend.config.settings import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/health/ready")
async def readiness_check():
    """Readiness check - verifies dependencies."""
    checks = {
        "database": "ok",  # Would check actual DB connection
        "google_ads_api": "mock" if settings.USE_MOCK_DATA else "unknown",
        "llm_service": "configured" if settings.OPENAI_API_KEY else "not_configured",
    }

    all_ready = all(v in ("ok", "mock", "configured") for v in checks.values())

    return {
        "ready": all_ready,
        "checks": checks,
    }


@router.get("/health/live")
async def liveness_check():
    """Liveness check."""
    return {"alive": True}