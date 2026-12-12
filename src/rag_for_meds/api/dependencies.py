from fastapi import Request

from rag_for_meds.config import Settings


def get_settings(request: Request) -> Settings:
    """Get the settings currently used by the application"""

    settings = getattr(request.app.state, "settings", None)

    if not isinstance(settings, Settings):
        raise RuntimeError("app.state.settings is missing or has the wrong type")

    return settings
