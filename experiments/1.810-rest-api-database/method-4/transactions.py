"""
Database Transaction Patterns

This module implements atomic transaction patterns with proper rollback handling.
All patterns ensure ACID properties and multi-tenant isolation.

Developed using Test-Driven Development (TDD):
- ROLLBACK tests written first
- Implementation makes tests pass
- Refactored for clarity

Key principle: Atomicity - all or nothing.
"""

from contextlib import contextmanager
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import User, Post, Comment, Tag, PostTag, validate_username, validate_email


# ============================================================================
# Transaction Context Manager
# ============================================================================

@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for transaction handling.

    Auto-commits on success, rolls back on any exception.
    This is the foundation of all transaction patterns.

    Usage:
        with transaction_scope(session):
            # Do multi-step operations
            user = User(...)
            post = Post(...)
            # Auto-commits here if no exceptions

    Args:
        session: SQLAlchemy session

    Yields:
        session: The same session for operations

    Raises:
        Any exception raised within the context (after rollback)
    """
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise


# ============================================================================
# Pattern 1: User Registration Transaction
# ============================================================================

def create_user_with_welcome(
    session: Session,
    org_id: int,
    username: str,
    email: str,
    full_name: Optional[str] = None
) -> User:
    """
    Atomically create user with welcome post and comment.

    Transaction contains:
    1. User creation with validation
    2. Welcome post creation
    3. Welcome comment creation

    If ANY step fails, entire transaction rolls back - no partial data.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        username: Username (lowercase, alphanumeric + underscore)
        email: Email address (basic format validation)
        full_name: Optional full name

    Returns:
        User: Created user with relationships loaded

    Raises:
        ValueError: Invalid username or email format
        IntegrityError: Duplicate username or email
    """
    # Validate BEFORE starting transaction (fail fast)
    if not validate_username(username):
        raise ValueError(f"Invalid username format: {username}")

    if not validate_email(email):
        raise ValueError(f"Invalid email format: {email}")

    with transaction_scope(session):
        # Step 1: Create user
        user = User(
            org_id=org_id,
            username=username,
            email=email,
            full_name=full_name
        )
        session.add(user)
        session.flush()  # Get user.id for relationships

        # Step 2: Create welcome post
        welcome_post = Post(
            org_id=org_id,
            author_id=user.id,
            title="Welcome!",
            slug=f"welcome-{username}",
            content=f"Welcome to the platform, {username}! This is your first post.",
            published=True,
            status='published',
            published_at=datetime.utcnow()
        )
        session.add(welcome_post)
        session.flush()  # Get post.id for comment

        # Step 3: Create welcome comment
        welcome_comment = Comment(
            org_id=org_id,
            post_id=welcome_post.id,
            author_id=user.id,
            content="Thanks for joining! Looking forward to your contributions.",
            is_approved=True
        )
        session.add(welcome_comment)

        # Transaction commits automatically on context exit
        # If any step failed, rollback is automatic

    # Refresh to load relationships
    session.refresh(user)
    session.refresh(welcome_post)
    return user, welcome_post


# ============================================================================
# Pattern 2: Post Publication Transaction
# ============================================================================

def publish_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int,
    tag_ids: List[int]
) -> Post:
    """
    Atomically publish post with tag assignments.

    Transaction contains:
    1. Verify post exists and belongs to org
    2. Update post status to published
    3. Set published_at timestamp
    4. Assign all tags (many-to-many)
    5. Create notification comment

    Rollback on: Invalid post_id, invalid tag_ids, cross-org access

    Args:
        session: Database session
        post_id: Post ID to publish
        org_id: Organization ID for multi-tenant isolation
        tag_ids: List of tag IDs to assign to post

    Returns:
        Post: Published post with tags loaded

    Raises:
        ValueError: Post not found or tag not found
        PermissionError: Cross-org access attempt
    """
    # Validate post exists and belongs to org BEFORE transaction
    post = session.query(Post).filter_by(id=post_id, org_id=org_id).first()
    if not post:
        # Check if post exists in another org
        post_other_org = session.query(Post).filter_by(id=post_id).first()
        if post_other_org:
            raise PermissionError(f"Cannot access post from another organization")
        raise ValueError(f"Post not found: {post_id}")

    # Validate all tags exist and belong to org
    if tag_ids:
        tags = session.query(Tag).filter(
            Tag.id.in_(tag_ids),
            Tag.org_id == org_id
        ).all()
        if len(tags) != len(tag_ids):
            found_ids = {t.id for t in tags}
            missing_ids = set(tag_ids) - found_ids
            raise ValueError(f"Tag not found: {missing_ids}")

    with transaction_scope(session):
        # Step 1: Update post status
        post.published = True
        post.published_at = datetime.utcnow()

        # Step 2: Assign tags (clear existing, add new)
        post.tags.clear()
        if tag_ids:
            tags = session.query(Tag).filter(Tag.id.in_(tag_ids)).all()
            post.tags.extend(tags)

        # Step 3: Create notification comment
        notification = Comment(
            org_id=org_id,
            post_id=post.id,
            author_id=post.author_id,
            content=f"Post published on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}",
            is_approved=True
        )
        session.add(notification)

        # Auto-commit on success, auto-rollback on failure

    # Refresh to load relationships
    session.refresh(post)
    return post


# ============================================================================
# Pattern 3: Batch Import Transaction
# ============================================================================

def batch_import_users_and_posts(
    session: Session,
    org_id: int,
    users_data: List[Dict]
) -> Dict:
    """
    Atomically import batch of users with their posts.

    Transaction contains:
    1. Validate ALL data before ANY inserts
    2. Create N users
    3. Create M posts for those users
    4. Generate summary statistics

    Critical: ALL-OR-NOTHING behavior. If ANY user or post fails,
    entire batch rolls back. No partial imports.

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        users_data: List of user dicts with format:
            {
                "username": str,
                "email": str,
                "full_name": str (optional),
                "posts": [
                    {"title": str, "slug": str, "content": str},
                    ...
                ]
            }

    Returns:
        Dict with summary: {
            "users_created": int,
            "posts_created": int,
            "org_id": int
        }

    Raises:
        ValueError: Invalid data format or validation error
        IntegrityError: Duplicate usernames/emails
    """
    # VALIDATE EVERYTHING FIRST (fail fast before any inserts)
    for idx, user_data in enumerate(users_data):
        username = user_data.get("username")
        email = user_data.get("email")

        if not username or not email:
            raise ValueError(f"User {idx}: missing username or email")

        if not validate_username(username):
            raise ValueError(f"User {idx}: invalid username format: {username}")

        if not validate_email(email):
            raise ValueError(f"User {idx}: invalid email format: {email}")

        # Validate posts
        posts = user_data.get("posts", [])
        for post_idx, post_data in enumerate(posts):
            if not post_data.get("title") or not post_data.get("slug") or not post_data.get("content"):
                raise ValueError(f"User {idx}, Post {post_idx}: missing required fields")

    # All validation passed - now do atomic batch insert
    users_created = 0
    posts_created = 0

    with transaction_scope(session):
        for user_data in users_data:
            # Create user
            user = User(
                org_id=org_id,
                username=user_data["username"],
                email=user_data["email"],
                full_name=user_data.get("full_name")
            )
            session.add(user)
            session.flush()  # Get user.id
            users_created += 1

            # Create user's posts
            for post_data in user_data.get("posts", []):
                post = Post(
                    org_id=org_id,
                    author_id=user.id,
                    title=post_data["title"],
                    slug=post_data["slug"],
                    content=post_data["content"],
                    published=post_data.get("published", False),
                    published_at=datetime.utcnow() if post_data.get("published") else None
                )
                session.add(post)
                posts_created += 1

        # Auto-commit entire batch on success
        # Auto-rollback EVERYTHING on any failure

    return {
        "users_created": users_created,
        "posts_created": posts_created,
        "org_id": org_id
    }


# ============================================================================
# Pattern 4: Cascading Delete Transaction
# ============================================================================

def delete_user_cascade(
    session: Session,
    user_id: int,
    org_id: int
) -> Dict:
    """
    Atomically delete user and all their content.

    Transaction contains:
    1. Verify user exists and belongs to org
    2. Delete all user's comments (including on others' posts)
    3. Delete all user's posts (cascade to post_tags and post comments)
    4. Delete user record
    5. Generate summary statistics

    Rollback on: User doesn't exist, cross-org access

    Args:
        session: Database session
        user_id: User ID to delete
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Dict with summary: {
            "user_deleted": bool,
            "posts_deleted": int,
            "comments_deleted": int
        }

    Raises:
        ValueError: User not found
        PermissionError: Cross-org access attempt
    """
    # Validate user exists and belongs to org BEFORE transaction
    user = session.query(User).filter_by(id=user_id, org_id=org_id).first()
    if not user:
        # Check if user exists in another org
        user_other_org = session.query(User).filter_by(id=user_id).first()
        if user_other_org:
            raise PermissionError(f"Cannot access user from another organization")
        raise ValueError(f"User not found: {user_id}")

    with transaction_scope(session):
        # Count what we're about to delete (for summary)
        posts_count = session.query(Post).filter_by(author_id=user_id, org_id=org_id).count()
        comments_count = session.query(Comment).filter_by(author_id=user_id, org_id=org_id).count()

        # Step 1: Delete all user's comments
        # (This includes comments on their own posts AND others' posts)
        session.query(Comment).filter_by(
            author_id=user_id,
            org_id=org_id
        ).delete()

        # Step 2: Delete all user's posts
        # (This cascades to post_tags and post comments due to CASCADE in models)
        session.query(Post).filter_by(
            author_id=user_id,
            org_id=org_id
        ).delete()

        # Step 3: Delete user
        session.delete(user)

        # Auto-commit on success, auto-rollback on failure

    return {
        "user_deleted": True,
        "posts_deleted": posts_count,
        "comments_deleted": comments_count
    }


# ============================================================================
# Utility Functions
# ============================================================================

def verify_transaction_isolation(session: Session, org_id: int) -> Dict:
    """
    Verify multi-tenant isolation - no cross-org data leakage.

    This is a utility function for testing/debugging transaction isolation.

    Args:
        session: Database session
        org_id: Organization ID to check

    Returns:
        Dict with counts per model for the org
    """
    return {
        "org_id": org_id,
        "users": session.query(User).filter_by(org_id=org_id).count(),
        "posts": session.query(Post).filter_by(org_id=org_id).count(),
        "comments": session.query(Comment).filter_by(org_id=org_id).count(),
        "tags": session.query(Tag).filter_by(org_id=org_id).count(),
    }
