"""
Comprehensive Error Handling for REST API

METHOD 1: IMMEDIATE IMPLEMENTATION
====================================
This module provides comprehensive error handling classes and utilities
for handling database constraints, validation errors, and edge cases.

Features:
- Custom exception classes for different error types
- Consistent JSON error response format
- Request ID tracking for debugging
- Field-specific error messages
- HTTP status code compliance
"""

from flask import jsonify
from sqlalchemy.exc import IntegrityError, DataError
from datetime import datetime
import uuid
import re


# ============================================================================
# Base Error Classes
# ============================================================================


class APIError(Exception):
    """Base API error class with consistent response format."""

    status_code = 500

    def __init__(self, message, status_code=None, payload=None):
        """
        Initialize API error.

        Args:
            message: Human-readable error message
            status_code: HTTP status code (optional override)
            payload: Additional error details (e.g., field errors)
        """
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.payload = payload or {}

    def to_dict(self):
        """
        Convert error to JSON response format.

        Returns:
            Dictionary with error details in standard format
        """
        error_dict = {
            "error": {
                "type": self.__class__.__name__,
                "message": self.message,
                "status_code": self.status_code,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "request_id": str(uuid.uuid4())
            }
        }

        if self.payload:
            error_dict["error"]["fields"] = self.payload

        return error_dict


class ValidationError(APIError):
    """400 Bad Request - Validation errors."""
    status_code = 400


class NotFoundError(APIError):
    """404 Not Found - Resource not found."""
    status_code = 404


class ForbiddenError(APIError):
    """403 Forbidden - Access denied (multi-tenant violations)."""
    status_code = 403


class ConflictError(APIError):
    """409 Conflict - Unique constraint violations."""
    status_code = 409


class UnprocessableEntityError(APIError):
    """422 Unprocessable Entity - Business rule violations."""
    status_code = 422


class InternalServerError(APIError):
    """500 Internal Server Error - Unexpected errors."""
    status_code = 500


# ============================================================================
# Error Parsing Utilities
# ============================================================================


def extract_field_from_unique_error(error_msg):
    """
    Extract field name from UNIQUE constraint error.

    Example: "UNIQUE constraint failed: users.email" -> "email"
    """
    match = re.search(r'UNIQUE constraint failed: \w+\.(\w+)', error_msg)
    if match:
        return match.group(1)
    return "field"


def extract_field_from_foreign_key_error(error_msg):
    """
    Extract field name from FOREIGN KEY constraint error.

    Returns generic message as SQLite doesn't specify field in FK errors.
    """
    return "foreign_key"


def extract_constraint_from_check_error(error_msg):
    """
    Extract constraint name from CHECK constraint error.

    Example: "CHECK constraint failed: check_email_format" -> "check_email_format"
    """
    match = re.search(r'CHECK constraint failed: (\w+)', error_msg)
    if match:
        return match.group(1)
    return "check_constraint"


def extract_field_from_not_null_error(error_msg):
    """
    Extract field name from NOT NULL constraint error.

    Example: "NOT NULL constraint failed: users.username" -> "username"
    """
    match = re.search(r'NOT NULL constraint failed: \w+\.(\w+)', error_msg)
    if match:
        return match.group(1)
    return "field"


def parse_check_constraint_to_field(constraint_name):
    """
    Map check constraint names to field names for better error messages.

    Args:
        constraint_name: Name of the check constraint

    Returns:
        Field name and user-friendly message
    """
    constraint_map = {
        "check_username_format": ("username", "Username must be lowercase alphanumeric with underscores only"),
        "check_email_format": ("email", "Email format is invalid (must be like user@example.com)"),
        "check_slug_format": ("slug", "Slug must be lowercase alphanumeric with hyphens only"),
        "check_tag_slug_format": ("slug", "Tag slug must be lowercase alphanumeric with hyphens only"),
        "check_view_count_non_negative": ("view_count", "View count cannot be negative"),
    }

    return constraint_map.get(constraint_name, ("field", "Constraint validation failed"))


# ============================================================================
# Error Handlers (for use with Flask @app.errorhandler)
# ============================================================================


def handle_integrity_error(error):
    """
    Handle SQLAlchemy IntegrityError with specific error types.

    Handles:
    - UNIQUE constraint violations (409 Conflict)
    - FOREIGN KEY violations (400 Bad Request)
    - CHECK constraint violations (400 Bad Request)
    - NOT NULL violations (400 Bad Request)

    Args:
        error: SQLAlchemy IntegrityError instance

    Returns:
        Tuple of (error_dict, status_code)
    """
    error_msg = str(error.orig)

    # UNIQUE constraint violation -> 409 Conflict
    if "UNIQUE constraint failed" in error_msg:
        field = extract_field_from_unique_error(error_msg)
        return ConflictError(
            f"Duplicate {field}",
            payload={field: [f"{field.capitalize()} already exists"]}
        ).to_dict(), 409

    # FOREIGN KEY violation -> 400 Bad Request
    elif "FOREIGN KEY constraint failed" in error_msg:
        return ValidationError(
            "Invalid foreign key reference",
            payload={"reference": ["Referenced resource does not exist"]}
        ).to_dict(), 400

    # CHECK constraint violation -> 400 Bad Request
    elif "CHECK constraint failed" in error_msg:
        constraint = extract_constraint_from_check_error(error_msg)
        field, message = parse_check_constraint_to_field(constraint)
        return ValidationError(
            f"Validation failed: {field}",
            payload={field: [message]}
        ).to_dict(), 400

    # NOT NULL violation -> 400 Bad Request
    elif "NOT NULL constraint failed" in error_msg:
        field = extract_field_from_not_null_error(error_msg)
        return ValidationError(
            f"Missing required field: {field}",
            payload={field: [f"{field.capitalize()} is required"]}
        ).to_dict(), 400

    # Unknown integrity error -> 500 Internal Server Error
    else:
        return InternalServerError(
            "Database integrity error",
            payload={"detail": [str(error_msg)]}
        ).to_dict(), 500


def handle_api_error(error):
    """
    Handle custom APIError exceptions.

    Args:
        error: APIError instance

    Returns:
        Tuple of (error_dict, status_code)
    """
    return error.to_dict(), error.status_code


def handle_data_error(error):
    """
    Handle SQLAlchemy DataError (e.g., type mismatches).

    Args:
        error: SQLAlchemy DataError instance

    Returns:
        Tuple of (error_dict, status_code)
    """
    return ValidationError(
        "Invalid data type or format",
        payload={"detail": [str(error.orig)]}
    ).to_dict(), 400


def handle_generic_exception(error):
    """
    Handle unexpected exceptions.

    Args:
        error: Exception instance

    Returns:
        Tuple of (error_dict, status_code)
    """
    return InternalServerError(
        "An unexpected error occurred",
        payload={"detail": [str(error)]}
    ).to_dict(), 500


# ============================================================================
# Helper Functions
# ============================================================================


def api_abort(status_code, message, fields=None):
    """
    Abort request with consistent error format.

    Args:
        status_code: HTTP status code
        message: Error message
        fields: Optional field-specific errors

    Raises:
        Appropriate APIError subclass
    """
    error_classes = {
        400: ValidationError,
        403: ForbiddenError,
        404: NotFoundError,
        409: ConflictError,
        422: UnprocessableEntityError,
        500: InternalServerError,
    }

    error_class = error_classes.get(status_code, APIError)
    raise error_class(message, payload=fields)
