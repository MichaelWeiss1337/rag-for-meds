import pytest
from pydantic import SecretStr
from sqlalchemy import make_url

from rag_for_meds.config import Settings
from rag_for_meds.db.engine import build_database_url

TRICKY_PASSWORDS = ["p@ss/w:rd", "a#b?c", "100%save", "contains blank", "äöü€"]


@pytest.mark.parametrize("password", TRICKY_PASSWORDS)
def test_password_with_problematic_characters(test_settings: Settings, password: str) -> None:

    settings = test_settings.model_copy(update={"db_password": SecretStr(password)})
    url = build_database_url(settings)

    # password mustn't show in stringified url
    assert password not in str(url)

    # make sure nothing was escaped twice, for example by user code
    assert url.password == password

    # check if received URL can be split into the original parts, i.e. nothing changed
    rendered = url.render_as_string(hide_password=False)
    assert make_url(rendered) == url


def test_database_url_uses_psycopg_driver(test_settings: Settings) -> None:
    url = build_database_url(test_settings)
    assert url.drivername == "postgresql+psycopg"
