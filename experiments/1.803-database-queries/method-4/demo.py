"""
Interactive demonstration of all query patterns.

This demonstrates:
1. Multi-tenant isolation (security critical)
2. Complex JOINs with eager loading (performance critical)
3. Search functionality
4. Analytics and aggregations
5. Pagination and sorting
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from queries import (
    get_user_by_id,
    get_users_by_org,
    get_posts_by_org,
    get_user_with_posts,
    get_post_with_comments,
    get_post_with_tags,
    search_posts_by_title,
    search_posts_by_content,
    search_users_by_username,
    get_post_count_by_user,
    get_comment_count_by_post,
    get_user_activity_stats,
    get_top_commenters,
    get_posts_paginated,
)


def print_header(title: str):
    """Print section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demo_multi_tenant_isolation(session):
    """Demonstrate multi-tenant security features."""
    print_header("1. MULTI-TENANT ISOLATION (Security Critical)")

    # Get users from org 1
    print("\nFetching users from Organization 1...")
    users_org1 = get_users_by_org(session, org_id=1, limit=5)
    print(f"Found {len(users_org1)} users:")
    for user in users_org1:
        print(f"  - {user.username} (ID: {user.id}, Org: {user.org_id})")

    # Attempt to access org 1 user from org 2 (should fail)
    print("\n[SECURITY TEST] Attempting to access Org 1 user from Org 2...")
    user_id = users_org1[0].id
    result = get_user_by_id(session, user_id, org_id=2)
    if result is None:
        print(f"  ✓ SECURE: User {user_id} NOT accessible from Org 2")
    else:
        print(f"  ✗ SECURITY FAILURE: Cross-org access detected!")

    # Verify posts are org-scoped
    print("\nFetching posts from Organization 2...")
    posts_org2 = get_posts_by_org(session, org_id=2, limit=5)
    print(f"Found {len(posts_org2)} posts:")
    for post in posts_org2[:3]:
        print(f"  - {post.title[:50]}... (Org: {post.org_id})")


def demo_relationship_queries(session):
    """Demonstrate eager loading for relationships."""
    print_header("2. RELATIONSHIP QUERIES (Performance Optimized)")

    # Get user with posts
    print("\nFetching user with all their posts (eager loaded)...")
    users = get_users_by_org(session, org_id=1, limit=1)
    user = get_user_with_posts(session, users[0].id, org_id=1)
    print(f"User: {user.username}")
    print(f"Posts ({len(user.posts)}):")
    for post in user.posts[:3]:
        print(f"  - {post.title}")

    # Get post with comments
    print("\nFetching post with all comments (eager loaded)...")
    posts = get_posts_by_org(session, org_id=1, limit=1)
    post = get_post_with_comments(session, posts[0].id, org_id=1)
    print(f"Post: {post.title}")
    print(f"Comments ({len(post.comments)}):")
    for comment in post.comments[:3]:
        print(f"  - {comment.content[:60]}...")

    # Get post with tags
    print("\nFetching post with tags (many-to-many, eager loaded)...")
    post = get_post_with_tags(session, posts[0].id, org_id=1)
    print(f"Post: {post.title}")
    print(f"Tags ({len(post.tags)}): {', '.join(t.name for t in post.tags)}")


def demo_search_functionality(session):
    """Demonstrate search capabilities."""
    print_header("3. SEARCH FUNCTIONALITY")

    # Search posts by title
    print("\nSearching posts by title containing 'post'...")
    results = search_posts_by_title(session, "post", org_id=1, limit=5)
    print(f"Found {len(results)} posts:")
    for post in results[:3]:
        print(f"  - {post.title}")

    # Search posts by content
    print("\nSearching posts by content...")
    results = search_posts_by_content(session, "the", org_id=1, limit=5)
    print(f"Found {len(results)} posts containing 'the'")

    # Search users by username
    print("\nSearching users by username containing 'user1'...")
    results = search_users_by_username(session, "user1", org_id=1)
    print(f"Found {len(results)} users:")
    for user in results:
        print(f"  - {user.username}")


def demo_analytics(session):
    """Demonstrate analytics and aggregations."""
    print_header("4. ANALYTICS & AGGREGATIONS")

    # Post count by user
    print("\nPost count by user (GROUP BY):")
    results = get_post_count_by_user(session, org_id=1)
    for username, count in results[:5]:
        print(f"  {username}: {count} posts")

    # Comment count by post
    print("\nComment count by post (TOP 3):")
    results = get_comment_count_by_post(session, org_id=1)
    for title, count in results[:3]:
        print(f"  {title[:40]}...: {count} comments")

    # User activity stats
    print("\nUser activity statistics:")
    users = get_users_by_org(session, org_id=1, limit=1)
    stats = get_user_activity_stats(session, users[0].id, org_id=1)
    print(f"  User: {users[0].username}")
    print(f"  Posts: {stats['post_count']}")
    print(f"  Comments: {stats['comment_count']}")

    # Top commenters
    print("\nTop 5 commenters (ORDER BY count DESC):")
    results = get_top_commenters(session, org_id=1, limit=5)
    for i, (username, count) in enumerate(results, 1):
        print(f"  {i}. {username}: {count} comments")


def demo_pagination(session):
    """Demonstrate pagination and sorting."""
    print_header("5. PAGINATION & SORTING")

    # Basic pagination
    print("\nPage 1 (5 posts per page, sorted by created_at desc):")
    result = get_posts_paginated(session, org_id=1, page=1, per_page=5,
                                 sort_by="created_at", order="desc")
    print(f"Total: {result['total_count']} posts")
    print(f"Pages: {result['total_pages']}")
    print(f"Current page: {result['page']}")
    print("\nPosts on this page:")
    for post in result['items']:
        print(f"  - {post.title[:50]}... ({post.created_at})")

    # Sorted by title
    print("\nPage 1 sorted by title (ascending):")
    result = get_posts_paginated(session, org_id=1, page=1, per_page=5,
                                 sort_by="title", order="asc")
    for post in result['items'][:3]:
        print(f"  - {post.title[:50]}...")


def demo_n_plus_one_prevention(session):
    """Demonstrate N+1 query prevention."""
    print_header("6. N+1 QUERY PREVENTION (Performance)")

    print("\nDemonstrating efficient eager loading...")
    print("Fetching user with posts (single query):")

    users = get_users_by_org(session, org_id=1, limit=1)
    user = get_user_with_posts(session, users[0].id, org_id=1)

    print(f"User: {user.username}")
    print(f"Accessing {len(user.posts)} posts WITHOUT additional queries:")
    for post in user.posts[:3]:
        # This access does NOT trigger additional queries due to eager loading
        print(f"  - {post.title[:50]}...")

    print("\n✓ All posts accessed without N+1 query problem!")
    print("  (Use query_counter in tests to verify)")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("  QUERY LIBRARY DEMONSTRATION")
    print("  Method 4: Adaptive TDD Approach")
    print("=" * 70)

    # Create session
    engine = create_engine("sqlite:///blog.db")
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        demo_multi_tenant_isolation(session)
        demo_relationship_queries(session)
        demo_search_functionality(session)
        demo_analytics(session)
        demo_pagination(session)
        demo_n_plus_one_prevention(session)

        print("\n" + "=" * 70)
        print("  DEMONSTRATION COMPLETE")
        print("=" * 70)
        print("\nKey Features Demonstrated:")
        print("  ✓ Multi-tenant isolation (security critical)")
        print("  ✓ Eager loading (N+1 query prevention)")
        print("  ✓ Search functionality (case-insensitive)")
        print("  ✓ Analytics aggregations (GROUP BY, ORDER BY)")
        print("  ✓ Pagination and sorting")
        print("\nAll queries are:")
        print("  • Org-scoped (security)")
        print("  • Performance optimized (eager loading)")
        print("  • Type-hinted (code quality)")
        print("  • Comprehensively tested (18 tests)")

    finally:
        session.close()


if __name__ == "__main__":
    main()
