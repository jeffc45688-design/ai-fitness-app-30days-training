from database import Base, engine
import models

if __name__ == "__main__":
    Base.metadata.create_all(engine)

    print("Database initialized successfully")
