import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine

from rag_for_meds import __version__
from rag_for_meds.api import api_router
from rag_for_meds.config import Settings, load_settings
from rag_for_meds.db.engine import build_database_url


def create_app(settings: Settings | None = None) -> FastAPI:

    if settings is None:
        settings = load_settings()

    # create database engine
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        engine = create_async_engine(build_database_url(settings))
        app.state.engine = engine
        yield
        await engine.dispose()

    app = FastAPI(
        title="RAG for medicine",
        version=__version__,
        lifespan=lifespan,
    )

    app.state.settings = settings

    setup_logging(settings)

    app.include_router(api_router)

    return app


def setup_logging(settings: Settings) -> None:
    logging.basicConfig(
        level=settings.log_level,
        force=True,
    )
