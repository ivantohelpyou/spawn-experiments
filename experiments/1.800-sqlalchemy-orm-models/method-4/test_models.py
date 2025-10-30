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

from models import Base, TimestampMixin, User, Post, Comment, Tag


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
        assert post.view_count == 0
        assert post.published is False

    def test_post_slug_unique_constraint(self, session):
        """Test that duplicate slugs are rejected."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post1 = Post(title="Test Post 1", slug="test-post", content="Content 1", author_id=user.id)
        session.add(post1)
        session.commit()

        post2 = Post(title="Test Post 2", slug="test-post", content="Content 2", author_id=user.id)
        session.add(post2)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_post_view_count_constraint(self, session):
        """Test that view_count cannot be negative."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=user.id, view_count=-1)
        session.add(post)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_cascade_delete_posts_when_user_deleted(self, session):
        """Test that posts are cascade deleted when user is deleted."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post1 = Post(title="Test Post 1", slug="test-post-1", content="Content 1", author_id=user.id)
        post2 = Post(title="Test Post 2", slug="test-post-2", content="Content 2", author_id=user.id)
        session.add_all([post1, post2])
        session.commit()

        post1_id = post1.id
        post2_id = post2.id

        session.delete(user)
        session.commit()

        result1 = session.get(Post, post1_id)
        result2 = session.get(Post, post2_id)
        assert result1 is None
        assert result2 is None


# Comment Model Tests
class TestCommentModel:
    """Tests for Comment model."""

    def test_comment_creation_basic(self, session):
        """Test basic comment creation."""
        user = User(username="commenter", email="commenter@example.com")
        author = User(username="author", email="author@example.com")
        session.add_all([user, author])
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=author.id, published=True)
        session.add(post)
        session.commit()

        comment = Comment(post_id=post.id, author_id=user.id, content="Great post!")
        session.add(comment)
        session.commit()

        assert comment.id is not None
        assert comment.post_id == post.id
        assert comment.is_approved is False

    def test_cascade_delete_comments_when_post_deleted(self, session):
        """Test that comments are cascade deleted when post is deleted."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=user.id)
        session.add(post)
        session.commit()

        comment1 = Comment(post_id=post.id, author_id=user.id, content="Comment 1")
        comment2 = Comment(post_id=post.id, author_id=user.id, content="Comment 2")
        session.add_all([comment1, comment2])
        session.commit()

        comment1_id = comment1.id
        comment2_id = comment2.id

        session.delete(post)
        session.commit()

        result1 = session.get(Comment, comment1_id)
        result2 = session.get(Comment, comment2_id)
        assert result1 is None
        assert result2 is None


# Tag Model Tests
class TestTagModel:
    """Tests for Tag model."""

    def test_tag_creation_basic(self, session):
        """Test basic tag creation."""
        tag = Tag(name="Python", slug="python")
        session.add(tag)
        session.commit()

        assert tag.id is not None
        assert tag.name == "Python"
        assert tag.slug == "python"
        assert tag.created_at is not None

    def test_tag_name_unique_constraint(self, session):
        """Test that duplicate tag names are rejected."""
        tag1 = Tag(name="Python", slug="python")
        session.add(tag1)
        session.commit()

        tag2 = Tag(name="Python", slug="python2")
        session.add(tag2)

        with pytest.raises(IntegrityError):
            session.commit()


# Many-to-Many Relationship Tests
class TestPostTagRelationship:
    """Tests for Post-Tag many-to-many relationship."""

    def test_add_tags_to_post(self, session):
        """Test adding tags to a post."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=user.id)
        tag1 = Tag(name="Python", slug="python")
        tag2 = Tag(name="Django", slug="django")
        session.add_all([post, tag1, tag2])
        session.commit()

        post.tags.append(tag1)
        post.tags.append(tag2)
        session.commit()

        assert len(post.tags) == 2
        assert tag1 in post.tags
        assert tag2 in post.tags

    def test_cascade_delete_associations_when_post_deleted(self, session):
        """Test that associations are deleted when post is deleted."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=user.id)
        tag = Tag(name="Python", slug="python")
        session.add_all([post, tag])
        session.commit()

        post.tags.append(tag)
        session.commit()

        tag_id = tag.id
        session.delete(post)
        session.commit()

        # Tag should still exist
        result_tag = session.get(Tag, tag_id)
        assert result_tag is not None

    def test_cascade_delete_associations_when_tag_deleted(self, session):
        """Test that associations are deleted when tag is deleted."""
        user = User(username="author", email="author@example.com")
        session.add(user)
        session.commit()

        post = Post(title="Test Post", slug="test-post", content="Content", author_id=user.id)
        tag = Tag(name="Python", slug="python")
        session.add_all([post, tag])
        session.commit()

        post.tags.append(tag)
        session.commit()

        post_id = post.id
        session.delete(tag)
        session.commit()

        # Post should still exist
        result_post = session.get(Post, post_id)
        assert result_post is not None
        assert len(result_post.tags) == 0
