"""
Interactive Demo: Database Transaction Patterns

Demonstrates all 4 transaction patterns with real examples:
1. User registration with welcome content
2. Post publication with tags
3. Batch user/post import
4. Cascading user deletion
"""

from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, User, Post, Comment, Tag, PostTag
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
    get_database_counts,
    TransactionError,
    ValidationError
)


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_counts(session, label: str):
    """Print current database counts."""
    counts = get_database_counts(session)
    print(f"\n{label}:")
    for model, count in counts.items():
        print(f"  - {model.capitalize()}: {count}")


def demo_user_registration(session):
    """Demo: User Registration Transaction."""
    print_section("DEMO 1: User Registration Transaction")

    print("\nAtomically creating user with welcome post and comment...")
    print("Steps: Create User -> Create Welcome Post -> Create Welcome Comment")

    user = create_user_with_welcome(
        session,
        org_id=1,
        username="alice_wonder",
        email="alice@wonderland.com",
        full_name="Alice Wonderland",
        bio="Curious explorer of rabbit holes"
    )

    print(f"\n✓ User created: {user.username} (ID: {user.id})")
    print(f"  - Email: {user.email}")
    print(f"  - Full Name: {user.full_name}")
    print(f"  - Bio: {user.bio}")

    print(f"\n✓ Welcome post created: '{user.posts[0].title}'")
    print(f"  - Slug: {user.posts[0].slug}")
    print(f"  - Published: {user.posts[0].published}")
    print(f"  - Published at: {user.posts[0].published_at}")

    print(f"\n✓ Welcome comment created:")
    print(f"  - Content: '{user.posts[0].comments[0].content[:50]}...'")
    print(f"  - Approved: {user.posts[0].comments[0].is_approved}")

    print("\n🎯 Result: All 3 operations committed atomically!")

    # Demo rollback scenario
    print("\n\n--- Rollback Scenario ---")
    print("Attempting to create user with invalid email...")

    try:
        create_user_with_welcome(
            session,
            org_id=1,
            username="bob_builder",
            email="invalid-email",
        )
    except ValidationError as e:
        print(f"✗ Transaction rolled back: {e}")
        print("  - No user created")
        print("  - No post created")
        print("  - No comment created")
        print("\n🎯 Result: Complete rollback - database unchanged!")

    return user


def demo_post_publication(session, author):
    """Demo: Post Publication Transaction."""
    print_section("DEMO 2: Post Publication Transaction")

    # Create draft post
    print("\nCreating a draft post...")
    draft = Post(
        title="My Journey Through the Looking Glass",
        slug="journey-through-looking-glass",
        content="Today I discovered the most curious thing behind the mirror...",
        author_id=author.id,
        published=False
    )
    session.add(draft)
    session.commit()
    print(f"✓ Draft post created: '{draft.title}'")
    print(f"  - Published: {draft.published}")

    # Create some tags
    print("\nCreating tags...")
    tags = [
        Tag(name="Adventure", slug="adventure"),
        Tag(name="Fantasy", slug="fantasy"),
        Tag(name="Discovery", slug="discovery")
    ]
    session.add_all(tags)
    session.commit()
    print(f"✓ Created {len(tags)} tags")

    # Publish with tags
    print("\nAtomically publishing post with tags...")
    print("Steps: Update Post -> Set Timestamp -> Assign Tags -> Create Notification")

    published = publish_post_with_tags(
        session,
        post_id=draft.id,
        org_id=1,
        tag_ids=[tag.id for tag in tags],
        notification_message="📢 New adventure story published!"
    )

    session.refresh(published)
    print(f"\n✓ Post published: '{published.title}'")
    print(f"  - Published: {published.published}")
    print(f"  - Published at: {published.published_at}")

    print(f"\n✓ Tags assigned: {len(published.tags)}")
    for tag in published.tags:
        print(f"  - {tag.name}")

    print(f"\n✓ Notification created:")
    notification = session.query(Comment).filter(
        Comment.post_id == published.id
    ).order_by(Comment.created_at.desc()).first()
    print(f"  - '{notification.content}'")

    print("\n🎯 Result: Post publication completed atomically!")

    # Demo rollback scenario
    print("\n\n--- Rollback Scenario ---")
    print("Attempting to publish with invalid tag...")

    draft2 = Post(
        title="Another Draft",
        slug="another-draft",
        content="Content",
        author_id=author.id,
        published=False
    )
    session.add(draft2)
    session.commit()

    try:
        publish_post_with_tags(
            session,
            post_id=draft2.id,
            org_id=1,
            tag_ids=[9999]  # Invalid tag ID
        )
    except ValidationError as e:
        print(f"✗ Transaction rolled back: {e}")
        session.refresh(draft2)
        print(f"  - Post stayed draft: {not draft2.published}")
        print(f"  - No tags assigned: {len(draft2.tags) == 0}")
        print("\n🎯 Result: Complete rollback - post unchanged!")

    return published


def demo_batch_import(session):
    """Demo: Batch Import Transaction."""
    print_section("DEMO 3: Batch Import Transaction")

    print("\nPreparing batch data (5 users with posts)...")
    users_data = [
        {
            'username': 'cheshire_cat',
            'email': 'cheshire@wonderland.com',
            'full_name': 'Cheshire Cat',
            'bio': 'Grinning feline philosopher',
            'posts': [
                {
                    'title': 'The Art of Disappearing',
                    'content': 'First lesson: smile goes last...',
                    'tags': []
                },
                {
                    'title': 'Riddles and Reality',
                    'content': 'What is the difference between a raven and a writing desk?',
                    'tags': []
                }
            ]
        },
        {
            'username': 'mad_hatter',
            'email': 'hatter@wonderland.com',
            'full_name': 'The Mad Hatter',
            'posts': [
                {
                    'title': 'Tea Time Chronicles',
                    'content': 'It is always six o clock here...',
                    'tags': []
                }
            ]
        },
        {
            'username': 'white_rabbit',
            'email': 'rabbit@wonderland.com',
            'full_name': 'White Rabbit',
            'bio': 'Always late, always worried',
            'posts': [
                {
                    'title': 'Time Management Tips',
                    'content': 'I am late! I am late! For a very important date!',
                    'tags': []
                },
                {
                    'title': 'The Queens Garden Party',
                    'content': 'Off with their heads! she screamed...',
                    'tags': []
                }
            ]
        },
        {
            'username': 'march_hare',
            'email': 'hare@wonderland.com',
            'posts': []
        },
        {
            'username': 'dormouse',
            'email': 'dormouse@wonderland.com',
            'full_name': 'Dormouse',
            'posts': [
                {
                    'title': 'Sleeping Techniques',
                    'content': 'Zzz... twinkle twinkle... zzz...',
                    'tags': []
                }
            ]
        }
    ]

    print("\nAtomically importing batch...")
    print("Steps: Validate All -> Create Users -> Create Posts -> Assign Tags")

    result = batch_import_users_and_posts(
        session,
        org_id=1,
        users_data=users_data
    )

    print(f"\n✓ Batch import completed!")
    print(f"  - Users created: {result['users_created']}")
    print(f"  - Posts created: {result['posts_created']}")
    print(f"  - User IDs: {result['user_ids']}")

    print("\n📊 Users and their posts:")
    for user_id in result['user_ids']:
        user = session.query(User).filter(User.id == user_id).first()
        print(f"  - {user.username}: {len(user.posts)} post(s)")

    print("\n🎯 Result: All 5 users and 6 posts created atomically!")

    # Demo rollback scenario
    print("\n\n--- Rollback Scenario ---")
    print("Attempting batch import with one invalid email...")

    bad_batch = [
        {
            'username': 'user1',
            'email': 'user1@example.com',
            'posts': [{'title': 'Post 1', 'content': 'Content'}]
        },
        {
            'username': 'user2',
            'email': 'user2@example.com',
            'posts': [{'title': 'Post 2', 'content': 'Content'}]
        },
        {
            'username': 'user3',
            'email': 'INVALID_EMAIL',  # This will fail
            'posts': [{'title': 'Post 3', 'content': 'Content'}]
        }
    ]

    initial_user_count = session.query(User).count()

    try:
        batch_import_users_and_posts(session, org_id=1, users_data=bad_batch)
    except ValidationError as e:
        print(f"✗ Transaction rolled back: {e}")
        current_user_count = session.query(User).count()
        print(f"  - Users before: {initial_user_count}")
        print(f"  - Users after: {current_user_count}")
        print(f"  - Users created: {current_user_count - initial_user_count}")
        print("\n🎯 Result: Complete rollback - ZERO users created (not 2 out of 3)!")


def demo_cascading_delete(session):
    """Demo: Cascading Delete Transaction."""
    print_section("DEMO 4: Cascading Delete Transaction")

    # Create user with content to delete
    print("\nCreating user with extensive content...")
    user = User(username="temp_user", email="temp@example.com", full_name="Temporary User")
    session.add(user)
    session.flush()

    # Create posts
    posts = [
        Post(
            title=f"Post {i}",
            slug=f"temp-post-{i}",
            content=f"Content for post {i}",
            author_id=user.id
        )
        for i in range(3)
    ]
    session.add_all(posts)
    session.flush()

    # Create comments
    comments = [
        Comment(
            post_id=posts[i].id,
            author_id=user.id,
            content=f"Comment {j} on post {i}"
        )
        for i in range(3)
        for j in range(2)
    ]
    session.add_all(comments)
    session.commit()

    print(f"✓ Created user: {user.username}")
    print(f"  - Posts: {len(posts)}")
    print(f"  - Comments: {len(comments)}")

    user_id = user.id

    # Cascading delete
    print("\nAtomically deleting user and all content...")
    print("Steps: Delete Comments -> Delete Posts -> Delete User")

    result = delete_user_cascade(session, user_id=user_id, org_id=1)

    print(f"\n✓ Cascading delete completed!")
    print(f"  - User deleted: {result['user_deleted']}")
    print(f"  - Posts deleted: {result['posts_deleted']}")
    print(f"  - Comments deleted: {result['comments_deleted']}")

    # Verify deletion
    print("\n📊 Verification:")
    print(f"  - User exists: {session.query(User).filter(User.id == user_id).first() is not None}")
    print(f"  - Posts remaining: {session.query(Post).filter(Post.author_id == user_id).count()}")
    print(f"  - Comments remaining: {session.query(Comment).filter(Comment.author_id == user_id).count()}")

    print("\n🎯 Result: User and all content deleted atomically!")

    # Demo rollback scenario
    print("\n\n--- Rollback Scenario ---")
    print("Attempting to delete non-existent user...")

    try:
        delete_user_cascade(session, user_id=9999, org_id=1)
    except Exception as e:
        print(f"✗ Transaction rolled back: {e}")
        print("  - No changes made to database")
        print("\n🎯 Result: Complete rollback - database unchanged!")


def main():
    """Run all transaction demos."""
    print("\n" + "🎪" * 35)
    print("  DATABASE TRANSACTION PATTERNS - INTERACTIVE DEMO")
    print("🎪" * 35)

    # Setup database
    engine = create_engine("sqlite:///demo_transactions.db", echo=False)
    Base.metadata.drop_all(engine)  # Clean slate
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    print_counts(session, "Initial Database State")

    # Run demos
    author = demo_user_registration(session)
    print_counts(session, "After User Registration")

    demo_post_publication(session, author)
    print_counts(session, "After Post Publication")

    demo_batch_import(session)
    print_counts(session, "After Batch Import")

    demo_cascading_delete(session)
    print_counts(session, "After Cascading Delete")

    # Summary
    print_section("SUMMARY")
    print("\n✓ All 4 transaction patterns demonstrated successfully!")
    print("\nKey Takeaways:")
    print("  1. User Registration: Atomic multi-step user creation")
    print("  2. Post Publication: Atomic status updates with relationships")
    print("  3. Batch Import: All-or-nothing bulk operations")
    print("  4. Cascading Delete: Atomic cleanup of related records")
    print("\n🔒 All transactions are ACID compliant:")
    print("  - Atomic: All operations succeed or all fail")
    print("  - Consistent: Database constraints enforced")
    print("  - Isolated: Transactions don't interfere")
    print("  - Durable: Committed changes persist")

    final_counts = get_database_counts(session)
    print(f"\n📊 Final Database State:")
    for model, count in final_counts.items():
        print(f"  - {model.capitalize()}: {count}")

    session.close()
    print("\n" + "🎪" * 35)
    print("  Demo completed! Database saved to: demo_transactions.db")
    print("🎪" * 35 + "\n")


if __name__ == "__main__":
    main()
