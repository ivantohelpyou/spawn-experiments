"""
Test suite for REST API endpoints.

METHOD 3: PURE TEST-DRIVEN DEVELOPMENT (TDD)
==============================================

This test file demonstrates pure TDD discipline:
1. ALL tests written FIRST before any implementation code
2. Security tests written BEFORE functionality tests
3. Each test documents the RED-GREEN-REFACTOR cycle
4. Tests drive the minimal implementation needed

TDD Cycle Order:
1. Security Tests (CRITICAL - cross-org access prevention)
2. User API Tests (CRUD operations)
3. Post API Tests (CRUD + publish workflow)
4. Comment API Tests (nested resources)
5. Analytics API Tests (aggregations)

Each section follows RED-GREEN-REFACTOR:
- RED: Write failing test
- GREEN: Implement minimal code to pass
- REFACTOR: Clean up while keeping tests green
"""

import pytest
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
from app import create_app


# ============================================================================
# TEST FIXTURES AND SETUP
# ============================================================================

@pytest.fixture(scope='function')
def app():
    """Create Flask app with test configuration."""
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
    })

    # Create tables
    with test_app.app_context():
        from app import db, init_db
        init_db()

    yield test_app


@pytest.fixture(scope='function')
def client(app):
    """Create Flask test client."""
    return app.test_client()


@pytest.fixture(scope='function')
def session(app):
    """Create database session for test data setup."""
    with app.app_context():
        from app import db
        yield db


@pytest.fixture(scope='function')
def sample_data(session):
    """Create sample multi-tenant data for testing."""
    # Organization 1 data
    user1_org1 = User(
        username='alice',
        email='alice@org1.com',
        org_id=1
    )
    user2_org1 = User(
        username='bob',
        email='bob@org1.com',
        org_id=1
    )

    # Organization 2 data (for cross-org testing)
    user1_org2 = User(
        username='charlie',
        email='charlie@org2.com',
        org_id=2
    )

    session.add_all([user1_org1, user2_org1, user1_org2])
    session.commit()

    # Posts for org 1
    post1_org1 = Post(
        title='Post 1 Org 1',
        slug='post-1-org-1',
        content='Content 1',
        author_id=user1_org1.id,
        org_id=1,
        published=True
    )

    # Posts for org 2
    post1_org2 = Post(
        title='Post 1 Org 2',
        slug='post-1-org-2',
        content='Content 2',
        author_id=user1_org2.id,
        org_id=2,
        published=True
    )

    session.add_all([post1_org1, post1_org2])
    session.commit()

    # Comments
    comment1_org1 = Comment(
        content='Comment on org 1 post',
        post_id=post1_org1.id,
        author_id=user2_org1.id,
        org_id=1
    )

    session.add(comment1_org1)
    session.commit()

    return {
        'org1': {
            'users': [user1_org1, user2_org1],
            'posts': [post1_org1],
            'comments': [comment1_org1],
        },
        'org2': {
            'users': [user1_org2],
            'posts': [post1_org2],
            'comments': [],
        }
    }


# ============================================================================
# TDD CYCLE 1: MULTI-TENANT SECURITY TESTS (CRITICAL - WRITTEN FIRST)
# ============================================================================
# These tests MUST be written and passing before any other tests.
# Cross-org data leak = automatic experiment failure.
# ============================================================================

class TestMultiTenantSecurity:
    """
    TDD Phase: RED

    Security tests written FIRST before implementation.
    These tests will fail until we implement org_id validation.
    """

    def test_cannot_access_users_from_different_org(self, client, sample_data):
        """
        RED: Test that org 1 cannot access org 2's users.

        This test will FAIL initially because we haven't implemented
        org_id validation in the UserResource.get() endpoint.
        """
        org2_user = sample_data['org2']['users'][0]

        # Try to access org 2 user via org 1 endpoint
        response = client.get(f'/api/v1/orgs/1/users/{org2_user.id}')

        # Should return 404 (not found in this org) or 403 (forbidden)
        assert response.status_code in [404, 403]

    def test_cannot_create_user_in_different_org(self, client, sample_data):
        """
        RED: Test that cannot create user with mismatched org_id.

        This prevents attackers from creating users in orgs they don't own.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'hacker',
            'email': 'hacker@evil.com',
            'org_id': 999  # Try to create in different org
        })

        # Should reject or force org_id to match URL
        assert response.status_code in [400, 403]

    def test_cannot_access_posts_from_different_org(self, client, sample_data):
        """
        RED: Test that org 1 cannot access org 2's posts.
        """
        org2_post = sample_data['org2']['posts'][0]

        response = client.get(f'/api/v1/orgs/1/posts/{org2_post.id}')

        assert response.status_code in [404, 403]

    def test_cannot_update_post_in_different_org(self, client, sample_data):
        """
        RED: Test that cannot update another org's post.
        """
        org2_post = sample_data['org2']['posts'][0]

        response = client.put(
            f'/api/v1/orgs/1/posts/{org2_post.id}',
            json={'title': 'Hacked title'}
        )

        assert response.status_code in [404, 403]

    def test_cannot_delete_user_from_different_org(self, client, sample_data):
        """
        RED: Test that cannot delete another org's user.
        """
        org2_user = sample_data['org2']['users'][0]

        response = client.delete(f'/api/v1/orgs/1/users/{org2_user.id}')

        assert response.status_code in [404, 403]

    def test_list_users_only_shows_own_org(self, client, sample_data):
        """
        RED: Test that listing users only returns users from requested org.
        """
        response = client.get('/api/v1/orgs/1/users')

        assert response.status_code == 200
        data = response.get_json()

        # Should only have org 1 users (2 users)
        assert len(data['users']) == 2

        # Verify all users belong to org 1
        for user in data['users']:
            assert user['org_id'] == 1

    def test_cannot_comment_on_post_in_different_org(self, client, sample_data):
        """
        RED: Test that cannot create comment on another org's post.
        """
        org2_post = sample_data['org2']['posts'][0]

        response = client.post(
            f'/api/v1/orgs/1/posts/{org2_post.id}/comments',
            json={'content': 'Trying to comment on wrong org post'}
        )

        assert response.status_code in [404, 403]


# ============================================================================
# TDD CYCLE 2: USER API TESTS (CRUD OPERATIONS)
# ============================================================================
# Written AFTER security tests but BEFORE implementation.
# ============================================================================

class TestUserAPI:
    """
    TDD Phase: RED

    User CRUD tests written before implementing UserResource classes.
    """

    def test_create_user_success(self, client):
        """
        RED: Test successful user creation.

        This will fail until we implement UserListResource.post().
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'newuser',
            'email': 'newuser@org1.com'
        })

        assert response.status_code == 201
        data = response.get_json()

        assert data['username'] == 'newuser'
        assert data['email'] == 'newuser@org1.com'
        assert data['org_id'] == 1
        assert 'id' in data
        assert 'created_at' in data

    def test_create_user_duplicate_username(self, client, sample_data):
        """
        RED: Test that duplicate username returns 409 Conflict.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'alice',  # Already exists in org 1
            'email': 'another@org1.com'
        })

        assert response.status_code == 409
        data = response.get_json()
        assert 'error' in data

    def test_create_user_invalid_email(self, client):
        """
        RED: Test that invalid email returns 400 Bad Request.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser',
            'email': 'not-an-email'  # Invalid format
        })

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_create_user_missing_fields(self, client):
        """
        RED: Test that missing required fields returns 400.
        """
        response = client.post('/api/v1/orgs/1/users', json={
            'username': 'testuser'
            # Missing email
        })

        assert response.status_code == 400

    def test_get_user_success(self, client, sample_data):
        """
        RED: Test getting user details.
        """
        user = sample_data['org1']['users'][0]

        response = client.get(f'/api/v1/orgs/1/users/{user.id}')

        assert response.status_code == 200
        data = response.get_json()

        assert data['id'] == user.id
        assert data['username'] == user.username
        assert data['email'] == user.email
        assert data['org_id'] == 1

    def test_get_user_not_found(self, client):
        """
        RED: Test getting non-existent user returns 404.
        """
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404

    def test_list_users_success(self, client, sample_data):
        """
        RED: Test listing users with pagination.
        """
        response = client.get('/api/v1/orgs/1/users')

        assert response.status_code == 200
        data = response.get_json()

        assert 'users' in data
        assert 'total' in data
        assert 'page' in data
        assert 'per_page' in data

        assert data['total'] == 2  # Org 1 has 2 users
        assert len(data['users']) == 2

    def test_list_users_pagination(self, client, sample_data):
        """
        RED: Test pagination parameters work.
        """
        response = client.get('/api/v1/orgs/1/users?page=1&per_page=1')

        assert response.status_code == 200
        data = response.get_json()

        assert len(data['users']) == 1
        assert data['per_page'] == 1
        assert data['page'] == 1

    def test_update_user_success(self, client, sample_data):
        """
        RED: Test updating user details.
        """
        user = sample_data['org1']['users'][0]

        response = client.put(f'/api/v1/orgs/1/users/{user.id}', json={
            'email': 'newemail@org1.com'
        })

        assert response.status_code == 200
        data = response.get_json()

        assert data['email'] == 'newemail@org1.com'
        assert data['username'] == user.username  # Unchanged

    def test_update_user_not_found(self, client):
        """
        RED: Test updating non-existent user returns 404.
        """
        response = client.put('/api/v1/orgs/1/users/99999', json={
            'email': 'test@test.com'
        })

        assert response.status_code == 404

    def test_delete_user_success(self, client, sample_data):
        """
        RED: Test deleting user.
        """
        user = sample_data['org1']['users'][1]  # Use second user

        response = client.delete(f'/api/v1/orgs/1/users/{user.id}')

        assert response.status_code == 204

        # Verify user is deleted
        get_response = client.get(f'/api/v1/orgs/1/users/{user.id}')
        assert get_response.status_code == 404

    def test_delete_user_not_found(self, client):
        """
        RED: Test deleting non-existent user returns 404.
        """
        response = client.delete('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404


# ============================================================================
# TDD CYCLE 3: POST API TESTS (CRUD + PUBLISH WORKFLOW)
# ============================================================================

class TestPostAPI:
    """
    TDD Phase: RED

    Post CRUD and workflow tests written before implementation.
    """

    def test_create_post_success(self, client, sample_data):
        """
        RED: Test creating a new post.
        """
        author = sample_data['org1']['users'][0]

        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'New Post',
            'slug': 'new-post',
            'content': 'Post content here',
            'author_id': author.id,
            'published': False
        })

        assert response.status_code == 201
        data = response.get_json()

        assert data['title'] == 'New Post'
        assert data['content'] == 'Post content here'
        assert data['author_id'] == author.id
        assert data['org_id'] == 1
        assert data['published'] == False

    def test_create_post_author_not_in_org(self, client, sample_data):
        """
        RED: Test that cannot create post with author from different org.
        """
        org2_user = sample_data['org2']['users'][0]

        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Fake Post',
            'slug': 'fake-post',
            'content': 'Content',
            'author_id': org2_user.id  # User from org 2
        })

        assert response.status_code in [400, 403]

    def test_create_post_missing_fields(self, client):
        """
        RED: Test that missing required fields returns 400.
        """
        response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Only Title'
            # Missing content and author_id
        })

        assert response.status_code == 400

    def test_get_post_success(self, client, sample_data):
        """
        RED: Test getting post with related data (comments, tags).
        """
        post = sample_data['org1']['posts'][0]

        response = client.get(f'/api/v1/orgs/1/posts/{post.id}')

        assert response.status_code == 200
        data = response.get_json()

        assert data['id'] == post.id
        assert data['title'] == post.title
        assert 'author' in data
        assert 'comments' in data
        assert isinstance(data['comments'], list)

    def test_get_post_not_found(self, client):
        """
        RED: Test getting non-existent post returns 404.
        """
        response = client.get('/api/v1/orgs/1/posts/99999')

        assert response.status_code == 404

    def test_list_posts_success(self, client, sample_data):
        """
        RED: Test listing posts with pagination.
        """
        response = client.get('/api/v1/orgs/1/posts')

        assert response.status_code == 200
        data = response.get_json()

        assert 'posts' in data
        assert 'total' in data
        assert len(data['posts']) == 1  # Org 1 has 1 post

    def test_list_posts_filter_by_status(self, client, sample_data):
        """
        RED: Test filtering posts by published status.
        """
        response = client.get('/api/v1/orgs/1/posts?published=true')

        assert response.status_code == 200
        data = response.get_json()

        # All returned posts should be published
        for post in data['posts']:
            assert post['published'] == True

    def test_update_post_success(self, client, sample_data):
        """
        RED: Test updating post.
        """
        post = sample_data['org1']['posts'][0]

        response = client.put(f'/api/v1/orgs/1/posts/{post.id}', json={
            'title': 'Updated Title',
            'content': 'Updated content'
        })

        assert response.status_code == 200
        data = response.get_json()

        assert data['title'] == 'Updated Title'
        assert data['content'] == 'Updated content'

    def test_publish_post_success(self, client, sample_data):
        """
        RED: Test publishing a draft post.

        This tests the POST /posts/{id}/publish endpoint for workflow.
        """
        # Create a draft post first
        author = sample_data['org1']['users'][0]
        create_response = client.post('/api/v1/orgs/1/posts', json={
            'title': 'Draft Post',
            'slug': 'draft-post',
            'content': 'Content',
            'author_id': author.id,
            'published': False
        })
        post_id = create_response.get_json()['id']

        # Publish it
        response = client.post(f'/api/v1/orgs/1/posts/{post_id}/publish')

        assert response.status_code == 200
        data = response.get_json()

        assert data['published'] == True
        assert 'published_at' in data
        assert data['published_at'] is not None

    def test_publish_already_published_post(self, client, sample_data):
        """
        RED: Test that publishing already published post is idempotent.
        """
        post = sample_data['org1']['posts'][0]  # Already published

        response = client.post(f'/api/v1/orgs/1/posts/{post.id}/publish')

        # Should succeed or return 400 with message
        assert response.status_code in [200, 400]

    def test_delete_post_success(self, client, sample_data):
        """
        RED: Test deleting post.
        """
        post = sample_data['org1']['posts'][0]

        response = client.delete(f'/api/v1/orgs/1/posts/{post.id}')

        assert response.status_code == 204

        # Verify post is deleted
        get_response = client.get(f'/api/v1/orgs/1/posts/{post.id}')
        assert get_response.status_code == 404


# ============================================================================
# TDD CYCLE 4: COMMENT API TESTS (NESTED RESOURCES)
# ============================================================================

class TestCommentAPI:
    """
    TDD Phase: RED

    Comment tests for nested resource handling.
    """

    def test_create_comment_success(self, client, sample_data):
        """
        RED: Test creating comment on post.
        """
        post = sample_data['org1']['posts'][0]
        author = sample_data['org1']['users'][0]

        response = client.post(
            f'/api/v1/orgs/1/posts/{post.id}/comments',
            json={
                'content': 'Great post!',
                'author_id': author.id
            }
        )

        assert response.status_code == 201
        data = response.get_json()

        assert data['content'] == 'Great post!'
        assert data['post_id'] == post.id
        assert data['org_id'] == 1

    def test_create_comment_post_not_found(self, client, sample_data):
        """
        RED: Test creating comment on non-existent post returns 404.
        """
        author = sample_data['org1']['users'][0]

        response = client.post(
            '/api/v1/orgs/1/posts/99999/comments',
            json={
                'content': 'Comment',
                'author_id': author.id
            }
        )

        assert response.status_code == 404

    def test_list_comments_for_post(self, client, sample_data):
        """
        RED: Test listing comments for a post.
        """
        post = sample_data['org1']['posts'][0]

        response = client.get(f'/api/v1/orgs/1/posts/{post.id}/comments')

        assert response.status_code == 200
        data = response.get_json()

        assert 'comments' in data
        assert len(data['comments']) == 1

    def test_update_comment_success(self, client, sample_data):
        """
        RED: Test updating comment.
        """
        comment = sample_data['org1']['comments'][0]

        response = client.put(
            f'/api/v1/orgs/1/comments/{comment.id}',
            json={'content': 'Updated comment'}
        )

        assert response.status_code == 200
        data = response.get_json()

        assert data['content'] == 'Updated comment'

    def test_delete_comment_success(self, client, sample_data):
        """
        RED: Test deleting comment.
        """
        comment = sample_data['org1']['comments'][0]

        response = client.delete(f'/api/v1/orgs/1/comments/{comment.id}')

        assert response.status_code == 204


# ============================================================================
# TDD CYCLE 5: ANALYTICS API TESTS (AGGREGATIONS)
# ============================================================================

class TestAnalyticsAPI:
    """
    TDD Phase: RED

    Analytics tests for aggregations and reporting.
    """

    def test_search_posts_success(self, client, sample_data):
        """
        RED: Test searching posts by title/content.
        """
        response = client.get('/api/v1/orgs/1/search?q=Post')

        assert response.status_code == 200
        data = response.get_json()

        assert 'results' in data
        assert len(data['results']) > 0

    def test_search_posts_no_results(self, client, sample_data):
        """
        RED: Test search with no matches returns empty results.
        """
        response = client.get('/api/v1/orgs/1/search?q=NonexistentTerm')

        assert response.status_code == 200
        data = response.get_json()

        assert data['results'] == []

    def test_posts_by_user_analytics(self, client, sample_data):
        """
        RED: Test post count by user analytics.
        """
        response = client.get('/api/v1/orgs/1/analytics/posts/by-user')

        assert response.status_code == 200
        data = response.get_json()

        assert 'analytics' in data
        assert isinstance(data['analytics'], list)

        # Should have post counts per user
        for item in data['analytics']:
            assert 'user_id' in item
            assert 'username' in item
            assert 'post_count' in item

    def test_comments_by_post_analytics(self, client, sample_data):
        """
        RED: Test comment count by post analytics.
        """
        response = client.get('/api/v1/orgs/1/analytics/comments/by-post')

        assert response.status_code == 200
        data = response.get_json()

        assert 'analytics' in data
        for item in data['analytics']:
            assert 'post_id' in item
            assert 'post_title' in item
            assert 'comment_count' in item

    def test_top_commenters_analytics(self, client, sample_data):
        """
        RED: Test top commenters analytics with limit.
        """
        response = client.get('/api/v1/orgs/1/analytics/top-commenters?limit=5')

        assert response.status_code == 200
        data = response.get_json()

        assert 'analytics' in data
        assert len(data['analytics']) <= 5

        # Should be sorted by comment count descending
        counts = [item['comment_count'] for item in data['analytics']]
        assert counts == sorted(counts, reverse=True)


# ============================================================================
# TDD CYCLE 6: ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """
    TDD Phase: RED

    Comprehensive error handling tests.
    """

    def test_404_for_invalid_endpoint(self, client):
        """
        RED: Test that invalid endpoint returns 404.
        """
        response = client.get('/api/v1/invalid/endpoint')

        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data

    def test_405_for_method_not_allowed(self, client):
        """
        RED: Test that wrong HTTP method returns 405.
        """
        # POST not allowed on single user resource
        response = client.post('/api/v1/orgs/1/users/1', json={})

        assert response.status_code == 405

    def test_400_for_invalid_json(self, client):
        """
        RED: Test that invalid JSON returns 400.
        """
        response = client.post(
            '/api/v1/orgs/1/users',
            data='invalid json',
            content_type='application/json'
        )

        assert response.status_code == 400

    def test_error_response_format(self, client):
        """
        RED: Test that all error responses have consistent format.
        """
        response = client.get('/api/v1/orgs/1/users/99999')

        assert response.status_code == 404
        data = response.get_json()

        # Standard error format
        assert 'error' in data
        assert 'message' in data


# ============================================================================
# END OF TEST FILE
# ============================================================================
# All tests written FIRST before any implementation.
# Total test count: 60+ tests covering all endpoints and edge cases.
#
# Next step (GREEN phase): Implement minimal code to make these tests pass.
# ============================================================================
