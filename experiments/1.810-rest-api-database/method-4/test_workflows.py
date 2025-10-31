"""
HIGH RISK - Workflow Tests (Written FIRST)
Test-first RECOMMENDED for complex business logic.

RISK ASSESSMENT:
- POST /posts/{id}/publish - State transition workflow
- Validation rules for publishing
- Business logic enforcement
"""

import pytest
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from models import Base, Organization, User, Post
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


class TestPostPublishWorkflow:
    """HIGH RISK: Post publish workflow tests (written FIRST)."""

    def test_publish_draft_post_succeeds(self, client, db_session):
        """Test publishing a draft post transitions to published status."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        draft_post = db_session.query(Post).filter_by(status="draft").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{draft_post.id}/publish',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['post']['status'] == 'published'
        assert data['post']['published_at'] is not None

        # Verify in database
        db_session.refresh(draft_post)
        assert draft_post.status == 'published'
        assert draft_post.published_at is not None

    def test_cannot_publish_already_published_post(self, client, db_session):
        """Test that publishing an already published post returns error."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        published_post = db_session.query(Post).filter_by(status="published").first()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{published_post.id}/publish',
            headers=headers
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'already published' in data['message'].lower()

    def test_cannot_publish_post_without_title(self, client, db_session):
        """Test validation: post must have title to publish."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        # Create post without title
        post = Post(
            title='',
            slug='test-no-title',
            content='Some content',
            status='draft',
            author_id=alice.id,
            org_id=org1.id
        )
        db_session.add(post)
        db_session.commit()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}/publish',
            headers=headers
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'title' in data['message'].lower() or 'content' in data['message'].lower()

    def test_cannot_publish_post_without_content(self, client, db_session):
        """Test validation: post must have content to publish."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        alice = db_session.query(User).filter_by(username="alice").first()

        # Create post without content
        post = Post(
            title='Title',
            slug='test-no-content',
            content='',
            status='draft',
            author_id=alice.id,
            org_id=org1.id
        )
        db_session.add(post)
        db_session.commit()

        headers = {'X-Org-ID': str(org1.id)}
        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{post.id}/publish',
            headers=headers
        )

        assert response.status_code == 400

    def test_publish_sets_published_at_timestamp(self, client, db_session):
        """Test that publishing sets the published_at timestamp."""
        org1 = db_session.query(Organization).filter_by(name="Acme Corp").first()
        draft_post = db_session.query(Post).filter_by(status="draft").first()

        assert draft_post.published_at is None

        headers = {'X-Org-ID': str(org1.id)}
        response = client.post(
            f'/api/v1/orgs/{org1.id}/posts/{draft_post.id}/publish',
            headers=headers
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['post']['published_at'] is not None

        # Verify timestamp is recent (within last minute)
        from datetime import datetime, timedelta
        db_session.refresh(draft_post)
        time_diff = datetime.utcnow() - draft_post.published_at
        assert time_diff < timedelta(minutes=1)
