"""
Database Query Library for Blog System

Implements safe, efficient data retrieval patterns with multi-tenant isolation.
All queries enforce org_id filtering to prevent cross-organization data leaks.

Categories:
1. Multi-tenant filtering (org_id security)
2. Relationship queries (JOINs, eager loading)
3. Search functionality
4. Analytics & aggregations
5. Pagination & sorting
"""

from typing import List, Optional, Tuple, Dict
from sqlalchemy import func, or_, desc, asc
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy.exc import NoResultFound, MultipleResultsFound
from models import User, Post, Comment, Tag


# ============================================================================
# 1. Multi-Tenant Filtering (org_id security - CRITICAL)
# ============================================================================


def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user by ID, scoped to organization.

    Security: MUST filter by org_id to prevent cross-org access.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        User object if found, None otherwise
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(User).filter(
        User.id == user_id,
        User.org_id == org_id
    ).first()


def get_users_by_org(session: Session, org_id: int, limit: int = 50) -> List[User]:
    """
    Get all users in an organization.

    Args:
        session: Database session
        org_id: Organization ID
        limit: Maximum number of users to return

    Returns:
        List of User objects
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(User).filter(
        User.org_id == org_id
    ).limit(limit).all()


def get_posts_by_org(session: Session, org_id: int, limit: int = 50) -> List[Post]:
    """
    Get all posts in an organization.

    Args:
        session: Database session
        org_id: Organization ID
        limit: Maximum number of posts to return

    Returns:
        List of Post objects
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(Post).filter(
        Post.org_id == org_id
    ).limit(limit).all()


def get_post_by_id(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post by ID, scoped to organization.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        Post object if found, None otherwise
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(Post).filter(
        Post.id == post_id,
        Post.org_id == org_id
    ).first()


# ============================================================================
# 2. Relationship Queries (JOINs, eager loading)
# ============================================================================


def get_user_with_posts(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user with their posts (eager loaded).

    Performance: Uses joinedload to avoid N+1 queries.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        User object with posts relationship loaded, None if not found
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(User).options(
        joinedload(User.posts)
    ).filter(
        User.id == user_id,
        User.org_id == org_id
    ).first()


def get_post_with_comments(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with all comments (eager loaded).

    Performance: Uses selectinload for one-to-many relationship.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        Post object with comments relationship loaded, None if not found
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(Post).options(
        selectinload(Post.comments).joinedload(Comment.author)
    ).filter(
        Post.id == post_id,
        Post.org_id == org_id
    ).first()


def get_post_with_tags(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with tags (many-to-many relationship).

    Performance: Uses selectinload for many-to-many.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        Post object with tags relationship loaded, None if not found
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(Post).options(
        selectinload(Post.tags)
    ).filter(
        Post.id == post_id,
        Post.org_id == org_id
    ).first()


def get_post_with_full_details(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with all relationships loaded (author, comments, tags).

    Performance: Uses multiple eager loading strategies.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for tenant isolation

    Returns:
        Post object with all relationships loaded, None if not found
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(Post).options(
        joinedload(Post.author),
        selectinload(Post.comments).joinedload(Comment.author),
        selectinload(Post.tags)
    ).filter(
        Post.id == post_id,
        Post.org_id == org_id
    ).first()


# ============================================================================
# 3. Search Functionality
# ============================================================================


def search_posts_by_title(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by title (case-insensitive partial match).

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for tenant isolation
        limit: Maximum number of results

    Returns:
        List of Post objects matching the query
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    search_pattern = f"%{query}%"
    return session.query(Post).filter(
        Post.org_id == org_id,
        Post.title.ilike(search_pattern)
    ).limit(limit).all()


def search_posts_by_content(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by content (case-insensitive partial match).

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for tenant isolation
        limit: Maximum number of results

    Returns:
        List of Post objects matching the query
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    search_pattern = f"%{query}%"
    return session.query(Post).filter(
        Post.org_id == org_id,
        Post.content.ilike(search_pattern)
    ).limit(limit).all()


def search_posts_by_title_or_content(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by title OR content (case-insensitive partial match).

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for tenant isolation
        limit: Maximum number of results

    Returns:
        List of Post objects matching the query in title or content
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    search_pattern = f"%{query}%"
    return session.query(Post).filter(
        Post.org_id == org_id,
        or_(
            Post.title.ilike(search_pattern),
            Post.content.ilike(search_pattern)
        )
    ).limit(limit).all()


def search_users_by_username(session: Session, query: str, org_id: int, limit: int = 20) -> List[User]:
    """
    Search users by username (case-insensitive partial match).

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for tenant isolation
        limit: Maximum number of results

    Returns:
        List of User objects matching the query
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    search_pattern = f"%{query}%"
    return session.query(User).filter(
        User.org_id == org_id,
        User.username.ilike(search_pattern)
    ).limit(limit).all()


# ============================================================================
# 4. Analytics & Aggregations
# ============================================================================


def get_post_count_by_user(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get post count per user (GROUP BY).

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation

    Returns:
        List of tuples [(username, count), ...] ordered by count descending
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(
        User.username,
        func.count(Post.id).label('post_count')
    ).join(Post).filter(
        User.org_id == org_id
    ).group_by(User.id, User.username).order_by(
        desc('post_count')
    ).all()


def get_comment_count_by_post(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get comment count per post (GROUP BY).

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation

    Returns:
        List of tuples [(post_title, count), ...] ordered by count descending
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(
        Post.title,
        func.count(Comment.id).label('comment_count')
    ).join(Comment).filter(
        Post.org_id == org_id
    ).group_by(Post.id, Post.title).order_by(
        desc('comment_count')
    ).all()


def get_user_activity_stats(session: Session, user_id: int, org_id: int) -> Dict[str, int]:
    """
    Get total posts and comments for a user.

    Args:
        session: Database session
        user_id: User ID to get stats for
        org_id: Organization ID for tenant isolation

    Returns:
        Dictionary with 'posts' and 'comments' counts
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    # Get post count
    post_count = session.query(func.count(Post.id)).filter(
        Post.author_id == user_id,
        Post.org_id == org_id
    ).scalar()

    # Get comment count
    comment_count = session.query(func.count(Comment.id)).join(Comment.author).filter(
        Comment.author_id == user_id,
        User.org_id == org_id
    ).scalar()

    return {
        'posts': post_count or 0,
        'comments': comment_count or 0
    }


def get_top_commenters(session: Session, org_id: int, limit: int = 10) -> List[Tuple[str, int]]:
    """
    Get most active commenters (ORDER BY count).

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation
        limit: Maximum number of results

    Returns:
        List of tuples [(username, comment_count), ...] ordered by count descending
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    return session.query(
        User.username,
        func.count(Comment.id).label('comment_count')
    ).join(Comment).filter(
        User.org_id == org_id
    ).group_by(User.id, User.username).order_by(
        desc('comment_count')
    ).limit(limit).all()


def get_org_statistics(session: Session, org_id: int) -> Dict[str, int]:
    """
    Get overall organization statistics.

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation

    Returns:
        Dictionary with counts for users, posts, comments, tags
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    user_count = session.query(func.count(User.id)).filter(
        User.org_id == org_id
    ).scalar()

    post_count = session.query(func.count(Post.id)).filter(
        Post.org_id == org_id
    ).scalar()

    comment_count = session.query(func.count(Comment.id)).join(Comment.post).filter(
        Post.org_id == org_id
    ).scalar()

    tag_count = session.query(func.count(Tag.id)).filter(
        Tag.org_id == org_id
    ).scalar()

    return {
        'users': user_count or 0,
        'posts': post_count or 0,
        'comments': comment_count or 0,
        'tags': tag_count or 0
    }


# ============================================================================
# 5. Pagination & Sorting
# ============================================================================


def get_posts_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict:
    """
    Get paginated posts with total count.

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation
        page: Page number (1-indexed)
        per_page: Items per page
        sort_by: Field to sort by ('created_at', 'updated_at', 'title')
        order: Sort order ('asc' or 'desc')

    Returns:
        Dictionary with:
            - items: List of Post objects
            - total_count: Total number of posts
            - page: Current page number
            - per_page: Items per page
            - total_pages: Total number of pages
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    # Validate sort field
    valid_sort_fields = ['created_at', 'updated_at', 'title']
    if sort_by not in valid_sort_fields:
        raise ValueError(f"sort_by must be one of {valid_sort_fields}")

    # Validate order
    if order not in ['asc', 'desc']:
        raise ValueError("order must be 'asc' or 'desc'")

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

    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page  # Ceiling division

    return {
        'items': items,
        'total_count': total_count,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages
    }


def get_users_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict:
    """
    Get paginated users with total count.

    Args:
        session: Database session
        org_id: Organization ID for tenant isolation
        page: Page number (1-indexed)
        per_page: Items per page
        sort_by: Field to sort by ('created_at', 'updated_at', 'username')
        order: Sort order ('asc' or 'desc')

    Returns:
        Dictionary with pagination metadata and user list
    """
    if not org_id:
        raise ValueError("org_id is required for security")

    # Validate sort field
    valid_sort_fields = ['created_at', 'updated_at', 'username']
    if sort_by not in valid_sort_fields:
        raise ValueError(f"sort_by must be one of {valid_sort_fields}")

    # Validate order
    if order not in ['asc', 'desc']:
        raise ValueError("order must be 'asc' or 'desc'")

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

    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page

    return {
        'items': items,
        'total_count': total_count,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages
    }
