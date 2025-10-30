"""
Test suite for database migrations following strict TDD.

This test file is written BEFORE the migrations exist.
Tests will initially FAIL (RED), then migrations will make them pass (GREEN).

Test Strategy:
1. Test each migration's forward migration (upgrade)
2. Test data preservation across migrations
3. Test reversibility (downgrade)
4. Test multi-tenant isolation after migrations complete
"""
import os
import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, Session
from alembic.config import Config
from alembic import command
from models import Base, User, Post, Comment, Tag


# Test database path
TEST_DB_PATH = '/home/ivanadamin/spawn-experiments/experiments/1.801-database-migrations/method-3/test.db'
ALEMBIC_INI_PATH = '/home/ivanadamin/spawn-experiments/experiments/1.801-database-migrations/method-3/alembic.ini'


@pytest.fixture(scope='function')
def db_engine():
    """Create a fresh database for each test."""
    # Remove existing test database
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

    # Create new engine
    engine = create_engine(f'sqlite:///{TEST_DB_PATH}')

    # Create base schema (pre-migration state)
    Base.metadata.create_all(engine)

    yield engine

    # Cleanup
    engine.dispose()
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def db_session(db_engine):
    """Create a database session."""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def alembic_config():
    """Create Alembic configuration."""
    config = Config(ALEMBIC_INI_PATH)
    return config


# =============================================================================
# RED PHASE - Tests written BEFORE migrations exist
# =============================================================================

class TestMigration001_Organizations:
    """Test Migration 001: Add Organizations Table (RED phase)"""

    def test_organizations_table_exists(self, db_engine, alembic_config):
        """
        RED TEST: Organizations table should exist after migration 001.
        This test will FAIL until we create the migration.
        """
        # Run migration to head
        command.upgrade(alembic_config, 'head')

        # Inspect database schema
        inspector = inspect(db_engine)
        tables = inspector.get_table_names()

        # Organizations table should exist
        assert 'organizations' in tables, "Organizations table should exist after migration"

    def test_organizations_table_columns(self, db_engine, alembic_config):
        """
        RED TEST: Organizations table should have correct columns.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('organizations')}

        # Check required columns exist
        assert 'id' in columns
        assert 'name' in columns
        assert 'slug' in columns
        assert 'created_at' in columns
        assert 'updated_at' in columns

        # Check column types (SQLite specific)
        assert columns['id']['type'].__class__.__name__ in ['INTEGER']
        assert columns['name']['type'].__class__.__name__ in ['VARCHAR']
        assert columns['slug']['type'].__class__.__name__ in ['VARCHAR']

    def test_organizations_table_constraints(self, db_engine, alembic_config):
        """
        RED TEST: Organizations table should have unique constraints on name and slug.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)

        # Get indexes (in SQLite, unique constraints create indexes)
        indexes = inspector.get_indexes('organizations')
        unique_columns = []
        for idx in indexes:
            if idx['unique']:
                unique_columns.extend(idx['column_names'])

        # name and slug should have unique constraints
        assert 'name' in unique_columns or 'slug' in unique_columns, "Should have unique constraints"


class TestMigration002_UsersOrgId:
    """Test Migration 002: Add org_id to Users (RED phase)"""

    def test_users_have_org_id_column(self, db_engine, alembic_config):
        """
        RED TEST: Users table should have org_id column after migration 002.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('users')}

        assert 'org_id' in columns, "Users table should have org_id column"
        assert columns['org_id']['type'].__class__.__name__ in ['INTEGER']

    def test_users_org_id_foreign_key(self, db_engine, alembic_config):
        """
        RED TEST: Users.org_id should have foreign key to organizations.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        foreign_keys = inspector.get_foreign_keys('users')

        # Should have foreign key to organizations
        org_fks = [fk for fk in foreign_keys if 'organizations' in fk.get('referred_table', '')]
        assert len(org_fks) > 0, "Users should have foreign key to organizations"

    def test_default_organization_created(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Default organization should be created during migration.
        """
        command.upgrade(alembic_config, 'head')

        # Query for default organization
        result = db_session.execute(text("SELECT * FROM organizations WHERE slug = 'default'"))
        default_org = result.fetchone()

        assert default_org is not None, "Default organization should exist"
        assert default_org[1] == 'Default Organization', "Should have correct name"


class TestMigration003_ContentOrgId:
    """Test Migration 003: Add org_id to Posts, Comments, Tags (RED phase)"""

    def test_posts_have_org_id(self, db_engine, alembic_config):
        """
        RED TEST: Posts table should have org_id column.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('posts')}

        assert 'org_id' in columns, "Posts should have org_id column"

    def test_comments_have_org_id(self, db_engine, alembic_config):
        """
        RED TEST: Comments table should have org_id column.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('comments')}

        assert 'org_id' in columns, "Comments should have org_id column"

    def test_tags_have_org_id(self, db_engine, alembic_config):
        """
        RED TEST: Tags table should have org_id column.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('tags')}

        assert 'org_id' in columns, "Tags should have org_id column"

    def test_org_scoped_unique_constraints(self, db_engine, alembic_config):
        """
        RED TEST: Unique constraints should be org-scoped.
        Posts and Tags slugs should be unique per organization, not globally.
        """
        command.upgrade(alembic_config, 'head')

        inspector = inspect(db_engine)

        # Check posts indexes
        posts_indexes = inspector.get_indexes('posts')
        # Should have an index on (org_id, slug)
        has_org_slug_index = any(
            'org_id' in idx.get('column_names', []) and 'slug' in idx.get('column_names', [])
            for idx in posts_indexes if idx.get('unique')
        )
        assert has_org_slug_index, "Posts should have org-scoped slug uniqueness"

        # Check tags indexes
        tags_indexes = inspector.get_indexes('tags')
        has_org_slug_index = any(
            'org_id' in idx.get('column_names', []) and 'slug' in idx.get('column_names', [])
            for idx in tags_indexes if idx.get('unique')
        )
        assert has_org_slug_index, "Tags should have org-scoped slug uniqueness"


class TestDataPreservation:
    """Test that migrations preserve existing data (RED phase)"""

    def test_existing_users_preserved(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Existing users should be preserved and assigned to default org.
        """
        # Create test users BEFORE migration
        db_session.execute(text(
            "INSERT INTO users (username, email, created_at, updated_at) "
            "VALUES ('alice', 'alice@example.com', datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            "INSERT INTO users (username, email, created_at, updated_at) "
            "VALUES ('bob', 'bob@example.com', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Run migrations
        command.upgrade(alembic_config, 'head')

        # Check users still exist
        result = db_session.execute(text("SELECT COUNT(*) FROM users"))
        count = result.scalar()
        assert count == 2, "Both users should still exist"

        # Check users have org_id assigned
        result = db_session.execute(text("SELECT org_id FROM users WHERE username = 'alice'"))
        org_id = result.scalar()
        assert org_id is not None, "User should have org_id assigned"

    def test_existing_posts_preserved(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Existing posts should be preserved and assigned correct org_id.
        """
        # Create test data BEFORE migration
        db_session.execute(text(
            "INSERT INTO users (username, email, created_at, updated_at) "
            "VALUES ('author', 'author@example.com', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        user_id = db_session.execute(text("SELECT id FROM users WHERE username = 'author'")).scalar()

        db_session.execute(text(
            f"INSERT INTO posts (title, slug, content, author_id, published, view_count, created_at, updated_at) "
            f"VALUES ('Test Post', 'test-post', 'Content', {user_id}, 0, 0, datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Run migrations
        command.upgrade(alembic_config, 'head')

        # Check post still exists
        result = db_session.execute(text("SELECT COUNT(*) FROM posts"))
        count = result.scalar()
        assert count == 1, "Post should still exist"

        # Check post has org_id matching user's org_id
        result = db_session.execute(text(
            "SELECT p.org_id, u.org_id FROM posts p "
            "JOIN users u ON p.author_id = u.id WHERE p.slug = 'test-post'"
        ))
        row = result.fetchone()
        assert row[0] == row[1], "Post org_id should match author's org_id"


class TestMigrationReversibility:
    """Test that migrations can be reversed without data loss (RED phase)"""

    def test_upgrade_downgrade_upgrade_cycle(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Should be able to upgrade -> downgrade -> upgrade without issues.
        """
        # Create initial data
        db_session.execute(text(
            "INSERT INTO users (username, email, created_at, updated_at) "
            "VALUES ('testuser', 'test@example.com', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Upgrade to head
        command.upgrade(alembic_config, 'head')

        # Verify organizations table exists
        inspector = inspect(db_engine)
        assert 'organizations' in inspector.get_table_names()

        # Downgrade to base
        command.downgrade(alembic_config, 'base')

        # Verify organizations table is removed
        inspector = inspect(db_engine)
        assert 'organizations' not in inspector.get_table_names()

        # Upgrade again to head
        command.upgrade(alembic_config, 'head')

        # Verify organizations table exists again
        inspector = inspect(db_engine)
        assert 'organizations' in inspector.get_table_names()

    def test_downgrade_preserves_core_data(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Downgrading should preserve users, posts, comments (even if org data is lost).
        """
        # Create initial data
        db_session.execute(text(
            "INSERT INTO users (username, email, created_at, updated_at) "
            "VALUES ('keepme', 'keepme@example.com', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Upgrade
        command.upgrade(alembic_config, 'head')

        # Downgrade
        command.downgrade(alembic_config, 'base')

        # Check user still exists
        result = db_session.execute(text("SELECT username FROM users WHERE username = 'keepme'"))
        username = result.scalar()
        assert username == 'keepme', "User should survive downgrade"


class TestMultiTenantIsolation:
    """Test multi-tenant isolation after all migrations (RED phase)"""

    def test_same_username_different_orgs(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Should allow same username in different organizations.
        """
        # Run migrations
        command.upgrade(alembic_config, 'head')

        # Create two organizations
        db_session.execute(text(
            "INSERT INTO organizations (name, slug, created_at, updated_at) "
            "VALUES ('Org A', 'org-a', datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            "INSERT INTO organizations (name, slug, created_at, updated_at) "
            "VALUES ('Org B', 'org-b', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        org_a_id = db_session.execute(text("SELECT id FROM organizations WHERE slug = 'org-a'")).scalar()
        org_b_id = db_session.execute(text("SELECT id FROM organizations WHERE slug = 'org-b'")).scalar()

        # Create users with same username in different orgs
        db_session.execute(text(
            f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
            f"VALUES ('john', 'john@orga.com', {org_a_id}, datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
            f"VALUES ('john', 'john@orgb.com', {org_b_id}, datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Should succeed - same username in different orgs is allowed
        result = db_session.execute(text("SELECT COUNT(*) FROM users WHERE username = 'john'"))
        count = result.scalar()
        assert count == 2, "Should allow same username in different orgs"

    def test_same_slug_different_orgs(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Should allow same post slug in different organizations.
        """
        # Run migrations
        command.upgrade(alembic_config, 'head')

        # Create organizations and users
        db_session.execute(text(
            "INSERT INTO organizations (name, slug, created_at, updated_at) "
            "VALUES ('Org X', 'org-x', datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            "INSERT INTO organizations (name, slug, created_at, updated_at) "
            "VALUES ('Org Y', 'org-y', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        org_x_id = db_session.execute(text("SELECT id FROM organizations WHERE slug = 'org-x'")).scalar()
        org_y_id = db_session.execute(text("SELECT id FROM organizations WHERE slug = 'org-y'")).scalar()

        # Create users in each org
        db_session.execute(text(
            f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
            f"VALUES ('author-x', 'x@example.com', {org_x_id}, datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
            f"VALUES ('author-y', 'y@example.com', {org_y_id}, datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        author_x_id = db_session.execute(text("SELECT id FROM users WHERE username = 'author-x'")).scalar()
        author_y_id = db_session.execute(text("SELECT id FROM users WHERE username = 'author-y'")).scalar()

        # Create posts with same slug in different orgs
        db_session.execute(text(
            f"INSERT INTO posts (title, slug, content, author_id, org_id, published, view_count, created_at, updated_at) "
            f"VALUES ('Welcome X', 'welcome', 'Content X', {author_x_id}, {org_x_id}, 0, 0, datetime('now'), datetime('now'))"
        ))
        db_session.execute(text(
            f"INSERT INTO posts (title, slug, content, author_id, org_id, published, view_count, created_at, updated_at) "
            f"VALUES ('Welcome Y', 'welcome', 'Content Y', {author_y_id}, {org_y_id}, 0, 0, datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Should succeed - same slug in different orgs is allowed
        result = db_session.execute(text("SELECT COUNT(*) FROM posts WHERE slug = 'welcome'"))
        count = result.scalar()
        assert count == 2, "Should allow same slug in different orgs"

    def test_duplicate_username_same_org_fails(self, db_engine, alembic_config, db_session):
        """
        RED TEST: Should NOT allow duplicate username within same organization.
        """
        # Run migrations
        command.upgrade(alembic_config, 'head')

        # Create organization
        db_session.execute(text(
            "INSERT INTO organizations (name, slug, created_at, updated_at) "
            "VALUES ('Test Org', 'test-org', datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        org_id = db_session.execute(text("SELECT id FROM organizations WHERE slug = 'test-org'")).scalar()

        # Create first user
        db_session.execute(text(
            f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
            f"VALUES ('duplicate', 'user1@example.com', {org_id}, datetime('now'), datetime('now'))"
        ))
        db_session.commit()

        # Try to create second user with same username in same org - should fail
        with pytest.raises(Exception):  # Will raise IntegrityError
            db_session.execute(text(
                f"INSERT INTO users (username, email, org_id, created_at, updated_at) "
                f"VALUES ('duplicate', 'user2@example.com', {org_id}, datetime('now'), datetime('now'))"
            ))
            db_session.commit()
