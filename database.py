from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy.orm import DeclarativeBase, Session
from collections.abc import Iterator

class Base(DeclarativeBase):
        pass

DATABASE_URL= "sqlite:///fitness.db"

engine=create_engine(DATABASE_URL)

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor=dbapi_connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.close()

def get_db() -> Iterator[Session]:

    with Session(engine) as session:

        yield session
