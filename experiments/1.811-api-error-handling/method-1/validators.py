"""
Application-level Validation Functions

METHOD 1: IMMEDIATE IMPLEMENTATION
====================================
This module provides validation functions for application-level checks
before data reaches the database layer.

Features:
- Format validation (email, username, slug, etc.)
- Business rule validation
- Multi-tenant validation
- Returns detailed error messages for failed validations
"""

import re
from errors import ValidationError, ForbiddenError, UnprocessableEntityError


# ============================================================================
# Format Validators
# ============================================================================


def validate_email(email):
    """
    Validate email format.

    Args:
        email: Email address to validate

    Raises:
        ValidationError: If email format is invalid

    Returns:
        True if valid
    """
    if not email:
        raise ValidationError(
            "Email is required",
            payload={"email": ["Email cannot be empty"]}
        )

    # Basic email format: something@something.something
    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        raise ValidationError(
            "Invalid email format",
            payload={"email": ["Email format is invalid (must be like user@example.com)"]}
        )

    return True


def validate_username(username):
    """
    Validate username format.

    Requirements:
    - 3-50 characters
    - Lowercase alphanumeric with underscores only

    Args:
        username: Username to validate

    Raises:
        ValidationError: If username format is invalid

    Returns:
        True if valid
    """
    if not username:
        raise ValidationError(
            "Username is required",
            payload={"username": ["Username cannot be empty"]}
        )

    if len(username) < 3:
        raise ValidationError(
            "Username too short",
            payload={"username": ["Username must be at least 3 characters"]}
        )

    if len(username) > 50:
        raise ValidationError(
            "Username too long",
            payload={"username": ["Username must be at most 50 characters"]}
        )

    if not re.match(r"^[a-z0-9_]+$", username):
        raise ValidationError(
            "Invalid username format",
            payload={"username": ["Username must be lowercase alphanumeric with underscores only"]}
        )

    return True


def validate_slug(slug):
    """
    Validate slug format.

    Requirements:
    - Lowercase alphanumeric with hyphens only

    Args:
        slug: Slug to validate

    Raises:
        ValidationError: If slug format is invalid

    Returns:
        True if valid
    """
    if not slug:
        raise ValidationError(
            "Slug is required",
            payload={"slug": ["Slug cannot be empty"]}
        )

    if not re.match(r"^[a-z0-9-]+$", slug):
        raise ValidationError(
            "Invalid slug format",
            payload={"slug": ["Slug must be lowercase alphanumeric with hyphens only"]}
        )

    return True


def validate_post_title(title):
    """
    Validate post title.

    Requirements:
    - 1-200 characters
    - Cannot be empty or whitespace only

    Args:
        title: Post title to validate

    Raises:
        ValidationError: If title is invalid

    Returns:
        True if valid
    """
    if not title:
        raise ValidationError(
            "Title is required",
            payload={"title": ["Post title cannot be empty"]}
        )

    if not title.strip():
        raise ValidationError(
            "Title cannot be whitespace only",
            payload={"title": ["Post title must contain non-whitespace characters"]}
        )

    if len(title) > 200:
        raise ValidationError(
            "Title too long",
            payload={"title": ["Post title must be at most 200 characters"]}
        )

    return True


def validate_comment_content(content):
    """
    Validate comment content.

    Requirements:
    - Cannot be empty
    - Max 1000 characters

    Args:
        content: Comment content to validate

    Raises:
        ValidationError: If content is invalid

    Returns:
        True if valid
    """
    if not content:
        raise ValidationError(
            "Comment content is required",
            payload={"content": ["Comment cannot be empty"]}
        )

    if not content.strip():
        raise ValidationError(
            "Comment cannot be whitespace only",
            payload={"content": ["Comment must contain non-whitespace characters"]}
        )

    if len(content) > 1000:
        raise ValidationError(
            "Comment too long",
            payload={"content": ["Comment must be at most 1000 characters"]}
        )

    return True


# ============================================================================
# Business Rule Validators
# ============================================================================


def validate_post_can_be_published(post):
    """
    Validate that a post can be published.

    Business rules:
    - Post cannot be empty (must have content)
    - Post must have a title

    Args:
        post: Post object to validate

    Raises:
        UnprocessableEntityError: If business rule violated

    Returns:
        True if valid
    """
    if not post.content or not post.content.strip():
        raise UnprocessableEntityError(
            "Cannot publish empty post",
            payload={"content": ["Post must have content to be published"]}
        )

    if not post.title or not post.title.strip():
        raise UnprocessableEntityError(
            "Cannot publish post without title",
            payload={"title": ["Post must have a title to be published"]}
        )

    return True


def validate_can_comment_on_post(post):
    """
    Validate that comments can be added to a post.

    Business rules:
    - Cannot comment on draft posts (must be published)

    Args:
        post: Post object to validate

    Raises:
        UnprocessableEntityError: If business rule violated

    Returns:
        True if valid
    """
    if not post.published:
        raise UnprocessableEntityError(
            "Cannot comment on draft post",
            payload={"post": ["Post must be published before accepting comments"]}
        )

    return True


def validate_post_can_be_deleted(post, db_session):
    """
    Validate that a post can be deleted.

    Business rules:
    - Cannot delete post with comments (referential integrity)

    Args:
        post: Post object to validate
        db_session: Database session for querying

    Raises:
        UnprocessableEntityError: If business rule violated

    Returns:
        True if valid
    """
    comment_count = len(post.comments)

    if comment_count > 0:
        raise UnprocessableEntityError(
            "Cannot delete post with comments",
            payload={"comments": [f"Post has {comment_count} comment(s). Delete comments first."]}
        )

    return True


# ============================================================================
# Multi-Tenant Validators
# ============================================================================


def validate_org_consistency(resource_org_id, request_org_id, resource_type="resource"):
    """
    Validate that resource belongs to the organization in the request.

    Multi-tenant security:
    - Prevents cross-organization access
    - Returns 404 (not 403) to avoid information leakage

    Args:
        resource_org_id: Organization ID from the resource
        request_org_id: Organization ID from the request path
        resource_type: Type of resource (for error message)

    Raises:
        NotFoundError: If org_id mismatch (404 to avoid info leakage)

    Returns:
        True if valid
    """
    from errors import NotFoundError

    if resource_org_id != request_org_id:
        # Return 404 instead of 403 to avoid leaking existence of resource
        raise NotFoundError(
            f"{resource_type.capitalize()} not found",
            payload={resource_type: [f"{resource_type.capitalize()} does not exist in this organization"]}
        )

    return True


def validate_org_id_match(header_org_id, path_org_id):
    """
    Validate that org_id in header matches org_id in path.

    Args:
        header_org_id: Organization ID from request header
        path_org_id: Organization ID from request path

    Raises:
        ForbiddenError: If org_id mismatch (security violation)

    Returns:
        True if valid
    """
    if header_org_id is not None and header_org_id != path_org_id:
        raise ForbiddenError(
            "Organization ID mismatch",
            payload={"org_id": ["Request org_id does not match authenticated org_id"]}
        )

    return True


def validate_resource_exists(resource, resource_type="resource", resource_id=None):
    """
    Validate that a resource exists.

    Args:
        resource: Resource object (or None if not found)
        resource_type: Type of resource (for error message)
        resource_id: ID of resource (for error message)

    Raises:
        NotFoundError: If resource is None

    Returns:
        True if resource exists
    """
    from errors import NotFoundError

    if resource is None:
        if resource_id:
            raise NotFoundError(
                f"{resource_type.capitalize()} not found",
                payload={resource_type: [f"{resource_type.capitalize()} with ID {resource_id} does not exist"]}
            )
        else:
            raise NotFoundError(
                f"{resource_type.capitalize()} not found",
                payload={resource_type: [f"{resource_type.capitalize()} does not exist"]}
            )

    return True


# ============================================================================
# Request Validators
# ============================================================================


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present in request data.

    Args:
        data: Request data dictionary
        required_fields: List of required field names

    Raises:
        ValidationError: If any required fields are missing

    Returns:
        True if all required fields present
    """
    missing_fields = [field for field in required_fields if field not in data or data[field] is None]

    if missing_fields:
        field_errors = {field: [f"{field.capitalize()} is required"] for field in missing_fields}
        raise ValidationError(
            "Missing required fields",
            payload=field_errors
        )

    return True


def validate_positive_integer(value, field_name):
    """
    Validate that a value is a positive integer.

    Args:
        value: Value to validate
        field_name: Name of field (for error message)

    Raises:
        ValidationError: If value is not a positive integer

    Returns:
        True if valid
    """
    if not isinstance(value, int) or value < 0:
        raise ValidationError(
            f"Invalid {field_name}",
            payload={field_name: [f"{field_name.capitalize()} must be a non-negative integer"]}
        )

    return True
