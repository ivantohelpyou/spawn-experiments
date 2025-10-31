"""
Custom error handling for REST API - Method 4 (Adaptive TDD)

ERROR RISK ASSESSMENT IMPLEMENTATION:
=====================================
This module implements comprehensive error handling based on risk assessment:
- CRITICAL: Multi-tenant violations, transaction rollbacks
- HIGH: Constraint violations, business rules
- MEDIUM: Format validation, not found errors
- LOW: Error message formatting
"""

from flask import jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import uuid
import re


class APIError(Exception):
    """
    Base API error class.

    Provides consistent error response format across all error types.
    """
    status_code = 500

    def __init__(self, message, status_code=None, fields=None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.fields = fields

    def to_dict(self):
        """
        Convert error to JSON response format.

        Returns consistent format:
        {
            "error": {
                "type": "ErrorClassName",
                "message": "Descriptive message",
                "status_code": 400,
                "fields": {...},  # Optional
                "timestamp": "2025-10-31T...",
                "request_id": "uuid"
            }
        }
        """
        rv = {
            "error": {
                "type": self.__class__.__name__,
                "message": self.message,
                "status_code": self.status_code,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "request_id": str(uuid.uuid4())
            }
        }
        if self.fields:
            rv["error"]["fields"] = self.fields
        return rv


class ValidationError(APIError):
    """
    400 Bad Request - Validation failures.

    Used for:
    - Format validation errors
    - Missing required fields
    - Invalid data types
    """
    status_code = 400


class ForbiddenError(APIError):
    """
    403 Forbidden - Authorization failures.

    Used for:
    - Multi-tenant violations (cross-org access attempts)
    - Insufficient permissions
    """
    status_code = 403


class NotFoundError(APIError):
    """
    404 Not Found - Resource not found.

    Used for:
    - Non-existent resources
    - Cross-org resources (return 404, not 403 to avoid info leakage)
    """
    status_code = 404


class ConflictError(APIError):
    """
    409 Conflict - Resource conflict.

    Used for:
    - Unique constraint violations
    - Concurrent modification conflicts
    """
    status_code = 409


class UnprocessableEntityError(APIError):
    """
    422 Unprocessable Entity - Business rule violations.

    Used for:
    - Cannot publish empty post
    - Cannot comment on draft post
    - Cannot delete post with comments
    """
    status_code = 422


class InternalServerError(APIError):
    """
    500 Internal Server Error - Unexpected errors.

    Used for:
    - Transaction rollback failures
    - Unexpected database errors
    - System failures
    """
    status_code = 500


def api_abort(status_code, message):
    """
    Abort with consistent error format.

    Compatible with existing baseline API error handling.
    """
    from werkzeug.exceptions import abort as werkzeug_abort

    error_names = {
        400: 'Bad Request',
        403: 'Forbidden',
        404: 'Not Found',
        405: 'Method Not Allowed',
        409: 'Conflict',
        422: 'Unprocessable Entity',
        500: 'Internal Server Error'
    }

    error_name = error_names.get(status_code, 'Error')

    # Create response with our format
    response_data = {
        'error': error_name,
        'message': message
    }

    # Use Flask-RESTful's error format but with our custom fields
    class CustomHTTPException(HTTPException):
        def __init__(self, response_data, status_code, message):
            super().__init__(description=message)
            self.code = status_code
            self.data = response_data
            self.description = message  # Ensure description is set

        def get_body(self, environ=None):
            return jsonify(self.data).get_data()

        def get_headers(self, environ=None):
            return [('Content-Type', 'application/json')]

    error = CustomHTTPException(response_data, status_code, message)
    raise error


def register_error_handlers(app):
    """
    Register comprehensive error handlers.

    CRITICAL ERROR HANDLERS (implemented first):
    - IntegrityError (database constraints)
    - Multi-tenant violations

    HIGH ERROR HANDLERS:
    - Unique constraint violations
    - Foreign key violations
    - Business rule violations

    MEDIUM ERROR HANDLERS:
    - HTTP exceptions
    - Not found errors

    LOW ERROR HANDLERS:
    - Generic exception handler
    """

    @app.errorhandler(APIError)
    def handle_api_error(error):
        """Handle custom API errors."""
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        """
        Handle SQLAlchemy IntegrityError.

        CRITICAL/HIGH RISK: Parse error to provide helpful messages.

        Handles:
        - UNIQUE constraint violations → 409 Conflict
        - FOREIGN KEY violations → 400 Bad Request
        - CHECK constraint violations → 400 Bad Request
        - NOT NULL violations → 400 Bad Request
        """
        from app import db
        db.rollback()

        error_msg = str(error.orig)

        # UNIQUE constraint violations (HIGH RISK)
        if "UNIQUE constraint failed" in error_msg:
            # Extract field name from error message
            # Format: "UNIQUE constraint failed: users.username"
            match = re.search(r'UNIQUE constraint failed: \w+\.(\w+)', error_msg)
            if match:
                field = match.group(1)
                return ConflictError(
                    f"Duplicate {field}",
                    fields={field: [f"This {field} already exists"]}
                ).to_dict(), 409
            else:
                return ConflictError("Duplicate entry").to_dict(), 409

        # FOREIGN KEY constraint violations (HIGH RISK)
        elif "FOREIGN KEY constraint failed" in error_msg:
            return ValidationError(
                "Invalid foreign key reference - referenced resource does not exist",
                fields={"reference": ["Referenced resource does not exist"]}
            ).to_dict(), 400

        # CHECK constraint violations (HIGH RISK)
        elif "CHECK constraint failed" in error_msg:
            # Extract constraint name
            match = re.search(r'CHECK constraint failed: (\w+)', error_msg)
            if match:
                constraint = match.group(1)
                return ValidationError(
                    f"Constraint violation: {constraint}",
                    fields={constraint: [f"Validation failed for {constraint}"]}
                ).to_dict(), 400
            else:
                return ValidationError("Constraint violation").to_dict(), 400

        # NOT NULL constraint violations (HIGH RISK)
        elif "NOT NULL constraint failed" in error_msg:
            match = re.search(r'NOT NULL constraint failed: \w+\.(\w+)', error_msg)
            if match:
                field = match.group(1)
                return ValidationError(
                    f"Missing required field: {field}",
                    fields={field: [f"{field} is required"]}
                ).to_dict(), 400
            else:
                return ValidationError("Missing required field").to_dict(), 400

        # Unknown integrity error
        else:
            return InternalServerError("Database integrity error").to_dict(), 500

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """
        Handle all HTTP exceptions with consistent format.

        MEDIUM RISK: Consistent error formatting.
        """
        response = {
            'error': {
                'type': error.name,
                'message': error.description if error.description else str(error),
                'status_code': error.code,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }
        return jsonify(response), error.code

    @app.errorhandler(404)
    def not_found(error):
        """
        Handle 404 Not Found errors.

        MEDIUM RISK: Clear error messages.
        """
        return jsonify({
            'error': {
                'type': 'NotFound',
                'message': str(error.description) if hasattr(error, 'description') else 'Resource not found',
                'status_code': 404,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 404

    @app.errorhandler(400)
    def bad_request(error):
        """
        Handle 400 Bad Request errors.

        MEDIUM/HIGH RISK: Validation errors.
        """
        return jsonify({
            'error': {
                'type': 'BadRequest',
                'message': str(error.description) if hasattr(error, 'description') else 'Bad request',
                'status_code': 400,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 400

    @app.errorhandler(403)
    def forbidden(error):
        """
        Handle 403 Forbidden errors.

        CRITICAL RISK: Multi-tenant violations.
        """
        return jsonify({
            'error': {
                'type': 'Forbidden',
                'message': str(error.description) if hasattr(error, 'description') else 'Access denied',
                'status_code': 403,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 403

    @app.errorhandler(409)
    def conflict(error):
        """
        Handle 409 Conflict errors.

        HIGH RISK: Duplicate data.
        """
        return jsonify({
            'error': {
                'type': 'Conflict',
                'message': str(error.description) if hasattr(error, 'description') else 'Resource conflict',
                'status_code': 409,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 409

    @app.errorhandler(422)
    def unprocessable_entity(error):
        """
        Handle 422 Unprocessable Entity errors.

        HIGH RISK: Business rule violations.
        """
        return jsonify({
            'error': {
                'type': 'UnprocessableEntity',
                'message': str(error.description) if hasattr(error, 'description') else 'Unprocessable entity',
                'status_code': 422,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 422

    @app.errorhandler(500)
    def internal_error(error):
        """
        Handle 500 Internal Server Error.

        CRITICAL RISK: System failures, transaction rollbacks.
        """
        return jsonify({
            'error': {
                'type': 'InternalServerError',
                'message': 'An unexpected error occurred',
                'status_code': 500,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        """
        Handle unexpected exceptions.

        LOW RISK: Catch-all for unknown errors.
        """
        # Log the error for debugging
        app.logger.error(f"Unexpected error: {str(error)}")

        return jsonify({
            'error': {
                'type': 'InternalServerError',
                'message': 'An unexpected error occurred',
                'status_code': 500,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'request_id': str(uuid.uuid4())
            }
        }), 500
