from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import declarative_base, sessionmaker

from config import BACKEND_DIR, Settings, settings


def build_database_url(configured_settings: Settings = settings) -> URL:
    if configured_settings.database_url:
        url = make_url(configured_settings.database_url)
        if url.drivername in {"postgres", "postgresql"}:
            return url.set(drivername="postgresql+psycopg2")
        return url

    if configured_settings.db_backend == "sqlite":
        sqlite_file = Path(configured_settings.sqlite_path)
        if not sqlite_file.is_absolute():
            sqlite_file = (BACKEND_DIR / sqlite_file).resolve()
        sqlite_file.parent.mkdir(parents=True, exist_ok=True)
        return URL.create(
            drivername="sqlite+pysqlite",
            database=str(sqlite_file),
        )

    required_settings = {
        "POSTGRES_HOST": configured_settings.postgres_host,
        "POSTGRES_DB": configured_settings.postgres_db,
        "POSTGRES_USER": configured_settings.postgres_user,
        "POSTGRES_PASSWORD": configured_settings.postgres_password,
    }
    missing = [name for name, value in required_settings.items() if not value]
    if missing:
        raise RuntimeError("Missing PostgreSQL settings: " + ", ".join(missing))

    return URL.create(
        drivername="postgresql+psycopg2",
        username=configured_settings.postgres_user,
        password=configured_settings.postgres_password,
        host=configured_settings.postgres_host,
        port=configured_settings.postgres_port,
        database=configured_settings.postgres_db,
    )


DATABASE_URL = build_database_url()
DATABASE_BACKEND = DATABASE_URL.get_backend_name()
IS_SQLITE = DATABASE_BACKEND == "sqlite"

engine_options = {}
if IS_SQLITE:
    engine_options["connect_args"] = {"check_same_thread": False}
else:
    engine_options["pool_pre_ping"] = True


engine = create_engine(
    DATABASE_URL,
    **engine_options,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def check_database_connection() -> bool:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
