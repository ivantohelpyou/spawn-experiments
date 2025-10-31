"""
Database Transaction Patterns - Method 4 (Adaptive TDD)

This module implements ACID transaction patterns using a risk-based approach:
- CRITICAL risks (atomicity, rollback) = Test-first mandatory
- HIGH risks (multi-tenant isolation) = Test-first recommended
- MEDIUM risks (success paths) = Direct implementation with light testing

All transaction functions are atomic (all-or-nothing) with proper rollback handling.
"""

from contextlib import contextmanager
from typing import List, Dict, Optional, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models import User, Post, Comment, Tag, validate_email, validate_username, generate_slug


# ============================================================================
# Custom Exceptions
# ============================================================================

class TransactionError(Exception):
    """Base exception for transaction errors."""
    pass


class ValidationError(TransactionError):
    """Raised when data validation fails."""
    pass


class PermissionError(TransactionError):
    """Raised when cross-org access is attempted."""
    pass


# ============================================================================
# Transaction Context Manager
# ============================================================================

@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for safe transaction handling with automatic rollback.

    Provides ACID guarantees:
    - Atomicity: All operations succeed or all fail
    - Consistency: Database constraints enforced
    - Isolation: Transaction isolated from others
    - Durability: Committed changes persist

    Usage:
        with transaction_scope(session):
            # Perform database operations
            user = User(...)
            session.add(user)
        # Auto-commits on success, rolls back on exception

    Args:
        session: SQLAlchemy session

    Yields:
        session: The same session for operations

    Raises:
        Any exception raised within the context, after rollback
    """
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise


# ============================================================================
# Transaction Pattern 1: User Registration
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

    CRITICAL TRANSACTION: All-or-nothing user registration workflow.
    If any step fails (validation, constraints), entire transaction rolls back.

    Transaction steps (atomic):
    1. Validate email and username format
    2. Create User record
    3. Create welcome Post for new user
    4. Create welcome Comment on that post

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        username: Username (lowercase, alphanumeric + underscore)
        email: Email address
        full_name: Optional full name

    Returns:
        User: Created user object with ID

    Raises:
        ValidationError: If email or username format invalid
        IntegrityError: If username or email already exists
        TransactionError: If any operation fails

    Example:
        user = create_user_with_welcome(
            session=session,
            org_id=1,
            username="john_doe",
            email="john@example.com"
        )
    """
    try:
        with transaction_scope(session):
            # Step 1: Validate input (CRITICAL: Must happen before any DB ops)
            if not validate_email(email):
                raise ValidationError(f"Invalid email format: {email}")

            if not validate_username(username):
                raise ValidationError(f"Invalid username format: {username}")

            # Step 2: Create User record
            user = User(
                org_id=org_id,
                username=username,
                email=email,
                full_name=full_name
            )
            session.add(user)
            session.flush()  # Get user.id for subsequent operations

            # Step 3: Create welcome Post
            post = Post(
                org_id=org_id,
                author_id=user.id,
                title=f"Welcome to the blog, {username}!",
                slug=generate_slug(f"welcome-{username}"),
                content=f"This is your first post. Welcome aboard!",
                published=True,
                published_at=datetime.utcnow()
            )
            session.add(post)
            session.flush()  # Get post.id for comment

            # Step 4: Create welcome Comment
            comment = Comment(
                org_id=org_id,
                post_id=post.id,
                author_id=user.id,
                content="Thanks for joining! Looking forward to your contributions.",
                is_approved=True
            )
            session.add(comment)

            # Transaction commits here (on context exit)
            return user

    except (ValidationError, ValueError) as e:
        # Validation errors - wrap for consistency
        raise ValidationError(str(e))
    except IntegrityError as e:
        # Database constraint violations (duplicate username/email)
        raise TransactionError(f"Database constraint violation: {e.orig}")
    except SQLAlchemyError as e:
        # Other database errors
        raise TransactionError(f"Database error: {str(e)}")


# ============================================================================
# Transaction Pattern 2: Post Publication
# ============================================================================

def publish_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int,
    tag_ids: List[int]
) -> Post:
    """
    Atomically publish post with tag assignments.

    CRITICAL TRANSACTION: Publishing must be atomic.
    If any tag is invalid, post stays as draft (no partial publish).

    Transaction steps (atomic):
    1. Validate post exists and belongs to org (security)
    2. Validate all tags exist and belong to org
    3. Update post status to published
    4. Set published_at timestamp
    5. Assign tags (many-to-many)

    Args:
        session: Database session
        post_id: Post ID to publish
        org_id: Organization ID for multi-tenant isolation
        tag_ids: List of tag IDs to assign

    Returns:
        Post: Published post object

    Raises:
        ValidationError: If post not found or tags invalid
        PermissionError: If post belongs to different org
        TransactionError: If any operation fails

    Example:
        post = publish_post_with_tags(
            session=session,
            post_id=123,
            org_id=1,
            tag_ids=[1, 2, 3]
        )
    """
    try:
        with transaction_scope(session):
            # Step 1: Validate post exists and belongs to org (SECURITY CRITICAL)
            post = session.query(Post).filter_by(id=post_id).first()
            if not post:
                raise ValidationError(f"Post not found: {post_id}")

            if post.org_id != org_id:
                raise PermissionError(
                    f"Cannot publish post from different org (post org_id={post.org_id}, requested org_id={org_id})"
                )

            # Step 2: Validate all tags exist and belong to org (CRITICAL)
            if tag_ids:
                tags = session.query(Tag).filter(Tag.id.in_(tag_ids), Tag.org_id == org_id).all()
                if len(tags) != len(tag_ids):
                    found_ids = {tag.id for tag in tags}
                    missing_ids = set(tag_ids) - found_ids
                    raise ValidationError(f"Invalid or missing tag IDs: {missing_ids}")

                # Step 5: Assign tags (before publish to maintain atomicity)
                post.tags = tags

            # Step 3: Update post status
            post.published = True

            # Step 4: Set published timestamp
            post.published_at = datetime.utcnow()

            # Transaction commits here
            return post

    except (ValidationError, PermissionError) as e:
        raise  # Re-raise validation/permission errors as-is
    except IntegrityError as e:
        raise TransactionError(f"Database constraint violation: {e.orig}")
    except SQLAlchemyError as e:
        raise TransactionError(f"Database error: {str(e)}")


# ============================================================================
# Transaction Pattern 3: Batch Import
# ============================================================================

def batch_import_users_and_posts(
    session: Session,
    org_id: int,
    user_data_list: List[Dict[str, str]]
) -> Dict[str, Any]:
    """
    Atomically import batch of users with their posts.

    CRITICAL TRANSACTION: All-or-nothing batch import.
    If ANY user fails validation, ENTIRE batch rolls back.
    This prevents partial imports (debugging nightmares).

    Transaction steps (atomic):
    1. Validate ALL user data before any inserts (fail-fast)
    2. Create all Users
    3. Create Posts for each user (2-3 posts each)
    4. Generate summary statistics

    Args:
        session: Database session
        org_id: Organization ID for multi-tenant isolation
        user_data_list: List of dicts with 'username', 'email' keys

    Returns:
        Dict with summary: {'users_created': N, 'posts_created': M}

    Raises:
        ValidationError: If ANY user data invalid
        TransactionError: If ANY operation fails

    Example:
        result = batch_import_users_and_posts(
            session=session,
            org_id=1,
            user_data_list=[
                {"username": "user1", "email": "user1@example.com"},
                {"username": "user2", "email": "user2@example.com"},
            ]
        )
    """
    if not user_data_list:
        return {"users_created": 0, "posts_created": 0}

    try:
        with transaction_scope(session):
            # Step 1: CRITICAL - Validate ALL data before any inserts (fail-fast)
            for i, user_data in enumerate(user_data_list):
                username = user_data.get("username")
                email = user_data.get("email")

                if not username or not email:
                    raise ValidationError(f"Row {i}: Missing username or email")

                if not validate_email(email):
                    raise ValidationError(f"Row {i}: Invalid email format: {email}")

                if not validate_username(username):
                    raise ValidationError(f"Row {i}: Invalid username format: {username}")

            # Check for duplicate usernames within batch
            usernames = [u["username"] for u in user_data_list]
            if len(usernames) != len(set(usernames)):
                duplicates = [u for u in usernames if usernames.count(u) > 1]
                raise ValidationError(f"Duplicate usernames in batch: {set(duplicates)}")

            # Step 2: Create all Users
            users_created = 0
            posts_created = 0

            for user_data in user_data_list:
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

                # Step 3: Create 2-3 posts for each user
                num_posts = 2  # Simple: 2 posts per user
                for j in range(num_posts):
                    post = Post(
                        org_id=org_id,
                        author_id=user.id,
                        title=f"Post {j+1} by {user.username}",
                        slug=generate_slug(f"post-{j+1}-{user.username}"),
                        content=f"This is post {j+1} content.",
                        published=False
                    )
                    session.add(post)
                    posts_created += 1

            # Transaction commits here
            return {
                "users_created": users_created,
                "posts_created": posts_created
            }

    except (ValidationError, ValueError) as e:
        raise ValidationError(str(e))
    except IntegrityError as e:
        raise TransactionError(f"Database constraint violation: {e.orig}")
    except SQLAlchemyError as e:
        raise TransactionError(f"Database error: {str(e)}")


# ============================================================================
# Transaction Pattern 4: Cascading Delete
# ============================================================================

def delete_user_cascade(
    session: Session,
    user_id: int,
    org_id: int
) -> Dict[str, int]:
    """
    Atomically delete user and all their content.

    CRITICAL TRANSACTION: Cascading delete must be atomic.
    If any step fails, nothing is deleted (no orphaned records).

    Transaction steps (atomic):
    1. Validate user exists and belongs to org (security)
    2. Delete all user's comments (manual cleanup)
    3. Delete all user's posts (cascades to post_tags, post comments)
    4. Delete user record
    5. Return deletion statistics

    Args:
        session: Database session
        user_id: User ID to delete
        org_id: Organization ID for multi-tenant isolation

    Returns:
        Dict with deletion counts: {'posts': N, 'comments': M, 'user': 1}

    Raises:
        ValidationError: If user not found
        PermissionError: If user belongs to different org
        TransactionError: If any operation fails

    Example:
        result = delete_user_cascade(
            session=session,
            user_id=123,
            org_id=1
        )
    """
    try:
        with transaction_scope(session):
            # Step 1: Validate user exists and belongs to org (SECURITY CRITICAL)
            user = session.query(User).filter_by(id=user_id).first()
            if not user:
                raise ValidationError(f"User not found: {user_id}")

            if user.org_id != org_id:
                raise PermissionError(
                    f"Cannot delete user from different org (user org_id={user.org_id}, requested org_id={org_id})"
                )

            # Count for statistics
            posts_count = session.query(Post).filter_by(author_id=user_id).count()
            comments_count = session.query(Comment).filter_by(author_id=user_id).count()

            # Step 2: Delete all user's comments on OTHER users' posts
            # (Comments on own posts will cascade delete with posts)
            session.query(Comment).filter_by(author_id=user_id).delete()

            # Step 3: Delete all user's posts
            # (This cascades to post_tags and comments via cascade="all, delete-orphan")
            session.query(Post).filter_by(author_id=user_id).delete()

            # Step 4: Delete user record
            session.delete(user)

            # Transaction commits here
            return {
                "posts": posts_count,
                "comments": comments_count,
                "user": 1
            }

    except (ValidationError, PermissionError) as e:
        raise  # Re-raise validation/permission errors as-is
    except IntegrityError as e:
        raise TransactionError(f"Database constraint violation: {e.orig}")
    except SQLAlchemyError as e:
        raise TransactionError(f"Database error: {str(e)}")


# ============================================================================
# Utility Functions
# ============================================================================

def get_transaction_stats(session: Session, org_id: int) -> Dict[str, int]:
    """
    Get database statistics for an organization.

    Args:
        session: Database session
        org_id: Organization ID

    Returns:
        Dict with counts: {'users': N, 'posts': M, 'comments': K, 'tags': T}
    """
    return {
        "users": session.query(User).filter_by(org_id=org_id).count(),
        "posts": session.query(Post).filter_by(org_id=org_id).count(),
        "comments": session.query(Comment).filter_by(org_id=org_id).count(),
        "tags": session.query(Tag).filter_by(org_id=org_id).count(),
    }
