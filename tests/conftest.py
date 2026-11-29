import pytest

from sqlalchemy import create_engine, event

from database import Base, enable_foreign_keys

@pytest.fixture
def db_engine(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path / 'text.db'}")

    event.listen(
        engine,
        "connect",
        enable_foreign_keys
    )

    Base.metadata.create_all(engine)

    try:
        yield engine

    finally:
        engine.dispose()
