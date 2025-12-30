# database setup with SQLAlchemy and SQLite

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# using sqlite database stored locally
databaseUrl = "sqlite:///./moodtrack.db"

# setup the database engine
engine = create_engine(
    databaseUrl,
    connect_args={"check_same_thread": False}
)

# session factory for database operations
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# base class for database models
Base = declarative_base()


def get_db():
    # gets a database session for each request
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

