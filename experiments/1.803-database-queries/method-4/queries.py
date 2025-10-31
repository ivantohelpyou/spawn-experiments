"""
Query Library for Blog System

Comprehensive query functions with multi-tenant isolation, eager loading,
search functionality, analytics, and pagination.

SECURITY CRITICAL: All queries MUST filter by org_id to prevent cross-org data leaks.
"""

from typing import List, Optional, Dict, Tuple
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import Session, joinedload
from models import User, Post, Comment, Tag


# ============================================================================
# CRITICAL: Multi-Tenant Query Functions
# ============================================================================


def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user by ID, scoped to organization.

    SECURITY CRITICAL: Must filter by org_id to prevent cross-org access.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID (security scope)

    Returns:
        User object if found in org, None otherwise
    """
    stmt = select(User).where(
        and_(
            User.id == user_id,
            User.org_id == org_id
        )
    )
    return session.scalar(stmt)


def get_users_by_org(session: Session, org_id: int, limit: int = 50) -> List[User]:
    """
    Get all users in an organization.

    SECURITY CRITICAL: Only returns users from specified org.

    Args:
        session: Database session
        org_id: Organization ID
        limit: Maximum number of users to return

    Returns:
        List of User objects in organization
    """
    stmt = (
        select(User)
        .where(User.org_id == org_id)
        .limit(limit)
    )
    return list(session.scalars(stmt).all())


def get_posts_by_org(session: Session, org_id: int, limit: int = 50) -> List[Post]:
    """
    Get all posts in an organization.

    SECURITY CRITICAL: Only returns posts from specified org.

    Args:
        session: Database session
        org_id: Organization ID
        limit: Maximum number of posts to return

    Returns:
        List of Post objects in organization
    """
    stmt = (
        select(Post)
        .where(Post.org_id == org_id)
        .limit(limit)
    )
    return list(session.scalars(stmt).all())


# ============================================================================
# HIGH RISK: Relationship Queries (JOINs with Eager Loading)
# ============================================================================


def get_user_with_posts(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user with their posts (eager loaded).

    SECURITY CRITICAL: Both user and posts must be org-scoped.
    PERFORMANCE: Uses joinedload to prevent N+1 queries.

    Args:
        session: Database session
        user_id: User ID to retrieve
        org_id: Organization ID (security scope)

    Returns:
        User object with posts loaded, None if not found in org
    """
    stmt = (
        select(User)
        .options(joinedload(User.posts))
        .where(
            and_(
                User.id == user_id,
                User.org_id == org_id
            )
        )
    )
    return session.scalar(stmt)


def get_post_with_comments(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with all comments (eager loaded).

    SECURITY CRITICAL: Post and comments must be org-scoped.
    PERFORMANCE: Uses joinedload to prevent N+1 queries.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID (security scope)

    Returns:
        Post object with comments loaded, None if not found in org
    """
    stmt = (
        select(Post)
        .options(joinedload(Post.comments))
        .where(
            and_(
                Post.id == post_id,
                Post.org_id == org_id
            )
        )
    )
    return session.scalar(stmt)


def get_post_with_tags(session: Session, post_id: int, org_id: int) -> Optional[Post]:
    """
    Get post with tags (eager loaded, many-to-many).

    SECURITY CRITICAL: Post must be org-scoped.
    PERFORMANCE: Uses joinedload to prevent N+1 queries.

    Args:
        session: Database session
        post_id: Post ID to retrieve
        org_id: Organization ID (security scope)

    Returns:
        Post object with tags loaded, None if not found in org
    """
    stmt = (
        select(Post)
        .options(joinedload(Post.tags))
        .where(
            and_(
                Post.id == post_id,
                Post.org_id == org_id
            )
        )
    )
    return session.scalar(stmt)


# ============================================================================
# MEDIUM RISK: Search Functionality
# ============================================================================


def search_posts_by_title(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by title (case-insensitive partial match).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID (security scope)
        limit: Maximum number of results

    Returns:
        List of matching Post objects
    """
    stmt = (
        select(Post)
        .where(
            and_(
                Post.title.ilike(f"%{query}%"),
                Post.org_id == org_id
            )
        )
        .limit(limit)
    )
    return list(session.scalars(stmt).all())


def search_posts_by_content(session: Session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """
    Search posts by content (case-insensitive partial match).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID (security scope)
        limit: Maximum number of results

    Returns:
        List of matching Post objects
    """
    stmt = (
        select(Post)
        .where(
            and_(
                Post.content.ilike(f"%{query}%"),
                Post.org_id == org_id
            )
        )
        .limit(limit)
    )
    return list(session.scalars(stmt).all())


def search_users_by_username(session: Session, query: str, org_id: int, limit: int = 20) -> List[User]:
    """
    Search users by username (case-insensitive partial match).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        query: Search query string
        org_id: Organization ID (security scope)
        limit: Maximum number of results

    Returns:
        List of matching User objects
    """
    stmt = (
        select(User)
        .where(
            and_(
                User.username.ilike(f"%{query}%"),
                User.org_id == org_id
            )
        )
        .limit(limit)
    )
    return list(session.scalars(stmt).all())


# ============================================================================
# MEDIUM RISK: Analytics & Aggregations
# ============================================================================


def get_post_count_by_user(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get post count per user (GROUP BY).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        org_id: Organization ID (security scope)

    Returns:
        List of tuples: [(username, post_count), ...]
        Sorted by post count descending
    """
    stmt = (
        select(User.username, func.count(Post.id).label("post_count"))
        .join(Post, Post.author_id == User.id)
        .where(User.org_id == org_id)
        .group_by(User.username)
        .order_by(func.count(Post.id).desc())
    )
    return list(session.execute(stmt).all())


def get_comment_count_by_post(session: Session, org_id: int) -> List[Tuple[str, int]]:
    """
    Get comment count per post (GROUP BY).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        org_id: Organization ID (security scope)

    Returns:
        List of tuples: [(post_title, comment_count), ...]
        Sorted by comment count descending
    """
    stmt = (
        select(Post.title, func.count(Comment.id).label("comment_count"))
        .join(Comment, Comment.post_id == Post.id)
        .where(Post.org_id == org_id)
        .group_by(Post.title)
        .order_by(func.count(Comment.id).desc())
    )
    return list(session.execute(stmt).all())


def get_user_activity_stats(session: Session, user_id: int, org_id: int) -> Dict:
    """
    Get user activity statistics (total posts, comments).

    SECURITY CRITICAL: User must be org-scoped.

    Args:
        session: Database session
        user_id: User ID
        org_id: Organization ID (security scope)

    Returns:
        Dict with user_id, post_count, comment_count
    """
    # Verify user belongs to org
    user = get_user_by_id(session, user_id, org_id)
    if not user:
        return {"user_id": user_id, "post_count": 0, "comment_count": 0}

    # Count posts
    post_count = session.scalar(
        select(func.count(Post.id))
        .where(
            and_(
                Post.author_id == user_id,
                Post.org_id == org_id
            )
        )
    )

    # Count comments
    comment_count = session.scalar(
        select(func.count(Comment.id))
        .where(
            and_(
                Comment.author_id == user_id,
                Comment.org_id == org_id
            )
        )
    )

    return {
        "user_id": user_id,
        "post_count": post_count or 0,
        "comment_count": comment_count or 0,
    }


def get_top_commenters(session: Session, org_id: int, limit: int = 10) -> List[Tuple[str, int]]:
    """
    Get most active commenters (ORDER BY count).

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        org_id: Organization ID (security scope)
        limit: Maximum number of results

    Returns:
        List of tuples: [(username, comment_count), ...]
        Sorted by comment count descending
    """
    stmt = (
        select(User.username, func.count(Comment.id).label("comment_count"))
        .join(Comment, Comment.author_id == User.id)
        .where(User.org_id == org_id)
        .group_by(User.username)
        .order_by(func.count(Comment.id).desc())
        .limit(limit)
    )
    return list(session.execute(stmt).all())


# ============================================================================
# MEDIUM RISK: Pagination & Sorting
# ============================================================================


def get_posts_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = "created_at",
    order: str = "desc"
) -> Dict:
    """
    Get paginated posts with sorting.

    SECURITY CRITICAL: Results must be org-scoped.

    Args:
        session: Database session
        org_id: Organization ID (security scope)
        page: Page number (1-indexed)
        per_page: Items per page
        sort_by: Field to sort by (created_at, updated_at, title)
        order: Sort order (asc, desc)

    Returns:
        Dict with:
        - items: List of Post objects
        - total_count: Total posts in org
        - page: Current page number
        - per_page: Items per page
        - total_pages: Total number of pages
    """
    # Validate sort field
    valid_sorts = {"created_at", "updated_at", "title"}
    if sort_by not in valid_sorts:
        sort_by = "created_at"

    # Get sort column
    sort_col = getattr(Post, sort_by)
    if order.lower() == "asc":
        sort_col = sort_col.asc()
    else:
        sort_col = sort_col.desc()

    # Get total count
    total_count = session.scalar(
        select(func.count(Post.id))
        .where(Post.org_id == org_id)
    )

    # Calculate pagination
    total_pages = (total_count + per_page - 1) // per_page
    offset = (page - 1) * per_page

    # Get paginated items
    stmt = (
        select(Post)
        .where(Post.org_id == org_id)
        .order_by(sort_col)
        .limit(per_page)
        .offset(offset)
    )
    items = list(session.scalars(stmt).all())

    return {
        "items": items,
        "total_count": total_count,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }
