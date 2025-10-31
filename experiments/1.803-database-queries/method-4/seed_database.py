"""
Database seeding script for testing multi-tenant queries.

Creates realistic test data across multiple organizations for comprehensive
testing of org_id filtering and query patterns.
"""

from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from faker import Faker
from models import Base, User, Post, Comment, Tag, PostTag, generate_slug

fake = Faker()
Faker.seed(42)  # Reproducible data


def seed_database(db_url: str = "sqlite:///blog.db"):
    """Seed database with multi-tenant test data."""
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Create data for 3 organizations
        org_ids = [1, 2, 3]

        all_users = []
        all_posts = []
        all_tags = []

        for org_id in org_ids:
            print(f"\nSeeding Organization {org_id}...")

            # Create users for this org (5 users per org)
            org_users = []
            for i in range(5):
                username = f"user{org_id}_{i+1}"
                user = User(
                    username=username,
                    email=f"{username}@org{org_id}.com",
                    full_name=fake.name(),
                    bio=fake.text(max_nb_chars=200),
                    org_id=org_id
                )
                session.add(user)
                org_users.append(user)

            session.flush()  # Get user IDs
            all_users.extend(org_users)

            # Create tags for this org (5 tags per org)
            org_tags = []
            for i in range(5):
                tag_name = f"Tag{org_id}_{i+1}"
                tag = Tag(
                    name=tag_name,
                    slug=generate_slug(tag_name),
                    org_id=org_id
                )
                session.add(tag)
                org_tags.append(tag)

            session.flush()
            all_tags.extend(org_tags)

            # Create posts for this org (10 posts per org, 2 per user)
            org_posts = []
            for i, user in enumerate(org_users):
                for j in range(2):
                    title = f"Post {i*2+j+1} from {user.username}"
                    post = Post(
                        title=title,
                        slug=generate_slug(f"{title}-{org_id}-{i}-{j}"),
                        content=fake.paragraph(nb_sentences=10),
                        author_id=user.id,
                        published=(j == 0),  # First post published
                        published_at=datetime.utcnow() - timedelta(days=i*2+j) if j == 0 else None,
                        view_count=fake.random_int(min=0, max=1000),
                        org_id=org_id
                    )
                    session.add(post)
                    org_posts.append(post)

            session.flush()
            all_posts.extend(org_posts)

            # Add tags to posts (2-3 tags per post)
            for post in org_posts:
                num_tags = fake.random_int(min=2, max=3)
                post_tags = fake.random_elements(elements=org_tags, length=num_tags, unique=True)
                for tag in post_tags:
                    post_tag = PostTag(
                        post_id=post.id,
                        tag_id=tag.id
                    )
                    session.add(post_tag)

            # Create comments (3-5 comments per post)
            for post in org_posts:
                num_comments = fake.random_int(min=3, max=5)
                for _ in range(num_comments):
                    commenter = fake.random_element(elements=org_users)
                    comment = Comment(
                        post_id=post.id,
                        author_id=commenter.id,
                        content=fake.sentence(nb_words=15),
                        is_approved=fake.boolean(chance_of_getting_true=80),
                        org_id=org_id
                    )
                    session.add(comment)

            print(f"  Created: {len(org_users)} users, {len(org_posts)} posts, "
                  f"{len(org_tags)} tags")

        session.commit()

        # Print summary
        print("\n" + "="*60)
        print("SEEDING COMPLETE")
        print("="*60)
        print(f"Total Users: {len(all_users)}")
        print(f"Total Posts: {len(all_posts)}")
        print(f"Total Tags: {len(all_tags)}")
        print(f"Organizations: {len(org_ids)}")
        print("\nData distribution:")
        for org_id in org_ids:
            users = [u for u in all_users if u.org_id == org_id]
            posts = [p for p in all_posts if p.org_id == org_id]
            tags = [t for t in all_tags if t.org_id == org_id]
            print(f"  Org {org_id}: {len(users)} users, {len(posts)} posts, {len(tags)} tags")

        return session

    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
