"""
User API Resources

GREEN PHASE: Implementation written AFTER tests.
Implements minimal code to pass UserAPI tests.

UPGRADED FOR ERROR HANDLING:
- Uses validators for application-level validation
- Catches errors before database
- Provides field-specific error messages
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from models import User
from serializers import serialize_user
from errors import api_abort, NotFoundError
from validators import validate_user_data, validate_org_id_match
import re


class UserListResource(Resource):
    """
    User collection endpoint.

    GREEN Phase: Implements POST and GET for user collection.
    """

    def get(self, org_id):
        """
        List users in organization (paginated).

        Implements test requirements:
        - test_list_users_success
        - test_list_users_pagination
        - test_list_users_only_shows_own_org (SECURITY)
        """
        from app import db

        # Pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        # Query users for this org only (SECURITY: org_id filter)
        query = db.query(User).filter(User.org_id == org_id)

        total = query.count()

        # Apply pagination
        offset = (page - 1) * per_page
        users = query.offset(offset).limit(per_page).all()

        return jsonify({
            'users': [serialize_user(user) for user in users],
            'total': total,
            'page': page,
            'per_page': per_page
        })

    def post(self, org_id):
        """
        Create new user in organization.

        UPGRADED: Uses validators for comprehensive error handling.
        """
        from app import db

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # SECURITY: Prevent creating user in different organization
        if 'org_id' in data and data['org_id'] != org_id:
            api_abort(403, 'Cannot create user in different organization')

        # Application-level validation (catches errors before database)
        validate_user_data(data)

        # Create user
        user = User(
            username=data['username'],
            email=data['email'],
            full_name=data.get('full_name'),
            bio=data.get('bio'),
            org_id=org_id  # Force org_id from URL
        )

        db.add(user)
        db.commit()

        return serialize_user(user), 201


class UserResource(Resource):
    """
    Individual user endpoint.

    GREEN Phase: Implements GET, PUT, DELETE for single user.
    """

    def get(self, org_id, user_id):
        """
        Get user details.

        UPGRADED: Uses NotFoundError for consistent error response.
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        if not user:
            raise NotFoundError(f'User {user_id} not found')

        return serialize_user(user)

    def put(self, org_id, user_id):
        """
        Update user details.

        UPGRADED: Uses validators for consistent error handling.
        """
        from app import db
        from validators import validate_email_format, validate_username_format

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        if not user:
            raise NotFoundError(f'User {user_id} not found')

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # Validate and update fields
        if 'email' in data:
            validate_email_format(data['email'])
            user.email = data['email']

        if 'username' in data:
            validate_username_format(data['username'])
            user.username = data['username']

        if 'full_name' in data:
            user.full_name = data['full_name']

        if 'bio' in data:
            user.bio = data['bio']

        # Note: org_id should NOT be updatable for security

        db.commit()
        return serialize_user(user)

    def delete(self, org_id, user_id):
        """
        Delete user.

        Implements test requirements:
        - test_delete_user_success
        - test_delete_user_not_found
        - test_cannot_delete_user_from_different_org (SECURITY)
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        if not user:
            api_abort(404, message=f'User {user_id} not found in organization {org_id}')

        db.delete(user)
        db.commit()

        return '', 204
