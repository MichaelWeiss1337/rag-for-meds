from fastapi import Request

from rag_for_meds.api.dependencies import get_settings
from rag_for_meds.config import Settings
from rag_for_meds.main import create_app


def test_get_settings_returns_app_instance(test_settings: Settings) -> None:
    app = create_app(settings=test_settings)
    request = Request({"type": "http", "app": app})  # minimal ASGI scope

    assert get_settings(request) is test_settings
