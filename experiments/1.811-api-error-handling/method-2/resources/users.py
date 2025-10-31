"""
User API Resources

GREEN PHASE: Implementation written AFTER tests.
Implements minimal code to pass UserAPI tests.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from models import User
from serializers import serialize_user
from errors import api_abort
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

        Method 2: Uses validators per ERROR_CATALOG.md specification
        """
        from app import db
        from validators import validate_email, validate_username
        from errors import ValidationError

        data = request.get_json()

        if not data:
            raise ValidationError('Request body is required')

        # Validate required fields
        if 'username' not in data:
            raise ValidationError('Username is required', fields={'username': ['Username is required']})
        if 'email' not in data:
            raise ValidationError('Email is required', fields={'email': ['Email is required']})

        # Pre-database validation (ERROR_CATALOG.md Section 5)
        try:
            validate_username(data['username'])
            validate_email(data['email'])
        except ValidationError:
            raise  # Re-raise validation errors

        # SECURITY: Multi-tenant validation (ERROR_CATALOG.md Section 8.4)
        if 'org_id' in data and data['org_id'] != org_id:
            from errors import ForbiddenError
            raise ForbiddenError(
                'Cannot create user in different organization',
                fields={'org_id': [f'Cannot create resource in organization {data["org_id"]} while accessing org {org_id}']}
            )

        # Check for duplicate username in this org (handled by IntegrityError, but check early for better UX)
        existing_user = db.query(User).filter(
            User.username == data['username'],
            User.org_id == org_id
        ).first()

        if existing_user:
            from errors import ConflictError
            raise ConflictError(
                'Username already exists',
                fields={'username': [f"Username '{data['username']}' is already taken"]}
            )

        try:
            # Create user
            user = User(
                username=data['username'],
                email=email,
                org_id=org_id  # Force org_id from URL
            )

            db.add(user)
            db.commit()

            return serialize_user(user), 201

        except IntegrityError as e:
            db.rollback()
            # Check if email already exists
            if 'email' in str(e.orig):
                api_abort(409, message=f"Email '{email}' already exists")
            else:
                api_abort(409, message='Duplicate entry')


class UserResource(Resource):
    """
    Individual user endpoint.

    GREEN Phase: Implements GET, PUT, DELETE for single user.
    """

    def get(self, org_id, user_id):
        """
        Get user details.

        Implements test requirements:
        - test_get_user_success
        - test_get_user_not_found
        - test_cannot_access_users_from_different_org (SECURITY)
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        if not user:
            api_abort(404, message=f'User {user_id} not found in organization {org_id}')

        return serialize_user(user)

    def put(self, org_id, user_id):
        """
        Update user details.

        Implements test requirements:
        - test_update_user_success
        - test_update_user_not_found
        """
        from app import db

        # SECURITY: Query must filter by BOTH user_id AND org_id
        user = db.query(User).filter(
            User.id == user_id,
            User.org_id == org_id
        ).first()

        if not user:
            api_abort(404, message=f'User {user_id} not found in organization {org_id}')

        data = request.get_json()

        if not data:
            api_abort(400, message='Request body is required')

        # Update allowed fields
        if 'email' in data:
            # Validate email format
            email = data['email']
            email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_regex, email):
                api_abort(400, message='Invalid email format')
            user.email = email

        if 'username' in data:
            user.username = data['username']

        # Note: org_id should NOT be updatable for security

        try:
            db.commit()
            return serialize_user(user)
        except IntegrityError as e:
            db.rollback()
            api_abort(409, message='Duplicate entry')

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
