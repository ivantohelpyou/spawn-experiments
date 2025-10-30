"""
Test suite for SQLAlchemy ORM blog models.
Following TDD approach with Red-Green-Refactor cycles.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError


# Test database setup
@pytest.fixture(scope='function')
def engine():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine('sqlite:///:memory:', echo=False)
    return engine


@pytest.fixture(scope='function')
def session(engine):
    """Create a new database session for each test."""
    from models import Base
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# RED PHASE: Test User unique constraints
def test_user_unique_username(session):
    """Test that duplicate usernames are rejected."""
    from models import User

    user1 = User(username='johndoe', email='john@example.com')
    session.add(user1)
    session.commit()

    # Try to create another user with the same username
    user2 = User(username='johndoe', email='different@example.com')
    session.add(user2)

    with pytest.raises(IntegrityError):
        session.commit()


def test_user_unique_email(session):
    """Test that duplicate emails are rejected."""
    from models import User

    user1 = User(username='johndoe', email='john@example.com')
    session.add(user1)
    session.commit()

    # Try to create another user with the same email
    user2 = User(username='janedoe', email='john@example.com')
    session.add(user2)

    with pytest.raises(IntegrityError):
        session.commit()
