
"""
SOGR - Database Connection
SQLite database setup using SQLAlchemy.
"""

import logging
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


# --------------------------------------------------
# 1. LOGGING
# --------------------------------------------------

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. DATABASE URL
# --------------------------------------------------

DATABASE_URL = settings.DATABASE_URL


# --------------------------------------------------
# 3. CREATE SQLITE DATABASE DIRECTORY
# --------------------------------------------------

if DATABASE_URL.startswith("sqlite:///"):

    database_path = DATABASE_URL.replace("sqlite:///", "", 1)

    database_file = Path(database_path)

    if not database_file.is_absolute():
        database_file = Path.cwd() / database_file

    database_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )


# --------------------------------------------------
# 4. CREATE DATABASE ENGINE
# --------------------------------------------------

try:

    connect_args = {}

    if DATABASE_URL.startswith("sqlite"):
        connect_args = {"check_same_thread": False}

    engine = create_engine(
        DATABASE_URL,
        connect_args=connect_args,
        echo=settings.DEBUG,
        pool_pre_ping=True
    )

    logger.info("Database engine created successfully.")

except Exception as error:

    logger.exception("Database engine creation failed.")

    raise RuntimeError(
        f"Unable to create database engine: {error}"
    ) from error


# --------------------------------------------------
# 5. CREATE SESSION FACTORY
# --------------------------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# --------------------------------------------------
# 6. DECLARATIVE BASE
# --------------------------------------------------

Base = declarative_base()


# --------------------------------------------------
# 7. DATABASE SESSION DEPENDENCY
# --------------------------------------------------

def get_db():

    db = SessionLocal()

    try:
        yield db

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
