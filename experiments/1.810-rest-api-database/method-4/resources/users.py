"""
User Management API Resources

RISK ASSESSMENT:
- GET /users - MEDIUM (simple query, pagination)
- GET /users/{id} - MEDIUM (simple fetch)
- POST /users - HIGH (transaction pattern - test-first recommended)
- PUT /users/{id} - MEDIUM (simple update)
- DELETE /users/{id} - HIGH (cascading deletes - test-first recommended)
"""

from flask import request, jsonify, current_app
from flask_restful import Resource
from middleware.auth import require_org_auth, validate_resource_ownership
from serializers import serialize_user, paginate_response
from models import User, Post, Comment
from queries import get_users_by_org, get_user_by_id
from transactions import create_user_with_welcome
from sqlalchemy.exc import IntegrityError


class UserListResource(Resource):
    """User collection endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: List users in organization (paginated).
        Direct implementation - uses proven query library.
        """
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))

        db_session = current_app.db_session

        # Use proven query library from 1.803
        users = get_users_by_org(db_session, org_id)

        # Paginate
        total = len(users)
        start = (page - 1) * per_page
        end = start + per_page
        users_page = users[start:end]

        # Serialize
        users_data = [serialize_user(u) for u in users_page]

        return {
            'users': users_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        }

    @require_org_auth
    def post(self, org_id):
        """
        HIGH RISK: Create new user (with welcome post).
        Uses transaction pattern from 1.804.
        Test-first recommended for atomicity.
        """
        data = request.get_json()

        # Validate required fields
        required_fields = ['username', 'email', 'full_name']
        for field in required_fields:
            if field not in data:
                return ({
                    'error': 'Bad Request',
                    'message': f'Missing required field: {field}'
                }), 400

        db_session = current_app.db_session

        try:
            # Use transaction pattern from 1.804 - creates user + welcome post atomically
            user, welcome_post = create_user_with_welcome(
                db_session,
                username=data['username'],
                email=data['email'],
                full_name=data['full_name'],
                org_id=org_id
            )

            return ({
                'user': serialize_user(user),
                'welcome_post_id': welcome_post.id if welcome_post else None
            }), 201

        except IntegrityError as e:
            db_session.rollback()
            return ({
                'error': 'Conflict',
                'message': 'User with this username or email already exists'
            }), 409

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500


class UserResource(Resource):
    """Individual user endpoint."""

    @require_org_auth
    def get(self, org_id, user_id):
        """
        MEDIUM RISK: Get user details.
        Direct implementation - uses proven query library.
        """
        db_session = current_app.db_session

        # Use proven query library from 1.803
        user = get_user_by_id(db_session, user_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(user, org_id, 'user')
        if error:
            return error

        return ({'user': serialize_user(user)})

    @require_org_auth
    def put(self, org_id, user_id):
        """
        MEDIUM RISK: Update user.
        Direct implementation - simple field updates.
        """
        db_session = current_app.db_session
        user = get_user_by_id(db_session, user_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(user, org_id, 'user')
        if error:
            return error

        data = request.get_json()

        # Update allowed fields
        allowed_fields = ['full_name', 'email']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])

        try:
            db_session.commit()
            return ({'user': serialize_user(user)})

        except IntegrityError:
            db_session.rollback()
            return ({
                'error': 'Conflict',
                'message': 'Email already exists'
            }), 409

    @require_org_auth
    def delete(self, org_id, user_id):
        """
        HIGH RISK: Delete user (cascading deletes).
        Test-first recommended for data integrity.
        """
        db_session = current_app.db_session
        user = get_user_by_id(db_session, user_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(user, org_id, 'user')
        if error:
            return error

        try:
            # Delete user's posts and comments (cascading)
            db_session.query(Comment).filter_by(author_id=user_id).delete()
            db_session.query(Post).filter_by(author_id=user_id).delete()

            # Delete user
            db_session.delete(user)
            db_session.commit()

            return '', 204

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500
