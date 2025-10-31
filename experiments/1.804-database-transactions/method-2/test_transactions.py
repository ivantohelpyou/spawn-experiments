"""
Comprehensive Transaction Tests

Tests all 4 transaction patterns with focus on:
- Success scenarios (baseline functionality)
- Rollback scenarios (CRITICAL - atomicity verification)
- Partial failure scenarios (MOST CRITICAL - early steps must roll back)
- Multi-tenant safety (cross-org protection)
- Constraint violations (database-level protection)

Every test follows the pattern:
1. Record initial database state
2. Execute transaction (success or intentional failure)
3. Verify expected final state
4. For rollback tests: Verify NO changes committed

Test Coverage:
- Pattern 1 (User Registration): 6 tests
- Pattern 2 (Post Publication): 7 tests
- Pattern 3 (Batch Import): 8 tests
- Pattern 4 (Cascading Delete): 6 tests
- Total: 27 comprehensive tests
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from models import Base, User, Post, Comment, Tag
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
    transaction_scope,
    validate_email,
    validate_username,
    ValidationError
)
from seed_database import seed_test_data


# ============================================================================
# Test Fixtures
# ============================================================================


@pytest.fixture
def engine():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    """Create test database session with seeded data."""
    Session = sessionmaker(bind=engine)
    session = Session()

    # Seed test data
    seed_test_data(session)

    yield session

    session.close()


@pytest.fixture
def clean_session(engine):
    """Create clean database session without seed data."""
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# ============================================================================
# Helper Functions
# ============================================================================


def get_counts(session):
    """Get count of all entities for verification."""
    return {
        "users": session.query(User).count(),
        "posts": session.query(Post).count(),
        "comments": session.query(Comment).count(),
    }


# ============================================================================
# Transaction Pattern 1: User Registration Tests
# ============================================================================


class TestUserRegistration:
    """Tests for create_user_with_welcome transaction."""

    def test_success_creates_user_post_and_comment(self, clean_session):
        """Test successful user registration creates all 3 records."""
        initial_counts = get_counts(clean_session)

        user = create_user_with_welcome(
            clean_session,
            org_id=1,
            username="alice",
            email="alice@example.com",
            bio="Alice's bio"
        )

        # Verify user created
        assert user.id is not None
        assert user.username == "alice"
        assert user.email == "alice@example.com"
        assert user.bio == "Alice's bio"
        assert user.org_id == 1

        # Verify counts increased by exactly 1 each
        final_counts = get_counts(clean_session)
        assert final_counts["users"] == initial_counts["users"] + 1
        assert final_counts["posts"] == initial_counts["posts"] + 1
        assert final_counts["comments"] == initial_counts["comments"] + 1

        # Verify welcome post created
        posts = clean_session.query(Post).filter_by(author_id=user.id).all()
        assert len(posts) == 1
        post = posts[0]
        assert "Welcome" in post.title
        assert post.published == True
        assert post.published_at is not None

        # Verify welcome comment created
        comments = clean_session.query(Comment).filter_by(post_id=post.id).all()
        assert len(comments) == 1
        comment = comments[0]
        assert comment.author_id == user.id

    def test_rollback_on_invalid_email(self, clean_session):
        """CRITICAL: Verify entire transaction rolls back on invalid email."""
        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Invalid email"):
            create_user_with_welcome(
                clean_session,
                org_id=1,
                username="alice",
                email="INVALID_EMAIL",  # Invalid format
            )

        # CRITICAL: Verify ZERO changes committed
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts, "Database state should be unchanged"

        # Verify user not created
        user = clean_session.query(User).filter_by(username="alice").first()
        assert user is None

    def test_rollback_on_invalid_username(self, clean_session):
        """CRITICAL: Verify entire transaction rolls back on invalid username."""
        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Invalid username"):
            create_user_with_welcome(
                clean_session,
                org_id=1,
                username="ab",  # Too short (< 3 chars)
                email="alice@example.com",
            )

        # CRITICAL: Verify ZERO changes committed
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_duplicate_username(self, session):
        """CRITICAL: Verify rollback on duplicate username constraint."""
        initial_counts = get_counts(session)

        # First user already exists from seed data
        existing_user = session.query(User).first()

        with pytest.raises(IntegrityError):
            create_user_with_welcome(
                session,
                org_id=existing_user.org_id,
                username=existing_user.username,  # Duplicate
                email="different@example.com",
            )

        # CRITICAL: Verify count unchanged
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_duplicate_email(self, session):
        """CRITICAL: Verify rollback on duplicate email constraint."""
        initial_counts = get_counts(session)

        # First user already exists from seed data
        existing_user = session.query(User).first()

        with pytest.raises(IntegrityError):
            create_user_with_welcome(
                session,
                org_id=existing_user.org_id,
                username="different_username",
                email=existing_user.email,  # Duplicate
            )

        # CRITICAL: Verify count unchanged
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_multiple_users_same_org(self, clean_session):
        """Test multiple users can be created in same org."""
        user1 = create_user_with_welcome(
            clean_session, org_id=1, username="alice", email="alice@example.com"
        )
        user2 = create_user_with_welcome(
            clean_session, org_id=1, username="bob", email="bob@example.com"
        )

        assert user1.org_id == user2.org_id == 1
        assert user1.id != user2.id

        # Verify each has their own welcome post
        posts1 = clean_session.query(Post).filter_by(author_id=user1.id).all()
        posts2 = clean_session.query(Post).filter_by(author_id=user2.id).all()
        assert len(posts1) == 1
        assert len(posts2) == 1


# ============================================================================
# Transaction Pattern 2: Post Publication Tests
# ============================================================================


class TestPostPublication:
    """Tests for publish_post_with_tags transaction."""

    def test_success_publishes_post_with_tags(self, session):
        """Test successful post publication with tags."""
        # Get draft post from seed data
        draft_post = session.query(Post).filter_by(published=False).first()
        assert draft_post is not None

        # Get tags from same org
        tags = session.query(Tag).filter_by(org_id=draft_post.org_id).limit(2).all()
        tag_ids = [tag.id for tag in tags]

        initial_comments = session.query(Comment).count()

        # Publish post
        published_post = publish_post_with_tags(
            session,
            post_id=draft_post.id,
            org_id=draft_post.org_id,
            tag_ids=tag_ids,
            notification_message="My post is live!"
        )

        # Verify post published
        assert published_post.published == True
        assert published_post.published_at is not None

        # Verify tags assigned
        session.refresh(published_post)
        assert len(published_post.tags) == len(tag_ids)
        post_tag_ids = {tag.id for tag in published_post.tags}
        assert post_tag_ids == set(tag_ids)

        # Verify notification comment created
        final_comments = session.query(Comment).count()
        assert final_comments == initial_comments + 1

        notification = session.query(Comment).filter_by(
            post_id=published_post.id,
            content="My post is live!"
        ).first()
        assert notification is not None

    def test_success_publish_without_tags(self, session):
        """Test publishing post without tags."""
        draft_post = session.query(Post).filter_by(published=False).first()

        published_post = publish_post_with_tags(
            session,
            post_id=draft_post.id,
            org_id=draft_post.org_id,
            tag_ids=[],  # No tags
        )

        assert published_post.published == True
        assert len(published_post.tags) == 0

    def test_rollback_on_post_not_found(self, session):
        """CRITICAL: Verify rollback when post doesn't exist."""
        initial_counts = get_counts(session)

        with pytest.raises(ValueError, match="Post .* not found"):
            publish_post_with_tags(
                session,
                post_id=999999,  # Non-existent
                org_id=1,
                tag_ids=[],
            )

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_cross_org_post(self, session):
        """CRITICAL: Verify rollback on cross-org access attempt."""
        # Get post from org 1
        post_org1 = session.query(Post).filter_by(org_id=1, published=False).first()
        assert post_org1 is not None

        initial_status = post_org1.published
        initial_counts = get_counts(session)

        # Try to publish from org 2
        with pytest.raises(PermissionError, match="Cannot access post"):
            publish_post_with_tags(
                session,
                post_id=post_org1.id,
                org_id=2,  # Different org
                tag_ids=[],
            )

        # Verify post unchanged
        session.refresh(post_org1)
        assert post_org1.published == initial_status

        # Verify no new records
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_already_published(self, session):
        """CRITICAL: Verify rollback when post already published."""
        # Get already published post
        published_post = session.query(Post).filter_by(published=True).first()
        assert published_post is not None

        initial_counts = get_counts(session)

        with pytest.raises(ValueError, match="already published"):
            publish_post_with_tags(
                session,
                post_id=published_post.id,
                org_id=published_post.org_id,
                tag_ids=[],
            )

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_invalid_tag_id(self, session):
        """CRITICAL: Verify rollback when tag doesn't exist."""
        draft_post = session.query(Post).filter_by(published=False).first()
        initial_status = draft_post.published
        initial_counts = get_counts(session)

        with pytest.raises(ValueError, match="Tags not found"):
            publish_post_with_tags(
                session,
                post_id=draft_post.id,
                org_id=draft_post.org_id,
                tag_ids=[999999],  # Non-existent tag
            )

        # Verify post still draft
        session.refresh(draft_post)
        assert draft_post.published == initial_status

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_cross_org_tag(self, session):
        """CRITICAL: Verify rollback when using tag from different org."""
        draft_post = session.query(Post).filter_by(published=False, org_id=1).first()
        tag_org2 = session.query(Tag).filter_by(org_id=2).first()

        assert draft_post is not None
        assert tag_org2 is not None

        initial_status = draft_post.published
        initial_counts = get_counts(session)

        with pytest.raises(PermissionError, match="Cannot use tag"):
            publish_post_with_tags(
                session,
                post_id=draft_post.id,
                org_id=1,
                tag_ids=[tag_org2.id],  # Tag from org 2
            )

        # Verify post still draft
        session.refresh(draft_post)
        assert draft_post.published == initial_status

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts


# ============================================================================
# Transaction Pattern 3: Batch Import Tests
# ============================================================================


class TestBatchImport:
    """Tests for batch_import_users_and_posts transaction."""

    def test_success_imports_multiple_users_and_posts(self, clean_session):
        """Test successful batch import of multiple users with posts."""
        # Create tags first
        tag1 = Tag(org_id=1, name="python", slug="python")
        tag2 = Tag(org_id=1, name="database", slug="database")
        clean_session.add_all([tag1, tag2])
        clean_session.commit()

        users_data = [
            {
                "username": "alice",
                "email": "alice@example.com",
                "bio": "Alice bio",
                "posts": [
                    {"title": "Alice Post 1", "slug": "slug-Alice Post 1", "content": "Content 1", "tag_ids": [tag1.id]},
                    {"title": "Alice Post 2", "slug": "slug-Alice Post 2", "content": "Content 2", "tag_ids": [tag2.id]},
                ]
            },
            {
                "username": "bob",
                "email": "bob@example.com",
                "posts": [
                    {"title": "Bob Post 1", "slug": "slug-Bob Post 1", "content": "Content 1", "tag_ids": [tag1.id, tag2.id]},
                ]
            },
            {
                "username": "charlie",
                "email": "charlie@example.com",
                "posts": [
                    {"title": "Charlie Post 1", "slug": "slug-Charlie Post 1", "content": "Content 1"},
                ]
            },
        ]

        initial_counts = get_counts(clean_session)

        result = batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # Verify statistics
        assert result["users_created"] == 3
        assert result["posts_created"] == 4
        assert result["tags_assigned"] == 4  # 1 + 1 + 2 + 0
        assert result["success"] is True

        # Verify counts
        final_counts = get_counts(clean_session)
        assert final_counts["users"] == initial_counts["users"] + 3
        assert final_counts["posts"] == initial_counts["posts"] + 4

        # Verify users can be queried
        alice = clean_session.query(User).filter_by(username="alice").first()
        assert alice is not None
        assert len(alice.posts) == 2

        bob = clean_session.query(User).filter_by(username="bob").first()
        assert bob is not None
        assert len(bob.posts) == 1

    def test_rollback_on_invalid_email_in_first_row(self, clean_session):
        """CRITICAL: Verify rollback when first row has invalid email."""
        users_data = [
            {
                "username": "alice",
                "email": "INVALID_EMAIL",  # Invalid
                "posts": [{"title": "Post 1", "slug": "slug-Post 1", "content": "Content 1"}]
            },
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Row 0.*Invalid email"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # CRITICAL: Verify ZERO records created
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_invalid_email_in_middle_row(self, clean_session):
        """CRITICAL: Verify entire batch rolls back when row 5 fails."""
        users_data = [
            {"username": "user1", "email": "user1@example.com", "posts": [{"title": "P1", "slug": "slug-P1", "content": "C1"}]},
            {"username": "user2", "email": "user2@example.com", "posts": [{"title": "P2", "slug": "slug-P2", "content": "C2"}]},
            {"username": "user3", "email": "user3@example.com", "posts": [{"title": "P3", "slug": "slug-P3", "content": "C3"}]},
            {"username": "user4", "email": "user4@example.com", "posts": [{"title": "P4", "slug": "slug-P4", "content": "C4"}]},
            {"username": "user5", "email": "INVALID_EMAIL", "posts": [{"title": "P5", "slug": "slug-P5", "content": "C5"}]},  # FAILS
            {"username": "user6", "email": "user6@example.com", "posts": [{"title": "P6", "slug": "slug-P6", "content": "C6"}]},
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Row 4.*Invalid email"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # CRITICAL: Verify ZERO users created (not 4 out of 6)
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

        # Verify specific users NOT created
        assert clean_session.query(User).filter_by(username="user1").first() is None
        assert clean_session.query(User).filter_by(username="user4").first() is None

    def test_rollback_on_duplicate_username_in_batch(self, clean_session):
        """CRITICAL: Verify rollback on duplicate username within batch."""
        users_data = [
            {"username": "alice", "email": "alice1@example.com", "posts": [{"title": "P1", "slug": "slug-P1", "content": "C1"}]},
            {"username": "bob", "email": "bob@example.com", "posts": [{"title": "P2", "slug": "slug-P2", "content": "C2"}]},
            {"username": "alice", "email": "alice2@example.com", "posts": [{"title": "P3", "slug": "slug-P3", "content": "C3"}]},  # Duplicate
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Duplicate username"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # CRITICAL: Verify ZERO records created
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_missing_posts(self, clean_session):
        """CRITICAL: Verify rollback when user has no posts."""
        users_data = [
            {"username": "alice", "email": "alice@example.com", "posts": []},  # No posts
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="at least 1 post"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # Verify no changes
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_empty_post_title(self, clean_session):
        """CRITICAL: Verify rollback on empty post title."""
        users_data = [
            {
                "username": "alice",
                "email": "alice@example.com",
                "posts": [
                    {"title": "", "content": "Content 1"},  # Empty title
                ]
            },
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="empty 'title'"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # Verify no changes
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_invalid_tag_id(self, clean_session):
        """CRITICAL: Verify rollback when tag doesn't exist."""
        users_data = [
            {
                "username": "alice",
                "email": "alice@example.com",
                "posts": [
                    {"title": "Post 1", "slug": "slug-Post 1", "content": "Content 1", "tag_ids": [999999]},  # Invalid tag
                ]
            },
        ]

        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="Tags not found"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=users_data)

        # Verify no changes
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts

    def test_rollback_on_empty_batch(self, clean_session):
        """Test rollback on empty batch."""
        initial_counts = get_counts(clean_session)

        with pytest.raises(ValueError, match="cannot be empty"):
            batch_import_users_and_posts(clean_session, org_id=1, users_data=[])

        # Verify no changes
        final_counts = get_counts(clean_session)
        assert final_counts == initial_counts


# ============================================================================
# Transaction Pattern 4: Cascading Delete Tests
# ============================================================================


class TestCascadingDelete:
    """Tests for delete_user_cascade transaction."""

    def test_success_deletes_user_and_all_content(self, session):
        """Test successful cascading delete of user and content."""
        # Get user with content
        user = session.query(User).filter_by(org_id=1).first()
        assert user is not None

        user_id = user.id
        org_id = user.org_id

        # Count user's content
        user_posts = session.query(Post).filter_by(author_id=user_id).all()
        user_comments = session.query(Comment).filter_by(author_id=user_id).all()

        initial_users = session.query(User).count()

        # Delete user
        result = delete_user_cascade(session, user_id=user_id, org_id=org_id)

        # Verify statistics
        assert result["user_deleted"] == 1
        assert result["posts_deleted"] >= 0
        assert result["comments_deleted"] >= 0

        # Verify user deleted
        assert session.query(User).count() == initial_users - 1
        deleted_user = session.query(User).filter_by(id=user_id).first()
        assert deleted_user is None

        # Verify user's posts deleted
        remaining_posts = session.query(Post).filter_by(author_id=user_id).all()
        assert len(remaining_posts) == 0

        # Verify user's comments deleted
        remaining_comments = session.query(Comment).filter_by(author_id=user_id).all()
        assert len(remaining_comments) == 0

    def test_rollback_on_user_not_found(self, session):
        """CRITICAL: Verify rollback when user doesn't exist."""
        initial_counts = get_counts(session)

        with pytest.raises(ValueError, match="User .* not found"):
            delete_user_cascade(session, user_id=999999, org_id=1)

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_rollback_on_cross_org_user(self, session):
        """CRITICAL: Verify rollback on cross-org delete attempt."""
        # Get user from org 1
        user_org1 = session.query(User).filter_by(org_id=1).first()
        assert user_org1 is not None

        initial_counts = get_counts(session)

        # Try to delete from org 2
        with pytest.raises(PermissionError, match="Cannot delete user"):
            delete_user_cascade(session, user_id=user_org1.id, org_id=2)

        # Verify user still exists
        user = session.query(User).filter_by(id=user_org1.id).first()
        assert user is not None

        # Verify no changes
        final_counts = get_counts(session)
        assert final_counts == initial_counts

    def test_delete_user_with_multiple_posts(self, clean_session):
        """Test deleting user with multiple posts."""
        # Create user with multiple posts
        user = create_user_with_welcome(
            clean_session, org_id=1, username="alice", email="alice@example.com"
        )

        # Add more posts
        post2 = Post(org_id=1, author_id=user.id, title="Post 2", slug="post-2", content="Content 2", published=True)
        post3 = Post(org_id=1, author_id=user.id, title="Post 3", slug="post-3", content="Content 3", published=False)
        clean_session.add_all([post2, post3])
        clean_session.commit()

        user_id = user.id
        initial_users = clean_session.query(User).count()

        # Delete user
        result = delete_user_cascade(clean_session, author_id=user_id, org_id=1)

        # Verify deletion
        assert result["user_deleted"] == 1
        assert result["posts_deleted"] == 3  # Welcome post + 2 more

        # Verify user gone
        assert clean_session.query(User).count() == initial_users - 1
        assert clean_session.query(Post).filter_by(author_id=user_id).count() == 0

    def test_delete_user_with_comments_on_others_posts(self, session):
        """Test deleting user who commented on others' posts."""
        # Get two users
        users = session.query(User).filter_by(org_id=1).limit(2).all()
        assert len(users) >= 2

        user1, user2 = users[0], users[1]

        # User2 comments on User1's post
        user1_posts = session.query(Post).filter_by(author_id=user1.id).all()
        if user1_posts:
            comment = Comment(
                org_id=1,
                post_id=user1_posts[0].id,
                author_id=user2.id,
                content="Comment by user2 on user1's post"
            )
            session.add(comment)
            session.commit()

        user2_id = user2.id
        initial_users = session.query(User).count()

        # Delete user2
        result = delete_user_cascade(session, user_id=user2_id, org_id=1)

        # Verify user2 deleted
        assert session.query(User).count() == initial_users - 1

        # Verify user2's comments deleted (even on others' posts)
        remaining_comments = session.query(Comment).filter_by(author_id=user2_id).all()
        assert len(remaining_comments) == 0

        # Verify user1's posts still exist
        user1_posts_after = session.query(Post).filter_by(author_id=user1.id).all()
        assert len(user1_posts_after) > 0

    def test_delete_preserves_other_org_users(self, session):
        """Test deleting user doesn't affect other organizations."""
        # Get users from different orgs
        user_org1 = session.query(User).filter_by(org_id=1).first()
        user_org2 = session.query(User).filter_by(org_id=2).first()

        assert user_org1 is not None
        assert user_org2 is not None

        org2_user_count = session.query(User).filter_by(org_id=2).count()

        # Delete user from org 1
        delete_user_cascade(session, user_id=user_org1.id, org_id=1)

        # Verify org 2 unaffected
        assert session.query(User).filter_by(org_id=2).count() == org2_user_count
        assert session.query(User).filter_by(id=user_org2.id).first() is not None


# ============================================================================
# Validation Function Tests
# ============================================================================


class TestValidation:
    """Tests for validation helper functions."""

    def test_validate_email_valid(self):
        """Test email validation with valid emails."""
        assert validate_email("user@example.com") is True
        assert validate_email("user.name@example.com") is True
        assert validate_email("user+tag@example.co.uk") is True

    def test_validate_email_invalid(self):
        """Test email validation with invalid emails."""
        assert validate_email("invalid") is False
        assert validate_email("@example.com") is False
        assert validate_email("user@") is False
        assert validate_email("") is False
        assert validate_email("user@example") is False

    def test_validate_username_valid(self):
        """Test username validation with valid usernames."""
        assert validate_username("alice") is True
        assert validate_username("alice123") is True
        assert validate_username("alice_bob") is True
        assert validate_username("a" * 50) is True  # Max length

    def test_validate_username_invalid(self):
        """Test username validation with invalid usernames."""
        assert validate_username("ab") is False  # Too short
        assert validate_username("a" * 51) is False  # Too long
        assert validate_username("alice-bob") is False  # Invalid char
        assert validate_username("alice bob") is False  # Space
        assert validate_username("") is False  # Empty


# ============================================================================
# Transaction Scope Tests
# ============================================================================


class TestTransactionScope:
    """Tests for transaction_scope context manager."""

    def test_commits_on_success(self, clean_session):
        """Test transaction commits on successful completion."""
        initial_count = clean_session.query(User).count()

        with transaction_scope(clean_session):
            user = User(org_id=1, username="alice", email="alice@example.com")
            clean_session.add(user)

        # Verify committed
        assert clean_session.query(User).count() == initial_count + 1

    def test_rolls_back_on_exception(self, clean_session):
        """Test transaction rolls back on exception."""
        initial_count = clean_session.query(User).count()

        with pytest.raises(ValueError):
            with transaction_scope(clean_session):
                user = User(org_id=1, username="alice", email="alice@example.com")
                clean_session.add(user)
                clean_session.flush()

                raise ValueError("Intentional error")

        # Verify rolled back
        assert clean_session.query(User).count() == initial_count

    def test_rolls_back_on_integrity_error(self, session):
        """Test transaction rolls back on IntegrityError."""
        existing_user = session.query(User).first()
        initial_count = session.query(User).count()

        with pytest.raises(IntegrityError):
            with transaction_scope(session):
                # Try to create duplicate
                user = User(
                    org_id=existing_user.org_id,
                    username=existing_user.username,
                    email="different@example.com"
                )
                session.add(user)

        # Verify rolled back
        assert session.query(User).count() == initial_count
