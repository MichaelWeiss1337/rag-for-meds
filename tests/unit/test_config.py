from collections.abc import Generator

import pytest
from pydantic import ValidationError

from rag_for_meds.config import Settings, get_settings


@pytest.fixture(autouse=True)
def set_valid_env(monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    # database
    monkeypatch.setenv("RAGAPP_DB_HOST", "testhost")
    monkeypatch.setenv("RAGAPP_DB_PORT", "4242")  # note that environment variables are always strings
    monkeypatch.setenv("RAGAPP_DB_USER", "bob")
    monkeypatch.setenv("RAGAPP_DB_NAME", "daDatabase")
    monkeypatch.setenv("RAGAPP_DB_PASSWORD", "uncrackable")
    # logging
    monkeypatch.setenv("RAGAPP_LOG_LEVEL", "WARNING")

    yield
    get_settings.cache_clear()


def test_password_not_in_plaintext(monkeypatch: pytest.MonkeyPatch) -> None:
    # setting password here so testing is more transparent and explicit
    password = "uncrackable"
    monkeypatch.setenv("RAGAPP_DB_PASSWORD", password)

    test_settings: Settings = Settings(_env_file=None)

    # general tests
    assert test_settings.db_host == "testhost"
    assert test_settings.db_port == 4242
    assert test_settings.db_user == "bob"
    assert test_settings.db_name == "daDatabase"
    assert test_settings.log_level == "WARNING"

    # test password stored not in plaintext
    assert password not in str(test_settings.db_password)
    assert password not in repr(test_settings.db_password)
    assert password not in repr(test_settings)


@pytest.mark.parametrize(
    ("missing_environment_variable", "expected_missing_setting"),
    [
        pytest.param("RAGAPP_DB_USER", "db_user", id="db_user"),
        pytest.param("RAGAPP_DB_HOST", "db_host", id="db_host"),
        pytest.param("RAGAPP_DB_PASSWORD", "db_password", id="db_password"),
        pytest.param("RAGAPP_DB_NAME", "db_name", id="db_name"),
    ],
)
def test_missing_mandatory_parameters(
    missing_environment_variable: str,
    expected_missing_setting: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(missing_environment_variable, raising=False)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    errors = {(error["loc"], error["type"]) for error in exc_info.value.errors()}
    expected_errors = {((expected_missing_setting,), "missing")}

    assert expected_errors == errors


def test_missing_database_port_defaults_to_postgres_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAGAPP_DB_PORT", raising=False)
    testSettings = Settings(_env_file=None)

    port_default = 5432
    assert testSettings.db_port == port_default


def test_log_level_info_as_default_if_not_in_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RAGAPP_LOG_LEVEL", raising=False)

    testSettings = Settings(_env_file=None)

    assert testSettings.log_level == "INFO"


def test_settings_singleton() -> None:
    get_settings.cache_clear()

    settings_1 = get_settings()
    settings_2 = get_settings()

    assert settings_1 is settings_2
