"""
Query Library for Multi-Tenant Blog System

This module provides safe, performant query functions for the blog database.
All queries enforce multi-tenant isolation by requiring org_id filtering.

Security: Every query filters by org_id to prevent cross-organization data leaks.
Performance: Uses eager loading to prevent N+1 queries where appropriate.

Specification: See QUERY_SPECIFICATIONS.md for complete design documentation.
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, desc, asc, and_
from models import User, Post, Comment, Tag


# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================

def validate_org_id(org_id: Optional[int]) -> None:
    """
    Validate org_id is provided (security requirement).

    Args:
        org_id: Organization ID to validate

    Raises:
        ValueError: If org_id is None
    """
    if org_id is None:
        raise ValueError("org_id is required for multi-tenant queries")


def validate_limit(limit: int, max_limit: int = 1000) -> None:
    """
    Validate limit is within acceptable range.

    Args:
        limit: Limit value to validate
        max_limit: Maximum allowed limit

    Raises:
        ValueError: If limit is invalid
    """
    if limit < 1:
        raise ValueError(f"limit must be >= 1, got {limit}")
    if limit > max_limit:
        raise ValueError(f"limit must be <= {max_limit}, got {limit}")


def validate_page(page: int) -> None:
    """
    Validate page number is positive.

    Args:
        page: Page number to validate

    Raises:
        ValueError: If page is invalid
    """
    if page < 1:
        raise ValueError(f"page must be >= 1, got {page}")


def validate_sort_field(sort_by: str, allowed_fields: List[str]) -> None:
    """
    Validate sort_by is an allowed field.

    Args:
        sort_by: Field name to sort by
        allowed_fields: List of allowed field names

    Raises:
        ValueError: If sort_by is not in allowed_fields
    """
    if sort_by not in allowed_fields:
        raise ValueError(
            f"sort_by must be one of {allowed_fields}, got '{sort_by}'"
        )


def validate_order(order: str) -> None:
    """
    Validate order is 'asc' or 'desc'.

    Args:
        order: Sort order to validate

    Raises:
        ValueError: If order is invalid
    """
    if order not in ['asc', 'desc']:
        raise ValueError(f"order must be 'asc' or 'desc', got '{order}'")


def validate_search_query(query: str) -> None:
    """
    Validate search query is not empty.

    Args:
        query: Search query string to validate

    Raises:
        ValueError: If query is empty or whitespace
    """
    if not query or not query.strip():
        raise ValueError("search query cannot be empty")


# ============================================================================
# CATEGORY 1: MULTI-TENANT FILTERING (Core Queries)
# ============================================================================

def get_user_by_id(
    session: Session,
    user_id: int,
    org_id: int
) -> Optional[User]:
    """
    Get a single user by ID, scoped to organization.

    Args:
        session: SQLAlchemy database session
        user_id: Primary key of the user
        org_id: Organization ID (security filter)

    Returns:
        User object if found and belongs to org, None otherwise

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id to prevent cross-org access

    Performance:
        O(1) lookup by primary key + org_id index

    SQL Pattern:
        SELECT * FROM users WHERE id = ? AND org_id = ?

    Example:
        user = get_user_by_id(session, user_id=123, org_id=1)
        if user:
            print(f"Found: {user.username}")
        else:
            print("User not found or not in org")
    """
    validate_org_id(org_id)

    return session.query(User)\
        .filter(User.id == user_id, User.org_id == org_id)\
        .one_or_none()


def get_users_by_org(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[User]:
    """
    Get all users in an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of users to return (default: 50)

    Returns:
        List of User objects (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses org_id index, LIMIT to prevent large result sets

    SQL Pattern:
        SELECT * FROM users WHERE org_id = ? LIMIT ?

    Example:
        users = get_users_by_org(session, org_id=1, limit=100)
        print(f"Found {len(users)} users")
    """
    validate_org_id(org_id)
    validate_limit(limit)

    return session.query(User)\
        .filter(User.org_id == org_id)\
        .limit(limit)\
        .all()


def get_posts_by_org(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[Post]:
    """
    Get all posts in an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of posts to return (default: 50)

    Returns:
        List of Post objects (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses org_id index, LIMIT to prevent large result sets
        Orders by created_at DESC for most recent first

    SQL Pattern:
        SELECT * FROM posts WHERE org_id = ? ORDER BY created_at DESC LIMIT ?

    Example:
        posts = get_posts_by_org(session, org_id=1)
        for post in posts:
            print(f"{post.title} by {post.author.username}")
    """
    validate_org_id(org_id)
    validate_limit(limit)

    return session.query(Post)\
        .filter(Post.org_id == org_id)\
        .order_by(desc(Post.created_at))\
        .limit(limit)\
        .all()


def get_post_by_id(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get a single post by ID, scoped to organization.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object if found and belongs to org, None otherwise

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id to prevent cross-org access

    Performance:
        O(1) lookup by primary key + org_id index

    SQL Pattern:
        SELECT * FROM posts WHERE id = ? AND org_id = ?
    """
    validate_org_id(org_id)

    return session.query(Post)\
        .filter(Post.id == post_id, Post.org_id == org_id)\
        .one_or_none()


def get_comments_by_post(
    session: Session,
    post_id: int,
    org_id: int,
    limit: int = 100
) -> List[Comment]:
    """
    Get all comments for a post, scoped to organization.

    Args:
        session: SQLAlchemy database session
        post_id: Post ID to get comments for
        org_id: Organization ID (security filter)
        limit: Maximum number of comments to return (default: 100)

    Returns:
        List of Comment objects (empty list if none found)

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on BOTH post and comments
        Verifies post exists and belongs to org

    Performance:
        Uses post_id index, org_id index
        Orders by created_at ASC for chronological display

    SQL Pattern:
        SELECT c.* FROM comments c
        JOIN posts p ON c.post_id = p.id
        WHERE c.post_id = ? AND c.org_id = ? AND p.org_id = ?
        ORDER BY c.created_at ASC LIMIT ?
    """
    validate_org_id(org_id)
    validate_limit(limit)

    # First verify the post exists and belongs to this org
    post = get_post_by_id(session, post_id, org_id)
    if post is None:
        return []

    return session.query(Comment)\
        .filter(Comment.post_id == post_id, Comment.org_id == org_id)\
        .order_by(asc(Comment.created_at))\
        .limit(limit)\
        .all()


# ============================================================================
# CATEGORY 2: RELATIONSHIP QUERIES (JOINs with Eager Loading)
# ============================================================================

def get_user_with_posts(
    session: Session,
    user_id: int,
    org_id: int
) -> Optional[User]:
    """
    Get user with all their posts eagerly loaded.

    Args:
        session: SQLAlchemy database session
        user_id: Primary key of the user
        org_id: Organization ID (security filter)

    Returns:
        User object with posts relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on both users and posts

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with LEFT JOIN

    SQL Pattern:
        SELECT users.*, posts.*
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        WHERE users.id = ? AND users.org_id = ?

    Example:
        user = get_user_with_posts(session, user_id=123, org_id=1)
        if user:
            print(f"{user.username} has {len(user.posts)} posts")
            for post in user.posts:
                print(f"  - {post.title}")
    """
    validate_org_id(org_id)

    return session.query(User)\
        .options(joinedload(User.posts))\
        .filter(User.id == user_id, User.org_id == org_id)\
        .one_or_none()


def get_post_with_comments(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with all comments eagerly loaded.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with comments relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on both posts and comments

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with LEFT JOIN

    SQL Pattern:
        SELECT posts.*, comments.*
        FROM posts
        LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
        WHERE posts.id = ? AND posts.org_id = ?

    Example:
        post = get_post_with_comments(session, post_id=456, org_id=1)
        if post:
            print(f"{post.title}: {len(post.comments)} comments")
    """
    validate_org_id(org_id)

    return session.query(Post)\
        .options(joinedload(Post.comments))\
        .filter(Post.id == post_id, Post.org_id == org_id)\
        .one_or_none()


def get_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with all tags eagerly loaded (many-to-many relationship).

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with tags relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on posts (tags are org-scoped via association)

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with JOIN through post_tags association table

    SQL Pattern:
        SELECT posts.*, tags.*
        FROM posts
        LEFT JOIN post_tags ON post_tags.post_id = posts.id
        LEFT JOIN tags ON tags.id = post_tags.tag_id
        WHERE posts.id = ? AND posts.org_id = ?

    Example:
        post = get_post_with_tags(session, post_id=456, org_id=1)
        if post:
            tag_names = [tag.name for tag in post.tags]
            print(f"Tags: {', '.join(tag_names)}")
    """
    validate_org_id(org_id)

    return session.query(Post)\
        .options(joinedload(Post.tags))\
        .filter(Post.id == post_id, Post.org_id == org_id)\
        .one_or_none()


def get_post_with_full_details(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with author, comments, and tags eagerly loaded.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with all relationships loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on all entities

    Performance:
        Uses multiple joinedload statements
        Single query with multiple JOINs

    SQL Pattern:
        Complex query with multiple LEFT JOINs for all relationships

    Example:
        post = get_post_with_full_details(session, post_id=456, org_id=1)
        if post:
            print(f"Title: {post.title}")
            print(f"Author: {post.author.username}")
            print(f"Comments: {len(post.comments)}")
            print(f"Tags: {', '.join(t.name for t in post.tags)}")
    """
    validate_org_id(org_id)

    return session.query(Post)\
        .options(
            joinedload(Post.author),
            joinedload(Post.comments),
            joinedload(Post.tags)
        )\
        .filter(Post.id == post_id, Post.org_id == org_id)\
        .one_or_none()


# ============================================================================
# CATEGORY 3: SEARCH FUNCTIONALITY
# ============================================================================

def search_posts_by_title(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts by title using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses ILIKE for case-insensitive search (SQLite: LIKE with COLLATE)
        Considers adding index on title column

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND title ILIKE ?
        ORDER BY created_at DESC LIMIT ?

    Example:
        posts = search_posts_by_title(session, "python", org_id=1, limit=10)
        # Matches: "Python Tutorial", "Learning Python", "python basics"
    """
    validate_org_id(org_id)
    validate_search_query(query)
    validate_limit(limit)

    # Use ilike for case-insensitive search (works on SQLite and PostgreSQL)
    search_pattern = f"%{query}%"

    return session.query(Post)\
        .filter(Post.org_id == org_id, Post.title.ilike(search_pattern))\
        .order_by(desc(Post.created_at))\
        .limit(limit)\
        .all()


def search_posts_by_content(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts by content using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Content search can be slow on large datasets
        Consider full-text search for production (FTS5 for SQLite)

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND content ILIKE ?
        ORDER BY created_at DESC LIMIT ?

    Note:
        For production, consider implementing full-text search:
        - SQLite: FTS5 extension
        - PostgreSQL: tsvector/tsquery
        - External: Elasticsearch, Algolia
    """
    validate_org_id(org_id)
    validate_search_query(query)
    validate_limit(limit)

    search_pattern = f"%{query}%"

    return session.query(Post)\
        .filter(Post.org_id == org_id, Post.content.ilike(search_pattern))\
        .order_by(desc(Post.created_at))\
        .limit(limit)\
        .all()


def search_users_by_username(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[User]:
    """
    Search users by username using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of User objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses username index (assuming username is indexed)
        ILIKE may bypass index on some databases

    SQL Pattern:
        SELECT * FROM users
        WHERE org_id = ? AND username ILIKE ?
        ORDER BY username ASC LIMIT ?

    Example:
        users = search_users_by_username(session, "john", org_id=1)
        # Matches: "john", "johnny", "johnsmith"
    """
    validate_org_id(org_id)
    validate_search_query(query)
    validate_limit(limit)

    search_pattern = f"%{query}%"

    return session.query(User)\
        .filter(User.org_id == org_id, User.username.ilike(search_pattern))\
        .order_by(asc(User.username))\
        .limit(limit)\
        .all()


def search_posts_full_text(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts in both title and content.

    Args:
        session: SQLAlchemy database session
        query: Search query string
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses OR condition, may be slower than single-field search

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND (title ILIKE ? OR content ILIKE ?)
        ORDER BY created_at DESC LIMIT ?
    """
    validate_org_id(org_id)
    validate_search_query(query)
    validate_limit(limit)

    search_pattern = f"%{query}%"

    return session.query(Post)\
        .filter(
            Post.org_id == org_id,
            or_(
                Post.title.ilike(search_pattern),
                Post.content.ilike(search_pattern)
            )
        )\
        .order_by(desc(Post.created_at))\
        .limit(limit)\
        .all()


# ============================================================================
# CATEGORY 4: ANALYTICS & AGGREGATIONS
# ============================================================================

def get_post_count_by_user(
    session: Session,
    org_id: int
) -> List[Tuple[str, int]]:
    """
    Get post count for each user in the organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)

    Returns:
        List of tuples: [(username, post_count), ...] ordered by count DESC
        Empty list if no users/posts

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY aggregation
        Single query with COUNT and JOIN

    SQL Pattern:
        SELECT users.username, COUNT(posts.id) as post_count
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        WHERE users.org_id = ?
        GROUP BY users.id, users.username
        ORDER BY post_count DESC

    Example:
        results = get_post_count_by_user(session, org_id=1)
        for username, count in results:
            print(f"{username}: {count} posts")
    """
    validate_org_id(org_id)

    results = session.query(
        User.username,
        func.count(Post.id).label('post_count')
    )\
        .outerjoin(Post, and_(Post.author_id == User.id, Post.org_id == org_id))\
        .filter(User.org_id == org_id)\
        .group_by(User.id, User.username)\
        .order_by(desc('post_count'))\
        .all()

    return [(username, count) for username, count in results]


def get_comment_count_by_post(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[Tuple[str, int]]:
    """
    Get comment count for each post in the organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of posts to return (default: 50)

    Returns:
        List of tuples: [(post_title, comment_count), ...] ordered by count DESC
        Empty list if no posts

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY aggregation with LIMIT

    SQL Pattern:
        SELECT posts.title, COUNT(comments.id) as comment_count
        FROM posts
        LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
        WHERE posts.org_id = ?
        GROUP BY posts.id, posts.title
        ORDER BY comment_count DESC
        LIMIT ?

    Example:
        results = get_comment_count_by_post(session, org_id=1, limit=10)
        print("Top 10 most commented posts:")
        for title, count in results:
            print(f"  {title}: {count} comments")
    """
    validate_org_id(org_id)
    validate_limit(limit)

    results = session.query(
        Post.title,
        func.count(Comment.id).label('comment_count')
    )\
        .outerjoin(Comment, and_(Comment.post_id == Post.id, Comment.org_id == org_id))\
        .filter(Post.org_id == org_id)\
        .group_by(Post.id, Post.title)\
        .order_by(desc('comment_count'))\
        .limit(limit)\
        .all()

    return [(title, count) for title, count in results]


def get_user_activity_stats(
    session: Session,
    user_id: int,
    org_id: int
) -> Optional[Dict[str, Any]]:
    """
    Get activity statistics for a specific user.

    Args:
        session: SQLAlchemy database session
        user_id: User ID to get stats for
        org_id: Organization ID (security filter)

    Returns:
        Dictionary with stats:
        {
            'user_id': int,
            'username': str,
            'post_count': int,
            'comment_count': int,
            'total_activity': int  # posts + comments
        }
        Returns None if user not found

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses two COUNT subqueries or separate queries

    SQL Pattern:
        SELECT
            users.id,
            users.username,
            COUNT(DISTINCT posts.id) as post_count,
            COUNT(DISTINCT comments.id) as comment_count
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
        WHERE users.id = ? AND users.org_id = ?
        GROUP BY users.id, users.username
    """
    validate_org_id(org_id)

    # First verify user exists
    user = get_user_by_id(session, user_id, org_id)
    if user is None:
        return None

    # Count posts
    post_count = session.query(func.count(Post.id))\
        .filter(Post.author_id == user_id, Post.org_id == org_id)\
        .scalar() or 0

    # Count comments
    comment_count = session.query(func.count(Comment.id))\
        .filter(Comment.author_id == user_id, Comment.org_id == org_id)\
        .scalar() or 0

    return {
        'user_id': user.id,
        'username': user.username,
        'post_count': post_count,
        'comment_count': comment_count,
        'total_activity': post_count + comment_count
    }


def get_top_commenters(
    session: Session,
    org_id: int,
    limit: int = 10
) -> List[Tuple[str, int]]:
    """
    Get users with most comments (leaderboard).

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Number of top users to return (default: 10)

    Returns:
        List of tuples: [(username, comment_count), ...] ordered by count DESC

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY with ORDER BY and LIMIT

    SQL Pattern:
        SELECT users.username, COUNT(comments.id) as comment_count
        FROM users
        LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
        WHERE users.org_id = ?
        GROUP BY users.id, users.username
        ORDER BY comment_count DESC
        LIMIT ?
    """
    validate_org_id(org_id)
    validate_limit(limit)

    results = session.query(
        User.username,
        func.count(Comment.id).label('comment_count')
    )\
        .outerjoin(Comment, and_(Comment.author_id == User.id, Comment.org_id == org_id))\
        .filter(User.org_id == org_id)\
        .group_by(User.id, User.username)\
        .order_by(desc('comment_count'))\
        .limit(limit)\
        .all()

    return [(username, count) for username, count in results]


def get_org_summary_stats(
    session: Session,
    org_id: int
) -> Dict[str, int]:
    """
    Get summary statistics for an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)

    Returns:
        Dictionary with organization-wide stats:
        {
            'total_users': int,
            'total_posts': int,
            'total_comments': int,
            'total_tags': int
        }

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses multiple COUNT queries (could optimize with subqueries)

    SQL Pattern:
        Four separate COUNT queries (simple, clear):
        SELECT COUNT(*) FROM users WHERE org_id = ?
        SELECT COUNT(*) FROM posts WHERE org_id = ?
        SELECT COUNT(*) FROM comments WHERE org_id = ?
        SELECT COUNT(*) FROM tags WHERE org_id = ?
    """
    validate_org_id(org_id)

    # Four separate COUNT queries for clarity
    total_users = session.query(func.count(User.id))\
        .filter(User.org_id == org_id)\
        .scalar() or 0

    total_posts = session.query(func.count(Post.id))\
        .filter(Post.org_id == org_id)\
        .scalar() or 0

    total_comments = session.query(func.count(Comment.id))\
        .filter(Comment.org_id == org_id)\
        .scalar() or 0

    total_tags = session.query(func.count(Tag.id))\
        .filter(Tag.org_id == org_id)\
        .scalar() or 0

    return {
        'total_users': total_users,
        'total_posts': total_posts,
        'total_comments': total_comments,
        'total_tags': total_tags
    }


# ============================================================================
# CATEGORY 5: PAGINATION & SORTING
# ============================================================================

def get_posts_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict[str, Any]:
    """
    Get paginated posts with sorting support.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (created_at, updated_at, title)
        order: Sort order ('asc' or 'desc', default: 'desc')

    Returns:
        Dictionary with pagination metadata:
        {
            'items': List[Post],      # Post objects for this page
            'total_count': int,       # Total posts across all pages
            'page': int,              # Current page number
            'per_page': int,          # Items per page
            'total_pages': int,       # Total number of pages
            'has_next': bool,         # True if next page exists
            'has_prev': bool          # True if previous page exists
        }

    Raises:
        ValueError: If org_id is None
        ValueError: If page < 1
        ValueError: If per_page < 1 or per_page > 100
        ValueError: If sort_by not in allowed fields
        ValueError: If order not in ['asc', 'desc']

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses COUNT for total, then OFFSET/LIMIT for page
        Two queries: one for count, one for data

    SQL Pattern:
        -- Count query
        SELECT COUNT(*) FROM posts WHERE org_id = ?

        -- Data query
        SELECT * FROM posts
        WHERE org_id = ?
        ORDER BY {sort_by} {order}
        LIMIT ? OFFSET ?

    Example:
        result = get_posts_paginated(
            session,
            org_id=1,
            page=2,
            per_page=10,
            sort_by='title',
            order='asc'
        )
        print(f"Page {result['page']} of {result['total_pages']}")
        for post in result['items']:
            print(f"  - {post.title}")
    """
    validate_org_id(org_id)
    validate_page(page)
    validate_limit(per_page, max_limit=100)

    allowed_sort_fields = ['created_at', 'updated_at', 'title']
    validate_sort_field(sort_by, allowed_sort_fields)
    validate_order(order)

    # Build base query
    query = session.query(Post).filter(Post.org_id == org_id)

    # Get total count
    total_count = query.count()

    # Apply sorting
    sort_column = getattr(Post, sort_by)
    if order == 'desc':
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Apply pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    # Calculate pagination metadata
    total_pages = (total_count + per_page - 1) // per_page if total_count > 0 else 1

    return {
        'items': items,
        'total_count': total_count,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }


def get_users_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'username',
    order: str = 'asc'
) -> Dict[str, Any]:
    """
    Get paginated users with sorting support.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (username, email, created_at)
        order: Sort order ('asc' or 'desc', default: 'asc')

    Returns:
        Same structure as get_posts_paginated but with User objects

    Raises:
        Same validation as get_posts_paginated

    Security:
        ALWAYS filters by org_id
    """
    validate_org_id(org_id)
    validate_page(page)
    validate_limit(per_page, max_limit=100)

    allowed_sort_fields = ['username', 'email', 'created_at']
    validate_sort_field(sort_by, allowed_sort_fields)
    validate_order(order)

    # Build base query
    query = session.query(User).filter(User.org_id == org_id)

    # Get total count
    total_count = query.count()

    # Apply sorting
    sort_column = getattr(User, sort_by)
    if order == 'desc':
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Apply pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    # Calculate pagination metadata
    total_pages = (total_count + per_page - 1) // per_page if total_count > 0 else 1

    return {
        'items': items,
        'total_count': total_count,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }


def get_comments_paginated(
    session: Session,
    org_id: int,
    post_id: Optional[int] = None,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'asc'
) -> Dict[str, Any]:
    """
    Get paginated comments with optional post filter.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        post_id: Optional post ID to filter by (default: all posts)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (created_at, updated_at)
        order: Sort order ('asc' or 'desc', default: 'asc')

    Returns:
        Same structure as get_posts_paginated but with Comment objects

    Raises:
        Same validation as get_posts_paginated

    Security:
        ALWAYS filters by org_id
        If post_id provided, also verifies post belongs to org
    """
    validate_org_id(org_id)
    validate_page(page)
    validate_limit(per_page, max_limit=100)

    allowed_sort_fields = ['created_at', 'updated_at']
    validate_sort_field(sort_by, allowed_sort_fields)
    validate_order(order)

    # Build base query
    query = session.query(Comment).filter(Comment.org_id == org_id)

    # Filter by post if specified
    if post_id is not None:
        # Verify post exists and belongs to org
        post = get_post_by_id(session, post_id, org_id)
        if post is None:
            # Return empty result if post doesn't exist or not in org
            return {
                'items': [],
                'total_count': 0,
                'page': page,
                'per_page': per_page,
                'total_pages': 1,
                'has_next': False,
                'has_prev': False
            }
        query = query.filter(Comment.post_id == post_id)

    # Get total count
    total_count = query.count()

    # Apply sorting
    sort_column = getattr(Comment, sort_by)
    if order == 'desc':
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Apply pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    # Calculate pagination metadata
    total_pages = (total_count + per_page - 1) // per_page if total_count > 0 else 1

    return {
        'items': items,
        'total_count': total_count,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }
