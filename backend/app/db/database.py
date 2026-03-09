"""Database configuration and session management (Synchronous)."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from backend.app.core.config import settings

# === Base class for SQLAlchemy models ===
Base = declarative_base()

# === Synchronous engine for SQLite ===
# check_same_thread=False потрібен саме для SQLite при роботі з FastAPI
engine = create_engine(
    settings['DATABASE_URL'],
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db_session():
    """Dependency for FastAPI database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()