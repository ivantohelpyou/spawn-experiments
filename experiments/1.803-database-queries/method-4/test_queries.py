"""
Comprehensive test suite for query functions.

Testing Strategy (Adaptive TDD):
1. CRITICAL RISK (Test-First): Multi-tenant isolation
2. HIGH RISK (Test-First): Complex JOINs with eager loading
3. MEDIUM RISK (Selective TDD): Search and analytics
4. LOW RISK (Test-After): Simple getters

This demonstrates strategic testing based on risk assessment.
"""

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
from queries import (
    get_user_by_id,
    get_users_by_org,
    get_posts_by_org,
    get_user_with_posts,
    get_post_with_comments,
    get_post_with_tags,
    search_posts_by_title,
    search_posts_by_content,
    search_users_by_username,
    get_post_count_by_user,
    get_comment_count_by_post,
    get_user_activity_stats,
    get_top_commenters,
    get_posts_paginated,
)


# ============================================================================
# Test Fixtures
# ============================================================================


@pytest.fixture(scope="function")
def engine():
    """Create test database engine with seeded data."""
    engine = create_engine("sqlite:///blog.db")
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def session(engine):
    """Create test database session."""
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture(scope="function")
def query_counter(engine):
    """Count SQL queries executed (for N+1 detection)."""
    queries = []

    @event.listens_for(engine, "after_cursor_execute")
    def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        queries.append(statement)

    yield queries

    event.remove(engine, "after_cursor_execute", receive_after_cursor_execute)


# ============================================================================
# CRITICAL RISK: Multi-Tenant Isolation Tests (TEST-FIRST)
# ============================================================================


class TestMultiTenantIsolation:
    """
    CRITICAL SECURITY TESTS - Test-First Mandatory

    These tests MUST pass or the system has critical security vulnerabilities.
    Cross-org data leaks are catastrophic failures.
    """

    def test_get_user_by_id_respects_org_id(self, session):
        """CRITICAL: User lookup must be scoped to organization."""
        # Get a user from org 1
        user_org1 = session.query(User).filter_by(org_id=1).first()
        assert user_org1 is not None

        # Should successfully get user from correct org
        result = get_user_by_id(session, user_org1.id, org_id=1)
        assert result is not None
        assert result.id == user_org1.id
        assert result.org_id == 1

        # CRITICAL: Should NOT get user when querying from different org
        result = get_user_by_id(session, user_org1.id, org_id=2)
        assert result is None, "SECURITY FAILURE: Cross-org data leak detected!"

    def test_get_users_by_org_only_returns_org_users(self, session):
        """CRITICAL: User listing must never leak cross-org data."""
        users_org1 = get_users_by_org(session, org_id=1)
        users_org2 = get_users_by_org(session, org_id=2)

        # Should have users
        assert len(users_org1) > 0
        assert len(users_org2) > 0

        # CRITICAL: All users must belong to requested org
        assert all(u.org_id == 1 for u in users_org1), "SECURITY FAILURE: Org 1 leaked other org users!"
        assert all(u.org_id == 2 for u in users_org2), "SECURITY FAILURE: Org 2 leaked other org users!"

        # No overlap between orgs
        org1_ids = {u.id for u in users_org1}
        org2_ids = {u.id for u in users_org2}
        assert org1_ids.isdisjoint(org2_ids), "SECURITY FAILURE: Orgs share users!"

    def test_get_posts_by_org_only_returns_org_posts(self, session):
        """CRITICAL: Post listing must never leak cross-org data."""
        posts_org1 = get_posts_by_org(session, org_id=1)
        posts_org2 = get_posts_by_org(session, org_id=2)
        posts_org3 = get_posts_by_org(session, org_id=3)

        # Should have posts
        assert len(posts_org1) > 0
        assert len(posts_org2) > 0
        assert len(posts_org3) > 0

        # CRITICAL: All posts must belong to requested org
        assert all(p.org_id == 1 for p in posts_org1), "SECURITY FAILURE: Org 1 leaked other org posts!"
        assert all(p.org_id == 2 for p in posts_org2), "SECURITY FAILURE: Org 2 leaked other org posts!"
        assert all(p.org_id == 3 for p in posts_org3), "SECURITY FAILURE: Org 3 leaked other org posts!"

    def test_get_user_with_posts_respects_org_id(self, session):
        """CRITICAL: Related posts must be org-scoped."""
        user_org1 = session.query(User).filter_by(org_id=1).first()

        # Should get user with posts from correct org
        result = get_user_with_posts(session, user_org1.id, org_id=1)
        assert result is not None
        assert result.org_id == 1

        # CRITICAL: Should NOT get user from different org
        result = get_user_with_posts(session, user_org1.id, org_id=2)
        assert result is None, "SECURITY FAILURE: Cross-org access in user_with_posts!"

    def test_get_post_with_comments_respects_org_id(self, session):
        """CRITICAL: Post and comments must be org-scoped."""
        post_org1 = session.query(Post).filter_by(org_id=1).first()

        # Should get post with comments from correct org
        result = get_post_with_comments(session, post_org1.id, org_id=1)
        assert result is not None
        assert result.org_id == 1
        # All comments must be from same org
        if result.comments:
            assert all(c.org_id == 1 for c in result.comments), "SECURITY FAILURE: Cross-org comments!"

        # CRITICAL: Should NOT get post from different org
        result = get_post_with_comments(session, post_org1.id, org_id=2)
        assert result is None, "SECURITY FAILURE: Cross-org access in post_with_comments!"

    def test_search_posts_respects_org_id(self, session):
        """CRITICAL: Search results must be org-scoped."""
        # Search in org 1
        results_org1 = search_posts_by_title(session, "post", org_id=1)
        results_org2 = search_posts_by_title(session, "post", org_id=2)

        # Should have results
        assert len(results_org1) > 0
        assert len(results_org2) > 0

        # CRITICAL: All results must belong to requested org
        assert all(p.org_id == 1 for p in results_org1), "SECURITY FAILURE: Search leaked cross-org posts!"
        assert all(p.org_id == 2 for p in results_org2), "SECURITY FAILURE: Search leaked cross-org posts!"


# ============================================================================
# HIGH RISK: Complex JOIN Tests (TEST-FIRST)
# ============================================================================


class TestComplexJoins:
    """
    HIGH RISK TESTS - Test-First for Complex Queries

    These test N+1 query prevention and proper eager loading.
    """

    def test_get_user_with_posts_eager_loads(self, session, query_counter):
        """Test that user with posts uses eager loading (no N+1)."""
        user_org1 = session.query(User).filter_by(org_id=1).first()

        # Clear query counter
        query_counter.clear()

        # Get user with posts
        result = get_user_with_posts(session, user_org1.id, org_id=1)
        assert result is not None

        # Access posts - should not trigger additional queries
        num_posts = len(result.posts)
        assert num_posts > 0

        # Should use at most 1-2 queries (one for user+posts, maybe one for setup)
        # If it's many more, we have N+1 problem
        assert len(query_counter) <= 3, f"N+1 Query detected! Executed {len(query_counter)} queries"

    def test_get_post_with_comments_eager_loads(self, session, query_counter):
        """Test that post with comments uses eager loading (no N+1)."""
        post_org1 = session.query(Post).filter_by(org_id=1).first()

        # Clear query counter
        query_counter.clear()

        # Get post with comments
        result = get_post_with_comments(session, post_org1.id, org_id=1)
        assert result is not None

        # Access comments - should not trigger additional queries
        num_comments = len(result.comments)
        assert num_comments > 0

        # Should use at most 1-2 queries
        assert len(query_counter) <= 3, f"N+1 Query detected! Executed {len(query_counter)} queries"

    def test_get_post_with_tags_eager_loads(self, session, query_counter):
        """Test that post with tags uses eager loading (no N+1)."""
        post_org1 = session.query(Post).filter_by(org_id=1).first()

        # Clear query counter
        query_counter.clear()

        # Get post with tags
        result = get_post_with_tags(session, post_org1.id, org_id=1)
        assert result is not None

        # Access tags - should not trigger additional queries
        num_tags = len(result.tags)
        assert num_tags > 0

        # Should use at most 1-2 queries
        assert len(query_counter) <= 3, f"N+1 Query detected! Executed {len(query_counter)} queries"


# ============================================================================
# MEDIUM RISK: Search and Analytics Tests (SELECTIVE TDD)
# ============================================================================


class TestSearchFunctions:
    """Medium risk - test search functionality."""

    def test_search_posts_by_title_case_insensitive(self, session):
        """Test case-insensitive title search."""
        results = search_posts_by_title(session, "POST", org_id=1)
        assert len(results) > 0
        assert all("post" in p.title.lower() for p in results)

    def test_search_posts_by_content(self, session):
        """Test content search functionality."""
        # Get a sample post to extract a word from its content
        post = session.query(Post).filter_by(org_id=1).first()
        word = post.content.split()[0][:5]  # First 5 chars of first word

        results = search_posts_by_content(session, word, org_id=1)
        assert len(results) > 0

    def test_search_users_by_username(self, session):
        """Test username search."""
        results = search_users_by_username(session, "user1", org_id=1)
        assert len(results) > 0
        assert all("user1" in u.username for u in results)


class TestAnalyticsFunctions:
    """Medium risk - test analytics aggregations."""

    def test_get_post_count_by_user(self, session):
        """Test post counting per user."""
        results = get_post_count_by_user(session, org_id=1)
        assert len(results) > 0
        # Each result should be (username, count)
        for username, count in results:
            assert isinstance(username, str)
            assert count > 0

    def test_get_comment_count_by_post(self, session):
        """Test comment counting per post."""
        results = get_comment_count_by_post(session, org_id=1)
        assert len(results) > 0
        # Each result should be (post_title, count)
        for title, count in results:
            assert isinstance(title, str)
            assert count > 0

    def test_get_user_activity_stats(self, session):
        """Test user activity statistics."""
        user = session.query(User).filter_by(org_id=1).first()
        stats = get_user_activity_stats(session, user.id, org_id=1)

        assert "user_id" in stats
        assert "post_count" in stats
        assert "comment_count" in stats
        assert stats["post_count"] >= 0
        assert stats["comment_count"] >= 0

    def test_get_top_commenters(self, session):
        """Test top commenters ranking."""
        results = get_top_commenters(session, org_id=1, limit=5)
        assert len(results) > 0
        assert len(results) <= 5

        # Should be sorted by count (descending)
        counts = [count for _, count in results]
        assert counts == sorted(counts, reverse=True)


class TestPagination:
    """Medium risk - test pagination functionality."""

    def test_get_posts_paginated_basic(self, session):
        """Test basic pagination."""
        result = get_posts_paginated(session, org_id=1, page=1, per_page=5)

        assert "items" in result
        assert "total_count" in result
        assert "page" in result
        assert "per_page" in result
        assert "total_pages" in result

        assert len(result["items"]) <= 5
        assert result["page"] == 1
        assert result["per_page"] == 5

    def test_get_posts_paginated_sorting(self, session):
        """Test pagination with sorting."""
        result = get_posts_paginated(session, org_id=1, page=1, per_page=10,
                                     sort_by="created_at", order="desc")

        items = result["items"]
        if len(items) > 1:
            # Should be sorted by created_at descending
            for i in range(len(items) - 1):
                assert items[i].created_at >= items[i+1].created_at


# ============================================================================
# Test Statistics
# ============================================================================


def test_statistics():
    """
    Summary of test coverage by risk level.

    CRITICAL RISK: 6 tests (multi-tenant isolation)
    HIGH RISK: 3 tests (complex JOINs, N+1 prevention)
    MEDIUM RISK: 9 tests (search, analytics, pagination)

    Total: 18 comprehensive tests
    """
    pass
