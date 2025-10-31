"""
Database connection and session management.

Provides centralized database session handling for the API.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Database URL - in production, use environment variable
DATABASE_URL = "sqlite:///blog.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False}  # SQLite specific
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_session() -> Session:
    """Get a new database session."""
    return SessionLocal()


def init_db():
    """Initialize database (create all tables)."""
    from models import Base
    Base.metadata.create_all(bind=engine)
