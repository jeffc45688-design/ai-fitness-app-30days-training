from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL= "sqlite:///fitness.db"

engine=create_engine(DATABASE_URL)

class Base(DeclarativeBase):
    pass

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor=dbapi_connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.close()
