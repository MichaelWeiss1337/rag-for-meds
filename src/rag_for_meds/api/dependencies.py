import asyncio
import logging

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from rag_for_meds.api.schemas.health_status import HealthStatus
from rag_for_meds.config import Settings

logger = logging.getLogger(__name__)


def get_settings(request: Request) -> Settings:
    """Get the settings currently used by the application"""

    settings = getattr(request.app.state, "settings", None)

    if not isinstance(settings, Settings):
        raise RuntimeError("app.state.settings is missing or has the wrong type")

    return settings


async def check_database(request: Request) -> HealthStatus:
    """Check if database is accessible.

    Runs a trivial query with a short timeout. Errors are logged, never raised.

    Returns:
        ``HealthStatus.OK`` if the query succeeds, ``HealthStatus.ERROR`` otherwise.
    Returns
    """

    engine = getattr(request.app.state, "engine", None)

    if not isinstance(engine, AsyncEngine):
        raise RuntimeError("app.state.engine is missing or has the wrong type")

    try:
        async with asyncio.timeout(2):
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
        return HealthStatus.OK
    except Exception:
        logger.exception("database health check failed")
        return HealthStatus.ERROR
