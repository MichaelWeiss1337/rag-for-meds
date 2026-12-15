from fastapi import FastAPI
from fastapi.testclient import TestClient

from rag_for_meds import __version__
from rag_for_meds.api.dependencies import check_database
from rag_for_meds.api.schemas.health_status import HealthStatus


def test_health_returns_503_when_database_is_down(app: FastAPI, client: TestClient) -> None:
    app.dependency_overrides[check_database] = lambda: HealthStatus.ERROR

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": HealthStatus.ERROR,
        "version": __version__,
        "checks": {
            "database": HealthStatus.ERROR,
        },
    }


def test_health_returns_ok(app: FastAPI, client: TestClient) -> None:
    app.dependency_overrides[check_database] = lambda: HealthStatus.OK

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": HealthStatus.OK,
        "version": __version__,
        "checks": {
            "database": HealthStatus.OK,
        },
    }
