"""
Database Seeding for Transaction Testing

Provides utility functions to seed test data for transaction patterns.
"""

from sqlalchemy.orm import Session
from models import User, Post, Comment, Tag
from datetime import datetime, timezone


def seed_test_data(session: Session) -> dict:
    """
    Seed minimal test data for transaction testing.

    Returns:
        Dictionary with created objects for testing
    """
    # Create tags for testing
    tag1 = Tag(org_id=1, name="python", slug="python")
    tag2 = Tag(org_id=1, name="database", slug="database")
    tag3 = Tag(org_id=1, name="testing", slug="testing")
    tag4 = Tag(org_id=2, name="javascript", slug="javascript")  # Different org

    session.add_all([tag1, tag2, tag3, tag4])
    session.flush()

    # Create test users
    user1 = User(
        org_id=1,
        username="testuser1",
        email="test1@example.com",
        bio="Test user 1"
    )
    user2 = User(
        org_id=1,
        username="testuser2",
        email="test2@example.com",
        bio="Test user 2"
    )
    user3 = User(
        org_id=2,
        username="testuser3",
        email="test3@example.com",
        bio="Test user 3 in org 2"
    )

    session.add_all([user1, user2, user3])
    session.flush()

    # Create test posts
    post1 = Post(
        org_id=1,
        author_id=user1.id,
        title="Test Post 1",
        slug="test-post-1",
        content="Content for test post 1",
        published=False
    )
    post2 = Post(
        org_id=1,
        author_id=user1.id,
        title="Test Post 2",
        slug="test-post-2",
        content="Content for test post 2",
        published=True,
        published_at=datetime.now(timezone.utc)
    )
    post3 = Post(
        org_id=2,
        author_id=user3.id,
        title="Test Post in Org 2",
        slug="test-post-org-2",
        content="Content for org 2 post",
        published=False
    )

    session.add_all([post1, post2, post3])
    session.flush()

    # Create test comments
    comment1 = Comment(
        org_id=1,
        post_id=post2.id,
        author_id=user2.id,
        content="Test comment 1"
    )

    session.add(comment1)
    session.commit()

    return {
        "users": [user1, user2, user3],
        "posts": [post1, post2, post3],
        "comments": [comment1],
        "tags": [tag1, tag2, tag3, tag4]
    }


def clear_database(session: Session):
    """Clear all data from database."""
    session.query(Comment).delete()
    session.query(Post).delete()
    session.query(User).delete()
    session.query(Tag).delete()
    session.commit()
