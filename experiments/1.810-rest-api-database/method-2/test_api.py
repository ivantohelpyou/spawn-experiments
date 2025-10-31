"""
Specification-Driven API Tests
Tests all endpoints according to API_SPECIFICATION.md

Method 2: Tests written based on comprehensive specification.
"""

import pytest
import json
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import create_app
from models import Base, User, Post, Comment, Tag


# Test database
TEST_DB = 'sqlite:///test_api.db'


@pytest.fixture(scope='session')
def app():
    """Create Flask app for testing."""
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture(scope='session')
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session():
    """Create clean database for each test."""
    engine = create_engine(TEST_DB)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # No need to create organizations - org_id is just an integer field

    yield session

    session.close()
    Base.metadata.drop_all(engine)


def get_headers(org_id=1):
    """Get authentication headers for org."""
    return {
        'X-API-Key': f'test-api-key-org-{org_id}',
        'Content-Type': 'application/json'
    }


# ============================================================================
# USER MANAGEMENT API TESTS
# ============================================================================

class TestUserManagement:
    """Test User Management API (5 endpoints)."""

    def test_create_user_success(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/users - Success (201)."""
        data = {
            'username': 'john_doe',
            'email': 'john@example.com',
            'full_name': 'John Doe',
            'bio': 'Software engineer'
        }

        response = client.post(
            '/api/v1/orgs/1/users',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 201
        result = response.get_json()
        assert result['username'] == 'john_doe'
        assert result['email'] == 'john@example.com'
        assert result['org_id'] == 1
        assert 'id' in result
        assert 'created_at' in result

    def test_create_user_validation_error(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/users - Validation Error (400)."""
        # Missing required fields
        response = client.post(
            '/api/v1/orgs/1/users',
            data=json.dumps({}),
            headers=get_headers(1)
        )

        assert response.status_code == 400
        result = response.get_json()
        assert result['error'] == 'Validation Error'
        assert 'username' in result['details']
        assert 'email' in result['details']

    def test_create_user_invalid_email(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/users - Invalid Email (400)."""
        data = {
            'username': 'john_doe',
            'email': 'invalid-email',
            'full_name': 'John Doe'
        }

        response = client.post(
            '/api/v1/orgs/1/users',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 400
        result = response.get_json()
        assert 'email' in result['details']

    def test_create_user_duplicate_username(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/users - Duplicate Username (409)."""
        # Create first user
        user = User(org_id=1, username='john_doe', email='john@example.com')
        db_session.add(user)
        db_session.commit()

        # Try to create with same username
        data = {
            'username': 'john_doe',
            'email': 'different@example.com'
        }

        response = client.post(
            '/api/v1/orgs/1/users',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 409
        result = response.get_json()
        assert result['error'] == 'Conflict'

    def test_create_user_cross_org_forbidden(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/users - Cross-Org Access (403)."""
        data = {
            'username': 'john_doe',
            'email': 'john@example.com'
        }

        # Try to create in org 1 with org 2 credentials
        response = client.post(
            '/api/v1/orgs/1/users',
            data=json.dumps(data),
            headers=get_headers(2)
        )

        assert response.status_code == 403

    def test_list_users_success(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users - Success (200)."""
        # Create test users
        for i in range(5):
            user = User(
                org_id=1,
                username=f'user{i}',
                email=f'user{i}@example.com'
            )
            db_session.add(user)
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/users',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert 'users' in result
        assert 'pagination' in result
        assert len(result['users']) == 5
        assert result['pagination']['total'] == 5

    def test_list_users_pagination(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users - Pagination."""
        # Create 25 users
        for i in range(25):
            user = User(
                org_id=1,
                username=f'user{i}',
                email=f'user{i}@example.com'
            )
            db_session.add(user)
        db_session.commit()

        # Get page 2 with 10 per page
        response = client.get(
            '/api/v1/orgs/1/users?page=2&per_page=10',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['users']) == 10
        assert result['pagination']['page'] == 2
        assert result['pagination']['total'] == 25
        assert result['pagination']['pages'] == 3

    def test_list_users_cross_org_isolation(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users - Multi-Tenant Isolation."""
        # Create users in org 1
        user1 = User(org_id=1, username='user1', email='user1@example.com')
        # Create users in org 2
        user2 = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add_all([user1, user2])
        db_session.commit()

        # List users in org 1
        response = client.get(
            '/api/v1/orgs/1/users',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['users']) == 1
        assert result['users'][0]['username'] == 'user1'

    def test_get_user_success(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users/{user_id} - Success (200)."""
        user = User(org_id=1, username='john_doe', email='john@example.com')
        db_session.add(user)
        db_session.commit()

        response = client.get(
            f'/api/v1/orgs/1/users/{user.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['id'] == user.id
        assert result['username'] == 'john_doe'
        assert 'stats' in result

    def test_get_user_not_found(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users/{user_id} - Not Found (404)."""
        response = client.get(
            '/api/v1/orgs/1/users/999',
            headers=get_headers(1)
        )

        assert response.status_code == 404

    def test_get_user_cross_org_not_found(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/users/{user_id} - Cross-Org (404)."""
        # Create user in org 2
        user = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add(user)
        db_session.commit()

        # Try to access from org 1
        response = client.get(
            f'/api/v1/orgs/1/users/{user.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 404

    def test_update_user_success(self, client, db_session):
        """Test PUT /api/v1/orgs/{org_id}/users/{user_id} - Success (200)."""
        user = User(org_id=1, username='john_doe', email='john@example.com')
        db_session.add(user)
        db_session.commit()

        data = {
            'email': 'newemail@example.com',
            'full_name': 'John Smith'
        }

        response = client.put(
            f'/api/v1/orgs/1/users/{user.id}',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['email'] == 'newemail@example.com'
        assert result['full_name'] == 'John Smith'

    def test_delete_user_success(self, client, db_session):
        """Test DELETE /api/v1/orgs/{org_id}/users/{user_id} - Success (204)."""
        user = User(org_id=1, username='john_doe', email='john@example.com')
        db_session.add(user)
        db_session.commit()

        response = client.delete(
            f'/api/v1/orgs/1/users/{user.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 204


# ============================================================================
# POST MANAGEMENT API TESTS
# ============================================================================

class TestPostManagement:
    """Test Post Management API (6 endpoints)."""

    def test_create_post_success(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/posts - Success (201)."""
        # Create author
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        data = {
            'author_id': user.id,
            'title': 'My First Post',
            'content': 'This is the post content',
            'status': 'draft',
            'tags': ['python', 'flask']
        }

        response = client.post(
            '/api/v1/orgs/1/posts',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 201
        result = response.get_json()
        assert result['title'] == 'My First Post'
        assert result['org_id'] == 1
        assert result['status'] == 'draft'
        assert 'python' in result['tags']

    def test_create_post_author_not_found(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/posts - Author Not Found (404)."""
        data = {
            'author_id': 999,
            'title': 'Test',
            'content': 'Content'
        }

        response = client.post(
            '/api/v1/orgs/1/posts',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 404

    def test_list_posts_success(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/posts - Success (200)."""
        # Create author and posts
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        for i in range(3):
            post = Post(
                org_id=1,
                author_id=user.id,
                title=f'Post {i}',
                content='Content',
                status='published'
            )
            db_session.add(post)
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/posts',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['posts']) == 3

    def test_list_posts_filter_by_status(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/posts - Filter by Status."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        # Create draft and published posts
        draft = Post(org_id=1, author_id=user.id, title='Draft', content='C', status='draft')
        published = Post(org_id=1, author_id=user.id, title='Published', content='C', status='published')
        db_session.add_all([draft, published])
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/posts?status=published',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['posts']) == 1
        assert result['posts'][0]['status'] == 'published'

    def test_get_post_with_comments(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/posts/{post_id} - With Comments."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        comment = Comment(post_id=post.id, author_id=user.id, content='Great post!')
        db_session.add(comment)
        db_session.commit()

        response = client.get(
            f'/api/v1/orgs/1/posts/{post.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert 'comments' in result
        assert len(result['comments']) == 1

    def test_update_post_success(self, client, db_session):
        """Test PUT /api/v1/orgs/{org_id}/posts/{post_id} - Success (200)."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Old Title', content='Content')
        db_session.add(post)
        db_session.commit()

        data = {'title': 'New Title'}

        response = client.put(
            f'/api/v1/orgs/1/posts/{post.id}',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['title'] == 'New Title'

    def test_delete_post_success(self, client, db_session):
        """Test DELETE /api/v1/orgs/{org_id}/posts/{post_id} - Success (204)."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        response = client.delete(
            f'/api/v1/orgs/1/posts/{post.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 204

    def test_publish_post_success(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/posts/{post_id}/publish - Success (200)."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Draft', content='Content', status='draft')
        db_session.add(post)
        db_session.commit()

        response = client.post(
            f'/api/v1/orgs/1/posts/{post.id}/publish',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['status'] == 'published'
        assert 'published_at' in result

    def test_publish_post_already_published(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/posts/{post_id}/publish - Already Published (400)."""
        user = User(org_id=1, username='author', email='author@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='C', status='published')
        db_session.add(post)
        db_session.commit()

        response = client.post(
            f'/api/v1/orgs/1/posts/{post.id}/publish',
            headers=get_headers(1)
        )

        assert response.status_code == 400


# ============================================================================
# COMMENT MANAGEMENT API TESTS
# ============================================================================

class TestCommentManagement:
    """Test Comment Management API (4 endpoints)."""

    def test_create_comment_success(self, client, db_session):
        """Test POST /api/v1/orgs/{org_id}/posts/{post_id}/comments - Success (201)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        data = {
            'author_id': user.id,
            'content': 'Great post!'
        }

        response = client.post(
            f'/api/v1/orgs/1/posts/{post.id}/comments',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 201
        result = response.get_json()
        assert result['content'] == 'Great post!'
        assert result['post_id'] == post.id

    def test_list_comments_for_post(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/posts/{post_id}/comments - Success (200)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        for i in range(3):
            comment = Comment(post_id=post.id, author_id=user.id, content=f'Comment {i}')
            db_session.add(comment)
        db_session.commit()

        response = client.get(
            f'/api/v1/orgs/1/posts/{post.id}/comments',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['comments']) == 3

    def test_update_comment_success(self, client, db_session):
        """Test PUT /api/v1/orgs/{org_id}/comments/{comment_id} - Success (200)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        comment = Comment(post_id=post.id, author_id=user.id, content='Old content')
        db_session.add(comment)
        db_session.commit()

        data = {'content': 'New content'}

        response = client.put(
            f'/api/v1/orgs/1/comments/{comment.id}',
            data=json.dumps(data),
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['content'] == 'New content'

    def test_delete_comment_success(self, client, db_session):
        """Test DELETE /api/v1/orgs/{org_id}/comments/{comment_id} - Success (204)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        comment = Comment(post_id=post.id, author_id=user.id, content='Comment')
        db_session.add(comment)
        db_session.commit()

        response = client.delete(
            f'/api/v1/orgs/1/comments/{comment.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 204


# ============================================================================
# SEARCH & ANALYTICS API TESTS
# ============================================================================

class TestSearchAndAnalytics:
    """Test Search & Analytics API (4 endpoints)."""

    def test_search_posts_success(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/search - Success (200)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post1 = Post(org_id=1, author_id=user.id, title='Python Tutorial', content='Learn Python', status='published')
        post2 = Post(org_id=1, author_id=user.id, title='Flask Guide', content='Python web framework', status='published')
        post3 = Post(org_id=1, author_id=user.id, title='Java Guide', content='Learn Java', status='published')
        db_session.add_all([post1, post2, post3])
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/search?q=Python',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['results']) == 2

    def test_search_missing_query(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/search - Missing Query (400)."""
        response = client.get(
            '/api/v1/orgs/1/search',
            headers=get_headers(1)
        )

        assert response.status_code == 400

    def test_posts_by_user_analytics(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/analytics/posts/by-user - Success (200)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        for i in range(3):
            post = Post(org_id=1, author_id=user.id, title=f'Post {i}', content='C', status='published')
            db_session.add(post)
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/analytics/posts/by-user',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['analytics']) == 1
        assert result['analytics'][0]['post_count'] == 3

    def test_comments_by_post_analytics(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/analytics/comments/by-post - Success (200)."""
        user = User(org_id=1, username='user', email='user@example.com')
        db_session.add(user)
        db_session.commit()

        post = Post(org_id=1, author_id=user.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        for i in range(5):
            comment = Comment(post_id=post.id, author_id=user.id, content=f'Comment {i}')
            db_session.add(comment)
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/analytics/comments/by-post',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert result['analytics'][0]['comment_count'] == 5

    def test_top_commenters_analytics(self, client, db_session):
        """Test GET /api/v1/orgs/{org_id}/analytics/top-commenters - Success (200)."""
        user1 = User(org_id=1, username='user1', email='user1@example.com')
        user2 = User(org_id=1, username='user2', email='user2@example.com')
        db_session.add_all([user1, user2])
        db_session.commit()

        post = Post(org_id=1, author_id=user1.id, title='Post', content='Content')
        db_session.add(post)
        db_session.commit()

        # User1 makes 5 comments, user2 makes 3
        for i in range(5):
            comment = Comment(post_id=post.id, author_id=user1.id, content='C')
            db_session.add(comment)
        for i in range(3):
            comment = Comment(post_id=post.id, author_id=user2.id, content='C')
            db_session.add(comment)
        db_session.commit()

        response = client.get(
            '/api/v1/orgs/1/analytics/top-commenters?limit=2',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        assert len(result['top_commenters']) == 2
        assert result['top_commenters'][0]['comment_count'] == 5


# ============================================================================
# MULTI-TENANT SECURITY TESTS (CRITICAL)
# ============================================================================

class TestMultiTenantSecurity:
    """Test multi-tenant isolation - CRITICAL security tests."""

    def test_cannot_access_other_org_users(self, client, db_session):
        """Test that org 1 cannot access org 2 users."""
        user1 = User(org_id=1, username='user1', email='user1@example.com')
        user2 = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add_all([user1, user2])
        db_session.commit()

        # Try to get org 2 user with org 1 credentials
        response = client.get(
            f'/api/v1/orgs/2/users/{user2.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 403

    def test_cannot_access_other_org_posts(self, client, db_session):
        """Test that org 1 cannot access org 2 posts."""
        user2 = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add(user2)
        db_session.commit()

        post2 = Post(org_id=2, author_id=user2.id, title='Org 2 Post', content='Content')
        db_session.add(post2)
        db_session.commit()

        # Try to get org 2 post with org 1 credentials
        response = client.get(
            f'/api/v1/orgs/2/posts/{post2.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 403

    def test_cannot_delete_other_org_users(self, client, db_session):
        """Test that org 1 cannot delete org 2 users."""
        user2 = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add(user2)
        db_session.commit()

        response = client.delete(
            f'/api/v1/orgs/2/users/{user2.id}',
            headers=get_headers(1)
        )

        assert response.status_code == 403

    def test_list_only_shows_own_org_data(self, client, db_session):
        """Test that list endpoints only return own org data."""
        user1 = User(org_id=1, username='user1', email='user1@example.com')
        user2 = User(org_id=2, username='user2', email='user2@example.com')
        db_session.add_all([user1, user2])
        db_session.commit()

        # List users in org 1
        response = client.get(
            '/api/v1/orgs/1/users',
            headers=get_headers(1)
        )

        assert response.status_code == 200
        result = response.get_json()
        # Should only see org 1 user
        assert len(result['users']) == 1
        assert result['users'][0]['org_id'] == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
