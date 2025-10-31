"""
CRITICAL RISK - Authentication and Multi-Tenant Security Middleware
Implemented AFTER tests to ensure security requirements are met.

RISK ASSESSMENT:
- Cross-org data leak = CATASTROPHIC
- Tests written FIRST to prove security before implementation
"""

from functools import wraps
from flask import request, current_app
from models import Organization


def require_org_auth(f):
    """
    CRITICAL: Require valid org_id authentication for all API endpoints.

    Security checks:
    1. X-Org-ID header must be present
    2. X-Org-ID must be valid integer
    3. Organization must exist
    4. org_id in URL path must match X-Org-ID header
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check 1: X-Org-ID header must be present
        org_id_header = request.headers.get('X-Org-ID')
        if not org_id_header:
            return ({
                'error': 'Unauthorized',
                'message': 'X-Org-ID header is required'
            }), 401

        # Check 2: X-Org-ID must be valid integer
        try:
            org_id_from_header = int(org_id_header)
        except ValueError:
            return ({
                'error': 'Unauthorized',
                'message': 'X-Org-ID must be a valid integer'
            }), 401

        # Check 3: Organization must exist
        db_session = current_app.db_session
        org = db_session.query(Organization).filter_by(id=org_id_from_header).first()
        if not org:
            return ({
                'error': 'Not Found',
                'message': f'Organization {org_id_from_header} not found'
            }), 404

        # Check 4: org_id in URL path must match X-Org-ID header
        org_id_from_path = kwargs.get('org_id')
        if org_id_from_path and org_id_from_path != org_id_from_header:
            return ({
                'error': 'Forbidden',
                'message': 'Access denied to this organization'
            }), 403

        # Store validated org in request context
        request.org_id = org_id_from_header
        request.org = org

        return f(*args, **kwargs)

    return decorated_function


def validate_resource_ownership(resource, org_id, resource_type='resource'):
    """
    CRITICAL: Validate that a resource belongs to the authenticated organization.

    Args:
        resource: Database model instance
        org_id: Authenticated organization ID
        resource_type: Type of resource for error message

    Returns:
        tuple: (error_response, status_code) if unauthorized, None if authorized
    """
    if not resource:
        return ({
            'error': 'Not Found',
            'message': f'{resource_type.capitalize()} not found'
        }), 404

    if hasattr(resource, 'org_id') and resource.org_id != org_id:
        # Return 404 instead of 403 to avoid leaking existence of resources
        # in other organizations
        return ({
            'error': 'Not Found',
            'message': f'{resource_type.capitalize()} not found'
        }), 404

    return None
