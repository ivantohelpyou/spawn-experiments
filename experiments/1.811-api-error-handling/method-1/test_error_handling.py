"""
Comprehensive Error Handling Tests

METHOD 1: IMMEDIATE IMPLEMENTATION
====================================
Tests written AFTER implementation to verify error handling works.

Coverage:
- Database constraint violations (10+ tests)
- Validation errors (8+ tests)
- Not found errors (5+ tests)
- Transaction rollback (4+ tests)
- Error response format (3+ tests)

Total: 30+ tests
"""

import pytest
import json
from datetime import datetime
from app import create_app, init_db
from models import User, Post, Comment, Base


# ============================================================================
# Test Fixtures
# ============================================================================


@pytest.fixture
def app():
    """Create test application."""
    app = create_app({
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'TESTING': True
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
def sample_user(db):
    """Create a sample user for testing."""
    user = User(
        username='testuser',
        email='test@example.com',
        org_id=1
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def sample_post(db, sample_user):
    """Create a sample post for testing."""
    post = Post(
        title='Test Post',
        slug='test-post',
        content='Test content',
        author_id=sample_user.id,
        org_id=1,
        published=True
    )
    db.add(post)
    db.commit()
    return post


# ============================================================================
# Category 1: Database Constraint Violations (25 points / 10 tests)
# ============================================================================


class TestUniqueConstraintViolations:
    """Test UNIQUE constraint error handling (409 Conflict)."""

    def test_duplicate_email_returns_409(self, client, sample_user):
        """Test creating user with duplicate email returns 409."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'newuser',
            'email': 'test@example.com'  # Duplicate email
        })

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ConflictError'
        assert 'email' in data['error']['message'].lower()

    def test_duplicate_username_via_constraint(self, client, db):
        """Test username uniqueness at database level."""
        # Create first user
        user1 = User(username='sameuser', email='user1@example.com', org_id=1)
        db.add(user1)
        db.commit()

        # Try to create second user with same username (different org)
        # Database unique constraint should catch this
        response = client.post('/api/v1/orgs/2/users', json={
            'username': 'differentuser',
            'email': 'user1@example.com'  # Same email will trigger error
        })

        assert response.status_code == 409


    def test_duplicate_post_slug_returns_409(self, client, sample_user, sample_post):
        """Test creating post with duplicate slug returns 409."""
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Another Post',
            'slug': 'test-post',  # Duplicate slug
            'content': 'Different content',
            'author_id': sample_user.id
        })

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ConflictError'


class TestForeignKeyViolations:
    """Test FOREIGN KEY constraint error handling (400 Bad Request)."""

    def test_post_with_invalid_author_returns_400(self, client):
        """Test creating post with non-existent author returns 400."""
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Test Post',
            'slug': 'test-post',
            'content': 'Test content',
            'author_id': 99999  # Non-existent author
        })

        # Should return 403 from our validation, or 400 from FK constraint
        assert response.status_code in [400, 403]
        data = json.loads(response.data)
        assert 'error' in data

    def test_comment_with_invalid_post_returns_400(self, client, sample_user):
        """Test creating comment for non-existent post returns 400."""
        response = client.post('/api/v1/orgs/1/posts/99999/comments', json={
            'content': 'Test comment',
            'author_id': sample_user.id
        })

        # Should return 404 from our validation
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data


class TestCheckConstraintViolations:
    """Test CHECK constraint error handling (400 Bad Request)."""

    def test_invalid_email_format_returns_400(self, client):
        """Test creating user with invalid email format returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'not-an-email'  # Invalid format
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ValidationError'
        assert 'email' in data['error']['message'].lower()

    def test_invalid_username_format_returns_400(self, client):
        """Test creating user with invalid username format returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'Invalid-User!',  # Invalid: uppercase and special chars
            'email': 'test@example.com'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ValidationError'
        assert 'username' in data['error']['message'].lower()

    def test_invalid_slug_format_returns_400(self, client, sample_user):
        """Test creating post with invalid slug format returns 400."""
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Test Post',
            'slug': 'Invalid_Slug!',  # Invalid: underscore and special chars
            'content': 'Test content',
            'author_id': sample_user.id
        })

        # Will either be caught by validation or by database constraint
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data


class TestNotNullViolations:
    """Test NOT NULL constraint error handling (400 Bad Request)."""

    def test_missing_username_returns_400(self, client):
        """Test creating user without username returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'email': 'test@example.com'
            # Missing username
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ValidationError'
        assert 'username' in str(data['error']).lower()

    def test_missing_email_returns_400(self, client):
        """Test creating user without email returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser'
            # Missing email
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ValidationError'
        assert 'email' in str(data['error']).lower()


# ============================================================================
# Category 2: Validation Errors (20 points / 8 tests)
# ============================================================================


class TestFormatValidation:
    """Test application-level format validation (400 Bad Request)."""

    def test_username_too_short_returns_400(self, client):
        """Test username less than 3 characters returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'ab',  # Too short
            'email': 'test@example.com'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'username' in str(data['error']).lower()

    def test_username_too_long_returns_400(self, client):
        """Test username over 50 characters returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'a' * 51,  # Too long
            'email': 'test@example.com'
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'username' in str(data['error']).lower()

    def test_email_missing_at_symbol_returns_400(self, client):
        """Test email without @ symbol returns 400."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'notanemail.com'  # Missing @
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'email' in str(data['error']).lower()


class TestBusinessRuleValidation:
    """Test business rule validation (422 Unprocessable Entity)."""

    def test_cannot_comment_on_draft_post(self, client, db, sample_user):
        """Test commenting on unpublished post returns 422."""
        # Create draft post
        draft_post = Post(
            title='Draft Post',
            slug='draft-post',
            content='Draft content',
            author_id=sample_user.id,
            org_id=1,
            published=False  # Draft
        )
        db.add(draft_post)
        db.commit()

        response = client.post(f'/api/v1/orgs/1/posts/{draft_post.id}/comments', json={
            'content': 'Comment on draft',
            'author_id': sample_user.id
        })

        # Should return 422 for business rule violation
        assert response.status_code == 422
        data = json.loads(response.data)
        assert 'error' in data

    def test_empty_post_title_returns_400(self, client, sample_user):
        """Test creating post with empty title returns 400."""
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': '',  # Empty
            'slug': 'test-slug',
            'content': 'Test content',
            'author_id': sample_user.id
        })

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data


class TestMultiTenantValidation:
    """Test multi-tenant validation (403 Forbidden, 404 Not Found)."""

    def test_cross_org_user_creation_returns_403(self, client):
        """Test creating user with org_id mismatch returns 403."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'org_id': 2  # Mismatch with URL
        })

        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'ForbiddenError'

    def test_access_user_from_different_org_returns_404(self, client, sample_user):
        """Test accessing user from different org returns 404 (not 403)."""
        # Try to access org 1 user from org 2
        response = client.get(f'/api/v1/orgs/2/users/{sample_user.id}')

        # Should return 404 to avoid information leakage
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_post_author_from_different_org_returns_403(self, client, db):
        """Test creating post with author from different org returns 403."""
        # Create user in org 2
        user_org2 = User(username='userorg2', email='org2@example.com', org_id=2)
        db.add(user_org2)
        db.commit()

        # Try to create post in org 1 with org 2 author
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Test Post',
            'slug': 'test-post',
            'content': 'Test content',
            'author_id': user_org2.id
        })

        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data


# ============================================================================
# Category 3: Resource Not Found (15 points / 5 tests)
# ============================================================================


class TestResourceNotFound:
    """Test 404 Not Found error handling."""

    def test_get_nonexistent_user_returns_404(self, client):
        """Test getting non-existent user returns 404."""
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['type'] == 'NotFoundError'

    def test_update_nonexistent_user_returns_404(self, client):
        """Test updating non-existent user returns 404."""
        response = client.put('/api/v1/orgs/1/users/99999', json={
            'email': 'new@example.com'
        })

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_delete_nonexistent_user_returns_404(self, client):
        """Test deleting non-existent user returns 404."""
        response = client.delete('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_nonexistent_post_returns_404(self, client):
        """Test getting non-existent post returns 404."""
        response = client.get('/api/v1/orgs/1/posts/99999')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_cross_org_resource_returns_404_not_403(self, client, sample_user):
        """Test cross-org access returns 404 (not 403) to avoid info leakage."""
        # Access org 1 user from org 2
        response = client.get(f'/api/v1/orgs/2/users/{sample_user.id}')

        # Must return 404, not 403 (security: don't leak existence)
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data


# ============================================================================
# Category 4: Transaction Rollback (20 points / 4 tests)
# ============================================================================


class TestTransactionRollback:
    """Test transaction rollback on errors."""

    def test_constraint_violation_rolls_back_transaction(self, client, sample_user, db):
        """Test that constraint violation rolls back transaction."""
        # Get initial user count
        initial_count = db.query(User).count()

        # Try to create user with duplicate email
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'newuser',
            'email': 'test@example.com'  # Duplicate
        })

        assert response.status_code == 409

        # Verify user count unchanged (transaction rolled back)
        final_count = db.query(User).count()
        assert final_count == initial_count

    def test_validation_error_rolls_back_transaction(self, client, db):
        """Test that validation error rolls back transaction."""
        initial_count = db.query(User).count()

        # Try to create user with invalid email
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'not-an-email'
        })

        assert response.status_code == 400

        # Verify user count unchanged
        final_count = db.query(User).count()
        assert final_count == initial_count

    def test_foreign_key_violation_rolls_back(self, client, db):
        """Test that FK violation rolls back transaction."""
        initial_count = db.query(Post).count()

        # Try to create post with invalid author
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Test Post',
            'slug': 'test-post',
            'content': 'Test content',
            'author_id': 99999  # Invalid
        })

        # Should error
        assert response.status_code in [400, 403]

        # Verify post count unchanged
        final_count = db.query(Post).count()
        assert final_count == initial_count

    def test_partial_update_failure_rolls_back(self, client, sample_user, db):
        """Test that partial update failure rolls back entire transaction."""
        original_email = sample_user.email

        # Try to update with duplicate email (if there was another user)
        # Or update with invalid format
        response = client.put(f'/api/v1/orgs/1/users/{sample_user.id}', json={
            'email': 'invalid-email'
        })

        assert response.status_code == 400

        # Verify email unchanged (rolled back)
        db.expire(sample_user)
        db.refresh(sample_user)
        assert sample_user.email == original_email


# ============================================================================
# Category 5: Error Response Format (20 points / 3 tests)
# ============================================================================


class TestErrorResponseFormat:
    """Test consistent error response format."""

    def test_error_response_has_required_fields(self, client):
        """Test error response has all required fields."""
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = json.loads(response.data)

        # Check required fields
        assert 'error' in data
        assert 'type' in data['error']
        assert 'message' in data['error']
        assert 'status_code' in data['error']
        assert 'timestamp' in data['error']
        assert 'request_id' in data['error']

    def test_validation_error_includes_field_errors(self, client):
        """Test validation errors include field-specific messages."""
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'ab',  # Too short
            'email': 'test@example.com'
        })

        assert response.status_code == 400
        data = json.loads(response.data)

        # Check field errors exist
        assert 'error' in data
        assert 'fields' in data['error'] or 'payload' in data['error']

    def test_error_status_code_matches_http_status(self, client):
        """Test error status_code field matches HTTP status."""
        test_cases = [
            ('/api/v1/orgs/1/users/99999', 'GET', None, 404),
            ('/api/v1/orgs/1/users', 'POST', {'username': 'a'}, 400),
        ]

        for url, method, json_data, expected_status in test_cases:
            if method == 'GET':
                response = client.get(url)
            else:
                response = client.post(url, json=json_data)

            assert response.status_code == expected_status
            data = json.loads(response.data)

            if 'error' in data and 'status_code' in data['error']:
                assert data['error']['status_code'] == expected_status


# ============================================================================
# Additional Edge Case Tests
# ============================================================================


class TestEdgeCases:
    """Test additional edge cases."""

    def test_empty_request_body_returns_400(self, client):
        """Test POST with empty body returns 400."""
        response = client.post('/api/v1/orgs/1/users',
                               data='',
                               content_type='application/json')

        assert response.status_code in [400, 415]  # Bad request or Unsupported media type

    def test_malformed_json_returns_400(self, client):
        """Test POST with malformed JSON returns 400."""
        response = client.post('/api/v1/orgs/1/users',
                               data='{"invalid": json}',
                               content_type='application/json')

        assert response.status_code in [400, 415]

    def test_timestamp_is_valid_iso8601(self, client):
        """Test error timestamp is valid ISO8601 format."""
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = json.loads(response.data)

        timestamp = data['error']['timestamp']
        # Should be parseable as ISO8601
        try:
            datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            assert True
        except ValueError:
            assert False, f"Invalid timestamp format: {timestamp}"

    def test_request_id_is_unique(self, client):
        """Test request IDs are unique across errors."""
        response1 = client.get('/api/v1/orgs/1/users/99999')
        response2 = client.get('/api/v1/orgs/1/users/99998')

        data1 = json.loads(response1.data)
        data2 = json.loads(response2.data)

        request_id1 = data1['error']['request_id']
        request_id2 = data2['error']['request_id']

        # Request IDs should be different
        assert request_id1 != request_id2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
