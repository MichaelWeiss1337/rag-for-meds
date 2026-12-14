from fastapi.testclient import TestClient

from rag_for_meds import __version__
from rag_for_meds.api.schemas.health_status import HealthStatus


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": HealthStatus.OK,
        "version": __version__,
    }
