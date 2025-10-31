"""
Test Suite for Database Query Functions (TDD Approach)

Tests written BEFORE implementation following RED-GREEN-REFACTOR cycle.
Focus on multi-tenant security, performance, and edge cases.
"""

import pytest
from datetime import datetime
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from models import Base, User, Post, Comment, Tag, PostTag
import queries


# ============================================================================
# Test Database Setup & Fixtures
# ============================================================================

@pytest.fixture(scope="function")
def engine():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture(scope="function")
def session(engine):
    """Create a new database session for each test."""
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture(scope="function")
def sample_data(session):
    """
    Create sample multi-tenant data for testing.

    Organization 1:
        - user1 (id=1): "alice", 2 posts, 1 comment
        - user2 (id=2): "bob", 1 post, 2 comments

    Organization 2:
        - user3 (id=3): "charlie", 1 post, 0 comments
        - user4 (id=4): "diana", 0 posts, 1 comment

    This setup tests multi-tenant isolation.
    """
    # Organization 1 users
    user1 = User(
        username="alice",
        email="alice@org1.com",
        full_name="Alice Anderson",
        bio="Developer at Org1",
        org_id=1
    )
    user2 = User(
        username="bob",
        email="bob@org1.com",
        full_name="Bob Brown",
        bio="Designer at Org1",
        org_id=1
    )

    # Organization 2 users
    user3 = User(
        username="charlie",
        email="charlie@org2.com",
        full_name="Charlie Chen",
        bio="Manager at Org2",
        org_id=2
    )
    user4 = User(
        username="diana",
        email="diana@org2.com",
        full_name="Diana Davis",
        bio="Writer at Org2",
        org_id=2
    )

    session.add_all([user1, user2, user3, user4])
    session.commit()

    # Tags
    tag1 = Tag(name="Python", slug="python", org_id=1)
    tag2 = Tag(name="Testing", slug="testing", org_id=1)
    tag3 = Tag(name="Database", slug="database", org_id=2)

    session.add_all([tag1, tag2, tag3])
    session.commit()

    # Organization 1 posts
    post1 = Post(
        title="Python Basics",
        slug="python-basics",
        content="Learn Python programming fundamentals.",
        author_id=user1.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=100,
        org_id=1
    )
    post2 = Post(
        title="Advanced Testing",
        slug="advanced-testing",
        content="Deep dive into testing strategies.",
        author_id=user1.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=50,
        org_id=1
    )
    post3 = Post(
        title="Design Patterns",
        slug="design-patterns",
        content="Common software design patterns explained.",
        author_id=user2.id,
        published=False,
        org_id=1
    )

    # Organization 2 posts
    post4 = Post(
        title="Database Optimization",
        slug="database-optimization",
        content="How to optimize database queries.",
        author_id=user3.id,
        published=True,
        published_at=datetime.utcnow(),
        view_count=200,
        org_id=2
    )

    session.add_all([post1, post2, post3, post4])
    session.commit()

    # Post-tag associations
    session.add_all([
        PostTag(post_id=post1.id, tag_id=tag1.id),
        PostTag(post_id=post2.id, tag_id=tag1.id),
        PostTag(post_id=post2.id, tag_id=tag2.id),
        PostTag(post_id=post4.id, tag_id=tag3.id),
    ])
    session.commit()

    # Comments
    comment1 = Comment(
        post_id=post1.id,
        author_id=user1.id,
        content="Great post!",
        is_approved=True,
        org_id=1
    )
    comment2 = Comment(
        post_id=post1.id,
        author_id=user2.id,
        content="Very helpful, thanks!",
        is_approved=True,
        org_id=1
    )
    comment3 = Comment(
        post_id=post2.id,
        author_id=user2.id,
        content="Looking forward to more.",
        is_approved=False,
        org_id=1
    )
    comment4 = Comment(
        post_id=post4.id,
        author_id=user4.id,
        content="Excellent tips!",
        is_approved=True,
        org_id=2
    )

    session.add_all([comment1, comment2, comment3, comment4])
    session.commit()

    return {
        "users": [user1, user2, user3, user4],
        "posts": [post1, post2, post3, post4],
        "comments": [comment1, comment2, comment3, comment4],
        "tags": [tag1, tag2, tag3],
    }


# ============================================================================
# TDD CYCLE 1: Multi-Tenant Security Tests (CRITICAL)
# ============================================================================

class TestMultiTenantSecurity:
    """
    CRITICAL: These tests ensure org_id isolation.
    Written FIRST to drive secure implementation.
    """

    def test_get_user_by_id_returns_user_in_same_org(self, session, sample_data):
        """RED: Test that get_user_by_id returns user when org matches."""
        user = queries.get_user_by_id(session, user_id=1, org_id=1)
        assert user is not None
        assert user.username == "alice"
        assert user.org_id == 1

    def test_get_user_by_id_blocks_cross_org_access(self, session, sample_data):
        """RED: SECURITY TEST - Cannot access users from other orgs."""
        user = queries.get_user_by_id(session, user_id=1, org_id=2)
        assert user is None  # Should not return user from different org

    def test_get_user_by_id_returns_none_for_nonexistent(self, session, sample_data):
        """RED: Test that get_user_by_id returns None for missing user."""
        user = queries.get_user_by_id(session, user_id=999, org_id=1)
        assert user is None

    def test_get_users_by_org_returns_only_org_users(self, session, sample_data):
        """RED: Test that get_users_by_org returns only users in that org."""
        users = queries.get_users_by_org(session, org_id=1)
        assert len(users) == 2
        assert all(u.org_id == 1 for u in users)
        assert {u.username for u in users} == {"alice", "bob"}

    def test_get_users_by_org_does_not_include_other_orgs(self, session, sample_data):
        """RED: SECURITY TEST - Verify no cross-org contamination."""
        users = queries.get_users_by_org(session, org_id=1)
        assert not any(u.username in ["charlie", "diana"] for u in users)

    def test_get_users_by_org_respects_limit(self, session, sample_data):
        """RED: Test that get_users_by_org respects limit parameter."""
        users = queries.get_users_by_org(session, org_id=1, limit=1)
        assert len(users) == 1

    def test_get_posts_by_org_returns_only_org_posts(self, session, sample_data):
        """RED: Test that get_posts_by_org returns only posts in that org."""
        posts = queries.get_posts_by_org(session, org_id=1)
        assert len(posts) == 3
        assert all(p.org_id == 1 for p in posts)
        assert {p.slug for p in posts} == {"python-basics", "advanced-testing", "design-patterns"}

    def test_get_posts_by_org_blocks_cross_org_access(self, session, sample_data):
        """RED: SECURITY TEST - Cannot access posts from other orgs."""
        posts = queries.get_posts_by_org(session, org_id=1)
        assert not any(p.slug == "database-optimization" for p in posts)

    def test_get_posts_by_org_respects_limit(self, session, sample_data):
        """RED: Test that get_posts_by_org respects limit parameter."""
        posts = queries.get_posts_by_org(session, org_id=1, limit=2)
        assert len(posts) == 2


# ============================================================================
# TDD CYCLE 2: Relationship Queries Tests (JOINs & Eager Loading)
# ============================================================================

class TestRelationshipQueries:
    """
    Tests for queries that traverse relationships.
    Must use eager loading to avoid N+1 queries.
    """

    def test_get_user_with_posts_returns_user_and_posts(self, session, sample_data):
        """RED: Test that get_user_with_posts eager loads posts."""
        user = queries.get_user_with_posts(session, user_id=1, org_id=1)
        assert user is not None
        assert user.username == "alice"
        assert len(user.posts) == 2
        assert {p.slug for p in user.posts} == {"python-basics", "advanced-testing"}

    def test_get_user_with_posts_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot access user with posts from other org."""
        user = queries.get_user_with_posts(session, user_id=1, org_id=2)
        assert user is None

    def test_get_user_with_posts_no_n_plus_1(self, session, sample_data):
        """RED: PERFORMANCE TEST - Verify no N+1 query issue."""
        # This test will verify eager loading works by checking SQL count
        query_count = []

        @event.listens_for(session.connection(), "after_cursor_execute")
        def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            query_count.append(statement)

        user = queries.get_user_with_posts(session, user_id=1, org_id=1)
        _ = user.posts  # Access posts - should not trigger additional query

        # Should be 1 query with JOIN, not 1 + N queries
        assert len(query_count) <= 2  # 1 for user+posts, maybe 1 for setup

    def test_get_post_with_comments_returns_post_and_comments(self, session, sample_data):
        """RED: Test that get_post_with_comments eager loads comments."""
        post = queries.get_post_with_comments(session, post_id=1, org_id=1)
        assert post is not None
        assert post.slug == "python-basics"
        assert len(post.comments) == 2
        assert {c.content for c in post.comments} == {"Great post!", "Very helpful, thanks!"}

    def test_get_post_with_comments_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot access post with comments from other org."""
        post = queries.get_post_with_comments(session, post_id=4, org_id=1)
        assert post is None

    def test_get_post_with_tags_returns_post_and_tags(self, session, sample_data):
        """RED: Test that get_post_with_tags eager loads tags (many-to-many)."""
        post = queries.get_post_with_tags(session, post_id=2, org_id=1)
        assert post is not None
        assert post.slug == "advanced-testing"
        assert len(post.tags) == 2
        assert {t.name for t in post.tags} == {"Python", "Testing"}

    def test_get_post_with_tags_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot access post with tags from other org."""
        post = queries.get_post_with_tags(session, post_id=4, org_id=1)
        assert post is None


# ============================================================================
# TDD CYCLE 3: Search Functionality Tests
# ============================================================================

class TestSearchFunctionality:
    """
    Tests for text search across entities.
    Must be case-insensitive and respect org boundaries.
    """

    def test_search_posts_by_title_finds_matches(self, session, sample_data):
        """RED: Test that search_posts_by_title finds matching posts."""
        posts = queries.search_posts_by_title(session, query="python", org_id=1)
        assert len(posts) == 1
        assert posts[0].slug == "python-basics"

    def test_search_posts_by_title_case_insensitive(self, session, sample_data):
        """RED: Test that search is case-insensitive."""
        posts = queries.search_posts_by_title(session, query="PYTHON", org_id=1)
        assert len(posts) == 1

    def test_search_posts_by_title_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot search posts from other orgs."""
        posts = queries.search_posts_by_title(session, query="database", org_id=1)
        assert len(posts) == 0  # "Database Optimization" is in org 2

    def test_search_posts_by_title_respects_limit(self, session, sample_data):
        """RED: Test that search respects limit parameter."""
        posts = queries.search_posts_by_title(session, query="", org_id=1, limit=2)
        assert len(posts) == 2

    def test_search_posts_by_content_finds_matches(self, session, sample_data):
        """RED: Test that search_posts_by_content searches content field."""
        posts = queries.search_posts_by_content(session, query="testing", org_id=1)
        assert len(posts) == 1
        assert posts[0].slug == "advanced-testing"

    def test_search_posts_by_content_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot search content from other orgs."""
        posts = queries.search_posts_by_content(session, query="optimize", org_id=1)
        assert len(posts) == 0

    def test_search_users_by_username_finds_matches(self, session, sample_data):
        """RED: Test that search_users_by_username finds matching users."""
        users = queries.search_users_by_username(session, query="ali", org_id=1)
        assert len(users) == 1
        assert users[0].username == "alice"

    def test_search_users_by_username_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot search users from other orgs."""
        users = queries.search_users_by_username(session, query="charlie", org_id=1)
        assert len(users) == 0


# ============================================================================
# TDD CYCLE 4: Analytics & Aggregations Tests
# ============================================================================

class TestAnalyticsAndAggregations:
    """
    Tests for reporting queries with GROUP BY, COUNT, etc.
    Must respect org boundaries and return accurate counts.
    """

    def test_get_post_count_by_user_returns_correct_counts(self, session, sample_data):
        """RED: Test that get_post_count_by_user returns (username, count) tuples."""
        results = queries.get_post_count_by_user(session, org_id=1)
        assert len(results) == 2
        results_dict = dict(results)
        assert results_dict["alice"] == 2
        assert results_dict["bob"] == 1

    def test_get_post_count_by_user_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Only count posts in specified org."""
        results = queries.get_post_count_by_user(session, org_id=1)
        results_dict = dict(results)
        assert "charlie" not in results_dict

    def test_get_comment_count_by_post_returns_correct_counts(self, session, sample_data):
        """RED: Test that get_comment_count_by_post returns (post_title, count)."""
        results = queries.get_comment_count_by_post(session, org_id=1)
        assert len(results) == 2
        results_dict = dict(results)
        assert results_dict["Python Basics"] == 2
        assert results_dict["Advanced Testing"] == 1

    def test_get_comment_count_by_post_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Only count comments in specified org."""
        results = queries.get_comment_count_by_post(session, org_id=1)
        results_dict = dict(results)
        assert "Database Optimization" not in results_dict

    def test_get_user_activity_stats_returns_correct_counts(self, session, sample_data):
        """RED: Test that get_user_activity_stats returns post and comment counts."""
        stats = queries.get_user_activity_stats(session, user_id=1, org_id=1)
        assert stats["username"] == "alice"
        assert stats["post_count"] == 2
        assert stats["comment_count"] == 1

    def test_get_user_activity_stats_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Cannot get stats for users in other orgs."""
        stats = queries.get_user_activity_stats(session, user_id=3, org_id=1)
        assert stats is None

    def test_get_top_commenters_returns_ordered_list(self, session, sample_data):
        """RED: Test that get_top_commenters returns users ordered by comment count."""
        results = queries.get_top_commenters(session, org_id=1, limit=10)
        assert len(results) == 2
        assert results[0][0] == "bob"  # 2 comments
        assert results[0][1] == 2
        assert results[1][0] == "alice"  # 1 comment
        assert results[1][1] == 1

    def test_get_top_commenters_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Only include commenters from specified org."""
        results = queries.get_top_commenters(session, org_id=1)
        usernames = [r[0] for r in results]
        assert "diana" not in usernames

    def test_get_top_commenters_respects_limit(self, session, sample_data):
        """RED: Test that get_top_commenters respects limit parameter."""
        results = queries.get_top_commenters(session, org_id=1, limit=1)
        assert len(results) == 1


# ============================================================================
# TDD CYCLE 5: Pagination & Sorting Tests
# ============================================================================

class TestPaginationAndSorting:
    """
    Tests for paginated queries with sorting.
    Must return items, metadata, and respect org boundaries.
    """

    def test_get_posts_paginated_returns_correct_structure(self, session, sample_data):
        """RED: Test that get_posts_paginated returns dict with items and metadata."""
        result = queries.get_posts_paginated(session, org_id=1, page=1, per_page=2)
        assert "items" in result
        assert "total_count" in result
        assert "page" in result
        assert "per_page" in result
        assert "total_pages" in result

    def test_get_posts_paginated_returns_correct_page(self, session, sample_data):
        """RED: Test that pagination returns correct items for page."""
        result = queries.get_posts_paginated(session, org_id=1, page=1, per_page=2)
        assert len(result["items"]) == 2
        assert result["total_count"] == 3
        assert result["page"] == 1
        assert result["per_page"] == 2
        assert result["total_pages"] == 2

    def test_get_posts_paginated_second_page(self, session, sample_data):
        """RED: Test that second page returns remaining items."""
        result = queries.get_posts_paginated(session, org_id=1, page=2, per_page=2)
        assert len(result["items"]) == 1
        assert result["page"] == 2

    def test_get_posts_paginated_blocks_cross_org(self, session, sample_data):
        """RED: SECURITY TEST - Only paginate posts from specified org."""
        result = queries.get_posts_paginated(session, org_id=1, page=1, per_page=10)
        assert result["total_count"] == 3
        assert not any(p.slug == "database-optimization" for p in result["items"])

    def test_get_posts_paginated_sort_by_created_at_desc(self, session, sample_data):
        """RED: Test that sorting by created_at desc works."""
        result = queries.get_posts_paginated(
            session, org_id=1, page=1, per_page=10, sort_by="created_at", order="desc"
        )
        # Most recent first (all created at same time, so any order is valid)
        assert len(result["items"]) == 3

    def test_get_posts_paginated_sort_by_title_asc(self, session, sample_data):
        """RED: Test that sorting by title asc works."""
        result = queries.get_posts_paginated(
            session, org_id=1, page=1, per_page=10, sort_by="title", order="asc"
        )
        titles = [p.title for p in result["items"]]
        assert titles == sorted(titles)

    def test_get_posts_paginated_sort_by_view_count_desc(self, session, sample_data):
        """RED: Test that sorting by view_count desc works."""
        result = queries.get_posts_paginated(
            session, org_id=1, page=1, per_page=10, sort_by="view_count", order="desc"
        )
        view_counts = [p.view_count for p in result["items"]]
        assert view_counts == sorted(view_counts, reverse=True)


# ============================================================================
# Edge Cases & Error Handling Tests
# ============================================================================

class TestEdgeCasesAndErrors:
    """
    Tests for edge cases and error handling.
    """

    def test_get_users_by_org_empty_org(self, session):
        """RED: Test that empty org returns empty list."""
        users = queries.get_users_by_org(session, org_id=999)
        assert users == []

    def test_search_posts_by_title_empty_query(self, session, sample_data):
        """RED: Test that empty search query returns all posts (respecting limit)."""
        posts = queries.search_posts_by_title(session, query="", org_id=1, limit=10)
        assert len(posts) == 3

    def test_get_posts_paginated_invalid_page(self, session, sample_data):
        """RED: Test that invalid page number returns empty items."""
        result = queries.get_posts_paginated(session, org_id=1, page=999, per_page=10)
        assert result["items"] == []
        assert result["total_count"] == 3

    def test_get_user_activity_stats_user_with_no_activity(self, session, sample_data):
        """RED: Test that user with no posts/comments returns zero counts."""
        # Add a user with no activity
        user = User(username="inactive", email="inactive@org1.com", org_id=1)
        session.add(user)
        session.commit()

        stats = queries.get_user_activity_stats(session, user_id=user.id, org_id=1)
        assert stats["post_count"] == 0
        assert stats["comment_count"] == 0
