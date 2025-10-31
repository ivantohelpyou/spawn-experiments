"""
Database Transaction Patterns

Implements 4 atomic transaction patterns with ACID guarantees:
1. User Registration (create user + welcome content)
2. Post Publication (publish + tags + notification)
3. Batch Import (multiple users + posts)
4. Cascading Delete (user + all content)

All transactions guarantee ACID properties:
- Atomicity: All-or-nothing execution
- Consistency: Valid state transitions only
- Isolation: Serializable (SQLite default)
- Durability: Commits persisted to disk

Implementation follows TRANSACTION_SPECIFICATIONS.md
"""

from contextlib import contextmanager
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from datetime import datetime, timezone
import re

# Import models
from models import User, Post, Comment, Tag


# ============================================================================
# Custom Exceptions
# ============================================================================


class TransactionError(Exception):
    """Base exception for transaction errors."""
    pass


class ValidationError(TransactionError):
    """Raised when validation fails."""
    pass


# ============================================================================
# Transaction Context Manager
# ============================================================================


@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for safe transaction handling.

    Provides automatic commit on success, rollback on error.

    Usage:
        with transaction_scope(session) as txn:
            # All operations here are atomic
            user = User(...)
            session.add(user)
        # Automatically commits on success, rolls back on exception

    Behavior:
    - On success: Automatically commits
    - On exception: Automatically rolls back and re-raises
    - On exit: Ensures transaction is complete

    Args:
        session: SQLAlchemy session

    Yields:
        session: The same session for operations

    Raises:
        Any exception raised within the context is re-raised after rollback
    """
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise


# ============================================================================
# Validation Functions
# ============================================================================


def validate_email(email: str) -> bool:
    """
    Validate email format.

    Args:
        email: Email address to validate

    Returns:
        True if valid email format, False otherwise
    """
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_username(username: str) -> bool:
    """
    Validate username (3-50 chars, alphanumeric + underscore).

    Args:
        username: Username to validate

    Returns:
        True if valid username, False otherwise
    """
    if not username or len(username) < 3 or len(username) > 50:
        return False
    return bool(re.match(r'^[a-zA-Z0-9_]+$', username))


def validate_user_data(username: str, email: str) -> None:
    """
    Validate user data and raise exception if invalid.

    Args:
        username: Username to validate
        email: Email to validate

    Raises:
        ValueError: If validation fails
    """
    if not validate_username(username):
        raise ValueError(
            f"Invalid username: {username}. Must be 3-50 chars, alphanumeric + underscore"
        )
    if not validate_email(email):
        raise ValueError(f"Invalid email: {email}")


# ============================================================================
# Transaction Pattern 1: User Registration
# ============================================================================


def create_user_with_welcome(
    session: Session,
    org_id: int,
    username: str,
    email: str,
    bio: Optional[str] = None
) -> User:
    """
    Atomically create user with welcome post and comment.

    This transaction creates a complete user onboarding experience:
    1. Creates user record
    2. Creates welcome post for the user
    3. Creates welcome comment on that post

    All three operations are atomic - if any step fails, all changes are
    rolled back and no records are created.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID for multi-tenancy
        username: Username (3-50 chars, alphanumeric + underscore)
        email: Email address (valid format)
        bio: Optional user bio

    Returns:
        User: Created user object with id populated

    Raises:
        ValueError: Validation errors (invalid username/email)
        IntegrityError: Database constraint violations (duplicate username/email)
        TransactionError: Transaction-specific errors

    Transaction Steps:
        1. Validate username and email format
        2. Create User record
        3. Flush to get user.id
        4. Create welcome Post for user
        5. Flush to get post.id
        6. Create welcome Comment on post
        7. Commit all changes atomically

    Rollback Scenarios:
        - Invalid username format → ValueError, zero records created
        - Invalid email format → ValueError, zero records created
        - Duplicate username → IntegrityError, zero records created
        - Duplicate email → IntegrityError, zero records created
        - Post creation fails → All rolled back, zero records created
        - Comment creation fails → All rolled back, zero records created

    Example:
        >>> user = create_user_with_welcome(
        ...     session, org_id=1, username="alice", email="alice@example.com"
        ... )
        >>> print(user.username)
        alice
        >>> print(len(user.posts))  # Should have 1 welcome post
        1
    """
    # Validate input before starting transaction
    validate_user_data(username, email)

    with transaction_scope(session):
        # Step 1: Create User record
        user = User(
            org_id=org_id,
            username=username,
            email=email,
            bio=bio
        )
        session.add(user)
        session.flush()  # Get user.id

        # Step 2: Create Welcome Post
        welcome_post = Post(
            org_id=org_id,
            author_id=user.id,
            title="Welcome to the platform!",
            content=f"Welcome {username}! This is your first post. Start exploring and sharing your thoughts.",
            slug=f"welcome-{username}",
            published=True,
            published_at=datetime.now(timezone.utc)
        )
        session.add(welcome_post)
        session.flush()  # Get post.id

        # Step 3: Create Welcome Comment
        welcome_comment = Comment(
            org_id=org_id,
            post_id=welcome_post.id,
            author_id=user.id,
            content="Welcome aboard! Start exploring and connecting with others."
        )
        session.add(welcome_comment)

    # Transaction committed successfully
    return user


# ============================================================================
# Transaction Pattern 2: Post Publication
# ============================================================================


def publish_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int,
    tag_ids: List[int],
    notification_message: Optional[str] = None
) -> Post:
    """
    Atomically publish post with tags and notification.

    This transaction handles the complete post publication workflow:
    1. Validates post exists and belongs to org
    2. Validates post is in draft status
    3. Updates post status to published
    4. Assigns tags to post
    5. Creates notification comment

    All operations are atomic - if any step fails, the post remains in
    draft status with no tags assigned.

    Args:
        session: SQLAlchemy session
        post_id: ID of post to publish
        org_id: Organization ID for multi-tenancy
        tag_ids: List of tag IDs to assign to post
        notification_message: Optional notification message (default provided)

    Returns:
        Post: Updated post object with status='published'

    Raises:
        ValueError: Post not found, already published, or invalid tags
        PermissionError: Post belongs to different organization
        IntegrityError: Database constraint violations
        TransactionError: Transaction-specific errors

    Transaction Steps:
        1. Fetch and validate post exists
        2. Verify post.org_id matches org_id (multi-tenant safety)
        3. Verify post status is 'draft'
        4. Validate all tags exist and belong to org
        5. Update post status to 'published'
        6. Set published_at timestamp
        7. Assign all tags to post
        8. Create notification comment
        9. Commit all changes atomically

    Rollback Scenarios:
        - Post not found → ValueError, no changes
        - Cross-org post access → PermissionError, no changes
        - Post already published → ValueError, no changes
        - Invalid tag_id → ValueError, post stays draft
        - Tag from different org → PermissionError, post stays draft
        - Comment creation fails → All rolled back, post stays draft

    Example:
        >>> post = publish_post_with_tags(
        ...     session, post_id=1, org_id=1, tag_ids=[1, 2, 3]
        ... )
        >>> print(post.status)
        published
        >>> print(len(post.tags))
        3
    """
    with transaction_scope(session):
        # Step 1: Fetch and validate post
        post = session.query(Post).filter_by(id=post_id).first()

        if not post:
            raise ValueError(f"Post {post_id} not found")

        # Step 2: Multi-tenant safety check
        if post.org_id != org_id:
            raise PermissionError(
                f"Cannot access post {post_id} from organization {post.org_id}. "
                f"You are in organization {org_id}"
            )

        # Step 3: Verify post is in draft status
        if post.published:
            raise ValueError(
                f"Post {post_id} is already {post.status}. "
                "Only draft posts can be published"
            )

        # Step 4: Validate tags
        if tag_ids:
            tags = session.query(Tag).filter(Tag.id.in_(tag_ids)).all()

            if len(tags) != len(tag_ids):
                found_ids = {tag.id for tag in tags}
                missing_ids = set(tag_ids) - found_ids
                raise ValueError(f"Tags not found: {missing_ids}")

            # Verify all tags belong to same org
            for tag in tags:
                if tag.org_id != org_id:
                    raise PermissionError(
                        f"Cannot use tag {tag.id} from organization {tag.org_id}. "
                        f"You are in organization {org_id}"
                    )

            # Step 5: Assign tags to post
            post.tags = tags

        # Step 6: Update post status
        post.published = True
        post.published_at = datetime.now(timezone.utc)
        session.flush()

        # Step 7: Create notification comment
        notification = notification_message or "Post published!"
        notification_comment = Comment(
            org_id=org_id,
            post_id=post.id,
            author_id=post.user_id,  # Author commenting on own post
            content=notification
        )
        session.add(notification_comment)

    # Transaction committed successfully
    return post


# ============================================================================
# Transaction Pattern 3: Batch Import
# ============================================================================


def batch_import_users_and_posts(
    session: Session,
    org_id: int,
    users_data: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Atomically import batch of users with their posts.

    This transaction handles bulk data import with strict atomicity:
    1. Validates ALL data before any inserts
    2. Creates all users
    3. Creates all posts for each user
    4. Assigns tags to posts
    5. Returns statistics

    ALL-OR-NOTHING: If any validation or creation fails, entire batch is
    rolled back and zero records are created. No partial imports allowed.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID for multi-tenancy
        users_data: List of user dictionaries with format:
            {
                "username": str,
                "email": str,
                "bio": str (optional),
                "posts": [
                    {
                        "title": str,
                        "content": str,
                        "tag_ids": List[int] (optional)
                    },
                    ...
                ]
            }

    Returns:
        Dict with statistics:
            {
                "users_created": int,
                "posts_created": int,
                "tags_assigned": int,
                "success": True
            }

    Raises:
        ValueError: Validation errors in any user or post
        IntegrityError: Database constraint violations
        TransactionError: Transaction-specific errors

    Transaction Steps:
        1. Validate ALL users data (usernames, emails)
        2. Validate ALL posts data (titles, content)
        3. Validate ALL tag_ids exist in org
        4. Create all User records (flush to get IDs)
        5. Create all Post records (flush to get IDs)
        6. Assign all tags to posts
        7. Generate statistics
        8. Commit all changes atomically

    Rollback Scenarios:
        - Invalid email in any row → ValueError, zero records created
        - Duplicate username in batch → ValueError, zero records created
        - Missing posts for any user → ValueError, zero records created
        - Invalid tag_id → ValueError, zero records created
        - Any constraint violation → IntegrityError, zero records created

    CRITICAL: If row 5 of 10 fails validation, rows 1-4 are NOT created.
    This is verified in tests.

    Example:
        >>> users_data = [
        ...     {
        ...         "username": "alice",
        ...         "email": "alice@example.com",
        ...         "posts": [
        ...             {"title": "Post 1", "content": "Content 1", "tag_ids": [1, 2]}
        ...         ]
        ...     }
        ... ]
        >>> result = batch_import_users_and_posts(session, org_id=1, users_data=users_data)
        >>> print(result)
        {'users_created': 1, 'posts_created': 1, 'tags_assigned': 2, 'success': True}
    """
    # Phase 1: VALIDATION (before any database operations)
    if not users_data:
        raise ValueError("users_data cannot be empty")

    # Validate each user
    usernames_seen = set()
    emails_seen = set()
    all_tag_ids = set()

    for idx, user_data in enumerate(users_data):
        # Validate required fields
        if "username" not in user_data:
            raise ValueError(f"Row {idx}: Missing 'username' field")
        if "email" not in user_data:
            raise ValueError(f"Row {idx}: Missing 'email' field")
        if "posts" not in user_data:
            raise ValueError(f"Row {idx}: Missing 'posts' field")

        username = user_data["username"]
        email = user_data["email"]
        posts = user_data["posts"]

        # Validate username and email
        try:
            validate_user_data(username, email)
        except ValueError as e:
            raise ValueError(f"Row {idx}: {str(e)}")

        # Check for duplicates within batch
        if username in usernames_seen:
            raise ValueError(f"Row {idx}: Duplicate username '{username}' in batch")
        if email in emails_seen:
            raise ValueError(f"Row {idx}: Duplicate email '{email}' in batch")

        usernames_seen.add(username)
        emails_seen.add(email)

        # Validate posts
        if not posts or len(posts) == 0:
            raise ValueError(f"Row {idx}: User must have at least 1 post")

        for post_idx, post_data in enumerate(posts):
            if "title" not in post_data or not post_data["title"]:
                raise ValueError(f"Row {idx}, Post {post_idx}: Missing or empty 'title'")
            if "content" not in post_data or not post_data["content"]:
                raise ValueError(f"Row {idx}, Post {post_idx}: Missing or empty 'content'")

            # Collect tag_ids for validation
            if "tag_ids" in post_data and post_data["tag_ids"]:
                all_tag_ids.update(post_data["tag_ids"])

    # Validate tags exist (if any)
    with transaction_scope(session):
        if all_tag_ids:
            existing_tags = session.query(Tag).filter(
                Tag.id.in_(all_tag_ids),
                Tag.org_id == org_id
            ).all()

            existing_tag_ids = {tag.id for tag in existing_tags}
            missing_tag_ids = all_tag_ids - existing_tag_ids

            if missing_tag_ids:
                raise ValueError(f"Tags not found in org {org_id}: {missing_tag_ids}")

        # Phase 2: USER CREATION
        created_users = []
        for user_data in users_data:
            user = User(
                org_id=org_id,
                username=user_data["username"],
                email=user_data["email"],
                bio=user_data.get("bio")
            )
            session.add(user)
            session.flush()  # Get user.id
            created_users.append(user)

        # Phase 3: POST CREATION
        created_posts = []
        tags_assigned = 0

        for user, user_data in zip(created_users, users_data):
            for post_data in user_data["posts"]:
                post = Post(
                    org_id=org_id,
                    author_id=user.id,
                    title=post_data["title"],
                    content=post_data["content"],
                    published=True,
                    published_at=datetime.now(timezone.utc)
                )
                session.add(post)
                session.flush()  # Get post.id

                # Phase 4: TAG ASSIGNMENT
                if "tag_ids" in post_data and post_data["tag_ids"]:
                    tags = session.query(Tag).filter(
                        Tag.id.in_(post_data["tag_ids"])
                    ).all()
                    post.tags = tags
                    tags_assigned += len(tags)

                created_posts.append(post)

    # Transaction committed successfully
    return {
        "users_created": len(created_users),
        "posts_created": len(created_posts),
        "tags_assigned": tags_assigned,
        "success": True
    }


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

    This transaction performs a complete cascading delete:
    1. Validates user exists and belongs to org
    2. Deletes all comments by user (on all posts)
    3. Deletes all posts by user (which cascades to their comments and tags)
    4. Deletes user record
    5. Returns deletion statistics

    All operations are atomic - if any deletion fails, user and all content
    remain intact.

    Args:
        session: SQLAlchemy session
        user_id: ID of user to delete
        org_id: Organization ID for multi-tenancy

    Returns:
        Dict with deletion statistics:
            {
                "user_deleted": 1,
                "posts_deleted": int,
                "comments_deleted": int,
                "tags_unlinked": int
            }

    Raises:
        ValueError: User not found
        PermissionError: User belongs to different organization
        IntegrityError: Database constraint violations
        TransactionError: Transaction-specific errors

    Transaction Steps:
        1. Fetch and validate user exists
        2. Verify user.org_id matches org_id (multi-tenant safety)
        3. Count items to delete (for statistics)
        4. Delete all comments by user
        5. Delete all posts by user (cascades to post comments and tags)
        6. Delete user record
        7. Commit all deletions atomically

    Rollback Scenarios:
        - User not found → ValueError, no changes
        - Cross-org user access → PermissionError, no changes
        - Foreign key violation → IntegrityError, all rolled back
        - Any deletion fails → All rolled back, user still exists

    Example:
        >>> result = delete_user_cascade(session, author_id=1, org_id=1)
        >>> print(result)
        {'user_deleted': 1, 'posts_deleted': 5, 'comments_deleted': 10, 'tags_unlinked': 15}
    """
    with transaction_scope(session):
        # Step 1: Fetch and validate user
        user = session.query(User).filter_by(id=user_id).first()

        if not user:
            raise ValueError(f"User {user_id} not found")

        # Step 2: Multi-tenant safety check
        if user.org_id != org_id:
            raise PermissionError(
                f"Cannot delete user {user_id} from organization {user.org_id}. "
                f"You are in organization {org_id}"
            )

        # Step 3: Count items for statistics
        user_posts = session.query(Post).filter_by(author_id=user_id).all()
        posts_count = len(user_posts)

        # Count comments by user
        user_comments = session.query(Comment).filter_by(author_id=user_id).all()
        comments_count = len(user_comments)

        # Count tags on user's posts (for statistics)
        tags_count = 0
        for post in user_posts:
            tags_count += len(post.tags)

        # Step 4: Delete all comments by user (on all posts, not just their own)
        session.query(Comment).filter_by(author_id=user_id).delete()

        # Step 5: Delete all posts by user
        # This cascades to:
        # - Comments on those posts (by others)
        # - post_tags relationships
        for post in user_posts:
            # Count comments on this post by others (already deleted user's comments)
            other_comments = session.query(Comment).filter_by(post_id=post.id).all()
            comments_count += len(other_comments)

            # Delete the post (cascades handled by SQLAlchemy relationships)
            session.delete(post)

        # Step 6: Delete user record
        session.delete(user)

    # Transaction committed successfully
    return {
        "user_deleted": 1,
        "posts_deleted": posts_count,
        "comments_deleted": comments_count,
        "tags_unlinked": tags_count
    }


# ============================================================================
# Helper Functions
# ============================================================================


def check_username_available(session: Session, org_id: int, username: str) -> bool:
    """
    Check if username is available in organization.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        username: Username to check

    Returns:
        True if username is available, False if taken
    """
    existing = session.query(User).filter_by(
        org_id=org_id,
        username=username
    ).first()
    return existing is None


def check_email_available(session: Session, org_id: int, email: str) -> bool:
    """
    Check if email is available in organization.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID
        email: Email to check

    Returns:
        True if email is available, False if taken
    """
    existing = session.query(User).filter_by(
        org_id=org_id,
        email=email
    ).first()
    return existing is None
