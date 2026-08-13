from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from auth_config import DATABASE_URL

# Connecting to the database using SQLAlchemy
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()