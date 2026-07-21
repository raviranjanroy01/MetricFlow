from database import engine
from models import Base


def migrate() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    migrate()
    print("Google authentication tables are ready.")
