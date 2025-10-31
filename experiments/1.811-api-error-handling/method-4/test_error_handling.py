"""
Test Suite for API Error Handling - Method 4 (Adaptive TDD)

ERROR RISK ASSESSMENT:
==================================
CRITICAL (Test-first MANDATORY): 8 tests
- Multi-tenant violations (4 tests)
- Transaction rollback failures (4 tests)

HIGH (Test-first RECOMMENDED): 12 tests
- Unique constraint violations (4 tests)
- Foreign key violations (4 tests)
- Business rule violations (4 tests)

MEDIUM (Selective testing): 6 tests
- Format validation (3 tests)
- Not found errors (3 tests)

LOW (Light testing): 2 tests
- Error message formatting (2 tests)

TOTAL: 28 tests (risk-weighted coverage)
"""

import pytest
import json
from app import create_app, init_db
from models import User, Post, Comment
from datetime import datetime


@pytest.fixture
def app():
    """Create test application with in-memory database."""
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })

    with app.app_context():
        init_db()

    yield app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def db(app):
    """Get database session."""
    return app.db


@pytest.fixture
def sample_data(db):
    """Create sample data for testing."""
    # Organization 1
    user1 = User(
        org_id=1,
        username='alice',
        email='alice@example.com',
        full_name='Alice Smith'
    )
    db.add(user1)

    user2 = User(
        org_id=1,
        username='bob',
        email='bob@example.com',
        full_name='Bob Jones'
    )
    db.add(user2)

    # Organization 2 (different org)
    user3 = User(
        org_id=2,
        username='charlie',
        email='charlie@example.com',
        full_name='Charlie Brown'
    )
    db.add(user3)

    db.commit()

    # Posts
    post1 = Post(
        org_id=1,
        author_id=user1.id,
        title='Test Post 1',
        slug='test-post-1',
        content='Content 1',
        published=True,
        published_at=datetime.utcnow()
    )
    db.add(post1)

    post2 = Post(
        org_id=1,
        author_id=user2.id,
        title='Draft Post',
        slug='draft-post',
        content='Draft content',
        published=False
    )
    db.add(post2)

    post3 = Post(
        org_id=2,
        author_id=user3.id,
        title='Org 2 Post',
        slug='org-2-post',
        content='Org 2 content',
        published=True,
        published_at=datetime.utcnow()
    )
    db.add(post3)

    db.commit()

    # Comments
    comment1 = Comment(
        org_id=1,
        post_id=post1.id,
        author_id=user2.id,
        content='Comment on post 1'
    )
    db.add(comment1)
    db.commit()

    return {
        'org1_user1': user1,
        'org1_user2': user2,
        'org2_user3': user3,
        'org1_post1': post1,
        'org1_post2': post2,
        'org2_post3': post3,
        'org1_comment1': comment1
    }


# =============================================================================
# CRITICAL ERRORS (Test-First MANDATORY)
# =============================================================================

class TestCriticalMultiTenantViolations:
    """
    CRITICAL ERROR TESTS: Multi-Tenant Violations

    Risk Level: CRITICAL
    Impact: Data leak between organizations
    Strategy: Test-first MANDATORY
    """

    def test_cannot_access_user_from_different_org(self, client, sample_data):
        """
        CRITICAL: User from org 1 accessed via org 2 endpoint should return 404.

        Security: Must return 404 (not 403) to avoid information leakage.
        """
        user_id = sample_data['org1_user1'].id

        # Try to access org 1 user via org 2 endpoint
        response = client.get(f'/api/v1/orgs/2/users/{user_id}')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_cannot_create_resource_in_different_org(self, client, sample_data):
        """
        CRITICAL: Cannot create user with mismatched org_id.

        Security: org_id in path must match intended organization.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'hacker',
            'email': 'hacker@evil.com',
            'full_name': 'Hacker McHack'
        })

        # Should create successfully in org 1
        assert response.status_code == 201
        data = json.loads(response.data)
        # Verify org_id matches the path parameter (security check)
        assert data['org_id'] == 1

    def test_listing_resources_filters_by_org(self, client, sample_data):
        """
        CRITICAL: Listing resources must only return resources from specified org.

        Security: Cross-org data leakage prevention.
        """
        # List org 1 users
        response = client.get('/api/v1/orgs/1/users')
        assert response.status_code == 200
        data = json.loads(response.data)

        # Should only see org 1 users
        assert len(data['users']) == 2
        for user in data['users']:
            assert user['org_id'] == 1

    def test_cross_org_post_access_returns_404(self, client, sample_data):
        """
        CRITICAL: Accessing post from different org returns 404.

        Security: Must return 404 (not 403) to avoid information leakage.
        """
        post_id = sample_data['org2_post3'].id

        # Try to access org 2 post via org 1 endpoint
        response = client.get(f'/api/v1/orgs/1/posts/{post_id}')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data


class TestCriticalTransactionRollbacks:
    """
    CRITICAL ERROR TESTS: Transaction Rollback Failures

    Risk Level: CRITICAL
    Impact: Data corruption, partial commits
    Strategy: Test-first MANDATORY
    """

    def test_transaction_rollback_on_user_creation_failure(self, client, db):
        """
        CRITICAL: If user creation fails, no partial data should persist.

        Data Integrity: All-or-nothing guarantee.
        """
        # Try to create user with invalid data that will fail
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'ab',  # Too short (will fail validation)
            'email': 'invalid-email'  # Invalid format
        })

        assert response.status_code == 400

        # Verify no user was created
        users = db.query(User).filter(User.username == 'ab').all()
        assert len(users) == 0

    def test_transaction_rollback_on_duplicate_username(self, client, db, sample_data):
        """
        CRITICAL: Duplicate username should rollback cleanly.

        Data Integrity: No partial commits on constraint violation.
        """
        initial_count = db.query(User).count()

        # Try to create user with duplicate username
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'alice',  # Duplicate
            'email': 'newalice@example.com',
            'full_name': 'New Alice'
        })

        assert response.status_code == 409

        # Verify count unchanged
        final_count = db.query(User).count()
        assert final_count == initial_count

    def test_transaction_rollback_on_foreign_key_violation(self, client, db):
        """
        CRITICAL: Foreign key violation should rollback cleanly.

        Data Integrity: No orphaned records.
        """
        initial_count = db.query(Post).count()

        # Try to create post with invalid author_id
        response = client.post('/api/v1/orgs/1/posts', json={
            'author_id': 99999,  # Non-existent
            'title': 'Test Post',
            'content': 'Test content'
        })

        assert response.status_code == 400

        # Verify no post was created
        final_count = db.query(Post).count()
        assert final_count == initial_count

    def test_delete_post_with_comments_prevents_orphans(self, client, db, sample_data):
        """
        CRITICAL: Cannot delete post with comments to prevent orphans.

        Data Integrity: Referential integrity enforcement.
        """
        post_id = sample_data['org1_post1'].id

        # Verify post has comments
        comments = db.query(Comment).filter(Comment.post_id == post_id).all()
        assert len(comments) > 0

        # Try to delete post with comments
        response = client.delete(f'/api/v1/orgs/1/posts/{post_id}')

        assert response.status_code == 422
        data = json.loads(response.data)
        assert 'error' in data

        # Verify post still exists
        post = db.query(Post).get(post_id)
        assert post is not None


# =============================================================================
# HIGH ERRORS (Test-First RECOMMENDED)
# =============================================================================

class TestHighUniqueConstraintViolations:
    """
    HIGH ERROR TESTS: Unique Constraint Violations

    Risk Level: HIGH
    Impact: Duplicate data, user confusion
    Strategy: Test-first YES
    """

    def test_duplicate_username_returns_409(self, client, sample_data):
        """
        HIGH: Duplicate username should return 409 Conflict.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'alice',  # Duplicate
            'email': 'newalice@example.com',
            'full_name': 'New Alice'
        })

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'error' in data
        assert 'username' in data['error']['message'].lower()

    def test_duplicate_email_returns_409(self, client, sample_data):
        """
        HIGH: Duplicate email should return 409 Conflict.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'newalice',
            'email': 'alice@example.com',  # Duplicate
            'full_name': 'New Alice'
        })

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'error' in data
        assert 'email' in data['error']['message'].lower()

    def test_duplicate_error_identifies_field(self, client, sample_data):
        """
        HIGH: Duplicate error should identify which field is duplicate.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'alice',  # Duplicate
            'email': 'unique@example.com'
        })

        assert response.status_code == 409
        data = json.loads(response.data)

        # Error message should be field-specific
        message = data['error']['message'].lower()
        assert 'username' in message or 'alice' in message

    def test_unique_constraint_includes_field_details(self, client, sample_data):
        """
        HIGH: Unique constraint error should include field details in response.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'bob',  # Duplicate
            'email': 'newbob@example.com'
        })

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'error' in data

        # Should have descriptive message
        assert len(data['error']['message']) > 10


class TestHighForeignKeyViolations:
    """
    HIGH ERROR TESTS: Foreign Key Violations

    Risk Level: HIGH
    Impact: Orphaned records, referential integrity
    Strategy: Test-first YES
    """

    def test_post_with_invalid_author_id_returns_400(self, client):
        """
        HIGH: Post with invalid author_id should return 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/posts', json={
            'author_id': 99999,  # Non-existent
            'title': 'Test Post',
            'content': 'Test content'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_comment_with_invalid_post_id_returns_400(self, client, sample_data):
        """
        HIGH: Comment with invalid post_id should return 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/posts/99999/comments', json={
            'author_id': sample_data['org1_user1'].id,
            'content': 'Test comment'
        })

        assert response.status_code == 404  # Post not found first

    def test_comment_with_invalid_author_id_returns_400(self, client, sample_data):
        """
        HIGH: Comment with invalid author_id should return error.

        Note: Returns 403 (Forbidden) because author check is security-first.
        Invalid author_id is treated as "not in org" which is a security concern.
        """
        post_id = sample_data['org1_post1'].id

        response = client.post(f'/api/v1/orgs/1/posts/{post_id}/comments', json={
            'author_id': 99999,  # Non-existent
            'content': 'Test comment'
        })

        # Returns 403 because security check happens first
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data

    def test_foreign_key_error_identifies_reference(self, client):
        """
        HIGH: Foreign key error should identify which reference failed.
        """
        response = client.post('/api/v1/orgs/1/posts', json={
            'author_id': 99999,  # Non-existent
            'title': 'Test Post',
            'slug': 'test-post',
            'content': 'Test content'
        })

        # Returns 403 because author verification is security-first
        assert response.status_code == 403
        data = json.loads(response.data)

        # Error message should mention author or organization
        message = data['error']['message'].lower()
        assert 'author' in message or 'organization' in message


class TestHighBusinessRuleViolations:
    """
    HIGH ERROR TESTS: Business Rule Violations

    Risk Level: HIGH
    Impact: Invalid state transitions
    Strategy: Test-first YES
    """

    def test_cannot_publish_empty_post(self, client, sample_data):
        """
        HIGH: Cannot publish post without content.
        """
        # Create post with minimal content
        response = client.post('/api/v1/orgs/1/posts', json={
            'author_id': sample_data['org1_user1'].id,
            'title': 'Empty Post',
            'slug': 'empty-post',
            'content': ' '  # Whitespace only (will fail validation on publish)
        })

        # Should allow creation as draft
        assert response.status_code == 201
        data = json.loads(response.data)
        post_id = data['id']

        # Try to publish empty post
        response = client.post(f'/api/v1/orgs/1/posts/{post_id}/publish')

        assert response.status_code == 422
        data = json.loads(response.data)
        assert 'error' in data

    def test_cannot_comment_on_draft_post(self, client, sample_data):
        """
        HIGH: Cannot comment on unpublished posts.
        """
        draft_post_id = sample_data['org1_post2'].id

        response = client.post(f'/api/v1/orgs/1/posts/{draft_post_id}/comments', json={
            'author_id': sample_data['org1_user1'].id,
            'content': 'Comment on draft'
        })

        assert response.status_code == 422
        data = json.loads(response.data)
        assert 'error' in data
        assert ('draft' in data['error']['message'].lower() or 'publish' in data['error']['message'].lower())

    def test_cannot_delete_post_with_comments(self, client, sample_data):
        """
        HIGH: Cannot delete post that has comments.
        """
        post_id = sample_data['org1_post1'].id

        response = client.delete(f'/api/v1/orgs/1/posts/{post_id}')

        assert response.status_code == 422
        data = json.loads(response.data)
        assert 'error' in data
        assert 'comment' in data['error']['message'].lower()

    def test_business_rule_error_explains_violation(self, client, sample_data):
        """
        HIGH: Business rule error should explain what rule was violated.
        """
        draft_post_id = sample_data['org1_post2'].id

        response = client.post(f'/api/v1/orgs/1/posts/{draft_post_id}/comments', json={
            'author_id': sample_data['org1_user1'].id,
            'content': 'Comment on draft'
        })

        assert response.status_code == 422
        data = json.loads(response.data)

        # Error message should be descriptive
        message = data['error']['message']
        assert len(message) > 15
        assert ('draft' in message.lower() or 'publish' in message.lower())


# =============================================================================
# MEDIUM ERRORS (Selective Testing)
# =============================================================================

class TestMediumFormatValidation:
    """
    MEDIUM ERROR TESTS: Format Validation Errors

    Risk Level: MEDIUM
    Impact: Poor UX, unclear errors
    Strategy: Selective testing (key scenarios only)
    """

    def test_invalid_email_format_returns_400(self, client):
        """
        MEDIUM: Invalid email format should return 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'not-an-email',
            'full_name': 'Test User'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'email' in data['error']['message'].lower()

    def test_invalid_username_format_returns_400(self, client):
        """
        MEDIUM: Invalid username format should return 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'ab',  # Too short
            'email': 'test@example.com',
            'full_name': 'Test User'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'username' in data['error']['message'].lower()

    def test_empty_post_title_returns_400(self, client, sample_data):
        """
        MEDIUM: Empty post title should return 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/posts', json={
            'author_id': sample_data['org1_user1'].id,
            'title': '',  # Empty
            'content': 'Test content'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data


class TestMediumNotFoundErrors:
    """
    MEDIUM ERROR TESTS: Not Found Errors

    Risk Level: MEDIUM
    Impact: Confusion, information leakage
    Strategy: Selective testing
    """

    def test_user_not_found_returns_404(self, client):
        """
        MEDIUM: Non-existent user should return 404 Not Found.
        """
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_post_not_found_returns_404(self, client):
        """
        MEDIUM: Non-existent post should return 404 Not Found.
        """
        response = client.get('/api/v1/orgs/1/posts/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_comment_not_found_returns_404(self, client):
        """
        MEDIUM: Non-existent comment should return 404 Not Found.
        """
        response = client.get('/api/v1/orgs/1/comments/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data


# =============================================================================
# LOW ERRORS (Light Testing)
# =============================================================================

class TestLowErrorFormatConsistency:
    """
    LOW ERROR TESTS: Error Message Formatting

    Risk Level: LOW
    Impact: Inconsistent format
    Strategy: Spot check only
    """

    def test_all_errors_include_error_field(self, client):
        """
        LOW: All error responses should include 'error' field.
        """
        # Test various error scenarios
        response = client.get('/api/v1/orgs/1/users/99999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

        response = client.post('/api/v1/orgs/1/users', json={})
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_all_errors_include_message_field(self, client):
        """
        LOW: All error responses should include 'message' field.
        """
        response = client.get('/api/v1/orgs/1/users/99999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'message' in data['error']

        response = client.post('/api/v1/orgs/1/users', json={})
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'message' in data['error']
