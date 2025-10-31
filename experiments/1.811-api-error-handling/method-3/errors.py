"""
Custom Error Handling for REST API

METHOD 3: PURE TDD - GREEN PHASE
=================================
This code is written AFTER tests to make them pass.
Implements comprehensive error handling based on test requirements.

Error Categories:
1. Database Constraint Violations
2. Validation Errors
3. Resource Not Found
4. Transaction Rollbacks
5. Consistent Error Response Format
"""

from flask import jsonify
from werkzeug.exceptions import HTTPException
from datetime import datetime
import uuid
import re


# ============================================================================
# TDD PHASE 2: ERROR CLASSES IMPLEMENTED TO PASS TESTS (GREEN)
# ============================================================================


class APIError(Exception):
    """
    Base API error class with consistent response format.

    GREEN Phase: Implements test requirement for structured error responses.
    """
    status_code = 500

    def __init__(self, message, status_code=None, fields=None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.fields = fields or {}

    def to_dict(self):
        """
        Convert error to JSON response format.

        GREEN Phase: Matches test expectations for error structure.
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

        if self.fields:
            error_dict["error"]["fields"] = self.fields

        return error_dict


class ValidationError(APIError):
    """400 Bad Request - Validation failure."""
    status_code = 400


class NotFoundError(APIError):
    """404 Not Found - Resource does not exist."""
    status_code = 404


class ConflictError(APIError):
    """409 Conflict - Resource conflict (e.g., duplicate)."""
    status_code = 409


class ForbiddenError(APIError):
    """403 Forbidden - Access denied."""
    status_code = 403


class UnprocessableEntityError(APIError):
    """422 Unprocessable Entity - Business rule violation."""
    status_code = 422


class InternalServerError(APIError):
    """500 Internal Server Error - Unexpected error."""
    status_code = 500


# ============================================================================
# ERROR HANDLER FUNCTIONS
# ============================================================================


def extract_field_from_constraint_error(error_msg):
    """
    Extract field name from SQLite constraint error message.

    GREEN Phase: Implements test requirement for field-specific errors.

    Examples:
        "UNIQUE constraint failed: users.username" -> "username"
        "FOREIGN KEY constraint failed" -> None
    """
    # Match pattern: "constraint_type constraint failed: table.field"
    match = re.search(r'constraint failed: \w+\.(\w+)', error_msg, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def extract_constraint_name(error_msg):
    """
    Extract constraint name from CHECK constraint error.

    Examples:
        "CHECK constraint failed: check_email_format" -> "email format"
    """
    match = re.search(r'CHECK constraint failed: check_(\w+)', error_msg, re.IGNORECASE)
    if match:
        constraint = match.group(1)
        # Convert snake_case to readable format
        return constraint.replace('_', ' ')
    return "validation"


def handle_integrity_error(error):
    """
    Handle SQLAlchemy IntegrityError with specific error types.

    GREEN Phase: Implements test requirements for constraint violations.

    Returns tuple: (error_dict, status_code)
    """
    from sqlalchemy.exc import IntegrityError

    error_msg = str(error.orig)

    # UNIQUE constraint violations -> 409 Conflict
    if "UNIQUE constraint failed" in error_msg:
        field = extract_field_from_constraint_error(error_msg)
        if field:
            return ConflictError(
                f"Duplicate {field}",
                fields={field: [f"{field.capitalize()} already exists"]}
            ).to_dict(), 409
        else:
            return ConflictError("Duplicate resource").to_dict(), 409

    # FOREIGN KEY violations -> 400 Bad Request
    elif "FOREIGN KEY constraint failed" in error_msg:
        return ValidationError(
            "Invalid foreign key reference",
            fields={"reference": ["Referenced resource does not exist"]}
        ).to_dict(), 400

    # CHECK constraint violations -> 400 Bad Request
    elif "CHECK constraint failed" in error_msg:
        constraint = extract_constraint_name(error_msg)
        field = extract_field_from_constraint_error(error_msg) or constraint.split()[0]

        return ValidationError(
            f"Validation failed: {constraint}",
            fields={field: [f"{constraint.capitalize()} validation failed"]}
        ).to_dict(), 400

    # NOT NULL violations -> 400 Bad Request
    elif "NOT NULL constraint failed" in error_msg:
        field = extract_field_from_constraint_error(error_msg)
        if field:
            return ValidationError(
                f"Missing required field: {field}",
                fields={field: ["This field is required"]}
            ).to_dict(), 400
        else:
            return ValidationError("Missing required fields").to_dict(), 400

    # Generic integrity error -> 500
    else:
        return InternalServerError("Database error").to_dict(), 500


def register_error_handlers(app):
    """
    Register all error handlers with Flask app.

    GREEN Phase: Implements comprehensive error handling for tests.
    """
    from sqlalchemy.exc import IntegrityError

    # Custom API errors
    @app.errorhandler(APIError)
    def handle_api_error(error):
        """Handle custom API errors."""
        response = error.to_dict()
        return jsonify(response), error.status_code

    # SQLAlchemy IntegrityError
    @app.errorhandler(IntegrityError)
    def handle_db_integrity_error(error):
        """Handle database integrity constraint violations."""
        app.db.rollback()  # Always rollback on integrity error
        error_dict, status_code = handle_integrity_error(error)
        return jsonify(error_dict), status_code

    # HTTP exceptions
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle all HTTP exceptions with consistent format."""
        # Map HTTP error to APIError type
        error_type_map = {
            400: ValidationError,
            403: ForbiddenError,
            404: NotFoundError,
            405: ValidationError,
            409: ConflictError,
            422: UnprocessableEntityError,
            500: InternalServerError
        }

        error_class = error_type_map.get(error.code, APIError)
        api_error = error_class(
            error.description if error.description else str(error)
        )

        return jsonify(api_error.to_dict()), error.code

    # Generic exceptions
    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        """Handle unexpected exceptions."""
        app.logger.error(f"Unexpected error: {str(error)}")
        app.db.rollback()  # Rollback any pending transaction

        api_error = InternalServerError("An unexpected error occurred")
        return jsonify(api_error.to_dict()), 500


def api_abort(status_code, message, fields=None):
    """
    Abort request with custom APIError.

    GREEN Phase: Helper function for raising errors in resources.

    Args:
        status_code: HTTP status code
        message: Error message
        fields: Optional field-specific errors dict
    """
    error_class_map = {
        400: ValidationError,
        403: ForbiddenError,
        404: NotFoundError,
        409: ConflictError,
        422: UnprocessableEntityError,
        500: InternalServerError
    }

    error_class = error_class_map.get(status_code, APIError)
    raise error_class(message, fields=fields)
