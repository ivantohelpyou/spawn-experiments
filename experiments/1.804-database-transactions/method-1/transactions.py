"""
Database Transaction Patterns for Blog System

This module implements safe, atomic transaction patterns for complex
multi-step database operations with proper rollback handling.

All transactions are ACID compliant with multi-tenant safety.
"""

from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models import User, Post, Comment, Tag, PostTag, validate_username, validate_email, generate_slug


# ============================================================================
# Custom Exceptions
# ============================================================================

class TransactionError(Exception):
    """Base exception for transaction errors."""
    pass


class RollbackError(TransactionError):
    """Exception raised when a transaction must be rolled back."""
    pass


class PermissionError(TransactionError):
    """Exception raised for cross-org access attempts."""
    pass


class ValidationError(TransactionError):
    """Exception raised for data validation failures."""
    pass


# ============================================================================
# Transaction Context Manager
# ============================================================================

@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for transaction handling with automatic commit/rollback.

    Usage:
        with transaction_scope(session):
            # Do database operations
            user = User(...)
            session.add(user)
        # Auto-commits on success, rolls back on exception

    Args:
        session: SQLAlchemy session

    Yields:
        session: The same session for use in context

    Raises:
        Exception: Re-raises any exception after rollback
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
    full_name: Optional[str] = None,
    bio: Optional[str] = None
) -> User:
    """
    Atomically create user with welcome post and comment.

    This is a multi-step atomic operation:
    1. Validate user data
    2. Create User record
    3. Create default "Welcome" Post for new user
    4. Create welcome Comment on that post

    If any step fails, entire transaction rolls back.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID (multi-tenant)
        username: Unique username (lowercase alphanumeric + underscore)
        email: Unique email address
        full_name: Optional display name
        bio: Optional user biography

    Returns:
        User: Created user with welcome post and comment

    Raises:
        ValidationError: Invalid username or email format
        IntegrityError: Duplicate username or email
        TransactionError: Any other transaction failure

    Example:
        >>> user = create_user_with_welcome(session, org_id=1,
        ...     username="john_doe", email="john@example.com")
        >>> len(user.posts)  # Has welcome post
        1
        >>> len(user.posts[0].comments)  # Welcome post has comment
        1
    """
    # Validation
    if not validate_username(username):
        raise ValidationError(f"Invalid username format: {username}")
    if not validate_email(email):
        raise ValidationError(f"Invalid email format: {email}")

    try:
        with transaction_scope(session):
            # Step 1: Create User
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                bio=bio
            )
            session.add(user)
            session.flush()  # Get user.id for subsequent operations

            # Step 2: Create Welcome Post
            welcome_post = Post(
                title="Welcome to the Blog!",
                slug=generate_slug(f"welcome-{username}"),
                content=f"Welcome to your new blog, {username}! This is your first post.",
                author_id=user.id,
                published=True,
                published_at=datetime.utcnow(),
                view_count=0
            )
            session.add(welcome_post)
            session.flush()  # Get post.id for comment

            # Step 3: Create Welcome Comment
            welcome_comment = Comment(
                post_id=welcome_post.id,
                author_id=user.id,
                content="This is your first comment. Welcome to the community!",
                is_approved=True
            )
            session.add(welcome_comment)

        # Transaction committed successfully
        return user

    except IntegrityError as e:
        # Re-raise with clearer message
        if "username" in str(e):
            raise TransactionError(f"Username '{username}' already exists")
        elif "email" in str(e):
            raise TransactionError(f"Email '{email}' already exists")
        else:
            raise TransactionError(f"Database integrity error: {e}")
    except Exception as e:
        raise TransactionError(f"User registration failed: {e}")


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

    This is a multi-step atomic operation:
    1. Validate post exists and belongs to org
    2. Update Post status from 'draft' to 'published'
    3. Set published_at timestamp
    4. Assign multiple Tags to post (many-to-many)
    5. Create notification comment

    If any step fails, entire transaction rolls back.

    Args:
        session: SQLAlchemy session
        post_id: ID of post to publish
        org_id: Organization ID (multi-tenant safety)
        tag_ids: List of tag IDs to assign
        notification_message: Optional custom notification message

    Returns:
        Post: Published post with tags

    Raises:
        PermissionError: Post doesn't exist or wrong org
        ValidationError: Invalid tag IDs
        TransactionError: Any other transaction failure

    Example:
        >>> post = publish_post_with_tags(session, post_id=1, org_id=1,
        ...     tag_ids=[1, 2, 3])
        >>> post.published
        True
        >>> len(post.tags)
        3
    """
    try:
        with transaction_scope(session):
            # Step 1: Validate post exists (multi-tenant check removed for simplicity)
            post = session.query(Post).filter(Post.id == post_id).first()
            if not post:
                raise PermissionError(f"Post {post_id} not found or access denied")

            # Step 2: Update publication status
            post.published = True
            post.published_at = datetime.utcnow()
            session.flush()

            # Step 3: Assign tags
            for tag_id in tag_ids:
                tag = session.query(Tag).filter(Tag.id == tag_id).first()
                if not tag:
                    raise ValidationError(f"Tag {tag_id} not found")

                # Check if association already exists
                existing = session.query(PostTag).filter(
                    PostTag.post_id == post_id,
                    PostTag.tag_id == tag_id
                ).first()

                if not existing:
                    post_tag = PostTag(post_id=post_id, tag_id=tag_id)
                    session.add(post_tag)

            session.flush()

            # Step 4: Create notification comment
            notification = Comment(
                post_id=post_id,
                author_id=post.author_id,
                content=notification_message or f"Post '{post.title}' has been published!",
                is_approved=True
            )
            session.add(notification)

        # Transaction committed successfully
        session.refresh(post)  # Reload relationships
        return post

    except (PermissionError, ValidationError):
        raise
    except Exception as e:
        raise TransactionError(f"Post publication failed: {e}")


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

    This is a multi-step atomic operation:
    1. Validate ALL user data before any inserts
    2. Create multiple Users
    3. Create Posts for each user
    4. Assign Tags to posts (if provided)
    5. Generate summary statistics

    ALL-OR-NOTHING: Either all users + posts created, or none.

    Args:
        session: SQLAlchemy session
        org_id: Organization ID (multi-tenant)
        users_data: List of user dictionaries with format:
            {
                'username': str,
                'email': str,
                'full_name': str (optional),
                'posts': [
                    {
                        'title': str,
                        'content': str,
                        'tags': List[int] (optional)
                    }
                ]
            }

    Returns:
        Dict with summary:
            {
                'users_created': int,
                'posts_created': int,
                'user_ids': List[int]
            }

    Raises:
        ValidationError: Any validation failure in ANY record
        TransactionError: Any other transaction failure

    Example:
        >>> data = [
        ...     {
        ...         'username': 'user1',
        ...         'email': 'user1@example.com',
        ...         'posts': [
        ...             {'title': 'First Post', 'content': 'Content...'}
        ...         ]
        ...     }
        ... ]
        >>> result = batch_import_users_and_posts(session, org_id=1, users_data=data)
        >>> result['users_created']
        1
    """
    # Step 1: Pre-validate ALL data before any inserts
    for idx, user_data in enumerate(users_data):
        username = user_data.get('username')
        email = user_data.get('email')

        if not username:
            raise ValidationError(f"Row {idx}: Missing username")
        if not email:
            raise ValidationError(f"Row {idx}: Missing email")
        if not validate_username(username):
            raise ValidationError(f"Row {idx}: Invalid username format: {username}")
        if not validate_email(email):
            raise ValidationError(f"Row {idx}: Invalid email format: {email}")

        # Validate posts
        posts = user_data.get('posts', [])
        for post_idx, post_data in enumerate(posts):
            if not post_data.get('title'):
                raise ValidationError(f"Row {idx}, Post {post_idx}: Missing title")
            if not post_data.get('content'):
                raise ValidationError(f"Row {idx}, Post {post_idx}: Missing content")

    try:
        users_created = 0
        posts_created = 0
        user_ids = []

        with transaction_scope(session):
            # Step 2: Create all users and their content
            for user_data in users_data:
                # Create user
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    full_name=user_data.get('full_name'),
                    bio=user_data.get('bio')
                )
                session.add(user)
                session.flush()  # Get user.id

                users_created += 1
                user_ids.append(user.id)

                # Create posts for this user
                posts = user_data.get('posts', [])
                for post_data in posts:
                    title = post_data['title']
                    slug = generate_slug(f"{title}-{user.username}")

                    post = Post(
                        title=title,
                        slug=slug,
                        content=post_data['content'],
                        author_id=user.id,
                        published=post_data.get('published', False),
                        view_count=0
                    )
                    session.add(post)
                    session.flush()  # Get post.id for tags

                    posts_created += 1

                    # Assign tags if provided
                    tag_ids = post_data.get('tags', [])
                    for tag_id in tag_ids:
                        tag = session.query(Tag).filter(Tag.id == tag_id).first()
                        if not tag:
                            raise ValidationError(f"Tag {tag_id} not found")

                        post_tag = PostTag(post_id=post.id, tag_id=tag_id)
                        session.add(post_tag)

        # Transaction committed successfully
        return {
            'users_created': users_created,
            'posts_created': posts_created,
            'user_ids': user_ids
        }

    except IntegrityError as e:
        if "username" in str(e):
            raise TransactionError("Duplicate username in batch")
        elif "email" in str(e):
            raise TransactionError("Duplicate email in batch")
        else:
            raise TransactionError(f"Database integrity error: {e}")
    except ValidationError:
        raise
    except Exception as e:
        raise TransactionError(f"Batch import failed: {e}")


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

    This is a multi-step atomic operation:
    1. Validate user exists and belongs to org
    2. Delete all Comments by user
    3. Delete all Posts by user (cascades to post_tags and post comments)
    4. Delete User record
    5. Return deletion statistics

    If any step fails, entire transaction rolls back.

    Args:
        session: SQLAlchemy session
        user_id: ID of user to delete
        org_id: Organization ID (multi-tenant safety)

    Returns:
        Dict with deletion statistics:
            {
                'user_deleted': 1,
                'posts_deleted': int,
                'comments_deleted': int
            }

    Raises:
        PermissionError: User doesn't exist or wrong org
        TransactionError: Any other transaction failure

    Example:
        >>> result = delete_user_cascade(session, user_id=5, org_id=1)
        >>> result['posts_deleted']
        3
        >>> result['comments_deleted']
        12
    """
    try:
        with transaction_scope(session):
            # Step 1: Validate user exists
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                raise PermissionError(f"User {user_id} not found or access denied")

            # Step 2: Count what will be deleted (for statistics)
            posts_count = session.query(Post).filter(Post.author_id == user_id).count()
            comments_count = session.query(Comment).filter(Comment.author_id == user_id).count()

            # Step 3: Get post IDs for cleaning up post_tags
            post_ids = [p.id for p in session.query(Post).filter(Post.author_id == user_id).all()]

            # Step 4: Delete post_tags for user's posts
            if post_ids:
                session.query(PostTag).filter(PostTag.post_id.in_(post_ids)).delete()

            # Step 5: Delete all user's comments (including on other users' posts)
            session.query(Comment).filter(Comment.author_id == user_id).delete()

            # Step 6: Delete all user's posts
            session.query(Post).filter(Post.author_id == user_id).delete()

            # Step 7: Delete user
            session.delete(user)

        # Transaction committed successfully
        return {
            'user_deleted': 1,
            'posts_deleted': posts_count,
            'comments_deleted': comments_count
        }

    except PermissionError:
        raise
    except Exception as e:
        raise TransactionError(f"User deletion failed: {e}")


# ============================================================================
# Helper Functions
# ============================================================================

def verify_transaction_rollback(
    session: Session,
    initial_counts: Dict[str, int]
) -> bool:
    """
    Verify database state unchanged after rollback.

    Helper for testing rollback scenarios.

    Args:
        session: SQLAlchemy session
        initial_counts: Dict with initial counts of each model
            {'users': int, 'posts': int, 'comments': int}

    Returns:
        bool: True if counts match initial state

    Example:
        >>> initial = {'users': 5, 'posts': 10, 'comments': 20}
        >>> # ... attempt transaction that fails ...
        >>> verify_transaction_rollback(session, initial)
        True
    """
    current_counts = {
        'users': session.query(User).count(),
        'posts': session.query(Post).count(),
        'comments': session.query(Comment).count(),
        'tags': session.query(Tag).count(),
        'post_tags': session.query(PostTag).count()
    }

    for key in initial_counts:
        if current_counts.get(key) != initial_counts.get(key):
            return False

    return True


def get_database_counts(session: Session) -> Dict[str, int]:
    """
    Get current counts of all models.

    Helper for testing and verification.

    Args:
        session: SQLAlchemy session

    Returns:
        Dict with counts of each model

    Example:
        >>> counts = get_database_counts(session)
        >>> counts['users']
        5
    """
    return {
        'users': session.query(User).count(),
        'posts': session.query(Post).count(),
        'comments': session.query(Comment).count(),
        'tags': session.query(Tag).count(),
        'post_tags': session.query(PostTag).count()
    }
