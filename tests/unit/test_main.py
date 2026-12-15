from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncEngine


def test_lifespan_creates_engine(app: FastAPI, client: TestClient) -> None:
    assert isinstance(app.state.engine, AsyncEngine)  # client fixture ran the lifespan
