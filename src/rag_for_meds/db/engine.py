from sqlalchemy import URL

from rag_for_meds.config import Settings


def build_database_url(settings: Settings) -> URL:
    """Create the database URL with username, passwort, host, etc."""

    return URL.create(
        drivername="postgresql+psycopg",
        username=settings.db_user,
        password=settings.db_password.get_secret_value(),
        host=settings.db_host,
        port=settings.db_port,
        database=settings.db_name,
    )
