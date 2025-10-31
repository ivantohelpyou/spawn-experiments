"""
Database configuration and session management.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Database URL (use SQLite for development/testing)
DATABASE_URL = 'sqlite:///blog.db'

# Create engine
engine = create_engine(DATABASE_URL, echo=False)

# Create session factory
SessionLocal = sessionmaker(bind=engine)


def get_db_session() -> Session:
    """
    Get database session.

    Returns:
        SQLAlchemy session
    """
    return SessionLocal()


def init_db():
    """Initialize database tables."""
    from models import Base
    Base.metadata.create_all(engine)


def drop_db():
    """Drop all database tables."""
    from models import Base
    Base.metadata.drop_all(engine)
