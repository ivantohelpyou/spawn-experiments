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


# Test timestamp auto-population
def test_user_timestamps_auto_populate(session):
    """Test that created_at and updated_at are automatically set."""
    from models import User
    from datetime import datetime, timezone

    user = User(username='johndoe', email='john@example.com')
    session.add(user)
    session.commit()

    assert user.created_at is not None
    assert user.updated_at is not None
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)


# RED PHASE: Test Post model with foreign key relationship
def test_post_requires_author(session):
    """Test that a post requires a valid author."""
    from models import Post

    # Try to create a post without an author
    post = Post(title='Test Post', slug='test-post', content='Test content')
    session.add(post)

    # Should fail because author_id is required
    with pytest.raises(IntegrityError):
        session.commit()


def test_post_unique_slug(session):
    """Test that post slugs must be unique."""
    from models import User, Post

    user = User(username='johndoe', email='john@example.com')
    session.add(user)
    session.commit()

    post1 = Post(title='Test Post', slug='test-post', content='Content 1', author_id=user.id)
    session.add(post1)
    session.commit()

    # Try to create another post with the same slug
    post2 = Post(title='Another Post', slug='test-post', content='Content 2', author_id=user.id)
    session.add(post2)

    with pytest.raises(IntegrityError):
        session.commit()


# RED PHASE: Test Post check constraint for view_count
def test_post_view_count_non_negative(session):
    """Test that view_count must be non-negative."""
    from models import User, Post

    user = User(username='johndoe', email='john@example.com')
    session.add(user)
    session.commit()

    # Try to create a post with negative view_count
    post = Post(
        title='Test Post',
        slug='test-post',
        content='Test content',
        author_id=user.id,
        view_count=-1
    )
    session.add(post)

    # Should fail due to check constraint
    with pytest.raises(IntegrityError):
        session.commit()


# Test Comment cascade delete
def test_comment_cascade_delete(session):
    """Test that deleting a post cascades to its comments."""
    from models import User, Post, Comment

    user = User(username='johndoe', email='john@example.com')
    session.add(user)
    session.commit()

    post = Post(title='Test Post', slug='test-post', content='Content', author_id=user.id)
    session.add(post)
    session.commit()

    comment = Comment(post_id=post.id, author_id=user.id, content='Great post!')
    session.add(comment)
    session.commit()

    comment_id = comment.id

    # Delete the post
    session.delete(post)
    session.commit()

    # Comment should be deleted too
    deleted_comment = session.get(Comment, comment_id)
    assert deleted_comment is None


# RED PHASE: Test Tag model
def test_tag_unique_name(session):
    """Test that tag names must be unique."""
    from models import Tag

    tag1 = Tag(name='Python', slug='python')
    session.add(tag1)
    session.commit()

    # Try to create another tag with the same name
    tag2 = Tag(name='Python', slug='python-2')
    session.add(tag2)

    with pytest.raises(IntegrityError):
        session.commit()


def test_tag_unique_slug(session):
    """Test that tag slugs must be unique."""
    from models import Tag

    tag1 = Tag(name='Python', slug='python')
    session.add(tag1)
    session.commit()

    # Try to create another tag with the same slug
    tag2 = Tag(name='Python Programming', slug='python')
    session.add(tag2)

    with pytest.raises(IntegrityError):
        session.commit()


# RED PHASE: Test many-to-many Post-Tag relationship
def test_post_tag_many_to_many(session):
    """Test many-to-many relationship between posts and tags."""
    from models import User, Post, Tag

    user = User(username='johndoe', email='john@example.com')
    session.add(user)
    session.commit()

    post = Post(title='Test Post', slug='test-post', content='Content', author_id=user.id)
    tag1 = Tag(name='Python', slug='python')
    tag2 = Tag(name='SQLAlchemy', slug='sqlalchemy')

    session.add_all([post, tag1, tag2])
    session.commit()

    # Add tags to post
    post.tags.append(tag1)
    post.tags.append(tag2)
    session.commit()

    # Verify the relationship
    assert len(post.tags) == 2
    assert tag1 in post.tags
    assert tag2 in post.tags

    # Verify reverse relationship
    assert post in tag1.posts
    assert post in tag2.posts
