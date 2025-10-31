"""
CRITICAL RISK - Security Tests (Written FIRST)
Test-first MANDATORY for multi-tenant isolation and authentication.

RISK ASSESSMENT:
- Cross-org data leak = CATASTROPHIC (automatic fail)
- Unauthorized access = CRITICAL security breach
- Tests MUST be written BEFORE middleware implementation
"""

import pytest
from flask import Flask
from flask_restful import Api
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
    # Import after app is created to avoid circular imports
    from app import setup_routes

    # Store db_session in app context
    app.db_session = db_session

    # Setup routes
    setup_routes(app)

    return app.test_client()


class TestMultiTenantIsolation:
    """CRITICAL: Multi-tenant isolation tests (written FIRST)."""

    def test_cannot_access_other_org_users(self, client, db_session):
        """CRITICAL: Cannot list users from another organization."""
        # Get org IDs
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        # Try to access org2's users while authenticated for org1
        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org2.id}/users', headers=headers)

        # Should get 403 Forbidden
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Forbidden' in data['error'] or 'forbidden' in data['error'].lower()

    def test_cannot_get_other_org_user_details(self, client, db_session):
        """CRITICAL: Cannot get user details from another organization."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        # Get a user from org2
        charlie = db_session.query(User).filter_by(username="charlie").first()

        # Try to access charlie's details while authenticated for org1
        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(
            f'/api/v1/orgs/{org2.id}/users/{charlie.id}',
            headers=headers
        )

        # Should get 403 Forbidden or 404 Not Found (both acceptable for security)
        assert response.status_code in [403, 404]

    def test_cannot_access_other_org_posts(self, client, db_session):
        """CRITICAL: Cannot list posts from another organization."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org2.id}/posts', headers=headers)

        assert response.status_code == 403

    def test_cannot_create_user_in_other_org(self, client, db_session):
        """CRITICAL: Cannot create user in another organization."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {
            'username': 'hacker',
            'email': 'hacker@evil.com',
            'full_name': 'Hacker McHackface'
        }

        response = client.post(
            f'/api/v1/orgs/{org2.id}/users',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code == 403

    def test_cannot_update_other_org_user(self, client, db_session):
        """CRITICAL: Cannot update user in another organization."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()
        charlie = db_session.query(User).filter_by(username="charlie").first()

        headers = {'X-Org-ID': str(org1.id), 'Content-Type': 'application/json'}
        payload = {'full_name': 'Hacked Name'}

        response = client.put(
            f'/api/v1/orgs/{org2.id}/users/{charlie.id}',
            headers=headers,
            data=json.dumps(payload)
        )

        assert response.status_code in [403, 404]

    def test_cannot_delete_other_org_user(self, client, db_session):
        """CRITICAL: Cannot delete user in another organization."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()
        charlie = db_session.query(User).filter_by(username="charlie").first()

        headers = {'X-Org-ID': str(org1.id)}

        response = client.delete(
            f'/api/v1/orgs/{org2.id}/users/{charlie.id}',
            headers=headers
        )

        assert response.status_code in [403, 404]

        # Verify charlie still exists
        charlie_check = db_session.query(User).filter_by(id=charlie.id).first()
        assert charlie_check is not None

    def test_org_id_in_path_must_match_header(self, client, db_session):
        """CRITICAL: org_id in URL path must match X-Org-ID header."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        # Request org1's users but with org2's header
        headers = {'X-Org-ID': str(org2.id)}
        response = client.get(f'/api/v1/orgs/{org1.id}/users', headers=headers)

        assert response.status_code == 403


class TestAuthentication:
    """CRITICAL: Authentication tests (written FIRST)."""

    def test_missing_org_id_header_returns_401(self, client):
        """CRITICAL: Request without X-Org-ID header should be unauthorized."""
        response = client.get('/api/v1/orgs/1/users')

        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Unauthorized' in data['error'] or 'unauthorized' in data['error'].lower()

    def test_invalid_org_id_returns_401(self, client):
        """CRITICAL: Invalid org_id should be unauthorized."""
        headers = {'X-Org-ID': 'invalid'}
        response = client.get('/api/v1/orgs/1/users', headers=headers)

        assert response.status_code == 401

    def test_non_existent_org_returns_404(self, client, db_session):
        """CRITICAL: Non-existent org_id should return 404."""
        headers = {'X-Org-ID': '99999'}
        response = client.get('/api/v1/orgs/99999/users', headers=headers)

        assert response.status_code == 404


class TestOrgIDValidation:
    """CRITICAL: org_id validation tests (written FIRST)."""

    def test_all_endpoints_require_org_id_validation(self, client, db_session):
        """CRITICAL: Verify all endpoints validate org_id."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        org2 = db_session.query(Organization).filter_by(name="TechStart Inc").first()

        # List of all endpoints that should enforce org_id
        endpoints_to_test = [
            ('GET', f'/api/v1/orgs/{org2.id}/users'),
            ('GET', f'/api/v1/orgs/{org2.id}/posts'),
            ('GET', f'/api/v1/orgs/{org2.id}/search?q=test'),
            ('GET', f'/api/v1/orgs/{org2.id}/analytics/posts/by-user'),
        ]

        headers = {'X-Org-ID': str(org1.id)}

        for method, endpoint in endpoints_to_test:
            if method == 'GET':
                response = client.get(endpoint, headers=headers)
            # Add POST, PUT, DELETE as needed

            assert response.status_code == 403, \
                f"Endpoint {endpoint} did not properly validate org_id"

    def test_posts_belong_to_correct_org(self, client, db_session):
        """CRITICAL: Verify posts returned belong only to requested org."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org1.id}/posts', headers=headers)

        assert response.status_code == 200
        data = json.loads(response.data)

        # Verify all returned posts belong to org1
        if 'posts' in data:
            for post in data['posts']:
                assert post['org_id'] == org1.id, \
                    "Returned post does not belong to requested organization!"

    def test_users_belong_to_correct_org(self, client, db_session):
        """CRITICAL: Verify users returned belong only to requested org."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.get(f'/api/v1/orgs/{org1.id}/users', headers=headers)

        assert response.status_code == 200
        data = json.loads(response.data)

        # Verify all returned users belong to org1
        if 'users' in data:
            for user in data['users']:
                assert user['org_id'] == org1.id, \
                    "Returned user does not belong to requested organization!"
