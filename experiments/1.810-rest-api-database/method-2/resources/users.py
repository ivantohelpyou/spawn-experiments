"""
User Management API Resources
Implements endpoints as per API specification.
"""

from flask import request
from flask_restful import Resource
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import User, Post, Comment
from database import get_db_session
from queries import get_user_by_id
from serializers import (
    serialize_user, serialize_pagination,
    validate_user_input
)
from middleware import require_auth


class UserListResource(Resource):
    """User collection endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        List users in organization (paginated).

        GET /api/v1/orgs/{org_id}/users?page=1&per_page=20
        """
        session = get_db_session()

        try:
            # Parse query parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            sort = request.args.get('sort', 'created_at')
            order = request.args.get('order', 'desc')

            # Validate pagination
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 20

            # Build query - MUST filter by org_id
            query = session.query(User).filter(User.org_id == org_id)

            # Apply sorting
            sort_column = getattr(User, sort, User.created_at)
            if order == 'asc':
                query = query.order_by(sort_column.asc())
            else:
                query = query.order_by(sort_column.desc())

            # Get total count
            total = query.count()

            # Apply pagination
            offset = (page - 1) * per_page
            users = query.offset(offset).limit(per_page).all()

            # Serialize response
            return ({
                'users': [serialize_user(u) for u in users],
                'pagination': serialize_pagination(page, per_page, total)
            })

        finally:
            session.close()

    @require_auth
    def post(self, org_id, authenticated_org_id):
        """
        Create new user.

        POST /api/v1/orgs/{org_id}/users
        """
        session = get_db_session()

        try:
            # Parse request body
            data = request.get_json()
            if not data:
                return ({
                    'error': 'Bad Request',
                    'message': 'Request body is required'
                }), 400

            # Validate input
            errors = validate_user_input(data, is_update=False)
            if errors:
                return ({
                    'error': 'Validation Error',
                    'message': 'Invalid input',
                    'details': errors
                }), 400

            # Check for existing username/email in org
            existing = session.query(User).filter(
                User.org_id == org_id,
                (User.username == data['username']) | (User.email == data['email'])
            ).first()

            if existing:
                if existing.username == data['username']:
                    return ({
                        'error': 'Conflict',
                        'message': 'Username already exists in organization',
                        'details': {'username': data['username']}
                    }), 409
                else:
                    return ({
                        'error': 'Conflict',
                        'message': 'Email already exists in organization',
                        'details': {'email': data['email']}
                    }), 409

            # Create user
            user = User(
                org_id=org_id,
                username=data['username'],
                email=data['email'],
                full_name=data.get('full_name'),
                bio=data.get('bio')
            )

            session.add(user)
            session.commit()
            session.refresh(user)

            # Return created user
            return (serialize_user(user)), 201

        except IntegrityError as e:
            session.rollback()
            return ({
                'error': 'Conflict',
                'message': 'User already exists'
            }), 409

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()


class UserResource(Resource):
    """Individual user endpoint."""

    @require_auth
    def get(self, org_id, user_id, authenticated_org_id):
        """
        Get user details.

        GET /api/v1/orgs/{org_id}/users/{user_id}
        """
        session = get_db_session()

        try:
            # Get user with org validation
            user = get_user_by_id(session, user_id, org_id)

            if not user:
                return ({
                    'error': 'Not Found',
                    'message': 'User not found'
                }), 404

            # Get stats
            post_count = session.query(func.count(Post.id)).filter(
                Post.author_id == user_id
            ).scalar()

            comment_count = session.query(func.count(Comment.id)).filter(
                Comment.author_id == user_id
            ).scalar()

            # Serialize with stats
            user_data = serialize_user(user)
            user_data['stats'] = {
                'post_count': post_count,
                'comment_count': comment_count
            }

            return (user_data)

        finally:
            session.close()

    @require_auth
    def put(self, org_id, user_id, authenticated_org_id):
        """
        Update user.

        PUT /api/v1/orgs/{org_id}/users/{user_id}
        """
        session = get_db_session()

        try:
            # Get user with org validation
            user = get_user_by_id(session, user_id, org_id)

            if not user:
                return ({
                    'error': 'Not Found',
                    'message': 'User not found'
                }), 404

            # Parse request body
            data = request.get_json()
            if not data:
                return ({
                    'error': 'Bad Request',
                    'message': 'Request body is required'
                }), 400

            # Validate input
            errors = validate_user_input(data, is_update=True)
            if errors:
                return ({
                    'error': 'Validation Error',
                    'message': 'Invalid input',
                    'details': errors
                }), 400

            # Check for email conflict (if email is being updated)
            if 'email' in data and data['email'] != user.email:
                existing = session.query(User).filter(
                    User.org_id == org_id,
                    User.email == data['email']
                ).first()

                if existing:
                    return ({
                        'error': 'Conflict',
                        'message': 'Email already exists in organization',
                        'details': {'email': data['email']}
                    }), 409

            # Update fields
            if 'email' in data:
                user.email = data['email']
            if 'full_name' in data:
                user.full_name = data['full_name']
            if 'bio' in data:
                user.bio = data['bio']

            session.commit()
            session.refresh(user)

            return (serialize_user(user))

        except IntegrityError:
            session.rollback()
            return ({
                'error': 'Conflict',
                'message': 'Email already exists'
            }), 409

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()

    @require_auth
    def delete(self, org_id, user_id, authenticated_org_id):
        """
        Delete user.

        DELETE /api/v1/orgs/{org_id}/users/{user_id}
        """
        session = get_db_session()

        try:
            # Get user with org validation
            user = get_user_by_id(session, user_id, org_id)

            if not user:
                return ({
                    'error': 'Not Found',
                    'message': 'User not found'
                }), 404

            # Delete user (cascades to posts and comments)
            session.delete(user)
            session.commit()

            return '', 204

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()
