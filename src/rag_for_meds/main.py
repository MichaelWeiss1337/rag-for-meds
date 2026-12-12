from fastapi import FastAPI

from rag_for_meds import __version__


def create_app() -> FastAPI:
    app = FastAPI(
        title = "RAG for medicine",
        version = __version__,
    )

    return app

app = create_app()
