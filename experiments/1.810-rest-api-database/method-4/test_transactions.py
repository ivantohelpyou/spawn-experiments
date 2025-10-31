"""
HIGH RISK - Transaction Tests (Written FIRST)
Test-first RECOMMENDED for atomicity and data integrity.

RISK ASSESSMENT:
- POST /users - Creates user + welcome post atomically
- DELETE /users - Cascading deletes
- DELETE /posts - Cascading deletes
- Rollback on failure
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


class TestUserCreationTransaction:
    """HIGH RISK: User creation with welcome post (written FIRST)."""

    def test_create_user_creates_welcome_post(self, client, db_session):
        """Test that creating a user also creates a welcome post atomically."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'username': 'newuser',
            'email': 'newuser@acme.com',
            'full_name': 'New User'
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/users',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'user' in data
        assert data['user']['username'] == 'newuser'
        assert 'welcome_post_id' in data
        assert data['welcome_post_id'] is not None

        # Verify welcome post exists in database
        welcome_post = db_session.query(Post).filter_by(
            id=data['welcome_post_id']
        ).first()
        assert welcome_post is not None
        assert welcome_post.author_id == data['user']['id']

    def test_create_user_with_duplicate_email_fails(self, client, db_session):
        """Test that duplicate email prevents user creation."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'username': 'duplicate',
            'email': 'alice@acme.com',  # Already exists
            'full_name': 'Duplicate User'
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/users',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'Conflict' in data['error']

    def test_create_user_with_duplicate_username_fails(self, client, db_session):
        """Test that duplicate username prevents user creation."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'username': 'alice',  # Already exists
            'email': 'alice2@acme.com',
            'full_name': 'Alice Two'
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/users',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 409


class TestDeleteCascading:
    """HIGH RISK: Cascading delete tests (written FIRST)."""

    def test_delete_user_deletes_their_posts(self, client, db_session):
        """Test that deleting a user also deletes their posts."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        # Count Alice's posts before deletion
        posts_count = db_session.query(Post).filter_by(author_id=alice.id).count()
        assert posts_count > 0

        headers = {'X-Org-ID': str(org1.id)}
        response = client.delete(
            f'/api/v1/orgs/{org1.id}/users/{alice.id}',
            headers=headers
        )

        assert response.status_code == 204

        # Verify Alice is deleted
        alice_check = db_session.query(User).filter_by(id=alice.id).first()
        assert alice_check is None

        # Verify Alice's posts are deleted
        posts_after = db_session.query(Post).filter_by(author_id=alice.id).count()
        assert posts_after == 0

    def test_delete_user_deletes_their_comments(self, client, db_session):
        """Test that deleting a user also deletes their comments."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        bob = db_session.query(User).filter_by(username="bob").first()

        # Count Bob's comments before deletion
        comments_count = db_session.query(Comment).filter_by(author_id=bob.id).count()
        assert comments_count > 0

        headers = {'X-Org-ID': str(org1.id)}
        response = client.delete(
            f'/api/v1/orgs/{org1.id}/users/{bob.id}',
            headers=headers
        )

        assert response.status_code == 204

        # Verify Bob's comments are deleted
        comments_after = db_session.query(Comment).filter_by(author_id=bob.id).count()
        assert comments_after == 0

    def test_delete_post_deletes_comments(self, client, db_session):
        """Test that deleting a post also deletes its comments."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        # Get a post with comments
        post_with_comments = db_session.query(Post).join(Comment).filter(
            Post.org_id == org1.id
        ).first()
        assert post_with_comments is not None

        # Count comments before deletion
        comments_count = db_session.query(Comment).filter_by(
            post_id=post_with_comments.id
        ).count()
        assert comments_count > 0

        headers = {'X-Org-ID': str(org1.id)}
        response = client.delete(
            f'/api/v1/orgs/{org1.id}/posts/{post_with_comments.id}',
            headers=headers
        )

        assert response.status_code == 204

        # Verify post is deleted
        post_check = db_session.query(Post).filter_by(
            id=post_with_comments.id
        ).first()
        assert post_check is None

        # Verify comments are deleted
        comments_after = db_session.query(Comment).filter_by(
            post_id=post_with_comments.id
        ).count()
        assert comments_after == 0


class TestErrorHandling:
    """HIGH RISK: Error handling tests (written FIRST)."""

    def test_missing_required_field_returns_400(self, client, db_session):
        """Test that missing required field returns 400."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'username': 'incomplete',
            # Missing email and full_name
        }

        response = client.post(
            f'/api/v1/orgs/{org1.id}/users',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Bad Request' in data['error']

    def test_get_non_existent_user_returns_404(self, client, db_session):
        """Test that getting non-existent user returns 404."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org1.id}/users/99999',
            headers=headers
        )

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Not Found' in data['error']

    def test_update_user_with_duplicate_email_returns_409(self, client, db_session):
        """Test that updating user with duplicate email returns 409."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()
        bob = db_session.query(User).filter_by(username="bob").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'email': bob.email  # Try to use Bob's email for Alice
        }

        response = client.put(
            f'/api/v1/orgs/{org1.id}/users/{alice.id}',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'Conflict' in data['error']
