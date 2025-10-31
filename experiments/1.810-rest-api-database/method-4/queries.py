"""
Database Query Functions for Blog System

This module implements safe, efficient data retrieval patterns with:
- Multi-tenant filtering (org_id security)
- Relationship queries with eager loading
- Search functionality
- Analytics and aggregations
- Pagination and sorting

All queries are session-based and respect multi-tenant boundaries.
"""

from typing import List, Optional, Tuple, Dict
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, desc, asc
from models import User, Post, Comment, Tag
import math


# ============================================================================
# Multi-Tenant Security Queries
# ============================================================================

def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user by ID, scoped to organization.

    SECURITY: Always filters by org_id to prevent cross-org access.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID for multi-tenant isolation

    Returns:
        User object if found in org, None otherwise
    """
    return session.query(User).filter_by(id=user_id, org_id=org_id).first()


def get_users_by_org(session: Session, org_id: int, limit: int = 50) -> List[User]:
    """
    Get all users in an organization.

    SECURITY: Only returns users within specified org.

    Args:
        session: Database session
        org_id: Organization ID
        limit: Maximum number of users to return

    Returns:
        List of User objects in the organization
    """
    return session.query(User).filter_by(org_id=org_id).limit(limit).all()


def get_posts_by_org(session: Session, org_id: int, status: Optional[str] = None, limit: int = 50) -> List[Post]:
    """
    Get all posts in an organization.

    SECURITY: Only returns posts within specified org.

    Args:
        session: Database session
        org_id: Organization ID
        status: Optional status filter (published, draft)
        limit: Maximum number of posts to return

    Returns:
        List of Post objects in the organization
    """
    query = session.query(Post).filter_by(org_id=org_id)
    if status:
        query = query.filter_by(status=status)
    return query.limit(limit).all()


def get_post_by_id(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post by ID with multi-tenant isolation.

    SECURITY: Only returns post if it belongs to the specified org_id.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Post object if found and belongs to org, None otherwise
    """
    return session.query(Post).filter_by(id=post_id, org_id=org_id).first()


def get_comments_by_post(session: Session, post_id: int, org_id: int) -> List["Comment"]:
    """
    Get all comments for a post with multi-tenant isolation.

    SECURITY: Only returns comments if post belongs to org.

    Args:
        session: Database session
        post_id: Post ID
        org_id: Organization ID for multi-tenant isolation

    Returns:
        List of Comment objects
    """
    from models import Comment
    return session.query(Comment).filter_by(post_id=post_id, org_id=org_id).all()


# ============================================================================
# Relationship Queries (JOINs & Eager Loading)
# ============================================================================

def get_user_with_posts(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user with their posts (eager loaded).

    SECURITY: Filters by org_id. Uses joinedload to avoid N+1 queries.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID for multi-tenant isolation

    Returns:
        User object with posts eager loaded, None if not found
    """
    return (
        session.query(User)
        .options(joinedload(User.posts))
        .filter_by(id=user_id, org_id=org_id)
        .first()
    )


def get_post_with_comments(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with all comments (eager loaded).

    SECURITY: Filters by org_id. Uses joinedload to avoid N+1 queries.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Post object with comments eager loaded, None if not found
    """
    return (
        session.query(Post)
        .options(joinedload(Post.comments))
        .filter_by(id=post_id, org_id=org_id)
        .first()
    )


def get_post_with_tags(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with tags (eager loaded many-to-many).

    SECURITY: Filters by org_id. Uses joinedload for many-to-many relationship.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Post object with tags eager loaded, None if not found
    """
    return (
        session.query(Post)
        .options(joinedload(Post.tags))
        .filter_by(id=post_id, org_id=org_id)
        .first()
    )


# ============================================================================
# Search Functionality
# ============================================================================

def search_posts_by_title(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by title (case-insensitive partial match).

    SECURITY: Always scoped to org_id.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for multi-tenant isolation
        limit: Maximum number of results

    Returns:
        List of matching Post objects
    """
    return (
        session.query(Post)
        .filter(Post.org_id == org_id)
        .filter(Post.title.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )


def search_posts_by_content(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by content (case-insensitive partial match).

    SECURITY: Always scoped to org_id.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for multi-tenant isolation
        limit: Maximum number of results

    Returns:
        List of matching Post objects
    """
    return (
        session.query(Post)
        .filter(Post.org_id == org_id)
        .filter(Post.content.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )


def search_users_by_username(session: Session, query: str, org_id: int, limit: int = 20) -> List[User]:
    """
    Search users by username (case-insensitive partial match).

    SECURITY: Always scoped to org_id.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID for multi-tenant isolation
        limit: Maximum number of results

    Returns:
        List of matching User objects
    """
    return (
        session.query(User)
        .filter(User.org_id == org_id)
        .filter(User.username.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )


# ============================================================================
# Analytics & Aggregations
# ============================================================================

def get_post_count_by_user(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get post count per user (GROUP BY).

    SECURITY: Only counts posts within specified org.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation

    Returns:
        List of tuples [(username, post_count), ...]
    """
    results = (
        session.query(User.username, func.count(Post.id))
        .join(Post, User.id == Post.author_id)
        .filter(User.org_id == org_id)
        .filter(Post.org_id == org_id)
        .group_by(User.username)
        .all()
    )
    return results


def get_comment_count_by_post(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get comment count per post (GROUP BY).

    SECURITY: Only counts comments within specified org.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation

    Returns:
        List of tuples [(post_title, comment_count), ...]
    """
    results = (
        session.query(Post.title, func.count(Comment.id))
        .join(Comment, Post.id == Comment.post_id)
        .filter(Post.org_id == org_id)
        .filter(Comment.org_id == org_id)
        .group_by(Post.title)
        .all()
    )
    return results


def get_user_activity_stats(session: Session, user_id: int, org_id: int) -> Optional[Dict]:
    """
    Get user activity statistics (posts, comments).

    SECURITY: Only returns stats for users within specified org.

    Args:
        session: Database session
        user_id: User ID to get stats for
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Dict with username, post_count, comment_count or None if user not found
    """
    user = session.query(User).filter_by(id=user_id, org_id=org_id).first()
    if not user:
        return None

    post_count = session.query(func.count(Post.id)).filter_by(author_id=user_id, org_id=org_id).scalar()
    comment_count = session.query(func.count(Comment.id)).filter_by(author_id=user_id, org_id=org_id).scalar()

    return {
        "username": user.username,
        "post_count": post_count,
        "comment_count": comment_count,
    }


def get_top_commenters(session: Session, org_id: int, limit: int = 10) -> List[Tuple[str, int]]:
    """
    Get most active commenters (ORDER BY count DESC).

    SECURITY: Only includes commenters within specified org.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        limit: Maximum number of commenters to return

    Returns:
        List of tuples [(username, comment_count), ...] ordered by count desc
    """
    results = (
        session.query(User.username, func.count(Comment.id))
        .join(Comment, User.id == Comment.author_id)
        .filter(User.org_id == org_id)
        .filter(Comment.org_id == org_id)
        .group_by(User.username)
        .order_by(desc(func.count(Comment.id)))
        .limit(limit)
        .all()
    )
    return results


# ============================================================================
# Pagination & Sorting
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
    Get paginated posts with sorting.

    SECURITY: Only returns posts within specified org.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        page: Page number (1-indexed)
        per_page: Items per page
        sort_by: Field to sort by (created_at, updated_at, title, view_count)
        order: Sort order (asc, desc)

    Returns:
        Dict with items, total_count, page, per_page, total_pages
    """
    # Build query
    query = session.query(Post).filter_by(org_id=org_id)

    # Get total count before pagination
    total_count = query.count()

    # Apply sorting
    sort_column = getattr(Post, sort_by, Post.created_at)
    if order == 'desc':
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # Apply pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    # Calculate total pages
    total_pages = math.ceil(total_count / per_page) if total_count > 0 else 0

    return {
        "items": items,
        "total_count": total_count,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }
