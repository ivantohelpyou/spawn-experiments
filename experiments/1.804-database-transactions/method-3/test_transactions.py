"""
Test Suite for Database Transaction Patterns

This module tests transaction atomicity, rollback safety, and error handling
using Test-Driven Development (TDD) methodology.

Test Structure:
- ROLLBACK tests first (most critical for atomicity)
- Success tests second
- Edge case tests third

All tests verify database state before and after to ensure rollback works.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models import Base, User, Post, Comment, Tag, PostTag
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
)


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture(scope="function")
def engine():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture(scope="function")
def session(engine):
    """Create a new database session for a test."""
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# ============================================================================
# Pattern 1: User Registration Transaction - ROLLBACK TESTS FIRST
# ============================================================================

def test_user_registration_rollback_on_invalid_email(session):
    """
    ROLLBACK TEST (Most Critical): Verify entire transaction rolls back on validation error.

    This is the FIRST test we write because atomicity is the primary concern.
    If this test passes, we know our transaction handles failures correctly.
    """
    # Count records before transaction attempt
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()
    initial_comment_count = session.query(Comment).count()

    # Attempt to create user with invalid email (should fail and rollback)
    with pytest.raises(ValueError, match="Invalid email format"):
        create_user_with_welcome(
            session,
            org_id=1,
            username="testuser",
            email="INVALID_EMAIL"  # This should trigger validation error
        )

    # Verify NOTHING was committed (complete rollback)
    assert session.query(User).count() == initial_user_count, "User should NOT be created"
    assert session.query(Post).count() == initial_post_count, "Post should NOT be created"
    assert session.query(Comment).count() == initial_comment_count, "Comment should NOT be created"


def test_user_registration_rollback_on_duplicate_username(session):
    """
    ROLLBACK TEST: Verify rollback when username constraint is violated.
    """
    # Create existing user
    existing_user = User(org_id=1, username="existinguser", email="existing@example.com")
    session.add(existing_user)
    session.commit()

    # Count records
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()
    initial_comment_count = session.query(Comment).count()

    # Attempt to create user with duplicate username
    with pytest.raises(Exception):  # IntegrityError or custom exception
        create_user_with_welcome(
            session,
            org_id=1,
            username="existinguser",  # Duplicate username
            email="newemail@example.com"
        )

    # Verify no new records created
    assert session.query(User).count() == initial_user_count
    assert session.query(Post).count() == initial_post_count
    assert session.query(Comment).count() == initial_comment_count


def test_user_registration_rollback_on_invalid_username(session):
    """
    ROLLBACK TEST: Verify rollback when username format is invalid.
    """
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()

    # Attempt with invalid username format (uppercase not allowed)
    with pytest.raises(ValueError, match="Invalid username format"):
        create_user_with_welcome(
            session,
            org_id=1,
            username="InvalidUser",  # Uppercase not allowed
            email="valid@example.com"
        )

    # Verify complete rollback
    assert session.query(User).count() == initial_user_count
    assert session.query(Post).count() == initial_post_count


# ============================================================================
# Pattern 1: User Registration Transaction - SUCCESS TESTS
# ============================================================================

def test_user_registration_success(session):
    """
    SUCCESS TEST: Verify user registration creates all records atomically.

    This test comes AFTER rollback tests to ensure we handle success correctly.
    """
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()
    initial_comment_count = session.query(Comment).count()

    # Create user with welcome post and comment
    result = create_user_with_welcome(
        session,
        org_id=1,
        username="newuser",
        email="newuser@example.com"
    )

    # Verify all records created
    assert session.query(User).count() == initial_user_count + 1
    assert session.query(Post).count() == initial_post_count + 1
    assert session.query(Comment).count() == initial_comment_count + 1

    # Verify relationships
    assert result.username == "newuser"
    assert result.email == "newuser@example.com"
    assert len(result.posts) == 1
    assert result.posts[0].title == "Welcome!"
    assert len(result.posts[0].comments) == 1


def test_user_registration_multi_tenant_isolation(session):
    """
    SECURITY TEST: Verify org_id is properly set on all created records.
    """
    # Create user in org 1
    user1 = create_user_with_welcome(
        session,
        org_id=1,
        username="user_org1",
        email="user1@example.com"
    )

    # Create user in org 2
    user2 = create_user_with_welcome(
        session,
        org_id=2,
        username="user_org2",
        email="user2@example.com"
    )

    # Verify org_id isolation
    assert user1.org_id == 1
    assert user1.posts[0].org_id == 1
    assert user1.posts[0].comments[0].org_id == 1

    assert user2.org_id == 2
    assert user2.posts[0].org_id == 2
    assert user2.posts[0].comments[0].org_id == 2


# ============================================================================
# Pattern 2: Post Publication Transaction - ROLLBACK TESTS FIRST
# ============================================================================

def test_post_publication_rollback_on_invalid_post_id(session):
    """
    ROLLBACK TEST: Verify rollback when post doesn't exist.
    """
    # Count records
    initial_post_count = session.query(Post).count()

    # Attempt to publish non-existent post
    with pytest.raises(ValueError, match="Post not found"):
        publish_post_with_tags(
            session,
            post_id=99999,  # Non-existent
            org_id=1,
            tag_ids=[]
        )

    # Verify no changes
    assert session.query(Post).count() == initial_post_count


def test_post_publication_rollback_on_invalid_tag_id(session):
    """
    ROLLBACK TEST: Verify rollback when tag doesn't exist.

    This is critical: if tag assignment fails mid-transaction,
    the post should remain in draft status.
    """
    # Create user and draft post
    user = User(org_id=1, username="author", email="author@example.com")
    session.add(user)
    session.flush()

    post = Post(
        org_id=1,
        author_id=user.id,
        title="Test Post",
        slug="test-post",
        content="Test content",
        published=False  # Draft status
    )
    session.add(post)
    session.commit()

    # Count records
    initial_post_tag_count = session.query(PostTag).count()

    # Attempt to publish with invalid tag
    with pytest.raises(ValueError, match="Tag not found"):
        publish_post_with_tags(
            session,
            post_id=post.id,
            org_id=1,
            tag_ids=[99999]  # Non-existent tag
        )

    # Verify post is still draft (not published)
    session.expire_all()  # Refresh from database
    post_check = session.query(Post).filter_by(id=post.id).first()
    assert post_check.published == False, "Post should remain draft after rollback"
    assert post_check.published_at is None, "published_at should remain null"
    assert session.query(PostTag).count() == initial_post_tag_count, "No tags should be assigned"


def test_post_publication_rollback_on_cross_org_access(session):
    """
    SECURITY ROLLBACK TEST: Cannot publish another org's post.
    """
    # Create post in org 1
    user = User(org_id=1, username="user_org1", email="user1@example.com")
    session.add(user)
    session.flush()

    post = Post(
        org_id=1,
        author_id=user.id,
        title="Org 1 Post",
        slug="org1-post",
        content="Content",
        published=False
    )
    session.add(post)
    session.commit()

    # Attempt to publish from org 2
    with pytest.raises(PermissionError, match="Cannot access post from another organization"):
        publish_post_with_tags(
            session,
            post_id=post.id,
            org_id=2,  # Different org
            tag_ids=[]
        )

    # Verify post unchanged
    session.expire_all()
    post_check = session.query(Post).filter_by(id=post.id).first()
    assert post_check.published == False


# ============================================================================
# Pattern 2: Post Publication Transaction - SUCCESS TESTS
# ============================================================================

def test_post_publication_success(session):
    """
    SUCCESS TEST: Verify post publishes with tags atomically.
    """
    # Create user, post, and tags
    user = User(org_id=1, username="author", email="author@example.com")
    session.add(user)
    session.flush()

    post = Post(
        org_id=1,
        author_id=user.id,
        title="Test Post",
        slug="test-post",
        content="Content",
        published=False
    )
    session.add(post)

    tag1 = Tag(org_id=1, name="Python", slug="python")
    tag2 = Tag(org_id=1, name="Tutorial", slug="tutorial")
    session.add_all([tag1, tag2])
    session.commit()

    # Publish post with tags
    result = publish_post_with_tags(
        session,
        post_id=post.id,
        org_id=1,
        tag_ids=[tag1.id, tag2.id]
    )

    # Verify publication
    assert result.published == True
    assert result.published_at is not None
    assert len(result.tags) == 2
    assert {t.name for t in result.tags} == {"Python", "Tutorial"}


# ============================================================================
# Pattern 3: Batch Import Transaction - ROLLBACK TESTS FIRST
# ============================================================================

def test_batch_import_rollback_on_single_invalid_email(session):
    """
    ROLLBACK TEST (Critical): One invalid email should rollback ENTIRE batch.

    This is the most important batch test: we must not partially import data.
    Either ALL users/posts created, or NONE.
    """
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()

    # Batch with one invalid email
    users_data = [
        {"username": "user1", "email": "user1@example.com", "posts": [
            {"title": "Post 1", "slug": "post-1", "content": "Content 1"}
        ]},
        {"username": "user2", "email": "user2@example.com", "posts": [
            {"title": "Post 2", "slug": "post-2", "content": "Content 2"}
        ]},
        {"username": "user3", "email": "INVALID_EMAIL", "posts": [  # Invalid
            {"title": "Post 3", "slug": "post-3", "content": "Content 3"}
        ]},
        {"username": "user4", "email": "user4@example.com", "posts": [
            {"title": "Post 4", "slug": "post-4", "content": "Content 4"}
        ]},
    ]

    # Attempt batch import
    with pytest.raises(ValueError):
        batch_import_users_and_posts(session, org_id=1, users_data=users_data)

    # Verify ZERO records created (not 2 out of 4)
    assert session.query(User).count() == initial_user_count, "No users should be created"
    assert session.query(Post).count() == initial_post_count, "No posts should be created"


def test_batch_import_rollback_on_duplicate_username_in_batch(session):
    """
    ROLLBACK TEST: Duplicate username in batch should rollback entire batch.
    """
    initial_user_count = session.query(User).count()

    # Batch with duplicate username
    users_data = [
        {"username": "user1", "email": "user1@example.com", "posts": []},
        {"username": "user1", "email": "different@example.com", "posts": []},  # Duplicate
    ]

    with pytest.raises(Exception):
        batch_import_users_and_posts(session, org_id=1, users_data=users_data)

    # Verify nothing created
    assert session.query(User).count() == initial_user_count


# ============================================================================
# Pattern 3: Batch Import Transaction - SUCCESS TESTS
# ============================================================================

def test_batch_import_success(session):
    """
    SUCCESS TEST: Verify batch import creates all users and posts atomically.
    """
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()

    # Valid batch data
    users_data = [
        {"username": "user1", "email": "user1@example.com", "posts": [
            {"title": "User1 Post1", "slug": "user1-post1", "content": "Content"},
            {"title": "User1 Post2", "slug": "user1-post2", "content": "Content"},
        ]},
        {"username": "user2", "email": "user2@example.com", "posts": [
            {"title": "User2 Post1", "slug": "user2-post1", "content": "Content"},
        ]},
    ]

    # Import batch
    summary = batch_import_users_and_posts(session, org_id=1, users_data=users_data)

    # Verify all created
    assert session.query(User).count() == initial_user_count + 2
    assert session.query(Post).count() == initial_post_count + 3
    assert summary["users_created"] == 2
    assert summary["posts_created"] == 3


# ============================================================================
# Pattern 4: Cascading Delete Transaction - ROLLBACK TESTS FIRST
# ============================================================================

def test_cascading_delete_rollback_on_invalid_user_id(session):
    """
    ROLLBACK TEST: Verify rollback when user doesn't exist.
    """
    initial_user_count = session.query(User).count()

    # Attempt to delete non-existent user
    with pytest.raises(ValueError, match="User not found"):
        delete_user_cascade(session, user_id=99999, org_id=1)

    # Verify no changes
    assert session.query(User).count() == initial_user_count


def test_cascading_delete_rollback_on_cross_org_access(session):
    """
    SECURITY ROLLBACK TEST: Cannot delete user from another org.
    """
    # Create user in org 1
    user = User(org_id=1, username="user_org1", email="user1@example.com")
    session.add(user)
    session.commit()

    initial_user_count = session.query(User).count()

    # Attempt to delete from org 2
    with pytest.raises(PermissionError, match="Cannot access user from another organization"):
        delete_user_cascade(session, user_id=user.id, org_id=2)

    # Verify user still exists
    assert session.query(User).count() == initial_user_count


# ============================================================================
# Pattern 4: Cascading Delete Transaction - SUCCESS TESTS
# ============================================================================

def test_cascading_delete_success(session):
    """
    SUCCESS TEST: Verify user and all content deleted atomically.
    """
    # Create user with content
    user = User(org_id=1, username="deleteme", email="deleteme@example.com")
    session.add(user)
    session.flush()

    post = Post(
        org_id=1,
        author_id=user.id,
        title="Post to delete",
        slug="post-delete",
        content="Content"
    )
    session.add(post)
    session.flush()

    comment = Comment(
        org_id=1,
        post_id=post.id,
        author_id=user.id,
        content="Comment to delete"
    )
    session.add(comment)
    session.commit()

    # Count records
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()
    initial_comment_count = session.query(Comment).count()

    # Delete user
    summary = delete_user_cascade(session, user_id=user.id, org_id=1)

    # Verify all deleted
    assert session.query(User).count() == initial_user_count - 1
    assert session.query(Post).count() == initial_post_count - 1
    assert session.query(Comment).count() == initial_comment_count - 1
    assert summary["user_deleted"] == True
    assert summary["posts_deleted"] == 1
    assert summary["comments_deleted"] == 1


# ============================================================================
# Summary Statistics
# ============================================================================

def test_count_summary():
    """
    Meta-test: Count test types to verify TDD approach.

    This experiment should have MORE rollback tests than success tests,
    proving we prioritized atomicity testing.
    """
    # This will be calculated at the end
    pass
