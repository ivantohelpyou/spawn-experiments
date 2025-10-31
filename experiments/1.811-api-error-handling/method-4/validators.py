"""
Validation functions for API error handling - Method 4 (Adaptive TDD)

RISK CLASSIFICATION:
===================
MEDIUM/HIGH RISK: Format validation and business rules
"""

import re
from errors import ValidationError, UnprocessableEntityError


def validate_email(email):
    """
    Validate email format.

    MEDIUM RISK: Format validation
    Returns: True if valid, False otherwise
    """
    if not email:
        return False

    # Basic email validation pattern
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None


def validate_username(username):
    """
    Validate username format.

    MEDIUM RISK: Format validation
    - Must be 3-50 characters
    - Must be alphanumeric with underscores
    - Must be lowercase

    Returns: True if valid, False otherwise
    """
    if not username:
        return False

    if len(username) < 3 or len(username) > 50:
        return False

    # Username must be lowercase alphanumeric with underscores
    username_pattern = r'^[a-z0-9_]+$'
    return re.match(username_pattern, username) is not None


def validate_post_title(title):
    """
    Validate post title.

    MEDIUM RISK: Format validation
    - Must not be empty
    - Must be 1-200 characters

    Returns: True if valid, False otherwise
    """
    if not title:
        return False

    if len(title.strip()) == 0:
        return False

    if len(title) > 200:
        return False

    return True


def validate_post_content(content):
    """
    Validate post content.

    MEDIUM RISK: Format validation
    - Must not be empty (for published posts)

    Returns: True if valid, False otherwise
    """
    if not content:
        return False

    if len(content.strip()) == 0:
        return False

    return True


def validate_comment_content(content):
    """
    Validate comment content.

    MEDIUM RISK: Format validation
    - Must not be empty

    Returns: True if valid, False otherwise
    """
    if not content:
        return False

    if len(content.strip()) == 0:
        return False

    return True


def can_publish_post(post):
    """
    Validate if post can be published.

    HIGH RISK: Business rule validation
    - Post must have content
    - Post must have title

    Raises: UnprocessableEntityError if cannot publish
    """
    if not post.title or len(post.title.strip()) == 0:
        raise UnprocessableEntityError(
            "Cannot publish post without title",
            fields={"title": ["Title is required for published posts"]}
        )

    if not post.content or len(post.content.strip()) == 0:
        raise UnprocessableEntityError(
            "Cannot publish post without content",
            fields={"content": ["Content is required for published posts"]}
        )


def can_comment_on_post(post):
    """
    Validate if comment can be added to post.

    HIGH RISK: Business rule validation
    - Post must be published (not draft)

    Raises: UnprocessableEntityError if cannot comment
    """
    if not post.published:
        raise UnprocessableEntityError(
            "Cannot comment on unpublished post",
            fields={"post": ["Post must be published to accept comments"]}
        )


def can_delete_post(post, db):
    """
    Validate if post can be deleted.

    HIGH RISK: Business rule validation
    - Post must not have comments

    Raises: UnprocessableEntityError if cannot delete
    """
    from models import Comment

    comment_count = db.query(Comment).filter(Comment.post_id == post.id).count()

    if comment_count > 0:
        raise UnprocessableEntityError(
            f"Cannot delete post with {comment_count} comment(s)",
            fields={"post": [f"Post has {comment_count} comment(s). Delete comments first."]}
        )
