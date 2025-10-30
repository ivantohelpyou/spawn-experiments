"""
Comprehensive test suite for SQLAlchemy Blog ORM models.

Test Categories:
1. Constraint Violation Tests - Verify database-level constraints
2. Relationship Integrity Tests - Verify foreign key relationships
3. Cascade Behavior Tests - Verify cascade delete operations
4. Data Integrity Tests - Verify timestamps and auto-population
5. Edge Case Tests - Verify boundary conditions

Coverage Goal: >90% of model code
"""

import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import (
    Base,
    User,
    Post,
    Comment,
    Tag,
    PostTag,
    generate_slug,
    validate_username,
    validate_email,
    create_tables,
    drop_tables,
)


# ============================================================================
# Test Fixtures
# ============================================================================


@pytest.fixture
def test_engine():
    """Create in-memory SQLite database engine for tests."""
    from sqlalchemy import event

    engine = create_engine("sqlite:///:memory:", echo=False)

    # Enable foreign key constraints for SQLite
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    create_tables(engine)
    yield engine
    drop_tables(engine)


@pytest.fixture
def session(test_engine):
    """Create a new database session for each test."""
    with Session(test_engine) as session:
        yield session
        session.rollback()


@pytest.fixture
def sample_user(session):
    """Create a sample user for tests."""
    user = User(
        username="john_doe",
        email="john@example.com",
        full_name="John Doe",
        bio="Software developer",
    )
    session.add(user)
    session.commit()
    return user


@pytest.fixture
def sample_post(session, sample_user):
    """Create a sample post for tests."""
    post = Post(
        title="My First Post",
        slug="my-first-post",
        content="This is my first blog post.",
        author_id=sample_user.id,
        published=True,
        published_at=datetime.utcnow(),
    )
    session.add(post)
    session.commit()
    return post


@pytest.fixture
def sample_tag(session):
    """Create a sample tag for tests."""
    tag = Tag(name="Python", slug="python")
    session.add(tag)
    session.commit()
    return tag


# ============================================================================
# Constraint Violation Tests
# ============================================================================


class TestUserConstraints:
    """Test User model constraint enforcement."""

    def test_duplicate_username_fails(self, session, sample_user):
        """Verify that duplicate usernames are rejected."""
        duplicate_user = User(
            username="john_doe",
            email="different@example.com",
        )
        session.add(duplicate_user)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_duplicate_email_fails(self, session, sample_user):
        """Verify that duplicate emails are rejected."""
        duplicate_user = User(
            username="jane_doe",
            email="john@example.com",
        )
        session.add(duplicate_user)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_valid_username_succeeds(self, session):
        """Verify that valid usernames are accepted."""
        valid_user = User(
            username="valid_user_123",
            email="valid@example.com",
        )
        session.add(valid_user)
        session.commit()
        assert valid_user.id is not None


class TestPostConstraints:
    """Test Post model constraint enforcement."""

    def test_duplicate_slug_fails(self, session, sample_user, sample_post):
        """Verify that duplicate slugs are rejected."""
        duplicate_post = Post(
            title="Another Post",
            slug="my-first-post",
            content="Different content",
            author_id=sample_user.id,
        )
        session.add(duplicate_post)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_zero_view_count_succeeds(self, session, sample_user):
        """Verify that zero view count is accepted."""
        post = Post(
            title="Test Post",
            slug="test-post",
            content="Test content",
            author_id=sample_user.id,
            view_count=0,
        )
        session.add(post)
        session.commit()
        assert post.view_count == 0


class TestTagConstraints:
    """Test Tag model constraint enforcement."""

    def test_duplicate_tag_name_fails(self, session, sample_tag):
        """Verify that duplicate tag names are rejected."""
        duplicate_tag = Tag(
            name="Python",
            slug="python-2",
        )
        session.add(duplicate_tag)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_duplicate_tag_slug_fails(self, session, sample_tag):
        """Verify that duplicate tag slugs are rejected."""
        duplicate_tag = Tag(
            name="Python 3",
            slug="python",
        )
        session.add(duplicate_tag)
        with pytest.raises(IntegrityError):
            session.commit()


# ============================================================================
# Relationship Integrity Tests
# ============================================================================


class TestRelationships:
    """Test foreign key relationships and referential integrity."""

    def test_post_author_relationship(self, session, sample_user):
        """Verify that posts are correctly linked to their authors."""
        post = Post(
            title="Test Post",
            slug="test-post",
            content="Test content",
            author_id=sample_user.id,
        )
        session.add(post)
        session.commit()

        assert post.author.id == sample_user.id
        assert post in sample_user.posts

    def test_comment_post_relationship(self, session, sample_post, sample_user):
        """Verify that comments are correctly linked to posts."""
        comment = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Great post!",
        )
        session.add(comment)
        session.commit()

        assert comment.post.id == sample_post.id
        assert comment in sample_post.comments

    def test_comment_author_relationship(self, session, sample_post, sample_user):
        """Verify that comments are correctly linked to their authors."""
        comment = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Great post!",
        )
        session.add(comment)
        session.commit()

        assert comment.author.id == sample_user.id
        assert comment in sample_user.comments

    def test_post_tag_many_to_many(self, session, sample_post, sample_tag):
        """Verify many-to-many relationship between posts and tags."""
        sample_post.tags.append(sample_tag)
        session.commit()

        assert sample_tag in sample_post.tags
        assert sample_post in sample_tag.posts

    def test_invalid_foreign_key_fails(self, session):
        """Verify that invalid foreign keys are rejected."""
        post = Post(
            title="Test Post",
            slug="test-post",
            content="Test content",
            author_id=99999,
        )
        session.add(post)
        with pytest.raises(IntegrityError):
            session.commit()


# ============================================================================
# Cascade Behavior Tests
# ============================================================================


class TestCascadeBehavior:
    """Test cascade delete operations."""

    def test_delete_post_cascades_to_comments(self, session, sample_post, sample_user):
        """Verify that deleting a post cascades to its comments."""
        comment1 = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Comment 1",
        )
        comment2 = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Comment 2",
        )
        session.add_all([comment1, comment2])
        session.commit()

        comment_ids = [comment1.id, comment2.id]

        session.delete(sample_post)
        session.commit()

        for comment_id in comment_ids:
            assert session.get(Comment, comment_id) is None

    def test_delete_user_cascades_to_posts(self, session, sample_user):
        """Verify that deleting a user cascades to their posts."""
        post1 = Post(
            title="Post 1",
            slug="post-1",
            content="Content 1",
            author_id=sample_user.id,
        )
        post2 = Post(
            title="Post 2",
            slug="post-2",
            content="Content 2",
            author_id=sample_user.id,
        )
        session.add_all([post1, post2])
        session.commit()

        post_ids = [post1.id, post2.id]

        session.delete(sample_user)
        session.commit()

        for post_id in post_ids:
            assert session.get(Post, post_id) is None

    def test_delete_tag_removes_associations(self, session, sample_post, sample_tag):
        """Verify that deleting a tag removes post-tag associations."""
        sample_post.tags.append(sample_tag)
        session.commit()

        tag_id = sample_tag.id

        association = session.query(PostTag).filter_by(
            post_id=sample_post.id,
            tag_id=tag_id,
        ).first()
        assert association is not None

        session.delete(sample_tag)
        session.commit()

        association = session.query(PostTag).filter_by(
            post_id=sample_post.id,
            tag_id=tag_id,
        ).first()
        assert association is None


# ============================================================================
# Data Integrity Tests
# ============================================================================


class TestTimestamps:
    """Test timestamp auto-population and updates."""

    def test_user_timestamps_auto_populate(self, session):
        """Verify that user timestamps are automatically set on creation."""
        user = User(username="testuser", email="test@example.com")
        session.add(user)
        session.commit()

        assert user.created_at is not None
        assert user.updated_at is not None
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_post_timestamps_auto_populate(self, session, sample_user):
        """Verify that post timestamps are automatically set on creation."""
        post = Post(
            title="Test Post",
            slug="test-post",
            content="Test content",
            author_id=sample_user.id,
        )
        session.add(post)
        session.commit()

        assert post.created_at is not None
        assert post.updated_at is not None

    def test_comment_timestamps_auto_populate(self, session, sample_post, sample_user):
        """Verify that comment timestamps are automatically set on creation."""
        comment = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Test comment",
        )
        session.add(comment)
        session.commit()

        assert comment.created_at is not None
        assert comment.updated_at is not None


class TestDefaults:
    """Test default values for model fields."""

    def test_post_default_values(self, session, sample_user):
        """Verify that post fields have correct default values."""
        post = Post(
            title="Test Post",
            slug="test-post",
            content="Test content",
            author_id=sample_user.id,
        )
        session.add(post)
        session.commit()

        assert post.published is False
        assert post.published_at is None
        assert post.view_count == 0

    def test_comment_default_values(self, session, sample_post, sample_user):
        """Verify that comment fields have correct default values."""
        comment = Comment(
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Test comment",
        )
        session.add(comment)
        session.commit()

        assert comment.is_approved is False


# ============================================================================
# Utility Function Tests
# ============================================================================


class TestUtilityFunctions:
    """Test utility functions for slug generation and validation."""

    def test_generate_slug_basic(self):
        """Test basic slug generation."""
        assert generate_slug("Hello World") == "hello-world"
        assert generate_slug("Python 3.9") == "python-39"

    def test_generate_slug_special_characters(self):
        """Test slug generation with special characters."""
        assert generate_slug("Hello, World!") == "hello-world"

    def test_validate_username_valid(self):
        """Test username validation with valid usernames."""
        assert validate_username("john_doe") is True
        assert validate_username("user123") is True
        assert validate_username("test_user_1") is True

    def test_validate_username_invalid(self):
        """Test username validation with invalid usernames."""
        assert validate_username("John-Doe") is False
        assert validate_username("user@example") is False

    def test_validate_email_valid(self):
        """Test email validation with valid emails."""
        assert validate_email("user@example.com") is True
        assert validate_email("test.user@domain.co.uk") is True

    def test_validate_email_invalid(self):
        """Test email validation with invalid emails."""
        assert validate_email("invalid.email") is False
        assert validate_email("@example.com") is False


# ============================================================================
# Integration Tests
# ============================================================================


class TestIntegration:
    """Test complex multi-model interactions."""

    def test_complete_blog_workflow(self, session):
        """Test a complete blog workflow: create user, post, comment, tag."""
        user = User(
            username="blogger",
            email="blogger@example.com",
            full_name="Blog Writer",
        )
        session.add(user)
        session.commit()

        post = Post(
            title="Getting Started with SQLAlchemy",
            slug="getting-started-sqlalchemy",
            content="SQLAlchemy is a powerful ORM...",
            author_id=user.id,
            published=True,
            published_at=datetime.utcnow(),
        )
        session.add(post)
        session.commit()

        tag1 = Tag(name="Python", slug="python")
        tag2 = Tag(name="SQLAlchemy", slug="sqlalchemy")
        session.add_all([tag1, tag2])
        session.commit()

        post.tags.extend([tag1, tag2])
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=user.id,
            content="Great tutorial!",
            is_approved=True,
        )
        session.add(comment)
        session.commit()

        assert len(user.posts) == 1
        assert len(user.comments) == 1
        assert len(post.comments) == 1
        assert len(post.tags) == 2
        assert post in tag1.posts
        assert post in tag2.posts
