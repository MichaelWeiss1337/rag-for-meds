from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from rag_for_meds.config import Settings
from rag_for_meds.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        _env_file=None,
        db_host="testhost",
        db_user="bob",
        db_password=SecretStr("uncrackable"),
        db_name="testdb",
        log_level="WARNING",
    )


@pytest.fixture
def client(test_settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings=test_settings)) as c:
        yield c
