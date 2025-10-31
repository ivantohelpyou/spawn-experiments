"""
Database seeding utility for testing.

Creates sample data for multiple organizations to test multi-tenant isolation.
"""

from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag, generate_slug


def seed_database(database_url: str = "sqlite:///blog.db"):
    """
    Seed the database with sample data.

    Creates:
    - 2 organizations with separate data
    - Users, posts, comments, and tags for each org
    """
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Organization 1: TechCorp
        # Users
        user1_org1 = User(
            org_id=1,
            username="alice_techcorp",
            email="alice@techcorp.com",
            full_name="Alice Johnson",
            bio="Software engineer"
        )
        user2_org1 = User(
            org_id=1,
            username="bob_techcorp",
            email="bob@techcorp.com",
            full_name="Bob Smith",
            bio="Product manager"
        )

        session.add_all([user1_org1, user2_org1])
        session.flush()

        # Posts
        post1_org1 = Post(
            org_id=1,
            title="Introduction to Python",
            slug=generate_slug("Introduction to Python"),
            content="Python is a great programming language...",
            author_id=user1_org1.id,
            published=True,
            published_at=datetime.utcnow()
        )
        post2_org1 = Post(
            org_id=1,
            title="Advanced SQLAlchemy",
            slug=generate_slug("Advanced SQLAlchemy"),
            content="SQLAlchemy ORM patterns for production...",
            author_id=user1_org1.id,
            published=True,
            published_at=datetime.utcnow()
        )
        post3_org1 = Post(
            org_id=1,
            title="Product Management 101",
            slug=generate_slug("Product Management 101"),
            content="Essential skills for product managers...",
            author_id=user2_org1.id,
            published=True,
            published_at=datetime.utcnow()
        )

        session.add_all([post1_org1, post2_org1, post3_org1])
        session.flush()

        # Comments
        comment1_org1 = Comment(
            post_id=post1_org1.id,
            author_id=user2_org1.id,
            content="Great introduction!",
            is_approved=True
        )
        comment2_org1 = Comment(
            post_id=post1_org1.id,
            author_id=user2_org1.id,
            content="Very helpful article.",
            is_approved=True
        )
        comment3_org1 = Comment(
            post_id=post2_org1.id,
            author_id=user2_org1.id,
            content="Advanced techniques explained well.",
            is_approved=True
        )

        session.add_all([comment1_org1, comment2_org1, comment3_org1])
        session.flush()

        # Tags
        tag1_org1 = Tag(
            org_id=1,
            name="Python",
            slug=generate_slug("Python")
        )
        tag2_org1 = Tag(
            org_id=1,
            name="SQLAlchemy",
            slug=generate_slug("SQLAlchemy")
        )
        tag3_org1 = Tag(
            org_id=1,
            name="Tutorial",
            slug=generate_slug("Tutorial")
        )

        session.add_all([tag1_org1, tag2_org1, tag3_org1])
        session.flush()

        # Assign tags to posts
        post1_org1.tags.extend([tag1_org1, tag3_org1])
        post2_org1.tags.extend([tag1_org1, tag2_org1, tag3_org1])

        # Organization 2: MediaCo
        # Users
        user1_org2 = User(
            org_id=2,
            username="charlie_mediaco",
            email="charlie@mediaco.com",
            full_name="Charlie Brown",
            bio="Content creator"
        )
        user2_org2 = User(
            org_id=2,
            username="diana_mediaco",
            email="diana@mediaco.com",
            full_name="Diana Prince",
            bio="Editor"
        )

        session.add_all([user1_org2, user2_org2])
        session.flush()

        # Posts
        post1_org2 = Post(
            org_id=2,
            title="Content Marketing Strategies",
            slug=generate_slug("Content Marketing Strategies"),
            content="Effective content marketing techniques...",
            author_id=user1_org2.id,
            published=True,
            published_at=datetime.utcnow()
        )
        post2_org2 = Post(
            org_id=2,
            title="Video Production Tips",
            slug=generate_slug("Video Production Tips"),
            content="Professional video production on a budget...",
            author_id=user1_org2.id,
            published=True,
            published_at=datetime.utcnow()
        )

        session.add_all([post1_org2, post2_org2])
        session.flush()

        # Comments
        comment1_org2 = Comment(
            post_id=post1_org2.id,
            author_id=user2_org2.id,
            content="Excellent strategies!",
            is_approved=True
        )

        session.add(comment1_org2)
        session.flush()

        # Tags
        tag1_org2 = Tag(
            org_id=2,
            name="Marketing",
            slug=generate_slug("Marketing")
        )
        tag2_org2 = Tag(
            org_id=2,
            name="Video",
            slug=generate_slug("Video")
        )

        session.add_all([tag1_org2, tag2_org2])
        session.flush()

        # Assign tags to posts
        post1_org2.tags.append(tag1_org2)
        post2_org2.tags.extend([tag1_org2, tag2_org2])

        session.commit()
        print("Database seeded successfully!")

    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
