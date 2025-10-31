"""
Interactive Demo: Database Transaction Patterns (Method 4 - Adaptive TDD)

This demo showcases all 4 transaction patterns with rollback scenarios:
1. User Registration Transaction
2. Post Publication Transaction
3. Batch Import Transaction
4. Cascading Delete Transaction

Run this script to see atomicity guarantees in action.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from models import Base, User, Post, Comment, Tag, generate_slug
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
    get_transaction_stats,
    ValidationError,
    TransactionError,
    PermissionError,
)


def print_header(title: str):
    """Print a formatted header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_stats(session, org_id: int, label: str = "Stats"):
    """Print current database statistics."""
    stats = get_transaction_stats(session, org_id)
    print(f"\n{label}:")
    print(f"  Users: {stats['users']}, Posts: {stats['posts']}, "
          f"Comments: {stats['comments']}, Tags: {stats['tags']}")


def setup_database():
    """Create database and return engine and session."""
    engine = create_engine("sqlite:///demo_transactions.db", echo=False)
    Base.metadata.drop_all(engine)  # Clean slate
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # Create some tags for demos
    tags = [
        Tag(org_id=1, name="Python", slug="python"),
        Tag(org_id=1, name="Database", slug="database"),
        Tag(org_id=1, name="Testing", slug="testing"),
        Tag(org_id=2, name="JavaScript", slug="javascript"),
    ]
    for tag in tags:
        session.add(tag)
    session.commit()

    return engine, session


def demo_1_user_registration(session):
    """Demo 1: User Registration Transaction."""
    print_header("DEMO 1: User Registration Transaction")

    print("\nPattern: Atomic user creation with welcome post and comment")
    print("CRITICAL: All-or-nothing - no partial user creation")

    print("\n--- Test 1a: Successful Registration ---")
    print_stats(session, org_id=1, label="Before")

    user = create_user_with_welcome(
        session=session,
        org_id=1,
        username="alice",
        email="alice@example.com",
        full_name="Alice Anderson"
    )

    print(f"\nCreated user: {user}")
    print(f"  - User ID: {user.id}")
    print(f"  - Posts: {len(user.posts)}")
    print(f"  - Comments: {len(user.comments)}")
    print_stats(session, org_id=1, label="After")

    print("\n--- Test 1b: ROLLBACK on Invalid Email ---")
    print("Attempting to create user with invalid email...")
    print_stats(session, org_id=1, label="Before")

    try:
        create_user_with_welcome(
            session=session,
            org_id=1,
            username="bob",
            email="INVALID_EMAIL"  # No @ symbol
        )
        print("ERROR: Should have failed!")
    except (ValidationError, TransactionError) as e:
        print(f"✓ Transaction rolled back: {e}")

    print_stats(session, org_id=1, label="After (unchanged)")

    print("\n--- Test 1c: ROLLBACK on Duplicate Username ---")
    print("Attempting to create user with duplicate username...")

    try:
        create_user_with_welcome(
            session=session,
            org_id=1,
            username="alice",  # Already exists!
            email="different@example.com"
        )
        print("ERROR: Should have failed!")
    except (IntegrityError, TransactionError) as e:
        print(f"✓ Transaction rolled back: Duplicate username detected")

    print_stats(session, org_id=1, label="After (unchanged)")


def demo_2_post_publication(session):
    """Demo 2: Post Publication Transaction."""
    print_header("DEMO 2: Post Publication Transaction")

    print("\nPattern: Atomic post publishing with tag assignment")
    print("CRITICAL: If tags invalid, post stays draft (no partial publish)")

    # Create a draft post
    user = session.query(User).filter_by(username="alice").first()
    draft_post = Post(
        org_id=1,
        author_id=user.id,
        title="My Database Journey",
        slug="my-database-journey",
        content="Learning about ACID transactions...",
        published=False
    )
    session.add(draft_post)
    session.commit()

    print(f"\nCreated draft post: {draft_post.title} (published={draft_post.published})")

    print("\n--- Test 2a: Successful Publication ---")
    tags = session.query(Tag).filter_by(org_id=1).limit(2).all()
    tag_ids = [tag.id for tag in tags]
    print(f"Publishing with tags: {[tag.name for tag in tags]}")

    publish_post_with_tags(
        session=session,
        post_id=draft_post.id,
        org_id=1,
        tag_ids=tag_ids
    )

    session.expire(draft_post)  # Refresh from DB
    print(f"\n✓ Post published: {draft_post.title}")
    print(f"  - Published: {draft_post.published}")
    print(f"  - Tags: {[tag.name for tag in draft_post.tags]}")
    print(f"  - Published at: {draft_post.published_at}")

    print("\n--- Test 2b: ROLLBACK on Invalid Tags ---")
    # Create another draft
    draft_post2 = Post(
        org_id=1,
        author_id=user.id,
        title="Another Post",
        slug="another-post",
        content="More content...",
        published=False
    )
    session.add(draft_post2)
    session.commit()

    print(f"\nAttempting to publish with invalid tag IDs...")
    try:
        publish_post_with_tags(
            session=session,
            post_id=draft_post2.id,
            org_id=1,
            tag_ids=[999, 1000]  # Don't exist
        )
        print("ERROR: Should have failed!")
    except (ValidationError, TransactionError) as e:
        print(f"✓ Transaction rolled back: {e}")

    session.expire(draft_post2)
    print(f"  - Post still draft: {draft_post2.published == False}")

    print("\n--- Test 2c: SECURITY - Cannot Publish Cross-Org ---")
    try:
        publish_post_with_tags(
            session=session,
            post_id=draft_post2.id,
            org_id=2,  # Wrong org!
            tag_ids=[]
        )
        print("ERROR: Should have failed!")
    except (PermissionError, TransactionError) as e:
        print(f"✓ Security check passed: {e}")


def demo_3_batch_import(session):
    """Demo 3: Batch Import Transaction."""
    print_header("DEMO 3: Batch Import Transaction")

    print("\nPattern: All-or-nothing batch import")
    print("CRITICAL: If ANY user fails, ENTIRE batch rolls back")

    print("\n--- Test 3a: Successful Batch Import ---")
    users_data = [
        {"username": "charlie", "email": "charlie@example.com"},
        {"username": "diana", "email": "diana@example.com"},
        {"username": "eve", "email": "eve@example.com"},
    ]

    print(f"Importing {len(users_data)} users...")
    print_stats(session, org_id=1, label="Before")

    result = batch_import_users_and_posts(
        session=session,
        org_id=1,
        user_data_list=users_data
    )

    print(f"\n✓ Batch import successful:")
    print(f"  - Users created: {result['users_created']}")
    print(f"  - Posts created: {result['posts_created']}")
    print_stats(session, org_id=1, label="After")

    print("\n--- Test 3b: ROLLBACK on Single Invalid Email ---")
    print("Importing batch where row 3 has invalid email...")

    bad_batch = [
        {"username": "frank", "email": "frank@example.com"},
        {"username": "grace", "email": "grace@example.com"},
        {"username": "henry", "email": "INVALID_EMAIL"},  # Fails here!
        {"username": "iris", "email": "iris@example.com"},
        {"username": "jack", "email": "jack@example.com"},
    ]

    print_stats(session, org_id=1, label="Before")

    try:
        batch_import_users_and_posts(
            session=session,
            org_id=1,
            user_data_list=bad_batch
        )
        print("ERROR: Should have failed!")
    except (ValidationError, TransactionError) as e:
        print(f"\n✓ Transaction rolled back: Row 2 invalid email")
        print(f"  - Error: {e}")

    print_stats(session, org_id=1, label="After (unchanged - ZERO users from batch)")

    print("\n--- Test 3c: ROLLBACK on Duplicate in Batch ---")
    duplicate_batch = [
        {"username": "kevin", "email": "kevin@example.com"},
        {"username": "kevin", "email": "different@example.com"},  # Duplicate!
    ]

    try:
        batch_import_users_and_posts(
            session=session,
            org_id=1,
            user_data_list=duplicate_batch
        )
        print("ERROR: Should have failed!")
    except (ValidationError, TransactionError) as e:
        print(f"✓ Transaction rolled back: Duplicate username in batch")


def demo_4_cascading_delete(session):
    """Demo 4: Cascading Delete Transaction."""
    print_header("DEMO 4: Cascading Delete Transaction")

    print("\nPattern: Atomic cascading delete of user and all content")
    print("CRITICAL: All-or-nothing - no orphaned records")

    # Find a user to delete
    user = session.query(User).filter_by(username="charlie").first()
    if not user:
        print("User not found, skipping demo")
        return

    print(f"\n--- Test 4a: Successful Cascading Delete ---")
    print(f"Deleting user: {user.username} (ID={user.id})")
    print_stats(session, org_id=1, label="Before")

    posts_before = session.query(Post).filter_by(author_id=user.id).count()
    comments_before = session.query(Comment).filter_by(author_id=user.id).count()
    print(f"  - User has {posts_before} posts, {comments_before} comments")

    result = delete_user_cascade(
        session=session,
        user_id=user.id,
        org_id=1
    )

    print(f"\n✓ Cascading delete successful:")
    print(f"  - Posts deleted: {result['posts']}")
    print(f"  - Comments deleted: {result['comments']}")
    print(f"  - User deleted: {result['user']}")
    print_stats(session, org_id=1, label="After")

    print("\n--- Test 4b: ROLLBACK on Non-existent User ---")
    print("Attempting to delete non-existent user...")
    print_stats(session, org_id=1, label="Before")

    try:
        delete_user_cascade(
            session=session,
            user_id=999,  # Doesn't exist
            org_id=1
        )
        print("ERROR: Should have failed!")
    except (ValidationError, TransactionError) as e:
        print(f"✓ Transaction rolled back: {e}")

    print_stats(session, org_id=1, label="After (unchanged)")

    print("\n--- Test 4c: SECURITY - Cannot Delete Cross-Org ---")
    user = session.query(User).filter_by(org_id=1).first()
    if user:
        print(f"Attempting to delete org 1 user from org 2...")
        try:
            delete_user_cascade(
                session=session,
                user_id=user.id,
                org_id=2  # Wrong org!
            )
            print("ERROR: Should have failed!")
        except (PermissionError, TransactionError) as e:
            print(f"✓ Security check passed: {e}")


def main():
    """Run all demos."""
    print_header("DATABASE TRANSACTION PATTERNS - ADAPTIVE TDD METHOD 4")
    print("\nThis demo showcases ACID guarantees with atomic transactions.")
    print("Watch for ROLLBACK scenarios that prevent data corruption.")

    engine, session = setup_database()

    try:
        demo_1_user_registration(session)
        demo_2_post_publication(session)
        demo_3_batch_import(session)
        demo_4_cascading_delete(session)

        print_header("DEMO COMPLETE")
        print("\nAll transaction patterns demonstrated:")
        print("  ✓ Atomicity: All-or-nothing behavior")
        print("  ✓ Rollback Safety: Complete rollback on errors")
        print("  ✓ Multi-tenant Isolation: Cross-org protection")
        print("  ✓ Data Integrity: No partial commits or orphaned records")

        print("\nFinal database state:")
        print_stats(session, org_id=1, label="Organization 1")
        print_stats(session, org_id=2, label="Organization 2")

        print("\nDatabase saved to: demo_transactions.db")
        print("Explore with: sqlite3 demo_transactions.db")

    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    main()
