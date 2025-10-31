"""
Authentication and authorization middleware for REST API.

Provides multi-tenant security through org_id validation and
simple API key-based authentication.
"""

from functools import wraps
from flask import request, jsonify, g
from sqlalchemy.orm import Session
from typing import Optional, Tuple


# Simple API key store (in production, use proper auth service)
VALID_API_KEYS = {
    'test-api-key-1': {'org_id': 1, 'name': 'Test Org 1'},
    'test-api-key-2': {'org_id': 2, 'name': 'Test Org 2'},
    'admin-api-key': {'org_id': None, 'name': 'Admin', 'is_admin': True}
}


def validate_api_key(api_key: str) -> Optional[dict]:
    """Validate API key and return associated org data."""
    return VALID_API_KEYS.get(api_key)


def get_api_key_from_request() -> Optional[str]:
    """Extract API key from request headers."""
    # Check Authorization header (Bearer token)
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]

    # Check X-API-Key header
    return request.headers.get('X-API-Key')


def authenticate_request() -> Tuple[bool, Optional[dict], Optional[str]]:
    """
    Authenticate the current request.

    Returns:
        (is_authenticated, org_data, error_message)
    """
    api_key = get_api_key_from_request()

    if not api_key:
        return False, None, "API key required. Provide via Authorization: Bearer <key> or X-API-Key header"

    org_data = validate_api_key(api_key)
    if not org_data:
        return False, None, "Invalid API key"

    return True, org_data, None


def require_auth(f):
    """Decorator to require authentication for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        is_authenticated, org_data, error_msg = authenticate_request()

        if not is_authenticated:
            return {
                'error': 'Unauthorized',
                'message': error_msg
            }, 401

        # Store org data in request context
        g.org_data = org_data
        g.authenticated_org_id = org_data.get('org_id')
        g.is_admin = org_data.get('is_admin', False)

        return f(*args, **kwargs)

    return decorated_function


def validate_org_access(requested_org_id: int) -> Tuple[bool, Optional[str]]:
    """
    Validate that the authenticated user can access the requested org.

    Returns:
        (is_authorized, error_message)
    """
    if not hasattr(g, 'org_data'):
        return False, "Not authenticated"

    # Admin can access any org
    if g.is_admin:
        return True, None

    # Regular users can only access their own org
    if g.authenticated_org_id != requested_org_id:
        return False, f"Access denied. You can only access org_id {g.authenticated_org_id}"

    return True, None


def require_org_access(f):
    """Decorator to validate org_id access for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Extract org_id from route parameters
        org_id = kwargs.get('org_id')

        if org_id is None:
            return {
                'error': 'Bad Request',
                'message': 'org_id is required'
            }, 400

        # Validate access
        is_authorized, error_msg = validate_org_access(org_id)

        if not is_authorized:
            return {
                'error': 'Forbidden',
                'message': error_msg
            }, 403

        return f(*args, **kwargs)

    return decorated_function


def combined_auth(f):
    """Combined decorator for authentication and org validation."""
    @wraps(f)
    @require_auth
    @require_org_access
    def decorated_function(*args, **kwargs):
        return f(*args, **kwargs)

    return decorated_function
