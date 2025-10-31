"""
Application-level validation functions.

Specification-Driven Development (Method 2):
All validators follow ERROR_CATALOG.md Section 5: Pre-Database Format Validation.

These validators run BEFORE database operations to provide better error messages
and avoid database constraint violations when possible.
"""

import re
from errors import ValidationError


def validate_email(email):
    """
    Validate email format.

    From ERROR_CATALOG.md Section 5.3: Email Format Invalid (Pre-Database)

    Args:
        email: Email string to validate

    Raises:
        ValidationError: If email format is invalid

    Returns:
        True if valid
    """
    if not email:
        raise ValidationError(
            "Validation failed",
            fields={"email": ["Email is required"]}
        )

    # Basic email pattern: something@something.something
    email_pattern = r'^[a-zA-Z0-9._%-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(email_pattern, email):
        raise ValidationError(
            "Validation failed",
            fields={"email": ["Invalid email format"]}
        )

    return True


def validate_username(username):
    """
    Validate username format and length.

    From ERROR_CATALOG.md Sections 5.1, 5.2:
    - Username Too Short: Minimum 3 characters
    - Username Too Long: Maximum 50 characters
    - Format: Lowercase letters, numbers, underscores only

    Args:
        username: Username string to validate

    Raises:
        ValidationError: If username is invalid

    Returns:
        True if valid
    """
    if not username:
        raise ValidationError(
            "Validation failed",
            fields={"username": ["Username is required"]}
        )

    if len(username) < 3:
        raise ValidationError(
            "Validation failed",
            fields={"username": ["Username must be at least 3 characters long"]}
        )

    if len(username) > 50:
        raise ValidationError(
            "Validation failed",
            fields={"username": ["Username must not exceed 50 characters"]}
        )

    # Must be lowercase alphanumeric + underscores
    if not re.match(r'^[a-z0-9_]+$', username):
        raise ValidationError(
            "Validation failed",
            fields={"username": ["Username must contain only lowercase letters, numbers, and underscores"]}
        )

    return True


def validate_post_title(title):
    """
    Validate post title.

    From ERROR_CATALOG.md Sections 5.4, 5.5:
    - Post Title Too Long: Maximum 200 characters
    - Post Title Empty: Cannot be whitespace only

    Args:
        title: Post title string to validate

    Raises:
        ValidationError: If title is invalid

    Returns:
        True if valid
    """
    if not title:
        raise ValidationError(
            "Validation failed",
            fields={"title": ["Title is required"]}
        )

    # Check for whitespace-only title
    if not title.strip():
        raise ValidationError(
            "Validation failed",
            fields={"title": ["Title cannot be empty"]}
        )

    if len(title) > 200:
        raise ValidationError(
            "Validation failed",
            fields={"title": ["Title must not exceed 200 characters"]}
        )

    return True


def validate_slug(slug):
    """
    Validate post slug format.

    From ERROR_CATALOG.md Section 3.3: Invalid Post Slug Format
    - Lowercase letters, numbers, hyphens only

    Args:
        slug: Slug string to validate

    Raises:
        ValidationError: If slug is invalid

    Returns:
        True if valid
    """
    if not slug:
        raise ValidationError(
            "Validation failed",
            fields={"slug": ["Slug is required"]}
        )

    # Must be lowercase alphanumeric + hyphens
    if not re.match(r'^[a-z0-9-]+$', slug):
        raise ValidationError(
            "Validation failed",
            fields={"slug": ["Slug must contain only lowercase letters, numbers, and hyphens"]}
        )

    return True


def validate_comment_content(content):
    """
    Validate comment content.

    From ERROR_CATALOG.md Section 5.6: Comment Content Too Short
    - Cannot be empty

    Args:
        content: Comment content string to validate

    Raises:
        ValidationError: If content is invalid

    Returns:
        True if valid
    """
    if not content:
        raise ValidationError(
            "Validation failed",
            fields={"content": ["Content is required"]}
        )

    if not content.strip():
        raise ValidationError(
            "Validation failed",
            fields={"content": ["Comment content must not be empty"]}
        )

    return True


def validate_post_content(content):
    """
    Validate post content.

    Args:
        content: Post content string to validate

    Raises:
        ValidationError: If content is invalid

    Returns:
        True if valid
    """
    if not content:
        raise ValidationError(
            "Validation failed",
            fields={"content": ["Content is required"]}
        )

    if not content.strip():
        raise ValidationError(
            "Validation failed",
            fields={"content": ["Post content must not be empty"]}
        )

    return True


def validate_tag_name(name):
    """
    Validate tag name format.

    From ERROR_CATALOG.md Section 3.6: Invalid Tag Name Format
    - Lowercase letters, numbers, hyphens only

    Args:
        name: Tag name string to validate

    Raises:
        ValidationError: If name is invalid

    Returns:
        True if valid
    """
    if not name:
        raise ValidationError(
            "Validation failed",
            fields={"name": ["Name is required"]}
        )

    # Must be lowercase alphanumeric + hyphens
    if not re.match(r'^[a-z0-9-]+$', name):
        raise ValidationError(
            "Validation failed",
            fields={"name": ["Tag name must contain only lowercase letters, numbers, and hyphens"]}
        )

    return True


def validate_org_id_match(path_org_id, header_org_id=None, resource_org_id=None):
    """
    Validate multi-tenant organization ID consistency.

    From ERROR_CATALOG.md Section 8: Multi-Tenant Security Errors
    - Section 8.3: Org ID Mismatch in Header vs Path
    - Section 8.4: Creating Resource in Different Organization

    Args:
        path_org_id: Organization ID from URL path
        header_org_id: Organization ID from request header (optional)
        resource_org_id: Organization ID from request body (optional)

    Raises:
        ForbiddenError: If organization IDs don't match
    """
    from errors import ForbiddenError

    # Check header vs path mismatch
    if header_org_id is not None and int(header_org_id) != int(path_org_id):
        raise ForbiddenError(
            "Organization ID mismatch",
            fields={"org_id": [f"Header org_id ({header_org_id}) does not match path org_id ({path_org_id})"]}
        )

    # Check resource creation in different org
    if resource_org_id is not None and int(resource_org_id) != int(path_org_id):
        raise ForbiddenError(
            "Cannot create resource in different organization",
            fields={"org_id": [f"Cannot create resource in organization {resource_org_id} while accessing org {path_org_id}"]}
        )


def validate_view_count(view_count):
    """
    Validate view count is non-negative.

    From ERROR_CATALOG.md Section 3.4: Negative View Count

    Args:
        view_count: View count integer

    Raises:
        ValidationError: If view count is negative

    Returns:
        True if valid
    """
    if view_count is None:
        return True  # Optional field

    try:
        count = int(view_count)
        if count < 0:
            raise ValidationError(
                "Validation failed",
                fields={"view_count": ["View count must be zero or positive"]}
            )
    except (ValueError, TypeError):
        raise ValidationError(
            "Validation failed",
            fields={"view_count": ["View count must be a valid integer"]}
        )

    return True


def validate_comment_status(status):
    """
    Validate comment status value.

    From ERROR_CATALOG.md Section 3.5: Invalid Comment Status

    Args:
        status: Comment status string

    Raises:
        ValidationError: If status is invalid

    Returns:
        True if valid
    """
    if not status:
        return True  # Optional field, defaults to 'pending'

    valid_statuses = ['pending', 'approved', 'spam']

    if status not in valid_statuses:
        raise ValidationError(
            "Validation failed",
            fields={"status": [f"Status must be one of: {', '.join(valid_statuses)}"]}
        )

    return True
