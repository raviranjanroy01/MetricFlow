from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from config import settings

engine_options = {"connect_args": {"check_same_thread": False}} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, **engine_options)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def ensure_report_details_column():
    """Add report columns required by newer local versions of MetricFlow."""
    inspector = inspect(engine)
    if "reports" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("reports")}
    required_columns = {
        "details": "JSON",
        "original_path": "VARCHAR",
        "processed_path": "VARCHAR",
        "preprocessing_config": "JSON",
        "preprocessing_audit_log": "JSON",
    }
    with engine.begin() as connection:
        for column_name, column_type in required_columns.items():
            if column_name not in column_names:
                connection.execute(text(
                    f"ALTER TABLE reports ADD COLUMN {column_name} {column_type}"
                ))

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()    
