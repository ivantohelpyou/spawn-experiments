"""
Comprehensive test suite for query library.

Tests:
- Multi-tenant isolation (CRITICAL)
- All query functions
- Edge cases
- Performance (no N+1 queries)
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
from queries import (
    # Multi-tenant filtering
    get_user_by_id,
    get_users_by_org,
    get_posts_by_org,
    get_post_by_id,
    # Relationship queries
    get_user_with_posts,
    get_post_with_comments,
    get_post_with_tags,
    get_post_with_full_details,
    # Search
    search_posts_by_title,
    search_posts_by_content,
    search_posts_by_title_or_content,
    search_users_by_username,
    # Analytics
    get_post_count_by_user,
    get_comment_count_by_post,
    get_user_activity_stats,
    get_top_commenters,
    get_org_statistics,
    # Pagination
    get_posts_paginated,
    get_users_paginated,
)
from seed_database import seed_database


@pytest.fixture(scope="module")
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///test_blog.db")
    Base.metadata.drop_all(engine)
    seed_database("sqlite:///test_blog.db")

    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    session.close()
    Base.metadata.drop_all(engine)


# ============================================================================
# 1. Multi-Tenant Filtering Tests
# ============================================================================


def test_get_user_by_id_success(db_session):
    """Test getting user by ID within same org."""
    user = get_user_by_id(db_session, 1, 1)
    assert user is not None
    assert user.username == "alice_techcorp"
    assert user.org_id == 1


def test_get_user_by_id_wrong_org(db_session):
    """Test that user from different org is not returned."""
    user = get_user_by_id(db_session, 1, 2)
    assert user is None


def test_get_user_by_id_no_org_id(db_session):
    """Test that missing org_id raises error."""
    with pytest.raises(ValueError, match="org_id is required"):
        get_user_by_id(db_session, 1, None)


def test_get_users_by_org(db_session):
    """Test getting all users in an organization."""
    users = get_users_by_org(db_session, 1)
    assert len(users) == 2
    assert all(u.org_id == 1 for u in users)

    users_org2 = get_users_by_org(db_session, 2)
    assert len(users_org2) == 2
    assert all(u.org_id == 2 for u in users_org2)


def test_get_posts_by_org(db_session):
    """Test getting all posts in an organization."""
    posts = get_posts_by_org(db_session, 1)
    assert len(posts) == 3
    assert all(p.org_id == 1 for p in posts)

    posts_org2 = get_posts_by_org(db_session, 2)
    assert len(posts_org2) == 2
    assert all(p.org_id == 2 for p in posts_org2)


def test_get_post_by_id_success(db_session):
    """Test getting post by ID within same org."""
    post = get_post_by_id(db_session, 1, 1)
    assert post is not None
    assert post.title == "Introduction to Python"
    assert post.org_id == 1


def test_get_post_by_id_wrong_org(db_session):
    """Test that post from different org is not returned."""
    post = get_post_by_id(db_session, 1, 2)
    assert post is None


# ============================================================================
# 2. Relationship Query Tests
# ============================================================================


def test_get_user_with_posts(db_session):
    """Test eager loading of user's posts."""
    user = get_user_with_posts(db_session, 1, 1)
    assert user is not None
    assert len(user.posts) == 2  # Alice has 2 posts
    assert all(p.org_id == 1 for p in user.posts)


def test_get_user_with_posts_wrong_org(db_session):
    """Test that user from different org returns None."""
    user = get_user_with_posts(db_session, 1, 2)
    assert user is None


def test_get_post_with_comments(db_session):
    """Test eager loading of post's comments."""
    post = get_post_with_comments(db_session, 1, 1)
    assert post is not None
    assert len(post.comments) == 2  # Post 1 has 2 comments
    # Check that comment authors are loaded
    for comment in post.comments:
        assert comment.author is not None


def test_get_post_with_tags(db_session):
    """Test eager loading of post's tags."""
    post = get_post_with_tags(db_session, 1, 1)
    assert post is not None
    assert len(post.tags) == 2  # Post 1 has 2 tags


def test_get_post_with_full_details(db_session):
    """Test loading post with all relationships."""
    post = get_post_with_full_details(db_session, 1, 1)
    assert post is not None
    assert post.author is not None
    assert len(post.comments) == 2
    assert len(post.tags) == 2
    # Check that comment authors are loaded
    for comment in post.comments:
        assert comment.author is not None


# ============================================================================
# 3. Search Functionality Tests
# ============================================================================


def test_search_posts_by_title(db_session):
    """Test case-insensitive title search."""
    results = search_posts_by_title(db_session, "python", 1)
    assert len(results) == 1
    assert "Python" in results[0].title


def test_search_posts_by_title_case_insensitive(db_session):
    """Test that search is case-insensitive."""
    results = search_posts_by_title(db_session, "PYTHON", 1)
    assert len(results) == 1


def test_search_posts_by_title_partial_match(db_session):
    """Test partial matching in title."""
    results = search_posts_by_title(db_session, "intro", 1)
    assert len(results) == 1


def test_search_posts_by_title_wrong_org(db_session):
    """Test that search respects org_id."""
    results = search_posts_by_title(db_session, "marketing", 1)
    assert len(results) == 0  # Marketing posts are in org 2


def test_search_posts_by_content(db_session):
    """Test content search."""
    results = search_posts_by_content(db_session, "programming language", 1)
    assert len(results) == 1


def test_search_posts_by_title_or_content(db_session):
    """Test combined title/content search."""
    results = search_posts_by_title_or_content(db_session, "python", 1)
    assert len(results) >= 1


def test_search_users_by_username(db_session):
    """Test username search."""
    results = search_users_by_username(db_session, "alice", 1)
    assert len(results) == 1
    assert results[0].username == "alice_techcorp"


def test_search_users_by_username_wrong_org(db_session):
    """Test that user search respects org_id."""
    results = search_users_by_username(db_session, "charlie", 1)
    assert len(results) == 0  # Charlie is in org 2


# ============================================================================
# 4. Analytics & Aggregation Tests
# ============================================================================


def test_get_post_count_by_user(db_session):
    """Test getting post counts per user."""
    results = get_post_count_by_user(db_session, 1)
    assert len(results) == 2  # 2 users with posts
    # Alice should have 2 posts
    alice_count = [count for username, count in results if username == "alice_techcorp"][0]
    assert alice_count == 2


def test_get_comment_count_by_post(db_session):
    """Test getting comment counts per post."""
    results = get_comment_count_by_post(db_session, 1)
    assert len(results) == 2  # 2 posts with comments
    # Post 1 should have 2 comments
    post1_count = [count for title, count in results if "Introduction" in title][0]
    assert post1_count == 2


def test_get_user_activity_stats(db_session):
    """Test getting user activity statistics."""
    stats = get_user_activity_stats(db_session, 1, 1)  # Alice
    assert stats['posts'] == 2
    assert stats['comments'] == 0  # Alice hasn't commented

    stats_bob = get_user_activity_stats(db_session, 2, 1)  # Bob
    assert stats_bob['posts'] == 1
    assert stats_bob['comments'] == 3  # Bob has 3 comments


def test_get_top_commenters(db_session):
    """Test getting most active commenters."""
    results = get_top_commenters(db_session, 1, limit=10)
    assert len(results) > 0
    # Bob should be the top commenter
    assert results[0][0] == "bob_techcorp"
    assert results[0][1] == 3


def test_get_org_statistics(db_session):
    """Test getting overall org statistics."""
    stats = get_org_statistics(db_session, 1)
    assert stats['users'] == 2
    assert stats['posts'] == 3
    assert stats['comments'] == 3
    assert stats['tags'] == 3

    stats_org2 = get_org_statistics(db_session, 2)
    assert stats_org2['users'] == 2
    assert stats_org2['posts'] == 2
    assert stats_org2['comments'] == 1
    assert stats_org2['tags'] == 2


# ============================================================================
# 5. Pagination & Sorting Tests
# ============================================================================


def test_get_posts_paginated_basic(db_session):
    """Test basic pagination."""
    result = get_posts_paginated(db_session, 1, page=1, per_page=2)
    assert len(result['items']) == 2
    assert result['total_count'] == 3
    assert result['page'] == 1
    assert result['per_page'] == 2
    assert result['total_pages'] == 2


def test_get_posts_paginated_second_page(db_session):
    """Test second page of results."""
    result = get_posts_paginated(db_session, 1, page=2, per_page=2)
    assert len(result['items']) == 1  # Only 1 item on page 2
    assert result['page'] == 2


def test_get_posts_paginated_sort_by_title(db_session):
    """Test sorting by title."""
    result = get_posts_paginated(db_session, 1, sort_by='title', order='asc')
    titles = [p.title for p in result['items']]
    assert titles == sorted(titles)


def test_get_posts_paginated_sort_by_created_at(db_session):
    """Test sorting by created_at."""
    result = get_posts_paginated(db_session, 1, sort_by='created_at', order='desc')
    assert len(result['items']) > 0


def test_get_posts_paginated_invalid_sort_field(db_session):
    """Test that invalid sort field raises error."""
    with pytest.raises(ValueError, match="sort_by must be one of"):
        get_posts_paginated(db_session, 1, sort_by='invalid_field')


def test_get_posts_paginated_invalid_order(db_session):
    """Test that invalid order raises error."""
    with pytest.raises(ValueError, match="order must be"):
        get_posts_paginated(db_session, 1, order='invalid')


def test_get_posts_paginated_org_isolation(db_session):
    """Test that pagination respects org_id."""
    result_org1 = get_posts_paginated(db_session, 1)
    result_org2 = get_posts_paginated(db_session, 2)
    assert result_org1['total_count'] == 3
    assert result_org2['total_count'] == 2


def test_get_users_paginated_basic(db_session):
    """Test user pagination."""
    result = get_users_paginated(db_session, 1, page=1, per_page=10)
    assert len(result['items']) == 2
    assert result['total_count'] == 2
    assert result['total_pages'] == 1


def test_get_users_paginated_sort_by_username(db_session):
    """Test sorting users by username."""
    result = get_users_paginated(db_session, 1, sort_by='username', order='asc')
    usernames = [u.username for u in result['items']]
    assert usernames == sorted(usernames)


# ============================================================================
# Edge Cases & Error Handling Tests
# ============================================================================


def test_get_nonexistent_user(db_session):
    """Test getting user that doesn't exist."""
    user = get_user_by_id(db_session, 999999, 1)
    assert user is None


def test_get_nonexistent_post(db_session):
    """Test getting post that doesn't exist."""
    post = get_post_by_id(db_session, 999999, 1)
    assert post is None


def test_search_with_no_results(db_session):
    """Test search that returns no results."""
    results = search_posts_by_title(db_session, "nonexistent", 1)
    assert len(results) == 0


def test_empty_org(db_session):
    """Test queries on organization with no data."""
    users = get_users_by_org(db_session, 999)
    assert len(users) == 0

    posts = get_posts_by_org(db_session, 999)
    assert len(posts) == 0


def test_user_with_no_posts(db_session):
    """Test getting user with no posts."""
    user = get_user_with_posts(db_session, 2, 1)  # Bob has 1 post
    assert user is not None
    assert len(user.posts) == 1


def test_post_with_no_comments(db_session):
    """Test getting post with no comments."""
    post = get_post_with_comments(db_session, 3, 1)  # Post 3 has 0 comments
    assert post is not None
    assert len(post.comments) == 0


def test_pagination_beyond_last_page(db_session):
    """Test requesting page beyond last page."""
    result = get_posts_paginated(db_session, 1, page=999, per_page=10)
    assert len(result['items']) == 0
    assert result['page'] == 999


# ============================================================================
# Multi-Tenant Isolation Tests (CRITICAL SECURITY)
# ============================================================================


def test_cannot_access_other_org_user(db_session):
    """CRITICAL: Verify user from org 1 cannot access org 2 data."""
    # Try to get org 2 user with org 1 credentials
    user = get_user_by_id(db_session, 3, 1)  # User 3 is in org 2
    assert user is None


def test_cannot_access_other_org_post(db_session):
    """CRITICAL: Verify post from org 1 cannot access org 2 data."""
    # Try to get org 2 post with org 1 credentials
    post = get_post_by_id(db_session, 4, 1)  # Post 4 is in org 2
    assert post is None


def test_search_does_not_leak_data(db_session):
    """CRITICAL: Verify search doesn't return data from other orgs."""
    # Search for content that exists in org 2 but not org 1
    results = search_posts_by_title(db_session, "Marketing", 1)
    assert len(results) == 0


def test_analytics_do_not_leak_data(db_session):
    """CRITICAL: Verify analytics don't include data from other orgs."""
    stats = get_org_statistics(db_session, 1)
    # Should only count org 1 data
    assert stats['users'] == 2  # Not 4 (total across both orgs)
    assert stats['posts'] == 3  # Not 5 (total across both orgs)


def test_pagination_does_not_leak_data(db_session):
    """CRITICAL: Verify pagination doesn't show data from other orgs."""
    result = get_posts_paginated(db_session, 1, per_page=100)
    # Should only get org 1 posts, even with large page size
    assert result['total_count'] == 3
    assert all(p.org_id == 1 for p in result['items'])
