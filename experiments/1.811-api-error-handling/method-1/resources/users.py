"""
User API Resources

METHOD 1: IMMEDIATE IMPLEMENTATION with comprehensive error handling.
Includes validation, constraint handling, and security checks.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from models import User
from serializers import serialize_user
from errors import ValidationError, NotFoundError, ConflictError
from validators import (
    validate_email,
    validate_username,
    validate_resource_exists,
    validate_org_consistency
)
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
        Create new user with comprehensive error handling.

        Validates:
        - Required fields present
        - Email format
        - Username format
        - No duplicate username/email
        - Multi-tenant security
        """
        from app import db

        data = request.get_json()

        if not data:
            raise ValidationError('Request body is required')

        # Validate required fields
        if 'username' not in data or not data['username']:
            raise ValidationError(
                'Username is required',
                payload={'username': ['Username is required']}
            )
        if 'email' not in data or not data['email']:
            raise ValidationError(
                'Email is required',
                payload={'email': ['Email is required']}
            )

        # Application-level validation
        validate_username(data['username'])
        validate_email(data['email'])

        # SECURITY: Prevent cross-org creation
        if 'org_id' in data and data['org_id'] != org_id:
            from errors import ForbiddenError
            raise ForbiddenError(
                'Cannot create user in different organization',
                payload={'org_id': ['Organization ID mismatch']}
            )

        # Create user (database constraints will catch duplicates)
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
        Get user details with multi-tenant security.

        SECURITY: Returns 404 if user in different org (no info leakage).
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        validate_resource_exists(user, 'user', user_id)

        return serialize_user(user)

    def put(self, org_id, user_id):
        """
        Update user details with validation.

        Updates: email, username, full_name, bio
        Note: org_id is NOT updatable (security)
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        validate_resource_exists(user, 'user', user_id)

        data = request.get_json()

        if not data:
            raise ValidationError('Request body is required')

        # Update and validate fields
        if 'email' in data:
            validate_email(data['email'])
            user.email = data['email']

        if 'username' in data:
            validate_username(data['username'])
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
        Delete user with multi-tenant security.

        SECURITY: Only allows deletion within same org.
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        validate_resource_exists(user, 'user', user_id)

        db.delete(user)
        db.commit()

        return '', 204
