import pytest

from sqlalchemy import create_engine, event

from database import Base, enable_foreign_keys

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import app
from database import get_db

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


@pytest.fixture
def api_client(db_engine):

    def override_get_db():

        with Session(db_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db #建立{get_db: overrride_get_db}

    try:
        with TestClient(app) as client:
            yield client

    finally:
            app.dependency_overrides.pop(get_db, None) #刪除 key #字典.pop(key, 找不到key時的回傳值)
