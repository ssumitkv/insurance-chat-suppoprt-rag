import httpx
from fastapi import APIRouter, Response, status
from sqlalchemy import text

from app.api.dependencies import DBSession
from app.core.config import get_settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def live() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready(session: DBSession, response: Response) -> dict[str, object]:
    settings = get_settings()
    checks: dict[str, str] = {"database": "unknown", "llm_provider": "unknown"}

    try:
        await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    if settings.llm_provider == "ollama":
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                r = await client.get(f"{settings.llm_base_url.rstrip('/')}/api/tags")
                checks["llm_provider"] = "ok" if r.status_code == 200 else "degraded"
        except Exception:
            checks["llm_provider"] = "unreachable"
    else:
        checks["llm_provider"] = f"unconfigured:{settings.llm_provider}"

    is_ready = checks["database"] == "ok"
    if not is_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "ready" if is_ready else "not_ready", "checks": checks}
