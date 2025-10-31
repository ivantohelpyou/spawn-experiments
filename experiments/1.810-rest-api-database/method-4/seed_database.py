"""
Database seeding utilities for testing.
Reuses patterns from Experiment 1.802.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Organization, User, Post, Comment, Tag
from datetime import datetime, timedelta
import random


def create_test_data(session):
    """Create test data for API testing."""

    # Create organizations
    org1 = Organization(name="Acme Corp", domain="acme.com")
    org2 = Organization(name="TechStart Inc", domain="techstart.io")
    session.add_all([org1, org2])
    session.flush()

    # Create users for org1
    alice = User(
        username="alice",
        email="alice@acme.com",
        full_name="Alice Anderson",
        org_id=org1.id
    )
    bob = User(
        username="bob",
        email="bob@acme.com",
        full_name="Bob Builder",
        org_id=org1.id
    )

    # Create users for org2
    charlie = User(
        username="charlie",
        email="charlie@techstart.io",
        full_name="Charlie Chen",
        org_id=org2.id
    )

    session.add_all([alice, bob, charlie])
    session.flush()

    # Create posts for org1
    post1 = Post(
        title="Getting Started with Flask",
        slug="getting-started-with-flask",
        content="Flask is a lightweight WSGI web application framework...",
        status="published",
        author_id=alice.id,
        org_id=org1.id,
        published_at=datetime.utcnow() - timedelta(days=5)
    )

    post2 = Post(
        title="Database Design Best Practices",
        slug="database-design-best-practices",
        content="When designing databases, consider normalization...",
        status="draft",
        author_id=bob.id,
        org_id=org1.id
    )

    # Create posts for org2
    post3 = Post(
        title="API Security Guide",
        slug="api-security-guide",
        content="Securing your API is critical...",
        status="published",
        author_id=charlie.id,
        org_id=org2.id,
        published_at=datetime.utcnow() - timedelta(days=3)
    )

    session.add_all([post1, post2, post3])
    session.flush()

    # Create comments
    comment1 = Comment(
        content="Great article! Very helpful.",
        author_id=bob.id,
        post_id=post1.id,
        org_id=org1.id
    )

    comment2 = Comment(
        content="Thanks for sharing!",
        author_id=alice.id,
        post_id=post1.id,
        org_id=org1.id
    )

    session.add_all([comment1, comment2])
    session.flush()

    # Create tags
    tag1 = Tag(name="flask", org_id=org1.id)
    tag2 = Tag(name="python", org_id=org1.id)
    tag3 = Tag(name="database", org_id=org1.id)
    tag4 = Tag(name="security", org_id=org2.id)

    session.add_all([tag1, tag2, tag3, tag4])
    session.flush()

    # Associate tags with posts
    post1.tags.extend([tag1, tag2])
    post2.tags.append(tag3)
    post3.tags.append(tag4)

    session.commit()

    return {
        'org1': org1,
        'org2': org2,
        'alice': alice,
        'bob': bob,
        'charlie': charlie,
        'post1': post1,
        'post2': post2,
        'post3': post3,
        'comment1': comment1,
        'comment2': comment2,
        'tag1': tag1,
        'tag2': tag2,
        'tag3': tag3,
        'tag4': tag4
    }


def setup_test_db(db_path='sqlite:///test.db'):
    """Setup test database with seed data."""
    engine = create_engine(db_path)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    data = create_test_data(session)
    session.close()

    return data


if __name__ == '__main__':
    setup_test_db()
    print("Test database seeded successfully!")
