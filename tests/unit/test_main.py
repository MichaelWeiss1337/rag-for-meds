from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncEngine


def test_lifespan_creates_engine(app: FastAPI) -> None:
    with TestClient(app):
        # client fixture ran the lifespan
        assert isinstance(app.state.engine, AsyncEngine)
