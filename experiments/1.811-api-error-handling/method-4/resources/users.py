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

        Implements test requirements:
        - test_create_user_success
        - test_create_user_duplicate_username
        - test_create_user_invalid_email
        - test_create_user_missing_fields
        - test_cannot_create_user_in_different_org (SECURITY)
        """
        from app import db

        data = request.get_json()

        if not data:
            api_abort(400, message='Request body is required')

        # Validate required fields
        if 'username' not in data:
            api_abort(400, message='Username is required')
        if 'email' not in data:
            api_abort(400, message='Email is required')

        # Validate email format (MEDIUM RISK)
        from validators import validate_email, validate_username

        email = data['email']
        if not validate_email(email):
            api_abort(400, message='Invalid email format')

        # Validate username format (MEDIUM RISK)
        username = data['username']
        if not validate_username(username):
            api_abort(400, message='Invalid username format - must be 3-50 lowercase alphanumeric characters with underscores')

        # SECURITY: Force org_id to match URL parameter
        # This prevents creating users in other organizations
        if 'org_id' in data and data['org_id'] != org_id:
            api_abort(403, message='Cannot create user in different organization')

        # Check for duplicate username in this org
        existing_user = db.query(User).filter(
            User.username == data['username'],
            User.org_id == org_id
        ).first()

        if existing_user:
            api_abort(409, message=f"Username '{data['username']}' already exists")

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
