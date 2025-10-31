"""
Comprehensive API integration tests.

Tests all endpoints with multi-tenant security validation,
error handling, and CRUD operations.
"""

import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import create_app
from models import Base, User, Post, Comment, Tag


# Test database setup
TEST_DATABASE_URL = "sqlite:///test_api.db"


@pytest.fixture(scope='function')
def app():
    """Create Flask app for testing."""
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture(scope='function')
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session():
    """Create test database session."""
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def seed_data(db_session):
    """Seed test database with sample data."""
    # Create users for org 1
    user1_org1 = User(id=1, username='alice', email='alice@org1.com', org_id=1)
    user2_org1 = User(id=2, username='bob', email='bob@org1.com', org_id=1)

    # Create users for org 2
    user1_org2 = User(id=3, username='charlie', email='charlie@org2.com', org_id=2)

    db_session.add_all([user1_org1, user2_org1, user1_org2])
    db_session.commit()

    # Create posts for org 1
    post1_org1 = Post(
        id=1, title='Post 1 Org 1', slug='post-1-org-1', content='Content 1',
        author_id=1, org_id=1, status='published',
        published_at=datetime.utcnow()
    )
    post2_org1 = Post(
        id=2, title='Post 2 Org 1', slug='post-2-org-1', content='Content 2',
        author_id=2, org_id=1, status='draft'
    )

    # Create posts for org 2
    post1_org2 = Post(
        id=3, title='Post 1 Org 2', slug='post-1-org-2', content='Content 1',
        author_id=3, org_id=2, status='published',
        published_at=datetime.utcnow()
    )

    db_session.add_all([post1_org1, post2_org1, post1_org2])
    db_session.commit()

    # Create comments for org 1
    comment1 = Comment(
        id=1, content='Comment 1', post_id=1,
        author_id=2, org_id=1
    )
    comment2 = Comment(
        id=2, content='Comment 2', post_id=1,
        author_id=1, org_id=1
    )

    # Create comments for org 2
    comment3 = Comment(
        id=3, content='Comment 3', post_id=3,
        author_id=3, org_id=2
    )

    db_session.add_all([comment1, comment2, comment3])
    db_session.commit()

    return {
        'org1_users': [user1_org1, user2_org1],
        'org2_users': [user1_org2],
        'org1_posts': [post1_org1, post2_org1],
        'org2_posts': [post1_org2],
        'org1_comments': [comment1, comment2],
        'org2_comments': [comment3]
    }


# Authentication headers
ORG1_HEADERS = {'Authorization': 'Bearer test-api-key-1'}
ORG2_HEADERS = {'Authorization': 'Bearer test-api-key-2'}
ADMIN_HEADERS = {'Authorization': 'Bearer admin-api-key'}


class TestAuthentication:
    """Test authentication middleware."""

    def test_missing_api_key(self, client):
        """Test request without API key returns 401."""
        response = client.get('/api/v1/orgs/1/users')
        assert response.status_code == 401
        data = response.get_json()
        assert 'API key required' in data['message']

    def test_invalid_api_key(self, client):
        """Test request with invalid API key returns 401."""
        headers = {'Authorization': 'Bearer invalid-key'}
        response = client.get('/api/v1/orgs/1/users', headers=headers)
        assert response.status_code == 401
        data = response.get_json()
        assert 'Invalid API key' in data['message']

    def test_valid_api_key(self, client, seed_data):
        """Test request with valid API key succeeds."""
        response = client.get('/api/v1/orgs/1/users', headers=ORG1_HEADERS)
        assert response.status_code == 200


class TestMultiTenantSecurity:
    """Test multi-tenant isolation (CRITICAL)."""

    def test_cannot_access_other_org_users(self, client, seed_data):
        """Test org 1 cannot access org 2 users."""
        response = client.get('/api/v1/orgs/2/users', headers=ORG1_HEADERS)
        assert response.status_code == 403
        data = response.get_json()
        assert 'Access denied' in data['message']

    def test_cannot_access_other_org_posts(self, client, seed_data):
        """Test org 1 cannot access org 2 posts."""
        response = client.get('/api/v1/orgs/2/posts', headers=ORG1_HEADERS)
        assert response.status_code == 403

    def test_cannot_create_user_in_other_org(self, client, seed_data):
        """Test org 1 cannot create user in org 2."""
        user_data = {
            'username': 'hacker',
            'email': 'hacker@evil.com'
        }
        response = client.post(
            '/api/v1/orgs/2/users',
            json=user_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 403

    def test_admin_can_access_all_orgs(self, client, seed_data):
        """Test admin can access any organization."""
        response = client.get('/api/v1/orgs/1/users', headers=ADMIN_HEADERS)
        assert response.status_code == 200

        response = client.get('/api/v1/orgs/2/users', headers=ADMIN_HEADERS)
        assert response.status_code == 200


class TestUserAPI:
    """Test User CRUD endpoints."""

    def test_list_users(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/users."""
        response = client.get('/api/v1/orgs/1/users', headers=ORG1_HEADERS)
        assert response.status_code == 200
        data = response.get_json()
        assert 'items' in data
        assert len(data['items']) == 2
        assert data['pagination']['total'] == 2

    def test_create_user(self, client, seed_data):
        """Test POST /api/v1/orgs/{org_id}/users."""
        user_data = {
            'username': 'newuser',
            'email': 'newuser@org1.com'
        }
        response = client.post(
            '/api/v1/orgs/1/users',
            json=user_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['username'] == 'newuser'
        assert data['email'] == 'newuser@org1.com'
        assert data['org_id'] == 1

    def test_create_user_duplicate_username(self, client, seed_data):
        """Test creating user with duplicate username returns 409."""
        user_data = {
            'username': 'alice',  # Already exists
            'email': 'alice2@org1.com'
        }
        response = client.post(
            '/api/v1/orgs/1/users',
            json=user_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 409
        data = response.get_json()
        assert 'already exists' in data['message']

    def test_create_user_invalid_email(self, client, seed_data):
        """Test creating user with invalid email returns 400."""
        user_data = {
            'username': 'testuser',
            'email': 'invalid-email'
        }
        response = client.post(
            '/api/v1/orgs/1/users',
            json=user_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid email' in data['message']

    def test_get_user(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/users/{user_id}."""
        response = client.get('/api/v1/orgs/1/users/1', headers=ORG1_HEADERS)
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == 1
        assert data['username'] == 'alice'

    def test_get_user_not_found(self, client, seed_data):
        """Test getting non-existent user returns 404."""
        response = client.get('/api/v1/orgs/1/users/999', headers=ORG1_HEADERS)
        assert response.status_code == 404

    def test_update_user(self, client, seed_data):
        """Test PUT /api/v1/orgs/{org_id}/users/{user_id}."""
        update_data = {'email': 'alice_updated@org1.com'}
        response = client.put(
            '/api/v1/orgs/1/users/1',
            json=update_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['email'] == 'alice_updated@org1.com'

    def test_delete_user(self, client, seed_data):
        """Test DELETE /api/v1/orgs/{org_id}/users/{user_id}."""
        # Create a user without posts/comments
        user_data = {
            'username': 'deleteuser',
            'email': 'delete@org1.com'
        }
        create_response = client.post(
            '/api/v1/orgs/1/users',
            json=user_data,
            headers=ORG1_HEADERS
        )
        user_id = create_response.get_json()['id']

        # Delete the user
        response = client.delete(
            f'/api/v1/orgs/1/users/{user_id}',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 204


class TestPostAPI:
    """Test Post CRUD endpoints."""

    def test_list_posts(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/posts."""
        response = client.get('/api/v1/orgs/1/posts', headers=ORG1_HEADERS)
        assert response.status_code == 200
        data = response.get_json()
        assert 'items' in data
        assert len(data['items']) == 2

    def test_list_posts_filter_by_status(self, client, seed_data):
        """Test filtering posts by status."""
        response = client.get(
            '/api/v1/orgs/1/posts?status=published',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['items']) == 1
        assert data['items'][0]['status'] == 'published'

    def test_create_post(self, client, seed_data):
        """Test POST /api/v1/orgs/{org_id}/posts."""
        post_data = {
            'title': 'New Post',
            'content': 'This is a new post',
            'author_id': 1,
            'status': 'draft'
        }
        response = client.post(
            '/api/v1/orgs/1/posts',
            json=post_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['title'] == 'New Post'
        assert data['status'] == 'draft'
        assert data['org_id'] == 1

    def test_create_post_invalid_author(self, client, seed_data):
        """Test creating post with non-existent author returns 404."""
        post_data = {
            'title': 'New Post',
            'content': 'Content',
            'author_id': 999
        }
        response = client.post(
            '/api/v1/orgs/1/posts',
            json=post_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 404
        data = response.get_json()
        assert 'not found' in data['message']

    def test_get_post_with_details(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/posts/{post_id}."""
        response = client.get('/api/v1/orgs/1/posts/1', headers=ORG1_HEADERS)
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == 1
        assert 'comments' in data
        assert len(data['comments']) == 2

    def test_update_post(self, client, seed_data):
        """Test PUT /api/v1/orgs/{org_id}/posts/{post_id}."""
        update_data = {'title': 'Updated Title'}
        response = client.put(
            '/api/v1/orgs/1/posts/2',
            json=update_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['title'] == 'Updated Title'

    def test_publish_post(self, client, seed_data):
        """Test POST /api/v1/orgs/{org_id}/posts/{post_id}/publish."""
        response = client.post(
            '/api/v1/orgs/1/posts/2/publish',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['post']['status'] == 'published'
        assert data['post']['published_at'] is not None

    def test_delete_post(self, client, seed_data):
        """Test DELETE /api/v1/orgs/{org_id}/posts/{post_id}."""
        response = client.delete('/api/v1/orgs/1/posts/2', headers=ORG1_HEADERS)
        assert response.status_code == 204


class TestCommentAPI:
    """Test Comment CRUD endpoints."""

    def test_list_comments_for_post(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/posts/{post_id}/comments."""
        response = client.get(
            '/api/v1/orgs/1/posts/1/comments',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'items' in data
        assert len(data['items']) == 2

    def test_create_comment(self, client, seed_data):
        """Test POST /api/v1/orgs/{org_id}/posts/{post_id}/comments."""
        comment_data = {
            'content': 'Great post!',
            'author_id': 1
        }
        response = client.post(
            '/api/v1/orgs/1/posts/1/comments',
            json=comment_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['content'] == 'Great post!'
        assert data['post_id'] == 1

    def test_create_comment_invalid_post(self, client, seed_data):
        """Test creating comment on non-existent post returns 404."""
        comment_data = {
            'content': 'Comment',
            'author_id': 1
        }
        response = client.post(
            '/api/v1/orgs/1/posts/999/comments',
            json=comment_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 404

    def test_get_comment(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/comments/{comment_id}."""
        response = client.get('/api/v1/orgs/1/comments/1', headers=ORG1_HEADERS)
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == 1

    def test_update_comment(self, client, seed_data):
        """Test PUT /api/v1/orgs/{org_id}/comments/{comment_id}."""
        update_data = {'content': 'Updated comment'}
        response = client.put(
            '/api/v1/orgs/1/comments/1',
            json=update_data,
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['content'] == 'Updated comment'

    def test_delete_comment(self, client, seed_data):
        """Test DELETE /api/v1/orgs/{org_id}/comments/{comment_id}."""
        response = client.delete('/api/v1/orgs/1/comments/1', headers=ORG1_HEADERS)
        assert response.status_code == 204


class TestAnalyticsAPI:
    """Test Analytics and Search endpoints."""

    def test_search_posts(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/search."""
        response = client.get(
            '/api/v1/orgs/1/search?q=Post',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'items' in data
        assert 'search_query' in data
        assert data['search_query'] == 'Post'

    def test_search_missing_query(self, client, seed_data):
        """Test search without query parameter returns 400."""
        response = client.get('/api/v1/orgs/1/search', headers=ORG1_HEADERS)
        assert response.status_code == 400

    def test_posts_by_user_analytics(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/analytics/posts/by-user."""
        response = client.get(
            '/api/v1/orgs/1/analytics/posts/by-user',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'results' in data
        assert data['analytics_type'] == 'posts_by_user'

    def test_comments_by_post_analytics(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/analytics/comments/by-post."""
        response = client.get(
            '/api/v1/orgs/1/analytics/comments/by-post',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'results' in data
        assert data['analytics_type'] == 'comments_by_post'

    def test_top_commenters(self, client, seed_data):
        """Test GET /api/v1/orgs/{org_id}/analytics/top-commenters."""
        response = client.get(
            '/api/v1/orgs/1/analytics/top-commenters?limit=5',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'results' in data
        assert data['analytics_type'] == 'top_commenters'
        assert data['limit'] == 5


class TestErrorHandling:
    """Test error handling and HTTP status codes."""

    def test_404_not_found(self, client):
        """Test 404 error for non-existent endpoint."""
        response = client.get('/api/v1/nonexistent', headers=ORG1_HEADERS)
        assert response.status_code == 404

    def test_400_bad_request(self, client, seed_data):
        """Test 400 error for invalid request."""
        response = client.post(
            '/api/v1/orgs/1/users',
            json={},  # Missing required fields
            headers=ORG1_HEADERS
        )
        assert response.status_code == 400

    def test_pagination_validation(self, client, seed_data):
        """Test pagination parameter validation."""
        # Invalid page number
        response = client.get(
            '/api/v1/orgs/1/users?page=0',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 400

        # Invalid per_page (too large)
        response = client.get(
            '/api/v1/orgs/1/users?per_page=999',
            headers=ORG1_HEADERS
        )
        assert response.status_code == 400


class TestHealthAndDocs:
    """Test health check and documentation endpoints."""

    def test_health_check(self, client):
        """Test /health endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'

    def test_api_documentation_root(self, client):
        """Test API root documentation endpoint."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert 'endpoints' in data
        assert 'users' in data['endpoints']
        assert 'posts' in data['endpoints']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
