"""
Authentication and Authorization Middleware
Implements multi-tenant security validation as per API specification.
"""

from functools import wraps
from flask import request, jsonify
from sqlalchemy.orm import Session


# Simulated API key to org mapping (in production, use database)
API_KEY_TO_ORG = {
    'test-api-key-org-1': 1,
    'test-api-key-org-2': 2,
    'test-api-key-org-3': 3,
}


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


class AuthorizationError(Exception):
    """Raised when org_id validation fails."""
    pass


def authenticate_request():
    """
    Authenticate request using X-API-Key header.

    Returns:
        int: Organization ID associated with API key

    Raises:
        AuthenticationError: If API key is missing or invalid
    """
    api_key = request.headers.get('X-API-Key')

    if not api_key:
        raise AuthenticationError('Missing X-API-Key header')

    org_id = API_KEY_TO_ORG.get(api_key)
    if org_id is None:
        raise AuthenticationError('Invalid API key')

    return org_id


def validate_org_access(request_org_id, authenticated_org_id):
    """
    Validate that request org_id matches authenticated org_id.

    This is CRITICAL for multi-tenant security. Every endpoint MUST call this.

    Args:
        request_org_id: org_id from URL path
        authenticated_org_id: org_id from authenticated session

    Raises:
        AuthorizationError: If org_id doesn't match
    """
    if request_org_id != authenticated_org_id:
        raise AuthorizationError('Access denied to this organization')


def require_auth(f):
    """
    Decorator to require authentication and org validation.

    Usage:
        @require_auth
        def get(self, org_id):
            # org_id is already validated
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Authenticate request
            authenticated_org_id = authenticate_request()

            # Extract org_id from kwargs (URL path parameter)
            request_org_id = kwargs.get('org_id')

            if request_org_id is not None:
                # Validate org access
                validate_org_access(request_org_id, authenticated_org_id)

            # Store authenticated_org_id in kwargs for use in endpoint
            kwargs['authenticated_org_id'] = authenticated_org_id

            return f(*args, **kwargs)

        except AuthenticationError as e:
            return jsonify({
                'error': 'Authentication Failed',
                'message': str(e)
            }), 401

        except AuthorizationError as e:
            return jsonify({
                'error': 'Forbidden',
                'message': str(e)
            }), 403

    return decorated_function


def handle_errors(app):
    """
    Register error handlers for the Flask app.

    Args:
        app: Flask application instance
    """

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad Request',
            'message': str(error)
        }), 400

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'Forbidden',
            'message': 'Access denied to this organization'
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not Found',
            'message': str(error)
        }), 404

    @app.errorhandler(409)
    def conflict(error):
        return jsonify({
            'error': 'Conflict',
            'message': str(error)
        }), 409

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }), 500
