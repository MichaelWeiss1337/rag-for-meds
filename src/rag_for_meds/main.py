import logging

from fastapi import FastAPI

from rag_for_meds import __version__
from rag_for_meds.api import api_router
from rag_for_meds.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:

    settings = get_settings() if settings is None else settings

    app = FastAPI(
        title="RAG for medicine",
        version=__version__,
    )

    setup_logging(settings)

    app.include_router(api_router)

    return app


def setup_logging(settings: Settings) -> None:
    logging.basicConfig(
        level=settings.log_level,
        force=True,
    )
