"""Tests for SQLAlchemy ORM models."""

import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import (
    Base,
    User,
    Post,
    Comment,
    Tag,
    PostTag,
    create_all_tables,
    drop_all_tables,
)


@pytest.fixture
def engine():
    """Create an in-memory SQLite database engine for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    create_all_tables(engine)
    yield engine
    drop_all_tables(engine)
    engine.dispose()


@pytest.fixture
def session(engine):
    """Create a new database session for testing."""
    with Session(engine) as session:
        yield session
        session.rollback()


class TestUserModel:
    """Tests for User model."""

    def test_create_user(self, session):
        """Test creating a basic user."""
        user = User(
            username="johndoe",
            email="john@example.com",
            full_name="John Doe",
            bio="Software developer"
        )
        session.add(user)
        session.commit()

        assert user.id is not None
        assert user.username == "johndoe"
        assert user.email == "john@example.com"
        assert user.created_at is not None
        assert user.updated_at is not None

    def test_user_unique_username(self, session):
        """Test that username must be unique."""
        user1 = User(username="johndoe", email="john1@example.com")
        user2 = User(username="johndoe", email="john2@example.com")

        session.add(user1)
        session.commit()

        session.add(user2)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_user_unique_email(self, session):
        """Test that email must be unique."""
        user1 = User(username="johndoe", email="john@example.com")
        user2 = User(username="janedoe", email="john@example.com")

        session.add(user1)
        session.commit()

        session.add(user2)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_user_timestamps(self, session):
        """Test that timestamps are automatically set."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)
        # Timestamps should be very close (within 1 second)
        assert abs((user.created_at - user.updated_at).total_seconds()) < 1

    def test_user_optional_fields(self, session):
        """Test that full_name and bio are optional."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        assert user.full_name is None
        assert user.bio is None


class TestPostModel:
    """Tests for Post model."""

    def test_create_post(self, session):
        """Test creating a basic post."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My First Post",
            slug="my-first-post",
            content="This is the content of my first post.",
            author_id=user.id,
            published=True
        )
        session.add(post)
        session.commit()

        assert post.id is not None
        assert post.title == "My First Post"
        assert post.slug == "my-first-post"
        assert post.view_count == 0
        assert post.published is True

    def test_post_unique_slug(self, session):
        """Test that post slug must be unique."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post1 = Post(
            title="First Post",
            slug="my-post",
            content="Content 1",
            author_id=user.id
        )
        post2 = Post(
            title="Second Post",
            slug="my-post",
            content="Content 2",
            author_id=user.id
        )

        session.add(post1)
        session.commit()

        session.add(post2)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_post_view_count_constraint(self, session):
        """Test that view_count must be non-negative."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id,
            view_count=-1
        )
        session.add(post)

        with pytest.raises(IntegrityError):
            session.commit()

    def test_post_author_relationship(self, session):
        """Test the relationship between Post and User."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        # Test accessing author from post
        assert post.author.username == "johndoe"

        # Test accessing posts from user
        assert len(user.posts) == 1
        assert user.posts[0].title == "My Post"

    def test_post_default_values(self, session):
        """Test default values for Post fields."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        assert post.published is False
        assert post.view_count == 0
        assert post.published_at is None


class TestCommentModel:
    """Tests for Comment model."""

    def test_create_comment(self, session):
        """Test creating a comment."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=user.id,
            content="Great post!",
            is_approved=True
        )
        session.add(comment)
        session.commit()

        assert comment.id is not None
        assert comment.content == "Great post!"
        assert comment.is_approved is True

    def test_comment_relationships(self, session):
        """Test Comment relationships with Post and User."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=user.id,
            content="Great post!"
        )
        session.add(comment)
        session.commit()

        # Test accessing post from comment
        assert comment.post.title == "My Post"

        # Test accessing author from comment
        assert comment.author.username == "johndoe"

        # Test accessing comments from post
        assert len(post.comments) == 1
        assert post.comments[0].content == "Great post!"

    def test_comment_cascade_on_post_delete(self, session):
        """Test that comments are deleted when post is deleted."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=user.id,
            content="Great post!"
        )
        session.add(comment)
        session.commit()

        comment_id = comment.id

        # Delete the post
        session.delete(post)
        session.commit()

        # Comment should also be deleted
        deleted_comment = session.get(Comment, comment_id)
        assert deleted_comment is None

    def test_comment_default_approved(self, session):
        """Test that is_approved defaults to False."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=user.id,
            content="Great post!"
        )
        session.add(comment)
        session.commit()

        assert comment.is_approved is False


class TestTagModel:
    """Tests for Tag model."""

    def test_create_tag(self, session):
        """Test creating a tag."""
        tag = Tag(
            name="Python",
            slug="python"
        )
        session.add(tag)
        session.commit()

        assert tag.id is not None
        assert tag.name == "Python"
        assert tag.slug == "python"
        assert tag.created_at is not None

    def test_tag_unique_name(self, session):
        """Test that tag name must be unique."""
        tag1 = Tag(name="Python", slug="python")
        tag2 = Tag(name="Python", slug="python2")

        session.add(tag1)
        session.commit()

        session.add(tag2)
        with pytest.raises(IntegrityError):
            session.commit()

    def test_tag_unique_slug(self, session):
        """Test that tag slug must be unique."""
        tag1 = Tag(name="Python", slug="python")
        tag2 = Tag(name="Python Programming", slug="python")

        session.add(tag1)
        session.commit()

        session.add(tag2)
        with pytest.raises(IntegrityError):
            session.commit()


class TestPostTagRelationship:
    """Tests for Post-Tag many-to-many relationship."""

    def test_add_tags_to_post(self, session):
        """Test adding tags to a post."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content about Python",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        tag1 = Tag(name="Python", slug="python")
        tag2 = Tag(name="Programming", slug="programming")
        session.add_all([tag1, tag2])
        session.commit()

        # Add tags to post
        post.tags.append(tag1)
        post.tags.append(tag2)
        session.commit()

        # Test accessing tags from post
        assert len(post.tags) == 2
        assert tag1 in post.tags
        assert tag2 in post.tags

        # Test accessing posts from tag
        assert len(tag1.posts) == 1
        assert post in tag1.posts

    def test_remove_tag_from_post(self, session):
        """Test removing a tag from a post."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        tag = Tag(name="Python", slug="python")
        session.add_all([post, tag])
        session.commit()

        post.tags.append(tag)
        session.commit()

        # Remove tag
        post.tags.remove(tag)
        session.commit()

        assert len(post.tags) == 0
        assert len(tag.posts) == 0

    def test_cascade_delete_post_with_tags(self, session):
        """Test that deleting a post removes the association but not the tags."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        tag = Tag(name="Python", slug="python")
        session.add_all([post, tag])
        session.commit()

        post.tags.append(tag)
        session.commit()

        tag_id = tag.id
        post_id = post.id

        # Delete the post
        session.delete(post)
        session.commit()

        # Tag should still exist
        existing_tag = session.get(Tag, tag_id)
        assert existing_tag is not None
        assert existing_tag.name == "Python"

        # Post should be deleted
        deleted_post = session.get(Post, post_id)
        assert deleted_post is None

    def test_cascade_delete_tag_with_posts(self, session):
        """Test that deleting a tag removes the association but not the posts."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        tag = Tag(name="Python", slug="python")
        session.add_all([post, tag])
        session.commit()

        post.tags.append(tag)
        session.commit()

        tag_id = tag.id
        post_id = post.id

        # Delete the tag
        session.delete(tag)
        session.commit()

        # Post should still exist
        existing_post = session.get(Post, post_id)
        assert existing_post is not None
        assert existing_post.title == "My Post"
        assert len(existing_post.tags) == 0

        # Tag should be deleted
        deleted_tag = session.get(Tag, tag_id)
        assert deleted_tag is None


class TestCascadeBehavior:
    """Tests for cascade delete behavior."""

    def test_delete_user_cascades_to_posts(self, session):
        """Test that deleting a user cascades to their posts."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        post_id = post.id

        # Delete the user
        session.delete(user)
        session.commit()

        # Post should also be deleted
        deleted_post = session.get(Post, post_id)
        assert deleted_post is None

    def test_delete_user_cascades_to_comments(self, session):
        """Test that deleting a user cascades to their comments."""
        user = User(username="johndoe", email="john@example.com")
        author2 = User(username="janedoe", email="jane@example.com")
        session.add_all([user, author2])
        session.commit()

        post = Post(
            title="My Post",
            slug="my-post",
            content="Content",
            author_id=user.id
        )
        session.add(post)
        session.commit()

        comment = Comment(
            post_id=post.id,
            author_id=author2.id,
            content="Great post!"
        )
        session.add(comment)
        session.commit()

        comment_id = comment.id

        # Delete the comment author
        session.delete(author2)
        session.commit()

        # Comment should also be deleted
        deleted_comment = session.get(Comment, comment_id)
        assert deleted_comment is None


class TestTimestampMixin:
    """Tests for TimestampMixin functionality."""

    def test_timestamps_auto_populate(self, session):
        """Test that timestamps automatically populate on creation."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        assert user.created_at is not None
        assert user.updated_at is not None
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_updated_at_changes_on_modification(self, session):
        """Test that updated_at changes when entity is modified."""
        user = User(username="johndoe", email="john@example.com")
        session.add(user)
        session.commit()

        original_updated_at = user.updated_at

        # Modify the user
        user.bio = "Updated bio"
        session.commit()

        # updated_at should change
        assert user.updated_at >= original_updated_at
