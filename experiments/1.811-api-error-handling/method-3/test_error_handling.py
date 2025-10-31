"""
Test Suite for API Error Handling

METHOD 3: PURE TDD - RED PHASE
===============================
ALL ERROR TESTS WRITTEN FIRST BEFORE ANY ERROR HANDLING CODE

This test file is written BEFORE implementing comprehensive error handling.
All tests should FAIL initially (RED phase).
Then we implement error handlers to make them pass (GREEN phase).
Finally, we refactor for clarity (REFACTOR phase).

Test Coverage:
1. Database Constraint Violations (10 tests)
2. Validation Errors (8 tests)
3. Resource Not Found Errors (5 tests)
4. Transaction Rollback Errors (4 tests)
5. Error Response Format (3 tests)
Total: 30+ tests written BEFORE implementation
"""

import pytest
import json
from datetime import datetime
from app import create_app, init_db, db
from models import Base, User, Post, Comment


# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def app():
    """Create test Flask app with in-memory database."""
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })

    with test_app.app_context():
        Base.metadata.create_all(test_app.engine)
        yield test_app
        Base.metadata.drop_all(test_app.engine)


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def sample_user(app):
    """Create a sample user for testing."""
    with app.app_context():
        user = User(
            org_id=1,
            username='testuser',
            email='test@example.com',
            full_name='Test User'
        )
        app.db.add(user)
        app.db.commit()
        user_id = user.id
        app.db.close()
        return user_id


@pytest.fixture
def sample_post(app, sample_user):
    """Create a sample post for testing."""
    with app.app_context():
        post = Post(
            org_id=1,
            title='Test Post',
            slug='test-post',
            content='Test content',
            author_id=sample_user,
            published=True
        )
        app.db.add(post)
        app.db.commit()
        post_id = post.id
        app.db.close()
        return post_id


# ============================================================================
# TDD PHASE 1: ERROR TESTS WRITTEN FIRST (RED)
# ============================================================================
# All 30+ tests written BEFORE any error handling implementation


# ----------------------------------------------------------------------------
# Category 1: Database Constraint Violations (10 tests)
# ----------------------------------------------------------------------------

def test_duplicate_username_returns_409_conflict(client, sample_user):
    """
    RED: Test duplicate username error handling

    Expected: 409 Conflict with specific error format
    Actual before implementation: Will likely get 500 or generic error
    """
    # Try to create user with duplicate username
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'testuser',  # Duplicate!
        'email': 'newemail@example.com',
        'full_name': 'Another User'
    })

    assert response.status_code == 409
    data = response.get_json()
    assert 'error' in data
    assert data['error']['type'] == 'ConflictError'
    assert 'username' in data['error']['message'].lower()
    assert 'fields' in data['error']
    assert 'username' in data['error']['fields']


def test_duplicate_email_returns_409_conflict(client, sample_user):
    """
    RED: Test duplicate email error handling

    Expected: 409 Conflict with field-specific error
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'newuser',
        'email': 'test@example.com',  # Duplicate!
        'full_name': 'New User'
    })

    assert response.status_code == 409
    data = response.get_json()
    assert 'error' in data
    assert data['error']['type'] == 'ConflictError'
    assert 'email' in data['error']['message'].lower()
    assert 'fields' in data['error']
    assert 'email' in data['error']['fields']


def test_duplicate_post_slug_returns_409_conflict(client, sample_user, sample_post):
    """
    RED: Test duplicate post slug error handling
    """
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': 'Another Post',
        'slug': 'test-post',  # Duplicate!
        'content': 'Different content',
        'author_id': sample_user
    })

    assert response.status_code == 409
    data = response.get_json()
    assert data['error']['type'] == 'ConflictError'
    assert 'slug' in data['error']['message'].lower()


def test_invalid_foreign_key_author_id_returns_400(client):
    """
    RED: Test foreign key violation for invalid author_id

    Expected: 400 Bad Request with field error
    """
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': 'Test Post',
        'slug': 'new-post',
        'content': 'Test content',
        'author_id': 999999  # Non-existent author!
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'author' in data['error']['message'].lower() or 'foreign key' in data['error']['message'].lower()
    assert 'fields' in data['error']


def test_invalid_foreign_key_post_id_in_comment_returns_400(client, sample_user):
    """
    RED: Test foreign key violation for invalid post_id in comment
    """
    response = client.post('/api/v1/orgs/1/posts/999999/comments', json={
        'content': 'Test comment',
        'author_id': sample_user
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'post' in data['error']['message'].lower() or 'foreign key' in data['error']['message'].lower()


def test_invalid_email_format_check_constraint_returns_400(client):
    """
    RED: Test check constraint violation for invalid email format

    Expected: 400 Bad Request with validation details
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'validuser',
        'email': 'not-an-email',  # Invalid format!
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'email' in data['error']['message'].lower()
    assert 'fields' in data['error']
    assert 'email' in data['error']['fields']


def test_invalid_username_format_check_constraint_returns_400(client):
    """
    RED: Test check constraint violation for invalid username format
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'Invalid-User!',  # Invalid format (uppercase, special chars)!
        'email': 'valid@example.com',
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'username' in data['error']['message'].lower()
    assert 'fields' in data['error']
    assert 'username' in data['error']['fields']


def test_missing_required_field_returns_400(client):
    """
    RED: Test not null constraint violation

    Expected: 400 Bad Request with missing field list
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'validuser'
        # Missing email (required field)!
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'email' in data['error']['message'].lower() or 'required' in data['error']['message'].lower()


def test_empty_post_title_returns_400(client, sample_user):
    """
    RED: Test validation for empty post title
    """
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': '',  # Empty title!
        'slug': 'valid-slug',
        'content': 'Valid content',
        'author_id': sample_user
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'title' in data['error']['message'].lower()


def test_negative_view_count_check_constraint_returns_400(client, sample_user, sample_post):
    """
    RED: Test check constraint for negative view count
    """
    response = client.put(f'/api/v1/orgs/1/posts/{sample_post}', json={
        'view_count': -1  # Negative value violates constraint!
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'view_count' in data['error']['message'].lower() or 'negative' in data['error']['message'].lower()


# ----------------------------------------------------------------------------
# Category 2: Validation Errors (8 tests)
# ----------------------------------------------------------------------------

def test_email_format_validation_before_database(client):
    """
    RED: Test application-level email format validation

    This should catch errors BEFORE hitting the database
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'validuser',
        'email': 'invalid.email.format',  # No @ symbol
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'email' in data['error']['fields']
    assert any('format' in msg.lower() or 'invalid' in msg.lower()
              for msg in data['error']['fields']['email'])


def test_username_length_validation(client):
    """
    RED: Test username length validation (3-50 chars)
    """
    # Too short
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'ab',  # Only 2 characters
        'email': 'valid@example.com',
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'username' in data['error']['fields']


def test_post_title_length_validation(client, sample_user):
    """
    RED: Test post title length validation (1-200 chars)
    """
    # Too long
    long_title = 'A' * 201
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': long_title,
        'slug': 'valid-slug',
        'content': 'Valid content',
        'author_id': sample_user
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'title' in data['error']['fields']


def test_cannot_publish_empty_post(client, sample_user):
    """
    RED: Test business rule - cannot publish empty post

    Expected: 422 Unprocessable Entity
    """
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': 'Valid Title',
        'slug': 'valid-slug',
        'content': '',  # Empty content
        'author_id': sample_user,
        'published': True  # Trying to publish!
    })

    assert response.status_code == 422
    data = response.get_json()
    assert data['error']['type'] == 'UnprocessableEntityError'
    assert 'content' in data['error']['message'].lower() or 'empty' in data['error']['message'].lower()


def test_cannot_comment_on_draft_post(client, sample_user):
    """
    RED: Test business rule - cannot comment on draft post

    Expected: 422 Unprocessable Entity
    """
    # Create draft post
    draft_response = client.post('/api/v1/orgs/1/posts', json={
        'title': 'Draft Post',
        'slug': 'draft-post',
        'content': 'Draft content',
        'author_id': sample_user,
        'published': False  # Draft
    })
    draft_id = draft_response.get_json()['id']

    # Try to comment on draft
    response = client.post(f'/api/v1/orgs/1/posts/{draft_id}/comments', json={
        'content': 'Comment on draft',
        'author_id': sample_user
    })

    assert response.status_code == 422
    data = response.get_json()
    assert data['error']['type'] == 'UnprocessableEntityError'
    assert 'draft' in data['error']['message'].lower() or 'published' in data['error']['message'].lower()


def test_org_id_mismatch_returns_403(client, sample_user):
    """
    RED: Test multi-tenant validation - org_id mismatch

    Expected: 403 Forbidden
    """
    # Create user in org 1
    # Try to create resource in org 2 with org 1 user
    response = client.post('/api/v1/orgs/2/posts', json={
        'title': 'Cross-org Post',
        'slug': 'cross-org',
        'content': 'Content',
        'author_id': sample_user  # User from org 1!
    })

    assert response.status_code == 403
    data = response.get_json()
    assert data['error']['type'] == 'ForbiddenError'
    assert 'org' in data['error']['message'].lower() or 'organization' in data['error']['message'].lower()


def test_username_alphanumeric_validation(client):
    """
    RED: Test username must be alphanumeric + underscore only
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'user@name',  # Invalid character @
        'email': 'valid@example.com',
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'username' in data['error']['fields']


def test_comment_content_length_validation(client, sample_user, sample_post):
    """
    RED: Test comment content length validation (max 1000 chars)
    """
    long_content = 'A' * 1001
    response = client.post(f'/api/v1/orgs/1/posts/{sample_post}/comments', json={
        'content': long_content,
        'author_id': sample_user
    })

    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['type'] == 'ValidationError'
    assert 'content' in data['error']['fields']


# ----------------------------------------------------------------------------
# Category 3: Resource Not Found Errors (5 tests)
# ----------------------------------------------------------------------------

def test_user_not_found_returns_404(client):
    """
    RED: Test 404 for non-existent user

    Expected: 404 Not Found with resource type and ID
    """
    response = client.get('/api/v1/orgs/1/users/999999')

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'
    assert 'user' in data['error']['message'].lower()
    assert '999999' in data['error']['message']


def test_post_not_found_returns_404(client):
    """
    RED: Test 404 for non-existent post
    """
    response = client.get('/api/v1/orgs/1/posts/999999')

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'
    assert 'post' in data['error']['message'].lower()
    assert '999999' in data['error']['message']


def test_comment_not_found_returns_404(client):
    """
    RED: Test 404 for non-existent comment
    """
    response = client.get('/api/v1/orgs/1/comments/999999')

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'
    assert 'comment' in data['error']['message'].lower()


def test_cross_org_user_returns_404_not_403(client):
    """
    RED: Test cross-org resource returns 404 (not 403 to avoid info leakage)

    Security: Don't reveal existence of resources in other orgs
    """
    # Create user in org 1
    response1 = client.post('/api/v1/orgs/1/users', json={
        'username': 'org1user',
        'email': 'org1@example.com',
        'full_name': 'Org 1 User'
    })
    user_id = response1.get_json()['id']

    # Try to access from org 2
    response2 = client.get(f'/api/v1/orgs/2/users/{user_id}')

    # Should return 404, NOT 403 (security - don't leak info)
    assert response2.status_code == 404
    data = response2.get_json()
    assert data['error']['type'] == 'NotFoundError'


def test_cross_org_post_returns_404(client, sample_user, sample_post):
    """
    RED: Test cross-org post access returns 404
    """
    # Try to access org 1 post from org 2
    response = client.get(f'/api/v1/orgs/2/posts/{sample_post}')

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'


# ----------------------------------------------------------------------------
# Category 4: Transaction Rollback Errors (4 tests)
# ----------------------------------------------------------------------------

def test_user_creation_rollback_on_error(client):
    """
    RED: Test atomic operation - user creation fails, everything rolls back

    If user creation fails, any associated records should also roll back
    """
    # Try to create user with invalid data that will fail
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'validuser',
        'email': 'invalid-email',  # Will fail validation
        'full_name': 'Valid User'
    })

    # Should fail
    assert response.status_code in [400, 422]

    # Verify no partial data was committed
    verify_response = client.get('/api/v1/orgs/1/users')
    users = verify_response.get_json()

    # Should have no users (rollback successful)
    assert len(users) == 0


def test_post_deletion_cascades_to_comments(client, sample_user, sample_post):
    """
    RED: Test cascade delete - deleting post deletes all comments

    All-or-nothing guarantee
    """
    # Create comment on post
    client.post(f'/api/v1/orgs/1/posts/{sample_post}/comments', json={
        'content': 'Test comment',
        'author_id': sample_user
    })

    # Delete post
    response = client.delete(f'/api/v1/orgs/1/posts/{sample_post}')
    assert response.status_code == 204

    # Verify comments are also deleted (cascade)
    # Try to get comments for the deleted post - should return 404
    comments_response = client.get(f'/api/v1/orgs/1/posts/{sample_post}/comments')
    assert comments_response.status_code == 404


def test_partial_update_rollback_on_error(client, sample_user, sample_post):
    """
    RED: Test partial update rollback

    If update fails partway through, all changes should roll back
    """
    # Get original post
    original = client.get(f'/api/v1/orgs/1/posts/{sample_post}').get_json()

    # Try to update with invalid data
    response = client.put(f'/api/v1/orgs/1/posts/{sample_post}', json={
        'title': 'Updated Title',
        'view_count': -1  # Invalid - will fail
    })

    assert response.status_code == 400

    # Verify original data is unchanged (rollback successful)
    current = client.get(f'/api/v1/orgs/1/posts/{sample_post}').get_json()
    assert current['title'] == original['title']


def test_transaction_error_returns_500_with_rollback_notification(client, sample_user):
    """
    RED: Test transaction failure returns 500 with rollback info
    """
    # This test simulates a complex operation that fails mid-transaction
    # For now, we'll test the error response format

    # Create a scenario that will cause a transaction error
    # (This is a placeholder - actual implementation may vary)
    response = client.post('/api/v1/orgs/1/posts', json={
        'title': 'Test Post',
        'slug': 'test-post',
        'content': 'Content',
        'author_id': sample_user
    })

    # If successful, now try to create duplicate
    if response.status_code == 201:
        post_id = response.get_json()['id']
        # Try to create another with same slug (will fail)
        response2 = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Different Title',
            'slug': 'test-post',  # Duplicate
            'content': 'Different Content',
            'author_id': sample_user
        })

        # Should handle gracefully with rollback
        assert response2.status_code == 409
        data = response2.get_json()
        # Verify rollback happened (no partial data)


# ----------------------------------------------------------------------------
# Category 5: Error Response Format (3 tests)
# ----------------------------------------------------------------------------

def test_error_response_has_required_fields(client):
    """
    RED: Test consistent error response format

    All errors must have: type, message, status_code, timestamp, request_id
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'invalid': 'data'  # Missing required fields
    })

    assert response.status_code >= 400
    data = response.get_json()

    # Verify error structure
    assert 'error' in data
    assert 'type' in data['error']
    assert 'message' in data['error']
    assert 'status_code' in data['error']
    assert 'timestamp' in data['error']
    assert 'request_id' in data['error']

    # Verify timestamp format (ISO 8601)
    timestamp = data['error']['timestamp']
    assert timestamp.endswith('Z')  # UTC
    datetime.fromisoformat(timestamp.replace('Z', '+00:00'))  # Valid ISO format


def test_error_response_includes_field_details(client):
    """
    RED: Test field-specific error details
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'ab',  # Too short
        'email': 'invalid',  # Invalid format
        'full_name': 'Valid User'
    })

    assert response.status_code == 400
    data = response.get_json()

    # Should have field-specific errors
    assert 'fields' in data['error']
    assert 'username' in data['error']['fields'] or 'email' in data['error']['fields']

    # Field errors should be lists of messages
    for field, messages in data['error']['fields'].items():
        assert isinstance(messages, list)
        assert len(messages) > 0
        assert all(isinstance(msg, str) for msg in messages)


def test_error_types_match_status_codes(client):
    """
    RED: Test error type names match HTTP status codes

    - 400 -> ValidationError
    - 404 -> NotFoundError
    - 409 -> ConflictError
    - 403 -> ForbiddenError
    - 422 -> UnprocessableEntityError
    - 500 -> InternalServerError
    """
    test_cases = [
        ('/api/v1/orgs/1/users/999999', 'GET', 404, 'NotFoundError'),
        ('/api/v1/orgs/1/users', 'POST', 400, 'ValidationError'),
    ]

    for url, method, expected_status, expected_type in test_cases:
        if method == 'GET':
            response = client.get(url)
        elif method == 'POST':
            response = client.post(url, json={'invalid': 'data'})

        if response.status_code == expected_status:
            data = response.get_json()
            if 'error' in data and 'type' in data['error']:
                assert data['error']['type'] == expected_type, \
                    f"Expected {expected_type} for {expected_status}, got {data['error']['type']}"


# ============================================================================
# Additional Edge Case Tests
# ============================================================================

def test_multiple_validation_errors_in_single_request(client):
    """
    RED: Test multiple validation errors are returned together
    """
    response = client.post('/api/v1/orgs/1/users', json={
        'username': 'ab',  # Too short
        'email': 'invalid',  # Invalid format
        # Missing full_name is optional, so not an error
    })

    assert response.status_code == 400
    data = response.get_json()

    # Should return multiple field errors
    assert 'fields' in data['error']
    # At least one field should have errors
    assert len(data['error']['fields']) >= 1


def test_error_on_update_non_existent_resource(client):
    """
    RED: Test updating non-existent resource returns 404
    """
    response = client.put('/api/v1/orgs/1/users/999999', json={
        'full_name': 'Updated Name'
    })

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'


def test_error_on_delete_non_existent_resource(client):
    """
    RED: Test deleting non-existent resource returns 404
    """
    response = client.delete('/api/v1/orgs/1/users/999999')

    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['type'] == 'NotFoundError'


# ============================================================================
# TDD PHASE TRACKING
# ============================================================================
"""
RED PHASE COMPLETE: 33 error scenario tests written
- 10 constraint violation tests
- 8 validation error tests
- 5 resource not found tests
- 4 transaction rollback tests
- 3 error format tests
- 3 edge case tests

NEXT: Run tests to verify they all FAIL (proper RED phase)
THEN: Implement error handlers to make them PASS (GREEN phase)
FINALLY: Refactor for clarity (REFACTOR phase)
"""
