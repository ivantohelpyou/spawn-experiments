"""
Interactive Demo of Database Query Functions

Demonstrates all query patterns implemented via TDD:
1. Multi-tenant security queries
2. Relationship queries with eager loading
3. Search functionality
4. Analytics and aggregations
5. Pagination and sorting

Run: python demo.py
"""

from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag, PostTag
import queries


def setup_demo_database():
    """Create in-memory database with demo data."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    # Create demo data (2 organizations)
    print("Setting up demo database...")

    # Organization 1 users
    alice = User(
        username="alice",
        email="alice@techcorp.com",
        full_name="Alice Anderson",
        bio="Senior Software Engineer",
        org_id=1
    )
    bob = User(
        username="bob",
        email="bob@techcorp.com",
        full_name="Bob Brown",
        bio="Product Designer",
        org_id=1
    )

    # Organization 2 users
    charlie = User(
        username="charlie",
        email="charlie@startupco.com",
        full_name="Charlie Chen",
        bio="Tech Lead",
        org_id=2
    )

    session.add_all([alice, bob, charlie])
    session.commit()

    # Tags
    python_tag = Tag(name="Python", slug="python", org_id=1)
    testing_tag = Tag(name="Testing", slug="testing", org_id=1)
    devops_tag = Tag(name="DevOps", slug="devops", org_id=2)

    session.add_all([python_tag, testing_tag, devops_tag])
    session.commit()

    # Organization 1 posts
    post1 = Post(
        title="Python Best Practices",
        slug="python-best-practices",
        content="A comprehensive guide to writing clean Python code.",
        author_id=alice.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=150,
        org_id=1
    )
    post2 = Post(
        title="Testing Strategies for Web Apps",
        slug="testing-strategies",
        content="Learn how to test your web applications effectively.",
        author_id=alice.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=89,
        org_id=1
    )
    post3 = Post(
        title="UI Design Principles",
        slug="ui-design-principles",
        content="Key principles for creating beautiful user interfaces.",
        author_id=bob.id,
        published=False,
        org_id=1
    )

    # Organization 2 posts
    post4 = Post(
        title="Docker for Developers",
        slug="docker-for-developers",
        content="Getting started with Docker and containerization.",
        author_id=charlie.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=200,
        org_id=2
    )

    session.add_all([post1, post2, post3, post4])
    session.commit()

    # Post-tag associations
    session.add_all([
        PostTag(post_id=post1.id, tag_id=python_tag.id),
        PostTag(post_id=post2.id, tag_id=python_tag.id),
        PostTag(post_id=post2.id, tag_id=testing_tag.id),
        PostTag(post_id=post4.id, tag_id=devops_tag.id),
    ])
    session.commit()

    # Comments
    comment1 = Comment(
        post_id=post1.id,
        author_id=bob.id,
        content="Great article! Very helpful.",
        is_approved=True,
        org_id=1
    )
    comment2 = Comment(
        post_id=post1.id,
        author_id=alice.id,
        content="Thanks for the feedback!",
        is_approved=True,
        org_id=1
    )
    comment3 = Comment(
        post_id=post2.id,
        author_id=bob.id,
        content="Looking forward to part 2.",
        is_approved=True,
        org_id=1
    )

    session.add_all([comment1, comment2, comment3])
    session.commit()

    print("Demo database ready!\n")
    return session


def demo_multi_tenant_security(session):
    """Demonstrate multi-tenant security queries."""
    print("=" * 70)
    print("1. MULTI-TENANT SECURITY QUERIES")
    print("=" * 70)

    print("\n--- Get user by ID (org 1) ---")
    user = queries.get_user_by_id(session, user_id=1, org_id=1)
    print(f"Found: {user.username} ({user.email})")

    print("\n--- Try to access user from different org (BLOCKED) ---")
    user = queries.get_user_by_id(session, user_id=1, org_id=2)
    print(f"Result: {user}  # Should be None - cross-org access prevented!")

    print("\n--- Get all users in org 1 ---")
    users = queries.get_users_by_org(session, org_id=1)
    print(f"Found {len(users)} users:")
    for u in users:
        print(f"  - {u.username} ({u.email})")

    print("\n--- Get all posts in org 1 ---")
    posts = queries.get_posts_by_org(session, org_id=1)
    print(f"Found {len(posts)} posts:")
    for p in posts:
        print(f"  - {p.title} by user #{p.author_id}")


def demo_relationship_queries(session):
    """Demonstrate relationship queries with eager loading."""
    print("\n" + "=" * 70)
    print("2. RELATIONSHIP QUERIES (JOINS & EAGER LOADING)")
    print("=" * 70)

    print("\n--- Get user with posts (eager loaded) ---")
    user = queries.get_user_with_posts(session, user_id=1, org_id=1)
    print(f"User: {user.username}")
    print(f"Posts ({len(user.posts)}):")
    for post in user.posts:
        print(f"  - {post.title}")

    print("\n--- Get post with comments (eager loaded) ---")
    post = queries.get_post_with_comments(session, post_id=1, org_id=1)
    print(f"Post: {post.title}")
    print(f"Comments ({len(post.comments)}):")
    for comment in post.comments:
        print(f"  - {comment.content[:50]}...")

    print("\n--- Get post with tags (many-to-many, eager loaded) ---")
    post = queries.get_post_with_tags(session, post_id=2, org_id=1)
    print(f"Post: {post.title}")
    print(f"Tags ({len(post.tags)}):")
    for tag in post.tags:
        print(f"  - {tag.name}")


def demo_search_functionality(session):
    """Demonstrate search functionality."""
    print("\n" + "=" * 70)
    print("3. SEARCH FUNCTIONALITY")
    print("=" * 70)

    print("\n--- Search posts by title: 'python' ---")
    posts = queries.search_posts_by_title(session, query="python", org_id=1)
    print(f"Found {len(posts)} posts:")
    for p in posts:
        print(f"  - {p.title}")

    print("\n--- Search posts by content: 'test' ---")
    posts = queries.search_posts_by_content(session, query="test", org_id=1)
    print(f"Found {len(posts)} posts:")
    for p in posts:
        print(f"  - {p.title}")

    print("\n--- Search users by username: 'ali' ---")
    users = queries.search_users_by_username(session, query="ali", org_id=1)
    print(f"Found {len(users)} users:")
    for u in users:
        print(f"  - {u.username}")

    print("\n--- Security: Search in org 1 doesn't find org 2 data ---")
    posts = queries.search_posts_by_title(session, query="docker", org_id=1)
    print(f"Found {len(posts)} posts (should be 0 - Docker post is in org 2)")


def demo_analytics(session):
    """Demonstrate analytics and aggregations."""
    print("\n" + "=" * 70)
    print("4. ANALYTICS & AGGREGATIONS")
    print("=" * 70)

    print("\n--- Post count by user (GROUP BY) ---")
    results = queries.get_post_count_by_user(session, org_id=1)
    print("User -> Post Count:")
    for username, count in results:
        print(f"  {username}: {count} posts")

    print("\n--- Comment count by post (GROUP BY) ---")
    results = queries.get_comment_count_by_post(session, org_id=1)
    print("Post -> Comment Count:")
    for title, count in results:
        print(f"  {title}: {count} comments")

    print("\n--- User activity stats ---")
    stats = queries.get_user_activity_stats(session, user_id=1, org_id=1)
    print(f"User: {stats['username']}")
    print(f"  Posts: {stats['post_count']}")
    print(f"  Comments: {stats['comment_count']}")

    print("\n--- Top commenters (ORDER BY count DESC) ---")
    results = queries.get_top_commenters(session, org_id=1, limit=5)
    print("Top commenters:")
    for username, count in results:
        print(f"  {username}: {count} comments")


def demo_pagination(session):
    """Demonstrate pagination and sorting."""
    print("\n" + "=" * 70)
    print("5. PAGINATION & SORTING")
    print("=" * 70)

    print("\n--- Get posts paginated (page 1, 2 per page) ---")
    result = queries.get_posts_paginated(session, org_id=1, page=1, per_page=2)
    print(f"Page {result['page']} of {result['total_pages']} (total: {result['total_count']})")
    print("Posts:")
    for post in result['items']:
        print(f"  - {post.title}")

    print("\n--- Get posts paginated (page 2) ---")
    result = queries.get_posts_paginated(session, org_id=1, page=2, per_page=2)
    print(f"Page {result['page']} of {result['total_pages']}")
    print("Posts:")
    for post in result['items']:
        print(f"  - {post.title}")

    print("\n--- Sort by title (ascending) ---")
    result = queries.get_posts_paginated(
        session, org_id=1, page=1, per_page=10, sort_by="title", order="asc"
    )
    print("Posts (alphabetically):")
    for post in result['items']:
        print(f"  - {post.title}")

    print("\n--- Sort by view_count (descending) ---")
    result = queries.get_posts_paginated(
        session, org_id=1, page=1, per_page=10, sort_by="view_count", order="desc"
    )
    print("Posts (most viewed first):")
    for post in result['items']:
        print(f"  - {post.title} ({post.view_count} views)")


def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print("DATABASE QUERY FUNCTIONS DEMO")
    print("Implemented via Test-Driven Development (TDD)")
    print("=" * 70)

    session = setup_demo_database()

    try:
        demo_multi_tenant_security(session)
        demo_relationship_queries(session)
        demo_search_functionality(session)
        demo_analytics(session)
        demo_pagination(session)

        print("\n" + "=" * 70)
        print("DEMO COMPLETE!")
        print("=" * 70)
        print("\nAll query patterns demonstrated successfully.")
        print("Key features:")
        print("  - Multi-tenant security (org_id isolation)")
        print("  - Eager loading (no N+1 queries)")
        print("  - Full-text search (case-insensitive)")
        print("  - Analytics with GROUP BY and aggregations")
        print("  - Pagination with flexible sorting")
        print("\nAll queries are production-ready and fully tested.")

    finally:
        session.close()


if __name__ == "__main__":
    main()
