"""
Interactive demo showing all query patterns.

Demonstrates:
1. Multi-tenant filtering
2. Relationship queries (JOINs)
3. Search functionality
4. Analytics & aggregations
5. Pagination & sorting
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base
from queries import *
from seed_database import seed_database


def print_section(title):
    """Print a section header."""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def demo_multi_tenant_filtering(session):
    """Demonstrate multi-tenant filtering."""
    print_section("1. Multi-Tenant Filtering (org_id security)")

    print("Get user by ID (org_id=1):")
    user = get_user_by_id(session, 1, 1)
    print(f"  {user}")

    print("\nAttempt to access user from different org (should return None):")
    user_wrong_org = get_user_by_id(session, 1, 2)
    print(f"  Result: {user_wrong_org}")

    print("\nGet all users in org 1:")
    users = get_users_by_org(session, 1, limit=10)
    for user in users:
        print(f"  - {user.username} (org_id={user.org_id})")

    print("\nGet all posts in org 1:")
    posts = get_posts_by_org(session, 1, limit=10)
    for post in posts:
        print(f"  - {post.title} (org_id={post.org_id})")


def demo_relationship_queries(session):
    """Demonstrate relationship queries with eager loading."""
    print_section("2. Relationship Queries (JOINs, eager loading)")

    print("Get user with their posts (eager loaded):")
    user = get_user_with_posts(session, 1, 1)
    if user:
        print(f"  User: {user.username}")
        print(f"  Posts ({len(user.posts)}):")
        for post in user.posts:
            print(f"    - {post.title}")

    print("\nGet post with comments (eager loaded):")
    post = get_post_with_comments(session, 1, 1)
    if post:
        print(f"  Post: {post.title}")
        print(f"  Comments ({len(post.comments)}):")
        for comment in post.comments:
            print(f"    - {comment.author.username}: {comment.content[:50]}...")

    print("\nGet post with tags (many-to-many):")
    post = get_post_with_tags(session, 1, 1)
    if post:
        print(f"  Post: {post.title}")
        print(f"  Tags ({len(post.tags)}):")
        for tag in post.tags:
            print(f"    - {tag.name}")

    print("\nGet post with full details (all relationships):")
    post = get_post_with_full_details(session, 2, 1)
    if post:
        print(f"  Post: {post.title}")
        print(f"  Author: {post.author.username}")
        print(f"  Comments: {len(post.comments)}")
        print(f"  Tags: {len(post.tags)}")


def demo_search_functionality(session):
    """Demonstrate search functionality."""
    print_section("3. Search Functionality")

    print("Search posts by title (query='python'):")
    results = search_posts_by_title(session, "python", 1)
    for post in results:
        print(f"  - {post.title}")

    print("\nSearch posts by content (query='programming'):")
    results = search_posts_by_content(session, "programming", 1)
    for post in results:
        print(f"  - {post.title}")

    print("\nSearch posts by title OR content (query='sqlalchemy'):")
    results = search_posts_by_title_or_content(session, "sqlalchemy", 1)
    for post in results:
        print(f"  - {post.title}")

    print("\nSearch users by username (query='alice'):")
    results = search_users_by_username(session, "alice", 1)
    for user in results:
        print(f"  - {user.username}")


def demo_analytics_aggregations(session):
    """Demonstrate analytics and aggregations."""
    print_section("4. Analytics & Aggregations")

    print("Post count by user:")
    results = get_post_count_by_user(session, 1)
    for username, count in results:
        print(f"  - {username}: {count} posts")

    print("\nComment count by post:")
    results = get_comment_count_by_post(session, 1)
    for title, count in results:
        print(f"  - {title}: {count} comments")

    print("\nUser activity stats (user_id=1):")
    stats = get_user_activity_stats(session, 1, 1)
    print(f"  - Posts: {stats['posts']}")
    print(f"  - Comments: {stats['comments']}")

    print("\nTop commenters:")
    results = get_top_commenters(session, 1, limit=5)
    for username, count in results:
        print(f"  - {username}: {count} comments")

    print("\nOrganization statistics (org_id=1):")
    stats = get_org_statistics(session, 1)
    print(f"  - Users: {stats['users']}")
    print(f"  - Posts: {stats['posts']}")
    print(f"  - Comments: {stats['comments']}")
    print(f"  - Tags: {stats['tags']}")


def demo_pagination_sorting(session):
    """Demonstrate pagination and sorting."""
    print_section("5. Pagination & Sorting")

    print("Posts paginated (page=1, per_page=2, sort by created_at desc):")
    result = get_posts_paginated(session, 1, page=1, per_page=2)
    print(f"  Total: {result['total_count']} posts")
    print(f"  Page: {result['page']}/{result['total_pages']}")
    print(f"  Items on this page:")
    for post in result['items']:
        print(f"    - {post.title}")

    print("\nPosts paginated (page=2, per_page=2):")
    result = get_posts_paginated(session, 1, page=2, per_page=2)
    print(f"  Page: {result['page']}/{result['total_pages']}")
    print(f"  Items on this page:")
    for post in result['items']:
        print(f"    - {post.title}")

    print("\nPosts sorted by title (ascending):")
    result = get_posts_paginated(session, 1, sort_by='title', order='asc', per_page=10)
    for post in result['items']:
        print(f"    - {post.title}")

    print("\nUsers paginated (sort by username):")
    result = get_users_paginated(session, 1, sort_by='username', order='asc')
    for user in result['items']:
        print(f"    - {user.username}")


def main():
    """Run the complete demo."""
    # Setup database
    print("Setting up database with sample data...")
    engine = create_engine("sqlite:///demo_blog.db")
    Base.metadata.drop_all(engine)
    seed_database("sqlite:///demo_blog.db")

    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Run all demos
        demo_multi_tenant_filtering(session)
        demo_relationship_queries(session)
        demo_search_functionality(session)
        demo_analytics_aggregations(session)
        demo_pagination_sorting(session)

        print_section("Demo Complete!")
        print("All query patterns demonstrated successfully.")
        print("\nKey takeaways:")
        print("  - All queries enforce org_id filtering (multi-tenant security)")
        print("  - Relationship queries use eager loading (no N+1 queries)")
        print("  - Search supports case-insensitive partial matches")
        print("  - Analytics use efficient aggregations (COUNT, GROUP BY)")
        print("  - Pagination supports flexible sorting and page sizes")

    finally:
        session.close()


if __name__ == "__main__":
    main()
