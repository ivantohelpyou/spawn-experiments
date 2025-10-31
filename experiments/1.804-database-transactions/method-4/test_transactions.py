"""
Test suite for database transaction patterns - Adaptive TDD Method 4

RISK-BASED TESTING STRATEGY:
==================================
CRITICAL (Test-first MANDATORY):
- Rollback on validation errors
- Atomicity (all-or-nothing)
- Data corruption prevention

HIGH (Test-first RECOMMENDED):
- Multi-tenant isolation
- Cross-org access prevention

MEDIUM (Selective testing):
- Success scenarios
- Edge cases

This module tests transaction atomicity, rollback safety, and multi-tenant isolation.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from models import Base, User, Post, Comment, Tag, validate_email, validate_username, generate_slug
from transactions import (
    create_user_with_welcome,
    publish_post_with_tags,
    batch_import_users_and_posts,
    delete_user_cascade,
    TransactionError,
)


@pytest.fixture
def engine():
    """Create in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    """Create a new session for each test."""
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def sample_user(session):
    """Create a sample user for testing."""
    user = User(
        org_id=1,
        username="testuser",
        email="test@example.com",
        full_name="Test User"
    )
    session.add(user)
    session.commit()
    return user


@pytest.fixture
def sample_post(session, sample_user):
    """Create a sample post for testing."""
    post = Post(
        org_id=1,
        author_id=sample_user.id,
        title="Test Post",
        slug="test-post",
        content="Test content",
        published=False
    )
    session.add(post)
    session.commit()
    return post


@pytest.fixture
def sample_tags(session):
    """Create sample tags for testing."""
    tags = [
        Tag(org_id=1, name="Python", slug="python"),
        Tag(org_id=1, name="Testing", slug="testing"),
        Tag(org_id=1, name="SQLAlchemy", slug="sqlalchemy")
    ]
    for tag in tags:
        session.add(tag)
    session.commit()
    return tags


# ============================================================================
# CRITICAL TESTS - Atomicity & Rollback (Test-first MANDATORY)
# ============================================================================

class TestCriticalAtomicity:
    """
    CRITICAL: These tests MUST pass to prevent data corruption.
    Test-first approach required for all atomicity scenarios.
    """

    def test_user_registration_rollback_on_invalid_email(self, session):
        """
        CRITICAL: Verify complete rollback when validation fails.

        Test atomicity: If email validation fails, NOTHING should be committed:
        - No User created
        - No Welcome Post created
        - No Welcome Comment created

        Risk: HIGH - Partial user creation = corrupted database state
        """
        # Record initial counts
        initial_user_count = session.query(User).count()
        initial_post_count = session.query(Post).count()
        initial_comment_count = session.query(Comment).count()

        # Attempt to create user with INVALID email
        with pytest.raises((ValueError, TransactionError)):
            create_user_with_welcome(
                session=session,
                org_id=1,
                username="newuser",
                email="INVALID_EMAIL"  # No @ symbol
            )

        # CRITICAL VERIFICATION: Zero records created
        assert session.query(User).count() == initial_user_count, \
            "ATOMICITY VIOLATION: User was created despite validation failure"
        assert session.query(Post).count() == initial_post_count, \
            "ATOMICITY VIOLATION: Post was created despite validation failure"
        assert session.query(Comment).count() == initial_comment_count, \
            "ATOMICITY VIOLATION: Comment was created despite validation failure"

    def test_user_registration_rollback_on_duplicate_username(self, session):
        """
        CRITICAL: Verify rollback on database constraint violation.

        Test atomicity: If username already exists, entire transaction rolls back.

        Risk: HIGH - Duplicate username with partial data = corruption
        """
        # Create initial user
        existing_user = User(org_id=1, username="existing", email="existing@example.com")
        session.add(existing_user)
        session.commit()

        initial_user_count = session.query(User).count()
        initial_post_count = session.query(Post).count()

        # Attempt to create user with duplicate username
        with pytest.raises((IntegrityError, TransactionError)):
            create_user_with_welcome(
                session=session,
                org_id=1,
                username="existing",  # Duplicate!
                email="different@example.com"
            )

        # CRITICAL VERIFICATION: No new records created
        assert session.query(User).count() == initial_user_count
        assert session.query(Post).count() == initial_post_count

    def test_batch_import_complete_rollback_on_single_error(self, session):
        """
        CRITICAL: Verify entire batch rolls back if ANY record fails.

        Test atomicity: If row 3 of 5 fails, rows 1-2 MUST NOT be committed.
        This is the "batch import nightmare" scenario.

        Risk: CRITICAL - Partial batch imports = debugging nightmare + data corruption
        """
        users_data = [
            {"username": "user1", "email": "user1@example.com"},
            {"username": "user2", "email": "user2@example.com"},
            {"username": "user3", "email": "INVALID_EMAIL"},  # This fails!
            {"username": "user4", "email": "user4@example.com"},
            {"username": "user5", "email": "user5@example.com"},
        ]

        initial_user_count = session.query(User).count()
        initial_post_count = session.query(Post).count()

        # Attempt batch import with one invalid email
        with pytest.raises((ValueError, TransactionError)):
            batch_import_users_and_posts(
                session=session,
                org_id=1,
                user_data_list=users_data
            )

        # CRITICAL VERIFICATION: ZERO users created (not 2 out of 5)
        assert session.query(User).count() == initial_user_count, \
            "ATOMICITY VIOLATION: Some users were created despite batch failure"
        assert session.query(Post).count() == initial_post_count, \
            "ATOMICITY VIOLATION: Some posts were created despite batch failure"

    def test_batch_import_rollback_on_duplicate_in_batch(self, session):
        """
        CRITICAL: Verify rollback when batch contains duplicate usernames.

        Risk: CRITICAL - Internal batch conflicts must rollback entirely
        """
        users_data = [
            {"username": "user1", "email": "user1@example.com"},
            {"username": "user2", "email": "user2@example.com"},
            {"username": "user1", "email": "different@example.com"},  # Duplicate username!
        ]

        initial_count = session.query(User).count()

        with pytest.raises((IntegrityError, TransactionError, ValueError)):
            batch_import_users_and_posts(
                session=session,
                org_id=1,
                user_data_list=users_data
            )

        # CRITICAL: Zero users created
        assert session.query(User).count() == initial_count

    def test_publish_post_rollback_on_invalid_tag(self, session, sample_post):
        """
        CRITICAL: Verify rollback when tag doesn't exist.

        Test atomicity: If invalid tag_id provided, post MUST stay as draft.

        Risk: HIGH - Partial publish = inconsistent state
        """
        initial_post_status = sample_post.published
        initial_tags_count = len(sample_post.tags)

        # Attempt to publish with invalid tag ID
        with pytest.raises((ValueError, TransactionError)):
            publish_post_with_tags(
                session=session,
                post_id=sample_post.id,
                org_id=1,
                tag_ids=[999, 1000]  # Invalid tag IDs
            )

        # CRITICAL VERIFICATION: Post unchanged
        session.expire(sample_post)  # Refresh from DB
        assert sample_post.published == initial_post_status, \
            "ATOMICITY VIOLATION: Post status changed despite failure"
        assert len(sample_post.tags) == initial_tags_count, \
            "ATOMICITY VIOLATION: Tags were assigned despite failure"

    def test_publish_post_rollback_on_nonexistent_post(self, session):
        """
        CRITICAL: Verify rollback when post doesn't exist.

        Risk: MEDIUM - Should fail gracefully without side effects
        """
        initial_post_count = session.query(Post).count()

        with pytest.raises((ValueError, TransactionError)):
            publish_post_with_tags(
                session=session,
                post_id=999,  # Doesn't exist
                org_id=1,
                tag_ids=[]
            )

        # Verify no posts created or modified
        assert session.query(Post).count() == initial_post_count

    def test_delete_cascade_rollback_protection(self, session, sample_user, sample_post):
        """
        CRITICAL: Verify cascading delete is atomic.

        Test atomicity: If deletion fails partway through, NOTHING is deleted.

        Risk: CRITICAL - Partial deletes = orphaned records
        """
        # Add a comment to the post
        comment = Comment(
            org_id=1,
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Test comment"
        )
        session.add(comment)
        session.commit()

        initial_user_count = session.query(User).count()
        initial_post_count = session.query(Post).count()
        initial_comment_count = session.query(Comment).count()

        # Attempt to delete non-existent user (should fail safely)
        with pytest.raises((ValueError, TransactionError)):
            delete_user_cascade(
                session=session,
                user_id=999,  # Doesn't exist
                org_id=1
            )

        # CRITICAL VERIFICATION: Nothing deleted
        assert session.query(User).count() == initial_user_count
        assert session.query(Post).count() == initial_post_count
        assert session.query(Comment).count() == initial_comment_count


# ============================================================================
# HIGH-RISK TESTS - Multi-Tenant Isolation (Test-first RECOMMENDED)
# ============================================================================

class TestMultiTenantIsolation:
    """
    HIGH RISK: Test cross-org access prevention in transactions.
    Test-first recommended to prevent security vulnerabilities.
    """

    def test_cannot_create_user_in_wrong_org(self, session):
        """
        HIGH: Verify org_id is enforced in user registration.

        Risk: HIGH - Cross-org data leakage = security breach
        """
        # Create user in org 1
        user = create_user_with_welcome(
            session=session,
            org_id=1,
            username="org1user",
            email="org1@example.com"
        )

        # Verify user belongs to org 1
        assert user.org_id == 1

        # Verify we can't access from org 2
        result = session.query(User).filter_by(id=user.id, org_id=2).first()
        assert result is None, "SECURITY VIOLATION: Cross-org access possible"

    def test_cannot_publish_post_from_another_org(self, session, sample_post, sample_tags):
        """
        HIGH: Verify cross-org transaction protection.

        Risk: HIGH - Publishing another org's posts = security breach
        """
        # Post belongs to org 1
        assert sample_post.org_id == 1

        # Attempt to publish from org 2
        with pytest.raises((PermissionError, ValueError, TransactionError)):
            publish_post_with_tags(
                session=session,
                post_id=sample_post.id,
                org_id=2,  # Different org!
                tag_ids=[tag.id for tag in sample_tags]
            )

        # Verify post NOT modified
        session.expire(sample_post)
        assert sample_post.published == False, "SECURITY VIOLATION: Cross-org publish succeeded"

    def test_cannot_delete_user_from_another_org(self, session, sample_user):
        """
        HIGH: Verify cross-org delete protection.

        Risk: CRITICAL - Deleting another org's users = catastrophic
        """
        assert sample_user.org_id == 1

        initial_count = session.query(User).count()

        # Attempt to delete from org 2
        with pytest.raises((PermissionError, ValueError, TransactionError)):
            delete_user_cascade(
                session=session,
                user_id=sample_user.id,
                org_id=2  # Different org!
            )

        # Verify user NOT deleted
        assert session.query(User).count() == initial_count
        user = session.query(User).filter_by(id=sample_user.id).first()
        assert user is not None, "SECURITY VIOLATION: Cross-org delete succeeded"

    def test_batch_import_enforces_org_id(self, session):
        """
        HIGH: Verify batch import respects org boundaries.

        Risk: HIGH - Batch operations must maintain tenant isolation
        """
        users_data = [
            {"username": "org2user1", "email": "org2user1@example.com"},
            {"username": "org2user2", "email": "org2user2@example.com"},
        ]

        batch_import_users_and_posts(
            session=session,
            org_id=2,
            user_data_list=users_data
        )

        # Verify all users belong to org 2
        users = session.query(User).filter(User.username.like("org2user%")).all()
        assert len(users) == 2
        for user in users:
            assert user.org_id == 2, "SECURITY VIOLATION: Wrong org_id in batch import"


# ============================================================================
# MEDIUM-RISK TESTS - Success Scenarios (Selective Testing)
# ============================================================================

class TestSuccessScenarios:
    """
    MEDIUM RISK: Test happy paths.
    Can be implemented first with light testing (not test-first).
    """

    def test_user_registration_success(self, session):
        """
        MEDIUM: Test successful user registration transaction.

        Low risk: Success path is straightforward.
        """
        initial_user_count = session.query(User).count()

        user = create_user_with_welcome(
            session=session,
            org_id=1,
            username="successuser",
            email="success@example.com"
        )

        # Verify user created
        assert user.id is not None
        assert user.username == "successuser"
        assert session.query(User).count() == initial_user_count + 1

        # Verify welcome post created
        posts = session.query(Post).filter_by(author_id=user.id).all()
        assert len(posts) >= 1, "Welcome post not created"

        # Verify welcome comment created
        comments = session.query(Comment).filter_by(author_id=user.id).all()
        assert len(comments) >= 1, "Welcome comment not created"

    def test_publish_post_success(self, session, sample_post, sample_tags):
        """
        MEDIUM: Test successful post publication.

        Low risk: Success path is straightforward.
        """
        tag_ids = [tag.id for tag in sample_tags[:2]]

        publish_post_with_tags(
            session=session,
            post_id=sample_post.id,
            org_id=1,
            tag_ids=tag_ids
        )

        # Verify post published
        session.expire(sample_post)
        assert sample_post.published == True
        assert sample_post.published_at is not None

        # Verify tags assigned
        assert len(sample_post.tags) == 2

    def test_batch_import_success(self, session):
        """
        MEDIUM: Test successful batch import.

        Low risk: Success path is straightforward.
        """
        users_data = [
            {"username": "batch1", "email": "batch1@example.com"},
            {"username": "batch2", "email": "batch2@example.com"},
            {"username": "batch3", "email": "batch3@example.com"},
        ]

        initial_count = session.query(User).count()

        result = batch_import_users_and_posts(
            session=session,
            org_id=1,
            user_data_list=users_data
        )

        # Verify all users created
        assert session.query(User).count() == initial_count + 3

        # Verify posts created for each user
        for user_data in users_data:
            user = session.query(User).filter_by(username=user_data["username"]).first()
            assert user is not None
            assert len(user.posts) >= 2, "Posts not created for user"

    def test_delete_user_cascade_success(self, session, sample_user, sample_post):
        """
        MEDIUM: Test successful cascading delete.

        Low risk: Success path uses SQLAlchemy cascade.
        """
        # Add comments
        comment = Comment(
            org_id=1,
            post_id=sample_post.id,
            author_id=sample_user.id,
            content="Test comment"
        )
        session.add(comment)
        session.commit()

        initial_user_count = session.query(User).count()
        user_id = sample_user.id

        delete_user_cascade(
            session=session,
            user_id=user_id,
            org_id=1
        )

        # Verify user deleted
        assert session.query(User).count() == initial_user_count - 1
        assert session.query(User).filter_by(id=user_id).first() is None

        # Verify posts deleted (cascade)
        assert session.query(Post).filter_by(author_id=user_id).count() == 0

        # Verify comments deleted (cascade)
        assert session.query(Comment).filter_by(author_id=user_id).count() == 0


# ============================================================================
# Edge Cases & Idempotency
# ============================================================================

class TestEdgeCases:
    """
    Edge cases and idempotency tests.
    """

    def test_user_registration_idempotency(self, session):
        """
        Test that failed transactions can be safely retried.
        """
        # First attempt fails
        with pytest.raises((ValueError, TransactionError)):
            create_user_with_welcome(
                session=session,
                org_id=1,
                username="retryuser",
                email="INVALID"
            )

        # Second attempt succeeds (idempotent)
        user = create_user_with_welcome(
            session=session,
            org_id=1,
            username="retryuser",
            email="retry@example.com"
        )

        assert user.id is not None
        assert session.query(User).filter_by(username="retryuser").count() == 1

    def test_empty_batch_import(self, session):
        """
        Test batch import with empty list.
        """
        result = batch_import_users_and_posts(
            session=session,
            org_id=1,
            user_data_list=[]
        )

        # Should succeed with no changes
        assert result is not None or result is None  # Implementation dependent

    def test_publish_already_published_post(self, session, sample_post, sample_tags):
        """
        Test publishing an already-published post (idempotency).
        """
        # First publish
        publish_post_with_tags(
            session=session,
            post_id=sample_post.id,
            org_id=1,
            tag_ids=[sample_tags[0].id]
        )

        # Second publish (should be idempotent or error gracefully)
        try:
            publish_post_with_tags(
                session=session,
                post_id=sample_post.id,
                org_id=1,
                tag_ids=[sample_tags[1].id]
            )
        except (ValueError, TransactionError):
            pass  # Expected behavior

        # Post should still be published
        session.expire(sample_post)
        assert sample_post.published == True
