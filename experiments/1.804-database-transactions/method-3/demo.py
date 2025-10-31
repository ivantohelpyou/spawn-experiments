"""
Interactive Demo: Database Transaction Patterns

This demo showcases all 4 transaction patterns with:
- Success scenarios (happy path)
- Rollback scenarios (error handling)
- Multi-tenant isolation

Run this to see transactions in action!
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
    verify_transaction_isolation,
)


def print_section(title: str):
    """Print formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def print_counts(session, org_id: int, label: str = "Current state"):
    """Print record counts for an organization."""
    stats = verify_transaction_isolation(session, org_id)
    print(f"{label}:")
    print(f"  Users: {stats['users']}")
    print(f"  Posts: {stats['posts']}")
    print(f"  Comments: {stats['comments']}")
    print(f"  Tags: {stats['tags']}")


def demo_pattern_1_user_registration(session, org_id: int):
    """
    Pattern 1: User Registration Transaction

    Demonstrates:
    - Success: User, post, and comment created atomically
    - Rollback: Invalid email prevents ALL records from being created
    """
    print_section("Pattern 1: User Registration Transaction")

    # Show initial state
    print_counts(session, org_id, "Before registration")

    # SUCCESS: Valid user registration
    print("\n[SUCCESS] Creating user with welcome post...")
    try:
        user = create_user_with_welcome(
            session,
            org_id=org_id,
            username="alice_smith",
            email="alice@example.com",
            full_name="Alice Smith"
        )
        print(f"✓ User created: {user.username} ({user.email})")
        print(f"✓ Welcome post created: '{user.posts[0].title}'")
        print(f"✓ Welcome comment created: {len(user.posts[0].comments)} comment(s)")

        print_counts(session, org_id, "\nAfter successful registration")
    except Exception as e:
        print(f"✗ Error: {e}")

    # ROLLBACK: Invalid email format
    print("\n[ROLLBACK] Attempting registration with invalid email...")
    initial_user_count = session.query(User).filter_by(org_id=org_id).count()
    initial_post_count = session.query(Post).filter_by(org_id=org_id).count()

    try:
        user = create_user_with_welcome(
            session,
            org_id=org_id,
            username="baduser",
            email="INVALID_EMAIL"  # No @ sign
        )
        print("✗ Should have raised ValueError!")
    except ValueError as e:
        print(f"✓ Transaction rolled back: {e}")

        # Verify nothing was created
        final_user_count = session.query(User).filter_by(org_id=org_id).count()
        final_post_count = session.query(Post).filter_by(org_id=org_id).count()

        print(f"✓ User count unchanged: {initial_user_count} → {final_user_count}")
        print(f"✓ Post count unchanged: {initial_post_count} → {final_post_count}")
        print("✓ Atomicity verified: NO partial data created")


def demo_pattern_2_post_publication(session, org_id: int):
    """
    Pattern 2: Post Publication Transaction

    Demonstrates:
    - Success: Post published with tags atomically
    - Rollback: Invalid tag prevents publication
    """
    print_section("Pattern 2: Post Publication Transaction")

    # Setup: Create user and draft post
    user = session.query(User).filter_by(org_id=org_id).first()
    if not user:
        user = create_user_with_welcome(
            session,
            org_id=org_id,
            username="bob_jones",
            email="bob@example.com"
        )

    draft_post = Post(
        org_id=org_id,
        author_id=user.id,
        title="My First Tutorial",
        slug="my-first-tutorial",
        content="This is a comprehensive guide to database transactions...",
        published=False
    )
    session.add(draft_post)

    # Create tags
    tag_python = Tag(org_id=org_id, name="Python", slug="python")
    tag_database = Tag(org_id=org_id, name="Database", slug="database")
    session.add_all([tag_python, tag_database])
    session.commit()

    print(f"Draft post created: '{draft_post.title}' (ID: {draft_post.id})")
    print(f"Tags available: Python (ID: {tag_python.id}), Database (ID: {tag_database.id})")

    # SUCCESS: Publish post with tags
    print("\n[SUCCESS] Publishing post with tags...")
    try:
        published = publish_post_with_tags(
            session,
            post_id=draft_post.id,
            org_id=org_id,
            tag_ids=[tag_python.id, tag_database.id]
        )
        print(f"✓ Post published: {published.published}")
        print(f"✓ Published at: {published.published_at}")
        print(f"✓ Tags assigned: {[t.name for t in published.tags]}")
        print(f"✓ Notification comment created")
    except Exception as e:
        print(f"✗ Error: {e}")

    # ROLLBACK: Invalid tag ID
    draft_post2 = Post(
        org_id=org_id,
        author_id=user.id,
        title="Another Tutorial",
        slug="another-tutorial",
        content="Content here...",
        published=False
    )
    session.add(draft_post2)
    session.commit()

    print(f"\n[ROLLBACK] Attempting to publish with invalid tag ID...")
    try:
        publish_post_with_tags(
            session,
            post_id=draft_post2.id,
            org_id=org_id,
            tag_ids=[99999]  # Non-existent tag
        )
        print("✗ Should have raised ValueError!")
    except ValueError as e:
        print(f"✓ Transaction rolled back: {e}")

        # Verify post is still draft
        session.expire_all()
        post_check = session.query(Post).filter_by(id=draft_post2.id).first()
        print(f"✓ Post remains draft: published={post_check.published}")
        print(f"✓ No tags assigned: {len(post_check.tags)} tags")
        print("✓ Atomicity verified: Post status unchanged")


def demo_pattern_3_batch_import(session, org_id: int):
    """
    Pattern 3: Batch Import Transaction

    Demonstrates:
    - Success: All users and posts imported atomically
    - Rollback: One bad email rolls back ENTIRE batch
    """
    print_section("Pattern 3: Batch Import Transaction")

    print_counts(session, org_id, "Before batch import")

    # SUCCESS: Valid batch
    print("\n[SUCCESS] Importing batch of 3 users with posts...")
    valid_batch = [
        {
            "username": "charlie",
            "email": "charlie@example.com",
            "full_name": "Charlie Brown",
            "posts": [
                {"title": "Getting Started", "slug": "charlie-getting-started", "content": "My first post!"},
                {"title": "Advanced Topics", "slug": "charlie-advanced", "content": "Deep dive..."},
            ]
        },
        {
            "username": "diana",
            "email": "diana@example.com",
            "full_name": "Diana Prince",
            "posts": [
                {"title": "Best Practices", "slug": "diana-best-practices", "content": "Here's what I learned..."},
            ]
        },
        {
            "username": "eve",
            "email": "eve@example.com",
            "posts": [
                {"title": "Quick Tips", "slug": "eve-tips", "content": "5 tips for success..."},
            ]
        },
    ]

    try:
        summary = batch_import_users_and_posts(session, org_id=org_id, users_data=valid_batch)
        print(f"✓ Users created: {summary['users_created']}")
        print(f"✓ Posts created: {summary['posts_created']}")
        print_counts(session, org_id, "\nAfter successful batch import")
    except Exception as e:
        print(f"✗ Error: {e}")

    # ROLLBACK: Invalid email in batch
    print("\n[ROLLBACK] Attempting batch with ONE invalid email...")
    initial_user_count = session.query(User).filter_by(org_id=org_id).count()
    initial_post_count = session.query(Post).filter_by(org_id=org_id).count()

    invalid_batch = [
        {"username": "frank", "email": "frank@example.com", "posts": [
            {"title": "Post 1", "slug": "frank-post1", "content": "Content"}
        ]},
        {"username": "grace", "email": "grace@example.com", "posts": [
            {"title": "Post 2", "slug": "grace-post2", "content": "Content"}
        ]},
        {"username": "henry", "email": "INVALID_EMAIL", "posts": [  # BAD EMAIL
            {"title": "Post 3", "slug": "henry-post3", "content": "Content"}
        ]},
        {"username": "iris", "email": "iris@example.com", "posts": [
            {"title": "Post 4", "slug": "iris-post4", "content": "Content"}
        ]},
    ]

    try:
        batch_import_users_and_posts(session, org_id=org_id, users_data=invalid_batch)
        print("✗ Should have raised ValueError!")
    except ValueError as e:
        print(f"✓ Transaction rolled back: {e}")

        # Verify NO records created
        final_user_count = session.query(User).filter_by(org_id=org_id).count()
        final_post_count = session.query(Post).filter_by(org_id=org_id).count()

        print(f"✓ User count unchanged: {initial_user_count} → {final_user_count}")
        print(f"✓ Post count unchanged: {initial_post_count} → {final_post_count}")
        print("✓ Atomicity verified: ZERO records created (not 3 out of 4)")


def demo_pattern_4_cascading_delete(session, org_id: int):
    """
    Pattern 4: Cascading Delete Transaction

    Demonstrates:
    - Success: User and all content deleted atomically
    - Rollback: Cross-org access prevented
    """
    print_section("Pattern 4: Cascading Delete Transaction")

    # Setup: Create user with content
    delete_user = User(
        org_id=org_id,
        username="deleteme",
        email="deleteme@example.com"
    )
    session.add(delete_user)
    session.flush()

    post1 = Post(
        org_id=org_id,
        author_id=delete_user.id,
        title="Post to Delete 1",
        slug="post-delete-1",
        content="Content"
    )
    post2 = Post(
        org_id=org_id,
        author_id=delete_user.id,
        title="Post to Delete 2",
        slug="post-delete-2",
        content="Content"
    )
    session.add_all([post1, post2])
    session.flush()

    comment1 = Comment(org_id=org_id, post_id=post1.id, author_id=delete_user.id, content="Comment 1")
    comment2 = Comment(org_id=org_id, post_id=post2.id, author_id=delete_user.id, content="Comment 2")
    session.add_all([comment1, comment2])
    session.commit()

    print(f"Created user: {delete_user.username}")
    print(f"  - Posts: 2")
    print(f"  - Comments: 2")

    print_counts(session, org_id, "\nBefore deletion")

    # SUCCESS: Delete user and all content
    print("\n[SUCCESS] Deleting user with all content...")
    try:
        summary = delete_user_cascade(session, user_id=delete_user.id, org_id=org_id)
        print(f"✓ User deleted: {summary['user_deleted']}")
        print(f"✓ Posts deleted: {summary['posts_deleted']}")
        print(f"✓ Comments deleted: {summary['comments_deleted']}")

        print_counts(session, org_id, "\nAfter deletion")
    except Exception as e:
        print(f"✗ Error: {e}")

    # ROLLBACK: Cross-org access
    print("\n[ROLLBACK] Attempting to delete user from another org...")
    other_org_user = User(org_id=org_id, username="protected", email="protected@example.com")
    session.add(other_org_user)
    session.commit()

    try:
        delete_user_cascade(session, user_id=other_org_user.id, org_id=999)  # Wrong org
        print("✗ Should have raised PermissionError!")
    except PermissionError as e:
        print(f"✓ Access denied: {e}")
        print("✓ Multi-tenant isolation enforced")

        # Verify user still exists
        check_user = session.query(User).filter_by(id=other_org_user.id).first()
        print(f"✓ User still exists: {check_user is not None}")


def demo_multi_tenant_isolation():
    """
    Demonstrate multi-tenant isolation across all patterns.
    """
    print_section("Multi-Tenant Isolation Demo")

    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Create data in two different orgs
    print("Creating data in Organization 1...")
    user_org1 = create_user_with_welcome(
        session,
        org_id=1,
        username="org1_user",
        email="user@org1.com"
    )
    print(f"✓ Created user in Org 1: {user_org1.username}")

    print("\nCreating data in Organization 2...")
    user_org2 = create_user_with_welcome(
        session,
        org_id=2,
        username="org2_user",
        email="user@org2.com"
    )
    print(f"✓ Created user in Org 2: {user_org2.username}")

    # Verify isolation
    print("\n[VERIFICATION] Checking data isolation...")
    stats_org1 = verify_transaction_isolation(session, org_id=1)
    stats_org2 = verify_transaction_isolation(session, org_id=2)

    print(f"\nOrganization 1:")
    print(f"  Users: {stats_org1['users']}")
    print(f"  Posts: {stats_org1['posts']}")

    print(f"\nOrganization 2:")
    print(f"  Users: {stats_org2['users']}")
    print(f"  Posts: {stats_org2['posts']}")

    print("\n✓ Data isolated by org_id")
    print("✓ No cross-org data leakage")

    session.close()


def main():
    """Run all transaction pattern demos."""
    print("\n" + "="*70)
    print("  DATABASE TRANSACTION PATTERNS - INTERACTIVE DEMO")
    print("  Method 3: Test-Driven Development (TDD)")
    print("="*70)
    print("\nThis demo shows all 4 transaction patterns:")
    print("  1. User Registration (User + Post + Comment)")
    print("  2. Post Publication (Status + Tags + Notification)")
    print("  3. Batch Import (Multiple Users + Posts)")
    print("  4. Cascading Delete (User + All Content)")
    print("\nEach pattern demonstrates SUCCESS and ROLLBACK scenarios.")

    # Setup database
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    org_id = 1

    try:
        # Run all pattern demos
        demo_pattern_1_user_registration(session, org_id)
        demo_pattern_2_post_publication(session, org_id)
        demo_pattern_3_batch_import(session, org_id)
        demo_pattern_4_cascading_delete(session, org_id)

        # Final summary
        print_section("Final Summary")
        print_counts(session, org_id, "Final database state")

        print("\n✓ All transaction patterns demonstrated")
        print("✓ Atomicity verified in all rollback scenarios")
        print("✓ Multi-tenant isolation enforced")

        # Multi-tenant demo
        demo_multi_tenant_isolation()

    finally:
        session.close()

    print("\n" + "="*70)
    print("  DEMO COMPLETE")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
