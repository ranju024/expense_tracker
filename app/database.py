'''
DATABASE_URL   →  connection string built from your .env values
engine         →  the actual connection to PostgreSQL
SessionLocal   →  factory that creates database sessions
Base           →  parent class for all your models
get_dbsession  →  dependency that opens and closes db session per request
'''

from .config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DATABASE_URL = f"postgresql+psycopg://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db  # gives db to the route function
        # yield ensures the database session is always closed after the request finishes ,
        # so we use yield instead of return..
    finally:
        db.close()  # runs after route function finishes