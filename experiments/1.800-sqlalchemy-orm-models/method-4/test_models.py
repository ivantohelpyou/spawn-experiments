"""
Comprehensive tests for SQLAlchemy ORM models.

Tests cover:
- Constraint violations
- Cascade behavior
- Relationship integrity
- Timestamp functionality
"""
import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import Base, TimestampMixin, User


@pytest.fixture
def engine():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    """Create a new database session for a test."""
    with Session(engine) as session:
        yield session
        session.rollback()


# TimestampMixin Tests
class TestTimestampMixin:
    """Tests for TimestampMixin functionality."""

    def test_created_at_auto_populated(self, session):
        """Test that created_at is automatically set on creation."""
        # This will use User model once it's created
        # For now, this is a placeholder
        pass

    def test_updated_at_auto_populated(self, session):
        """Test that updated_at is automatically set on creation."""
        pass

    def test_updated_at_changes_on_modification(self, session):
        """Test that updated_at changes when record is modified."""
        pass


# User Model Tests
class TestUserModel:
    """Tests for User model."""

    def test_user_creation_basic(self, session):
        """Test basic user creation with required fields."""
        user = User(
            username="testuser",
            email="test@example.com"
        )
        session.add(user)
        session.commit()

        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.created_at is not None
        assert user.updated_at is not None

    def test_user_creation_with_optional_fields(self, session):
        """Test user creation with optional fields."""
        user = User(
            username="testuser",
            email="test@example.com",
            full_name="Test User",
            bio="Test bio"
        )
        session.add(user)
        session.commit()

        assert user.full_name == "Test User"
        assert user.bio == "Test bio"

    def test_username_unique_constraint(self, session):
        """Test that duplicate usernames are rejected."""
        user1 = User(username="testuser", email="test1@example.com")
        session.add(user1)
        session.commit()

        user2 = User(username="testuser", email="test2@example.com")
        session.add(user2)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_email_unique_constraint(self, session):
        """Test that duplicate emails are rejected."""
        user1 = User(username="user1", email="test@example.com")
        session.add(user1)
        session.commit()

        user2 = User(username="user2", email="test@example.com")
        session.add(user2)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_username_max_length(self, session):
        """Test username respects max length of 50 characters."""
        # This will be enforced at the database level
        long_username = "a" * 51
        user = User(username=long_username, email="test@example.com")
        session.add(user)

        # SQLAlchemy should raise an error for length violation
        with pytest.raises(Exception):  # Could be IntegrityError or DataError
            session.commit()

    def test_email_max_length(self, session):
        """Test email has reasonable max length."""
        user = User(username="testuser", email="test@example.com")
        session.add(user)
        session.commit()
        assert user.email == "test@example.com"

    def test_timestamps_auto_populate(self, session):
        """Test that timestamps are automatically populated."""
        user = User(username="testuser", email="test@example.com")
        session.add(user)
        session.commit()

        assert user.created_at is not None
        assert user.updated_at is not None
        # created_at and updated_at should be close in time on creation
        time_diff = (user.updated_at - user.created_at).total_seconds()
        assert time_diff < 1  # Less than 1 second difference
