# Register ORM models before creating tables.
import models  # noqa: F401
from database import Base, engine

if __name__ == "__main__":
    Base.metadata.create_all(engine)

    print("Database initialized successfully")
