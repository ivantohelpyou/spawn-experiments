"""
MEDIUM RISK - API Integration Tests (Written AFTER Implementation)
Selective testing for standard CRUD operations.

RISK ASSESSMENT:
- Standard GET/PUT operations = MEDIUM risk
- Uses proven query library (already tested)
- Pagination, filtering (standard patterns)
- Direct implementation, test after
"""

import pytest
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from models import Base, Organization, User, Post, Comment
from seed_database import create_test_data
import json


@pytest.fixture
def app():
    """Create Flask app for testing."""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    return app


@pytest.fixture
def db_session():
    """Create in-memory database session."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = scoped_session(sessionmaker(bind=engine))
    session = Session()

    # Create test data
    create_test_data(session)

    yield session

    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def client(app, db_session):
    """Create test client with database session."""
    from app import setup_routes

    app.db_session = db_session
    setup_routes(app)

    return app.test_client()


class TestUserEndpoints:
    """MEDIUM RISK: User CRUD endpoint tests."""

    def test_list_users(self, client, db_session):
        """Test listing users with pagination."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org1.id}/users', headers=headers)

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'users' in data
        assert 'pagination' in data
        assert len(data['users']) > 0

    def test_get_user_by_id(self, client, db_session):
        """Test getting user by ID."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/users/{alice.id}',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['username'] == 'alice'
        assert data['user']['email'] == alice.email

    def test_update_user(self, client, db_session):
        """Test updating user."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {'full_name': 'Alice Updated'}

        response = client.put(
            f'/api/v1/orgs/{org1.id}/users/{alice.id}',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['full_name'] == 'Alice Updated'

        # Verify in database
        db_session.refresh(alice)
        assert alice.full_name == 'Alice Updated'

    def test_pagination_works(self, client, db_session):
        """Test pagination parameters."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/users?page=1&per_page=1',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['pagination']['page'] == 1
        assert data['pagination']['per_page'] == 1
        assert len(data['users']) <= 1


class TestPostEndpoints:
    """MEDIUM RISK: Post CRUD endpoint tests."""

    def test_list_posts(self, client, db_session):
        """Test listing posts."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org1.id}/posts', headers=headers)

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'posts' in data
        assert len(data['posts']) > 0

    def test_list_posts_filtered_by_status(self, client, db_session):
        """Test filtering posts by status."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/posts?status=published',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        # All returned posts should be published
        for post in data['posts']:
            assert post['status'] == 'published'

    def test_get_post_by_id_includes_comments_and_tags(self, client, db_session):
        """Test getting post includes comments and tags."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        post = db_session.query(Post).filter_by(org_id=org1.id).first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'post' in data
        assert 'comments' in data['post']
        assert 'tags' in data['post']

    def test_create_post(self, client, db_session):
        """Test creating a post."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'title': 'New Test Post',
            'content': 'This is a test post',
            'author_id': alice.id,
            'status': 'draft'
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['post']['title'] == 'New Test Post'
        assert data['post']['status'] == 'draft'

    def test_update_post(self, client, db_session):
        """Test updating a post."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        post = db_session.query(Post).filter_by(org_id=org1.id, status='draft').first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {'title': 'Updated Title'}

        response = client.put(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['post']['title'] == 'Updated Title'


class TestCommentEndpoints:
    """MEDIUM RISK: Comment CRUD endpoint tests."""

    def test_list_post_comments(self, client, db_session):
        """Test listing comments for a post."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        post = db_session.query(Post).filter_by(org_id=org1.id).first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}/comments',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'comments' in data

    def test_create_comment(self, client, db_session):
        """Test creating a comment."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        post = db_session.query(Post).filter_by(org_id=org1.id).first()
        alice = db_session.query(User).filter_by(username="alice").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'content': 'This is a new comment',
            'author_id': alice.id
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}/comments',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['comment']['content'] == 'This is a new comment'

    def test_update_comment(self, client, db_session):
        """Test updating a comment."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        comment = db_session.query(Comment).filter_by(org_id=org1.id).first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {'content': 'Updated comment'}

        response = client.put(
            f'/api/v1/orgs/{org1.id}/comments/{comment.id}',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['comment']['content'] == 'Updated comment'

    def test_delete_comment(self, client, db_session):
        """Test deleting a comment."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        comment = db_session.query(Comment).filter_by(org_id=org1.id).first()
        comment_id = comment.id

        headers = {'X-Org-ID': str(org1.id)}
        response = client.delete(
            f'/api/v1/orgs/{org1.id}/comments/{comment_id}',
            headers=headers
        )

        assert response.status_code == 204

        # Verify comment is deleted
        comment_check = db_session.query(Comment).filter_by(id=comment_id).first()
        assert comment_check is None


class TestAnalyticsEndpoints:
    """MEDIUM RISK: Analytics endpoint tests."""

    def test_search_posts(self, client, db_session):
        """Test searching posts."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/search?q=Flask',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'results' in data
        assert 'query' in data
        assert data['query'] == 'Flask'

    def test_posts_by_user_analytics(self, client, db_session):
        """Test posts by user analytics."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/analytics/posts/by-user',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'analytics' in data
        assert isinstance(data['analytics'], list)

    def test_comments_by_post_analytics(self, client, db_session):
        """Test comments by post analytics."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/analytics/comments/by-post',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'analytics' in data

    def test_top_commenters_analytics(self, client, db_session):
        """Test top commenters analytics."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/analytics/top-commenters?limit=5',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'top_commenters' in data
        assert data['limit'] == 5

    def test_search_without_query_returns_400(self, client, db_session):
        """Test search without query parameter."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/search',
            headers=headers
        )

        assert response.status_code == 400
