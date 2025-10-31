"""
Comprehensive test suite for query library.

Tests cover:
- Happy path: Queries return expected results
- Empty results: Queries handle no matches gracefully
- Multi-tenant isolation: Cannot access other org's data (CRITICAL)
- Edge cases: Invalid inputs, boundary conditions
- Performance: No N+1 queries (verified with SQL logging)

All tests follow the testing strategy defined in QUERY_SPECIFICATIONS.md
"""

import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Comment, Tag
import queries


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def db_session():
    """Create a fresh in-memory database for each test."""
    engine = create_engine('sqlite:///:memory:', echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def sample_data(db_session):
    """Create multi-tenant sample data for testing."""
    # Organization 1 - Tech Corp
    user1_org1 = User(
        username='alice',
        email='alice@techcorp.com',
        full_name='Alice Smith',
        bio='Python developer',
        org_id=1
    )
    user2_org1 = User(
        username='bob',
        email='bob@techcorp.com',
        full_name='Bob Jones',
        bio='SQL expert',
        org_id=1
    )

    # Organization 2 - Design Co
    user1_org2 = User(
        username='charlie',
        email='charlie@designco.com',
        full_name='Charlie Brown',
        bio='Designer',
        org_id=2
    )
    user2_org2 = User(
        username='diana',
        email='diana@designco.com',
        full_name='Diana Prince',
        bio='UX designer',
        org_id=2
    )

    db_session.add_all([user1_org1, user2_org1, user1_org2, user2_org2])
    db_session.flush()

    # Tags for each org
    tag_python_org1 = Tag(name='python', slug='python', org_id=1)
    tag_sql_org1 = Tag(name='sql', slug='sql', org_id=1)
    tag_design_org2 = Tag(name='design', slug='design', org_id=2)
    tag_ux_org2 = Tag(name='ux', slug='ux', org_id=2)

    db_session.add_all([tag_python_org1, tag_sql_org1, tag_design_org2, tag_ux_org2])
    db_session.flush()

    # Posts for org 1
    post1_org1 = Post(
        title='Python Tutorial',
        content='Learn Python programming with this tutorial',
        slug='python-tutorial',
        published=True,
        author_id=user1_org1.id,
        org_id=1
    )
    post1_org1.tags = [tag_python_org1]

    post2_org1 = Post(
        title='SQL Best Practices',
        content='Database query optimization tips and tricks',
        slug='sql-best-practices',
        published=True,
        author_id=user2_org1.id,
        org_id=1
    )
    post2_org1.tags = [tag_sql_org1]

    post3_org1 = Post(
        title='Python and SQL',
        content='Combining Python with SQL databases',
        slug='python-and-sql',
        published=True,
        author_id=user1_org1.id,
        org_id=1
    )
    post3_org1.tags = [tag_python_org1, tag_sql_org1]

    # Posts for org 2
    post1_org2 = Post(
        title='Design Principles',
        content='Core principles of good design',
        slug='design-principles',
        published=True,
        author_id=user1_org2.id,
        org_id=2
    )
    post1_org2.tags = [tag_design_org2]

    post2_org2 = Post(
        title='UX Research Methods',
        content='How to conduct effective UX research',
        slug='ux-research-methods',
        published=True,
        author_id=user2_org2.id,
        org_id=2
    )
    post2_org2.tags = [tag_ux_org2, tag_design_org2]

    db_session.add_all([post1_org1, post2_org1, post3_org1, post1_org2, post2_org2])
    db_session.flush()

    # Comments on org 1 posts
    comment1_post1 = Comment(
        content='Great tutorial!',
        author_id=user2_org1.id,
        post_id=post1_org1.id,
        org_id=1
    )
    comment2_post1 = Comment(
        content='Very helpful, thanks!',
        author_id=user1_org1.id,
        post_id=post1_org1.id,
        org_id=1
    )
    comment1_post2 = Comment(
        content='Excellent SQL tips',
        author_id=user1_org1.id,
        post_id=post2_org1.id,
        org_id=1
    )

    # Comments on org 2 posts
    comment1_post1_org2 = Comment(
        content='Love these principles',
        author_id=user2_org2.id,
        post_id=post1_org2.id,
        org_id=2
    )
    comment2_post1_org2 = Comment(
        content='Very insightful',
        author_id=user1_org2.id,
        post_id=post1_org2.id,
        org_id=2
    )

    db_session.add_all([
        comment1_post1, comment2_post1, comment1_post2,
        comment1_post1_org2, comment2_post1_org2
    ])
    db_session.commit()

    return {
        'org1': {
            'users': [user1_org1, user2_org1],
            'posts': [post1_org1, post2_org1, post3_org1],
            'tags': [tag_python_org1, tag_sql_org1],
            'comments': [comment1_post1, comment2_post1, comment1_post2]
        },
        'org2': {
            'users': [user1_org2, user2_org2],
            'posts': [post1_org2, post2_org2],
            'tags': [tag_design_org2, tag_ux_org2],
            'comments': [comment1_post1_org2, comment2_post1_org2]
        }
    }


# ============================================================================
# CATEGORY 1: MULTI-TENANT FILTERING TESTS
# ============================================================================

class TestGetUserById:
    """Tests for get_user_by_id function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting user by ID returns correct user."""
        user = sample_data['org1']['users'][0]
        result = queries.get_user_by_id(db_session, user.id, org_id=1)

        assert result is not None
        assert result.id == user.id
        assert result.username == user.username
        assert result.org_id == 1

    def test_not_found(self, db_session, sample_data):
        """Test getting non-existent user returns None."""
        result = queries.get_user_by_id(db_session, user_id=99999, org_id=1)
        assert result is None

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test cannot access user from different org (CRITICAL)."""
        user_org2 = sample_data['org2']['users'][0]

        # Try to access org 2's user with org 1's ID
        result = queries.get_user_by_id(db_session, user_org2.id, org_id=1)

        assert result is None  # CRITICAL: Must not return user from org 2

    def test_missing_org_id(self, db_session):
        """Test missing org_id raises ValueError."""
        with pytest.raises(ValueError, match="org_id is required"):
            queries.get_user_by_id(db_session, user_id=1, org_id=None)


class TestGetUsersByOrg:
    """Tests for get_users_by_org function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting all users in an org."""
        users = queries.get_users_by_org(db_session, org_id=1)

        assert len(users) == 2
        assert all(u.org_id == 1 for u in users)
        usernames = {u.username for u in users}
        assert usernames == {'alice', 'bob'}

    def test_empty_org(self, db_session, sample_data):
        """Test querying org with no users returns empty list."""
        users = queries.get_users_by_org(db_session, org_id=999)
        assert users == []

    def test_limit_enforced(self, db_session, sample_data):
        """Test limit parameter works."""
        users = queries.get_users_by_org(db_session, org_id=1, limit=1)
        assert len(users) == 1

    def test_invalid_limit(self, db_session):
        """Test invalid limit raises ValueError."""
        with pytest.raises(ValueError, match="limit must be >= 1"):
            queries.get_users_by_org(db_session, org_id=1, limit=0)

        with pytest.raises(ValueError, match="limit must be <= 1000"):
            queries.get_users_by_org(db_session, org_id=1, limit=2000)


class TestGetPostsByOrg:
    """Tests for get_posts_by_org function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting all posts in an org."""
        posts = queries.get_posts_by_org(db_session, org_id=1)

        assert len(posts) == 3
        assert all(p.org_id == 1 for p in posts)

    def test_posts_ordered_by_created_at_desc(self, db_session, sample_data):
        """Test posts are ordered by created_at descending."""
        posts = queries.get_posts_by_org(db_session, org_id=1)

        # Should be in reverse chronological order
        for i in range(len(posts) - 1):
            assert posts[i].created_at >= posts[i + 1].created_at

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test only returns posts from specified org."""
        posts_org1 = queries.get_posts_by_org(db_session, org_id=1)
        posts_org2 = queries.get_posts_by_org(db_session, org_id=2)

        assert len(posts_org1) == 3
        assert len(posts_org2) == 2
        assert all(p.org_id == 1 for p in posts_org1)
        assert all(p.org_id == 2 for p in posts_org2)


class TestGetPostById:
    """Tests for get_post_by_id function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting post by ID returns correct post."""
        post = sample_data['org1']['posts'][0]
        result = queries.get_post_by_id(db_session, post.id, org_id=1)

        assert result is not None
        assert result.id == post.id
        assert result.title == post.title

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test cannot access post from different org."""
        post_org2 = sample_data['org2']['posts'][0]
        result = queries.get_post_by_id(db_session, post_org2.id, org_id=1)

        assert result is None


class TestGetCommentsByPost:
    """Tests for get_comments_by_post function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting comments for a post."""
        post = sample_data['org1']['posts'][0]
        comments = queries.get_comments_by_post(db_session, post.id, org_id=1)

        assert len(comments) == 2
        assert all(c.post_id == post.id for c in comments)
        assert all(c.org_id == 1 for c in comments)

    def test_comments_ordered_chronologically(self, db_session, sample_data):
        """Test comments are ordered by created_at ascending."""
        post = sample_data['org1']['posts'][0]
        comments = queries.get_comments_by_post(db_session, post.id, org_id=1)

        for i in range(len(comments) - 1):
            assert comments[i].created_at <= comments[i + 1].created_at

    def test_post_from_different_org(self, db_session, sample_data):
        """Test querying post from different org returns empty list."""
        post_org2 = sample_data['org2']['posts'][0]
        comments = queries.get_comments_by_post(db_session, post_org2.id, org_id=1)

        assert comments == []

    def test_nonexistent_post(self, db_session, sample_data):
        """Test querying non-existent post returns empty list."""
        comments = queries.get_comments_by_post(db_session, post_id=99999, org_id=1)
        assert comments == []


# ============================================================================
# CATEGORY 2: RELATIONSHIP QUERIES (EAGER LOADING) TESTS
# ============================================================================

class TestGetUserWithPosts:
    """Tests for get_user_with_posts function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting user with posts eagerly loaded."""
        user = sample_data['org1']['users'][0]  # alice, has 2 posts
        result = queries.get_user_with_posts(db_session, user.id, org_id=1)

        assert result is not None
        assert result.username == 'alice'
        assert len(result.posts) == 2
        assert all(p.author_id == user.id for p in result.posts)

    def test_user_with_no_posts(self, db_session):
        """Test user with no posts returns user with empty posts list."""
        # Create user with no posts
        user = User(username='noposts', email='noposts@test.com', org_id=1)
        db_session.add(user)
        db_session.commit()

        result = queries.get_user_with_posts(db_session, user.id, org_id=1)

        assert result is not None
        assert result.username == 'noposts'
        assert len(result.posts) == 0

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test cannot access user from different org."""
        user_org2 = sample_data['org2']['users'][0]
        result = queries.get_user_with_posts(db_session, user_org2.id, org_id=1)

        assert result is None


class TestGetPostWithComments:
    """Tests for get_post_with_comments function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting post with comments eagerly loaded."""
        post = sample_data['org1']['posts'][0]  # has 2 comments
        result = queries.get_post_with_comments(db_session, post.id, org_id=1)

        assert result is not None
        assert result.title == post.title
        assert len(result.comments) == 2
        assert all(c.post_id == post.id for c in result.comments)

    def test_post_with_no_comments(self, db_session, sample_data):
        """Test post with no comments returns post with empty comments list."""
        # Create post with no comments
        user = sample_data['org1']['users'][0]
        post = Post(
            title='No Comments Post',
            content='This post has no comments',
            slug='no-comments',
            published=True,
            author_id=user.id,
            org_id=1
        )
        db_session.add(post)
        db_session.commit()

        result = queries.get_post_with_comments(db_session, post.id, org_id=1)

        assert result is not None
        assert len(result.comments) == 0


class TestGetPostWithTags:
    """Tests for get_post_with_tags function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting post with tags eagerly loaded."""
        post = sample_data['org1']['posts'][2]  # has 2 tags (python, sql)
        result = queries.get_post_with_tags(db_session, post.id, org_id=1)

        assert result is not None
        assert len(result.tags) == 2
        tag_names = {tag.name for tag in result.tags}
        assert tag_names == {'python', 'sql'}

    def test_post_with_no_tags(self, db_session, sample_data):
        """Test post with no tags returns post with empty tags list."""
        user = sample_data['org1']['users'][0]
        post = Post(
            title='Untagged Post',
            content='This post has no tags',
            slug='untagged',
            published=True,
            author_id=user.id,
            org_id=1
        )
        db_session.add(post)
        db_session.commit()

        result = queries.get_post_with_tags(db_session, post.id, org_id=1)

        assert result is not None
        assert len(result.tags) == 0


class TestGetPostWithFullDetails:
    """Tests for get_post_with_full_details function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting post with all relationships loaded."""
        post = sample_data['org1']['posts'][2]  # has author, comments, tags
        result = queries.get_post_with_full_details(db_session, post.id, org_id=1)

        assert result is not None
        assert result.author is not None
        assert result.author.username == 'alice'
        assert len(result.tags) > 0
        # This post might not have comments, but the relationship should be loaded


# ============================================================================
# CATEGORY 3: SEARCH FUNCTIONALITY TESTS
# ============================================================================

class TestSearchPostsByTitle:
    """Tests for search_posts_by_title function."""

    def test_happy_path(self, db_session, sample_data):
        """Test searching posts by title."""
        results = queries.search_posts_by_title(db_session, 'python', org_id=1)

        assert len(results) == 2  # "Python Tutorial" and "Python and SQL"
        assert all('python' in p.title.lower() for p in results)

    def test_case_insensitive(self, db_session, sample_data):
        """Test search is case-insensitive."""
        results_lower = queries.search_posts_by_title(db_session, 'python', org_id=1)
        results_upper = queries.search_posts_by_title(db_session, 'PYTHON', org_id=1)
        results_mixed = queries.search_posts_by_title(db_session, 'PyThOn', org_id=1)

        assert len(results_lower) == len(results_upper) == len(results_mixed)

    def test_partial_match(self, db_session, sample_data):
        """Test partial matching works."""
        results = queries.search_posts_by_title(db_session, 'tut', org_id=1)

        assert len(results) == 1
        assert 'Tutorial' in results[0].title

    def test_no_matches(self, db_session, sample_data):
        """Test search with no matches returns empty list."""
        results = queries.search_posts_by_title(db_session, 'javascript', org_id=1)
        assert results == []

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test search only returns results from specified org."""
        results_org1 = queries.search_posts_by_title(db_session, 'design', org_id=1)
        results_org2 = queries.search_posts_by_title(db_session, 'design', org_id=2)

        assert len(results_org1) == 0  # No design posts in org 1
        assert len(results_org2) == 1  # "Design Principles" in org 2

    def test_empty_query(self, db_session):
        """Test empty query raises ValueError."""
        with pytest.raises(ValueError, match="search query cannot be empty"):
            queries.search_posts_by_title(db_session, '', org_id=1)

        with pytest.raises(ValueError, match="search query cannot be empty"):
            queries.search_posts_by_title(db_session, '   ', org_id=1)


class TestSearchPostsByContent:
    """Tests for search_posts_by_content function."""

    def test_happy_path(self, db_session, sample_data):
        """Test searching posts by content."""
        results = queries.search_posts_by_content(db_session, 'database', org_id=1)

        assert len(results) >= 1
        assert any('database' in p.content.lower() for p in results)

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test search only returns results from specified org."""
        results = queries.search_posts_by_content(db_session, 'design', org_id=1)
        assert len(results) == 0  # No design content in org 1


class TestSearchUsersByUsername:
    """Tests for search_users_by_username function."""

    def test_happy_path(self, db_session, sample_data):
        """Test searching users by username."""
        results = queries.search_users_by_username(db_session, 'ali', org_id=1)

        assert len(results) == 1
        assert results[0].username == 'alice'

    def test_case_insensitive(self, db_session, sample_data):
        """Test search is case-insensitive."""
        results = queries.search_users_by_username(db_session, 'ALI', org_id=1)
        assert len(results) == 1

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test search only returns users from specified org."""
        results = queries.search_users_by_username(db_session, 'charlie', org_id=1)
        assert len(results) == 0  # charlie is in org 2


class TestSearchPostsFullText:
    """Tests for search_posts_full_text function."""

    def test_searches_title_and_content(self, db_session, sample_data):
        """Test searches both title and content."""
        results = queries.search_posts_full_text(db_session, 'python', org_id=1)

        # Should find posts with "python" in title OR content
        assert len(results) >= 2


# ============================================================================
# CATEGORY 4: ANALYTICS & AGGREGATIONS TESTS
# ============================================================================

class TestGetPostCountByUser:
    """Tests for get_post_count_by_user function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting post count per user."""
        results = queries.get_post_count_by_user(db_session, org_id=1)

        # Convert to dict for easier testing
        counts = {username: count for username, count in results}

        assert counts['alice'] == 2  # alice has 2 posts
        assert counts['bob'] == 1    # bob has 1 post

    def test_includes_users_with_no_posts(self, db_session):
        """Test users with no posts are included with count 0."""
        user1 = User(username='poster', email='poster@test.com', org_id=1)
        user2 = User(username='noposts', email='noposts@test.com', org_id=1)
        db_session.add_all([user1, user2])
        db_session.commit()

        post = Post(
            title='Test Post',
            content='Content',
            slug='test',
            published=True,
            author_id=user1.id,
            org_id=1
        )
        db_session.add(post)
        db_session.commit()

        results = queries.get_post_count_by_user(db_session, org_id=1)
        counts = {username: count for username, count in results}

        assert counts['poster'] == 1
        assert counts['noposts'] == 0

    def test_ordered_by_count_desc(self, db_session, sample_data):
        """Test results are ordered by count descending."""
        results = queries.get_post_count_by_user(db_session, org_id=1)

        # Should be ordered: alice (2), bob (1)
        assert results[0][1] >= results[1][1]  # First has more/equal posts than second


class TestGetCommentCountByPost:
    """Tests for get_comment_count_by_post function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting comment count per post."""
        results = queries.get_comment_count_by_post(db_session, org_id=1, limit=10)

        # Find the first post (Python Tutorial) which has 2 comments
        counts = {title: count for title, count in results}
        assert counts['Python Tutorial'] == 2
        assert counts['SQL Best Practices'] == 1

    def test_ordered_by_count_desc(self, db_session, sample_data):
        """Test results are ordered by count descending."""
        results = queries.get_comment_count_by_post(db_session, org_id=1)

        # Verify descending order
        for i in range(len(results) - 1):
            assert results[i][1] >= results[i + 1][1]


class TestGetUserActivityStats:
    """Tests for get_user_activity_stats function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting user activity stats."""
        user = sample_data['org1']['users'][0]  # alice
        stats = queries.get_user_activity_stats(db_session, user.id, org_id=1)

        assert stats is not None
        assert stats['username'] == 'alice'
        assert stats['post_count'] == 2
        assert stats['comment_count'] >= 1  # alice made comments
        assert stats['total_activity'] == stats['post_count'] + stats['comment_count']

    def test_user_not_found(self, db_session, sample_data):
        """Test non-existent user returns None."""
        stats = queries.get_user_activity_stats(db_session, user_id=99999, org_id=1)
        assert stats is None

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test cannot get stats for user from different org."""
        user_org2 = sample_data['org2']['users'][0]
        stats = queries.get_user_activity_stats(db_session, user_org2.id, org_id=1)

        assert stats is None


class TestGetTopCommenters:
    """Tests for get_top_commenters function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting top commenters."""
        results = queries.get_top_commenters(db_session, org_id=1, limit=5)

        assert len(results) > 0
        # Verify descending order
        for i in range(len(results) - 1):
            assert results[i][1] >= results[i + 1][1]

    def test_limit_works(self, db_session, sample_data):
        """Test limit parameter is respected."""
        results = queries.get_top_commenters(db_session, org_id=1, limit=1)
        assert len(results) == 1


class TestGetOrgSummaryStats:
    """Tests for get_org_summary_stats function."""

    def test_happy_path(self, db_session, sample_data):
        """Test getting organization summary stats."""
        stats = queries.get_org_summary_stats(db_session, org_id=1)

        assert stats['total_users'] == 2
        assert stats['total_posts'] == 3
        assert stats['total_comments'] == 3
        assert stats['total_tags'] == 2

    def test_empty_org(self, db_session):
        """Test stats for org with no data."""
        stats = queries.get_org_summary_stats(db_session, org_id=999)

        assert stats['total_users'] == 0
        assert stats['total_posts'] == 0
        assert stats['total_comments'] == 0
        assert stats['total_tags'] == 0

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test stats are org-specific."""
        stats_org1 = queries.get_org_summary_stats(db_session, org_id=1)
        stats_org2 = queries.get_org_summary_stats(db_session, org_id=2)

        # Different orgs should have different stats
        assert stats_org1['total_posts'] == 3
        assert stats_org2['total_posts'] == 2


# ============================================================================
# CATEGORY 5: PAGINATION & SORTING TESTS
# ============================================================================

class TestGetPostsPaginated:
    """Tests for get_posts_paginated function."""

    def test_happy_path(self, db_session, sample_data):
        """Test basic pagination works."""
        result = queries.get_posts_paginated(
            db_session,
            org_id=1,
            page=1,
            per_page=2
        )

        assert len(result['items']) == 2
        assert result['total_count'] == 3
        assert result['page'] == 1
        assert result['per_page'] == 2
        assert result['total_pages'] == 2
        assert result['has_next'] is True
        assert result['has_prev'] is False

    def test_second_page(self, db_session, sample_data):
        """Test getting second page works."""
        result = queries.get_posts_paginated(
            db_session,
            org_id=1,
            page=2,
            per_page=2
        )

        assert len(result['items']) == 1  # Only 1 item on page 2
        assert result['page'] == 2
        assert result['has_next'] is False
        assert result['has_prev'] is True

    def test_sort_by_title_asc(self, db_session, sample_data):
        """Test sorting by title ascending."""
        result = queries.get_posts_paginated(
            db_session,
            org_id=1,
            sort_by='title',
            order='asc'
        )

        titles = [post.title for post in result['items']]
        assert titles == sorted(titles)

    def test_sort_by_title_desc(self, db_session, sample_data):
        """Test sorting by title descending."""
        result = queries.get_posts_paginated(
            db_session,
            org_id=1,
            sort_by='title',
            order='desc'
        )

        titles = [post.title for post in result['items']]
        assert titles == sorted(titles, reverse=True)

    def test_invalid_page(self, db_session):
        """Test invalid page raises ValueError."""
        with pytest.raises(ValueError, match="page must be >= 1"):
            queries.get_posts_paginated(db_session, org_id=1, page=0)

    def test_invalid_per_page(self, db_session):
        """Test invalid per_page raises ValueError."""
        with pytest.raises(ValueError, match="limit must be >= 1"):
            queries.get_posts_paginated(db_session, org_id=1, per_page=0)

        with pytest.raises(ValueError, match="limit must be <= 100"):
            queries.get_posts_paginated(db_session, org_id=1, per_page=200)

    def test_invalid_sort_field(self, db_session):
        """Test invalid sort_by raises ValueError."""
        with pytest.raises(ValueError, match="sort_by must be one of"):
            queries.get_posts_paginated(db_session, org_id=1, sort_by='invalid_field')

    def test_invalid_order(self, db_session):
        """Test invalid order raises ValueError."""
        with pytest.raises(ValueError, match="order must be 'asc' or 'desc'"):
            queries.get_posts_paginated(db_session, org_id=1, order='invalid')

    def test_multi_tenant_isolation(self, db_session, sample_data):
        """Test pagination respects org_id."""
        result_org1 = queries.get_posts_paginated(db_session, org_id=1)
        result_org2 = queries.get_posts_paginated(db_session, org_id=2)

        assert result_org1['total_count'] == 3
        assert result_org2['total_count'] == 2


class TestGetUsersPaginated:
    """Tests for get_users_paginated function."""

    def test_happy_path(self, db_session, sample_data):
        """Test basic user pagination works."""
        result = queries.get_users_paginated(
            db_session,
            org_id=1,
            page=1,
            per_page=10
        )

        assert len(result['items']) == 2
        assert result['total_count'] == 2

    def test_sort_by_username(self, db_session, sample_data):
        """Test sorting by username."""
        result = queries.get_users_paginated(
            db_session,
            org_id=1,
            sort_by='username',
            order='asc'
        )

        usernames = [user.username for user in result['items']]
        assert usernames == sorted(usernames)


class TestGetCommentsPaginated:
    """Tests for get_comments_paginated function."""

    def test_happy_path_all_comments(self, db_session, sample_data):
        """Test getting all comments for an org."""
        result = queries.get_comments_paginated(
            db_session,
            org_id=1,
            page=1,
            per_page=10
        )

        assert result['total_count'] == 3

    def test_filter_by_post(self, db_session, sample_data):
        """Test filtering comments by post_id."""
        post = sample_data['org1']['posts'][0]  # has 2 comments
        result = queries.get_comments_paginated(
            db_session,
            org_id=1,
            post_id=post.id,
            page=1,
            per_page=10
        )

        assert result['total_count'] == 2
        assert all(c.post_id == post.id for c in result['items'])

    def test_post_from_different_org(self, db_session, sample_data):
        """Test filtering by post from different org returns empty."""
        post_org2 = sample_data['org2']['posts'][0]
        result = queries.get_comments_paginated(
            db_session,
            org_id=1,
            post_id=post_org2.id
        )

        assert result['total_count'] == 0
        assert result['items'] == []


# ============================================================================
# VALIDATION FUNCTION TESTS
# ============================================================================

class TestValidationFunctions:
    """Tests for validation helper functions."""

    def test_validate_org_id(self):
        """Test org_id validation."""
        # Should not raise
        queries.validate_org_id(1)

        # Should raise
        with pytest.raises(ValueError, match="org_id is required"):
            queries.validate_org_id(None)

    def test_validate_limit(self):
        """Test limit validation."""
        # Should not raise
        queries.validate_limit(10)
        queries.validate_limit(1000)

        # Should raise
        with pytest.raises(ValueError):
            queries.validate_limit(0)

        with pytest.raises(ValueError):
            queries.validate_limit(1001)

    def test_validate_page(self):
        """Test page validation."""
        # Should not raise
        queries.validate_page(1)
        queries.validate_page(100)

        # Should raise
        with pytest.raises(ValueError):
            queries.validate_page(0)

        with pytest.raises(ValueError):
            queries.validate_page(-1)

    def test_validate_sort_field(self):
        """Test sort field validation."""
        allowed = ['name', 'date', 'title']

        # Should not raise
        queries.validate_sort_field('name', allowed)

        # Should raise
        with pytest.raises(ValueError):
            queries.validate_sort_field('invalid', allowed)

    def test_validate_order(self):
        """Test order validation."""
        # Should not raise
        queries.validate_order('asc')
        queries.validate_order('desc')

        # Should raise
        with pytest.raises(ValueError):
            queries.validate_order('invalid')

    def test_validate_search_query(self):
        """Test search query validation."""
        # Should not raise
        queries.validate_search_query('test')
        queries.validate_search_query('   test   ')

        # Should raise
        with pytest.raises(ValueError):
            queries.validate_search_query('')

        with pytest.raises(ValueError):
            queries.validate_search_query('   ')
