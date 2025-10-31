"""
Database seeding script for testing query functionality.

This creates realistic multi-tenant test data for the blog system.
"""

from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
import random


def seed_database(database_url: str = "sqlite:///blog.db", small_dataset: bool = False):
    """
    Seed the database with multi-tenant test data.

    Args:
        database_url: Database connection string
        small_dataset: If True, create smaller dataset for quick testing
    """
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # Clear existing data
    session.query(Comment).delete()
    session.query(Post).delete()
    session.query(Tag).delete()
    session.query(User).delete()
    session.commit()

    # Configuration
    num_orgs = 2 if small_dataset else 3
    users_per_org = 3 if small_dataset else 5
    posts_per_user = 2 if small_dataset else 4
    comments_per_post = 2 if small_dataset else 3
    tags_per_org = 3 if small_dataset else 5

    # Base timestamp
    base_time = datetime.utcnow() - timedelta(days=30)

    # Create data for each organization
    for org_id in range(1, num_orgs + 1):
        print(f"Seeding organization {org_id}...")

        # Create users
        users = []
        for user_num in range(1, users_per_org + 1):
            user = User(
                username=f"user{user_num}_org{org_id}",
                email=f"user{user_num}@org{org_id}.com",
                full_name=f"User {user_num} (Org {org_id})",
                bio=f"I am user {user_num} from organization {org_id}",
                org_id=org_id,
                created_at=base_time + timedelta(days=user_num),
                updated_at=base_time + timedelta(days=user_num)
            )
            session.add(user)
            users.append(user)

        session.flush()  # Get user IDs

        # Create tags
        tags = []
        tag_names = ["python", "sql", "database", "testing", "tutorial"]
        for tag_num in range(1, tags_per_org + 1):
            base_tag_name = tag_names[tag_num - 1]
            tag = Tag(
                name=f"{base_tag_name}-org{org_id}",  # Make name unique across orgs
                slug=f"{base_tag_name}-org{org_id}",  # Make slug unique across orgs
                org_id=org_id,
                created_at=base_time
            )
            session.add(tag)
            tags.append(tag)

        session.flush()  # Get tag IDs

        # Create posts and comments
        for user in users:
            for post_num in range(1, posts_per_user + 1):
                # Create post
                post_time = base_time + timedelta(days=post_num * 2)
                post = Post(
                    title=f"Post {post_num} by {user.username}",
                    content=f"This is the content of post {post_num} by {user.username}. " * 3,
                    slug=f"post-{post_num}-{user.username}",
                    published=True,
                    author_id=user.id,
                    org_id=org_id,
                    created_at=post_time,
                    updated_at=post_time
                )

                # Add random tags (1-3 tags per post)
                num_tags = random.randint(1, min(3, len(tags)))
                post.tags = random.sample(tags, num_tags)

                session.add(post)
                session.flush()  # Get post ID

                # Create comments on this post
                for comment_num in range(1, comments_per_post + 1):
                    # Random commenter from same org
                    commenter = random.choice(users)
                    comment_time = post_time + timedelta(hours=comment_num * 2)

                    comment = Comment(
                        content=f"Comment {comment_num} on {post.title} by {commenter.username}",
                        author_id=commenter.id,
                        post_id=post.id,
                        org_id=org_id,
                        created_at=comment_time,
                        updated_at=comment_time
                    )
                    session.add(comment)

    session.commit()

    # Print summary
    print("\n=== Seeding Complete ===")
    print(f"Organizations: {num_orgs}")
    print(f"Users per org: {users_per_org}")
    print(f"Total users: {session.query(User).count()}")
    print(f"Total posts: {session.query(Post).count()}")
    print(f"Total comments: {session.query(Comment).count()}")
    print(f"Total tags: {session.query(Tag).count()}")

    # Print breakdown by org
    for org_id in range(1, num_orgs + 1):
        print(f"\nOrganization {org_id}:")
        print(f"  Users: {session.query(User).filter_by(org_id=org_id).count()}")
        print(f"  Posts: {session.query(Post).filter_by(org_id=org_id).count()}")
        print(f"  Comments: {session.query(Comment).filter_by(org_id=org_id).count()}")
        print(f"  Tags: {session.query(Tag).filter_by(org_id=org_id).count()}")

    session.close()
    print("\nDatabase seeded successfully!")
    return True


if __name__ == "__main__":
    import sys
    small = "--small" in sys.argv
    seed_database(small_dataset=small)
