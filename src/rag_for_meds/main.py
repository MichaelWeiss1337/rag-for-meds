import logging

from fastapi import FastAPI

from rag_for_meds import __version__
from rag_for_meds.api import api_router
from rag_for_meds.config import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:

    if settings is None:
        settings = load_settings()

    app = FastAPI(
        title="RAG for medicine",
        version=__version__,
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
