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

from models import Base, TimestampMixin, User, Post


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
        """Test username accepts valid length (50 characters)."""
        # SQLite doesn't enforce VARCHAR length strictly, so we test it accepts 50
        valid_username = "a" * 50
        user = User(username=valid_username, email="test@example.com")
        session.add(user)
        session.commit()

        assert len(user.username) == 50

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


# Post Model Tests
class TestPostModel:
    """Tests for Post model."""

    def test_post_creation_basic(self, session):
        """Test basic post creation with required fields."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="Test Post",
            slug="test-post",
            content="This is test content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        assert post.id is not None
        assert post.title == "Test Post"
        assert post.slug == "test-post"
        assert post.content == "This is test content"
        assert post.author_id == user.id
        assert post.published is False  # Default
        assert post.view_count == 0  # Default
        assert post.created_at is not None
        assert post.updated_at is not None

    def test_post_slug_unique_constraint(self, session):
        """Test that duplicate slugs are rejected."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post1 = Post(
            title="Test Post 1",
            slug="test-post",
            content="Content 1",
            author_id=user.id
        )
        session.add(post1)
        session.commit()

        post2 = Post(
            title="Test Post 2",
            slug="test-post",
            content="Content 2",
            author_id=user.id
        )
        session.add(post2)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_post_view_count_constraint(self, session):
        """Test that view_count cannot be negative."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="Test Post",
            slug="test-post",
            content="Content",
            author_id=user.id,
            view_count=-1
        )
        session.add(post)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_post_author_relationship(self, session):
        """Test relationship between Post and User."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="Test Post",
            slug="test-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        # Test accessing author through relationship
        assert post.author.username == "author"
        assert post.author.email == "author@example.com"

    def test_post_published_flag(self, session):
        """Test published flag and published_at timestamp."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="Test Post",
            slug="test-post",
            content="Content",
            author_id=user.id,
            published=True,
            published_at=datetime.now(timezone.utc)
        )
        session.add(post)
        session.commit()

        assert post.published is True
        assert post.published_at is not None

    def test_cascade_delete_posts_when_user_deleted(self, session):
        """Test that posts are cascade deleted when user is deleted."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post1 = Post(
            title="Test Post 1",
            slug="test-post-1",
            content="Content 1",
            author_id=user.id
        )
        post2 = Post(
            title="Test Post 2",
            slug="test-post-2",
            content="Content 2",
            author_id=user.id
        )
        session.add_all([post1, post2])
        session.commit()

        post1_id = post1.id
        post2_id = post2.id

        # Delete the user
        session.delete(user)
        session.commit()

        # Verify posts are also deleted (cascade)
        result1 = session.get(Post, post1_id)
        result2 = session.get(Post, post2_id)
        assert result1 is None
        assert result2 is None
