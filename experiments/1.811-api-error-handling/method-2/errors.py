"""
Custom error handling for REST API.

Specification-Driven Development (Method 2):
All error classes and handling follow ERROR_CATALOG.md specification.

This module implements comprehensive error handling with:
- Consistent JSON error response format
- Field-specific error messages
- Request ID tracking
- HTTP status code compliance
"""

from flask import jsonify
from datetime import datetime
import uuid
import re


class APIError(Exception):
    """
    Base API error class.

    All custom errors inherit from this class and follow the standard
    error response format defined in ERROR_CATALOG.md.
    """
    status_code = 500

    def __init__(self, message, status_code=None, fields=None):
        """
        Initialize API error.

        Args:
            message: High-level error description
            status_code: HTTP status code (optional, uses class default)
            fields: Dict of field-specific errors (optional)
        """
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.fields = fields or {}

    def to_dict(self):
        """
        Convert error to JSON response format.

        Returns error dict following ERROR_CATALOG.md specification:
        {
            "error": {
                "type": "ErrorClassName",
                "message": "...",
                "status_code": 400,
                "fields": {...},
                "timestamp": "2025-11-01T10:30:00.000Z",
                "request_id": "uuid-v4"
            }
        }
        """
        return {
            "error": {
                "type": self.__class__.__name__,
                "message": self.message,
                "status_code": self.status_code,
                "fields": self.fields,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "request_id": str(uuid.uuid4())
            }
        }


class ValidationError(APIError):
    """
    Validation error (HTTP 400 Bad Request).

    Used for:
    - Format validation errors
    - Missing required fields
    - Type errors
    - Foreign key constraint violations
    - Check constraint violations
    - Not null violations
    """
    status_code = 400


class NotFoundError(APIError):
    """
    Resource not found error (HTTP 404 Not Found).

    Used for:
    - User/Post/Comment/Tag not found
    - Invalid endpoints
    - Cross-org access (security: return 404 instead of 403)
    """
    status_code = 404


class ConflictError(APIError):
    """
    Conflict error (HTTP 409 Conflict).

    Used for:
    - Unique constraint violations (duplicate username, email, slug)
    - Concurrent modification conflicts
    """
    status_code = 409


class ForbiddenError(APIError):
    """
    Forbidden error (HTTP 403 Forbidden).

    Used for:
    - Organization ID mismatch (header vs path)
    - Creating resource in different organization
    """
    status_code = 403


class UnprocessableEntityError(APIError):
    """
    Unprocessable entity error (HTTP 422).

    Used for:
    - Business rule violations
    - Cannot publish empty post
    - Cannot comment on draft post
    - Cannot delete post with comments
    - Cannot delete user with posts/comments
    """
    status_code = 422


class InternalServerError(APIError):
    """
    Internal server error (HTTP 500).

    Used for:
    - Transaction rollback errors
    - Database connection lost
    - Unexpected errors
    """
    status_code = 500


class MethodNotAllowedError(APIError):
    """
    Method not allowed error (HTTP 405).

    Used for:
    - Wrong HTTP method on endpoint
    """
    status_code = 405


class UnsupportedMediaTypeError(APIError):
    """
    Unsupported media type error (HTTP 415).

    Used for:
    - Non-JSON content type
    """
    status_code = 415


class RequestTimeoutError(APIError):
    """
    Request timeout error (HTTP 408).

    Used for:
    - Long-running queries exceeding timeout
    """
    status_code = 408


# ============================================================================
# Error Parser Utilities
# ============================================================================

def parse_integrity_error(error):
    """
    Parse SQLAlchemy IntegrityError and return appropriate APIError.

    This function implements the error parsing logic from ERROR_CATALOG.md
    Section 2: Database Constraint Violations.

    Args:
        error: SQLAlchemy IntegrityError

    Returns:
        Tuple of (error_dict, status_code) ready for Flask response
    """
    error_msg = str(error.orig)

    # UNIQUE constraint violations -> 409 Conflict
    if "UNIQUE constraint failed" in error_msg:
        field = extract_field_from_constraint(error_msg, "UNIQUE constraint failed: ")

        # Map field names to user-friendly messages
        field_messages = {
            "users.username": ("username", "Username already exists", "Username '{}' is already taken"),
            "users.email": ("email", "Email already exists", "Email '{}' is already registered"),
            "posts.slug": ("slug", "Post slug already exists", "Slug '{}' is already in use"),
            "tags.name": ("name", "Tag name already exists", "Tag '{}' already exists"),
        }

        for db_field, (field_name, message, template) in field_messages.items():
            if db_field in error_msg:
                return ConflictError(
                    message,
                    fields={field_name: [template.format(field_name)]}
                ).to_dict(), 409

        # Generic unique constraint
        return ConflictError(
            "Duplicate value",
            fields={field: [f"{field.capitalize()} already exists"]}
        ).to_dict(), 409

    # FOREIGN KEY constraint violations -> 400 Bad Request
    elif "FOREIGN KEY constraint failed" in error_msg:
        return ValidationError(
            "Invalid foreign key reference",
            fields={"reference": ["Referenced resource does not exist"]}
        ).to_dict(), 400

    # CHECK constraint violations -> 400 Bad Request
    elif "CHECK constraint failed" in error_msg:
        constraint = extract_constraint_name(error_msg)

        # Map constraint names to user-friendly messages
        constraint_messages = {
            "check_username_format": ("username", "Username format validation failed",
                                     "Username must contain only lowercase letters, numbers, and underscores"),
            "check_email_format": ("email", "Email format validation failed",
                                  "Email must be in valid format (e.g., user@domain.com)"),
            "check_slug_format": ("slug", "Slug format validation failed",
                                 "Slug must contain only lowercase letters, numbers, and hyphens"),
            "check_view_count_positive": ("view_count", "View count validation failed",
                                         "View count must be zero or positive"),
            "check_comment_status": ("status", "Comment status validation failed",
                                    "Status must be one of: pending, approved, spam"),
            "check_tag_name_format": ("name", "Tag name format validation failed",
                                     "Tag name must contain only lowercase letters, numbers, and hyphens"),
        }

        for constraint_name, (field, message, detail) in constraint_messages.items():
            if constraint_name in error_msg:
                return ValidationError(
                    message,
                    fields={field: [detail]}
                ).to_dict(), 400

        # Generic check constraint
        return ValidationError(
            f"Constraint violation: {constraint}",
            fields={constraint: [f"{constraint} validation failed"]}
        ).to_dict(), 400

    # NOT NULL constraint violations -> 400 Bad Request
    elif "NOT NULL constraint failed" in error_msg:
        field = extract_field_from_constraint(error_msg, "NOT NULL constraint failed: ")

        # Map field names to user-friendly messages
        field_messages = {
            "users.username": ("username", "Username is required"),
            "users.email": ("email", "Email is required"),
            "posts.title": ("title", "Title is required"),
            "posts.content": ("content", "Content is required"),
            "comments.content": ("content", "Content is required"),
        }

        for db_field, (field_name, message) in field_messages.items():
            if db_field in error_msg:
                return ValidationError(
                    "Missing required field",
                    fields={field_name: [message]}
                ).to_dict(), 400

        # Generic not null
        simple_field = field.split('.')[-1] if '.' in field else field
        return ValidationError(
            "Missing required field",
            fields={simple_field: [f"{simple_field.capitalize()} is required"]}
        ).to_dict(), 400

    # Unknown integrity error -> 500
    else:
        return InternalServerError(
            "Database error",
            fields={"database": ["An unexpected database error occurred"]}
        ).to_dict(), 500


def extract_field_from_constraint(error_msg, prefix):
    """
    Extract field name from constraint error message.

    Args:
        error_msg: Error message containing constraint info
        prefix: Constraint type prefix (e.g., "UNIQUE constraint failed: ")

    Returns:
        Field name (e.g., "username" from "users.username")
    """
    match = re.search(rf"{re.escape(prefix)}(\S+)", error_msg)
    if match:
        full_field = match.group(1)
        # Extract simple field name (e.g., "username" from "users.username")
        if '.' in full_field:
            return full_field.split('.')[-1]
        return full_field
    return "field"


def extract_constraint_name(error_msg):
    """
    Extract constraint name from CHECK constraint error.

    Args:
        error_msg: Error message containing constraint name

    Returns:
        Constraint name or "constraint" if not found
    """
    match = re.search(r"CHECK constraint failed: (\w+)", error_msg)
    if match:
        return match.group(1)
    return "constraint"


# ============================================================================
# Legacy compatibility (for existing code)
# ============================================================================

def api_abort(status_code, message):
    """
    Legacy abort function for backward compatibility.

    This function is maintained for compatibility with existing code
    but new code should use the error classes directly.
    """
    error_classes = {
        400: ValidationError,
        403: ForbiddenError,
        404: NotFoundError,
        405: MethodNotAllowedError,
        409: ConflictError,
        422: UnprocessableEntityError,
        500: InternalServerError,
    }

    error_class = error_classes.get(status_code, APIError)
    raise error_class(message, status_code=status_code)
