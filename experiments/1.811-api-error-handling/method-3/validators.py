"""
Application-Level Validators

METHOD 3: PURE TDD - GREEN PHASE
=================================
Validation functions to catch errors BEFORE hitting database.
Implements test requirements for format and business rule validation.
"""

import re
from errors import ValidationError, UnprocessableEntityError, ForbiddenError


# ============================================================================
# TDD PHASE 2: VALIDATORS IMPLEMENTED TO PASS TESTS (GREEN)
# ============================================================================


def validate_email_format(email):
    """
    Validate email format (application-level).

    GREEN Phase: Catches errors before database CHECK constraint.

    Raises:
        ValidationError: If email format is invalid

    Returns:
        True if valid
    """
    if not email:
        raise ValidationError(
            "Email is required",
            fields={"email": ["Email is required"]}
        )

    # Basic email format: user@domain.tld
    pattern = r'^[^@]+@[^@]+\.[^@]+$'
    if not re.match(pattern, email):
        raise ValidationError(
            "Invalid email format",
            fields={"email": ["Invalid email format"]}
        )

    return True


def validate_username_format(username):
    """
    Validate username format (application-level).

    GREEN Phase: Validates alphanumeric + underscore, lowercase only.

    Rules:
        - 3-50 characters
        - Lowercase alphanumeric + underscore only
        - No special characters

    Raises:
        ValidationError: If username format is invalid

    Returns:
        True if valid
    """
    if not username:
        raise ValidationError(
            "Username is required",
            fields={"username": ["Username is required"]}
        )

    # Length validation
    if len(username) < 3:
        raise ValidationError(
            "Username too short",
            fields={"username": ["Username must be at least 3 characters"]}
        )

    if len(username) > 50:
        raise ValidationError(
            "Username too long",
            fields={"username": ["Username must be at most 50 characters"]}
        )

    # Format validation: lowercase alphanumeric + underscore
    pattern = r'^[a-z0-9_]+$'
    if not re.match(pattern, username):
        raise ValidationError(
            "Invalid username format",
            fields={"username": ["Username must be lowercase alphanumeric characters and underscores only"]}
        )

    return True


def validate_post_title(title):
    """
    Validate post title.

    GREEN Phase: Implements test requirements for title validation.

    Rules:
        - 1-200 characters
        - Cannot be empty

    Raises:
        ValidationError: If title is invalid

    Returns:
        True if valid
    """
    if not title or len(title.strip()) == 0:
        raise ValidationError(
            "Post title cannot be empty",
            fields={"title": ["Post title is required"]}
        )

    if len(title) > 200:
        raise ValidationError(
            "Post title too long",
            fields={"title": ["Post title must be at most 200 characters"]}
        )

    return True


def validate_comment_content(content):
    """
    Validate comment content.

    GREEN Phase: Implements max length validation.

    Rules:
        - Max 1000 characters
        - Cannot be empty

    Raises:
        ValidationError: If content is invalid

    Returns:
        True if valid
    """
    if not content or len(content.strip()) == 0:
        raise ValidationError(
            "Comment content cannot be empty",
            fields={"content": ["Comment content is required"]}
        )

    if len(content) > 1000:
        raise ValidationError(
            "Comment content too long",
            fields={"content": ["Comment content must be at most 1000 characters"]}
        )

    return True


def validate_publish_post(post):
    """
    Validate business rule: cannot publish empty post.

    GREEN Phase: Implements test requirement for business logic.

    Args:
        post: Post object or dict with 'content' and 'published' fields

    Raises:
        UnprocessableEntityError: If trying to publish empty post

    Returns:
        True if valid
    """
    content = post.get('content') if isinstance(post, dict) else post.content
    published = post.get('published') if isinstance(post, dict) else post.published

    if published and (not content or len(content.strip()) == 0):
        raise UnprocessableEntityError(
            "Cannot publish post with empty content",
            fields={"content": ["Cannot publish empty post"]}
        )

    return True


def validate_comment_on_post(post):
    """
    Validate business rule: cannot comment on draft post.

    GREEN Phase: Implements test requirement for business logic.

    Args:
        post: Post object with 'published' field

    Raises:
        UnprocessableEntityError: If post is not published

    Returns:
        True if valid
    """
    if not post.published:
        raise UnprocessableEntityError(
            "Cannot comment on draft post",
            fields={"post": ["Cannot comment on unpublished post"]}
        )

    return True


def validate_org_id_match(resource_org_id, request_org_id, resource_type="resource"):
    """
    Validate multi-tenant security: org_id must match.

    GREEN Phase: Implements test requirement for multi-tenant validation.

    Args:
        resource_org_id: Organization ID of the resource
        request_org_id: Organization ID from the request path
        resource_type: Type of resource for error message

    Raises:
        ForbiddenError: If org IDs don't match

    Returns:
        True if valid
    """
    if resource_org_id != request_org_id:
        raise ForbiddenError(
            f"Access denied: {resource_type} belongs to different organization",
            fields={"org_id": ["Organization ID mismatch"]}
        )

    return True


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present.

    GREEN Phase: Generic validator for required fields.

    Args:
        data: Dictionary of data
        required_fields: List of required field names

    Raises:
        ValidationError: If any required fields are missing

    Returns:
        True if all present
    """
    missing_fields = {}

    for field in required_fields:
        if field not in data or data[field] is None:
            missing_fields[field] = [f"{field.capitalize()} is required"]

    if missing_fields:
        raise ValidationError(
            "Missing required fields",
            fields=missing_fields
        )

    return True


def validate_view_count(view_count):
    """
    Validate view count is non-negative.

    GREEN Phase: Implements test requirement for check constraint.

    Raises:
        ValidationError: If view count is negative

    Returns:
        True if valid
    """
    if view_count is not None and view_count < 0:
        raise ValidationError(
            "View count cannot be negative",
            fields={"view_count": ["View count must be non-negative"]}
        )

    return True


# ============================================================================
# COMPOSITE VALIDATORS
# ============================================================================


def validate_user_data(data):
    """
    Validate complete user data.

    GREEN Phase: Combines multiple validations for user creation/update.

    Args:
        data: Dictionary with user data

    Returns:
        True if all validations pass
    """
    # Required fields
    required = ['username', 'email']
    validate_required_fields(data, required)

    # Format validations
    validate_username_format(data['username'])
    validate_email_format(data['email'])

    return True


def validate_post_data(data):
    """
    Validate complete post data.

    GREEN Phase: Combines multiple validations for post creation/update.

    Args:
        data: Dictionary with post data

    Returns:
        True if all validations pass
    """
    # Title validation
    if 'title' in data:
        validate_post_title(data['title'])

    # Publish validation
    if data.get('published'):
        validate_publish_post(data)

    # View count validation
    if 'view_count' in data:
        validate_view_count(data['view_count'])

    return True


def validate_comment_data(data):
    """
    Validate complete comment data.

    GREEN Phase: Combines multiple validations for comment creation/update.

    Args:
        data: Dictionary with comment data

    Returns:
        True if all validations pass
    """
    # Required fields
    required = ['content']
    validate_required_fields(data, required)

    # Content validation
    validate_comment_content(data['content'])

    return True
