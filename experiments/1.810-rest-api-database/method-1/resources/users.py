"""
User management REST API resources.

Provides CRUD operations for users with multi-tenant security.
"""

from flask import request, jsonify, g
from flask_restful import Resource
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import User
from database import get_session
from serializers import (
    serialize_user, paginate_response, error_response,
    validate_email, validate_username
)
from middleware.auth import combined_auth
import queries


class UserListResource(Resource):
    """User collection endpoint - List and Create users."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """List users in organization (paginated)."""
        # Parse query params
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        # Validate pagination params
        if page < 1 or per_page < 1 or per_page > 100:
            return error_response("Invalid pagination parameters", 400), 400

        session = get_session()
        try:
            # Use queries module for data retrieval
            users = queries.get_users_by_org(session, org_id)

            # Calculate pagination
            total = len(users)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_users = users[start:end]

            response = paginate_response(
                paginated_users, page, per_page, total, serialize_user
            )

            return jsonify(response)

        finally:
            session.close()

    def post(self, org_id):
        """Create new user."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        # Validate required fields
        required_fields = ['username', 'email']
        missing_fields = [f for f in required_fields if f not in data]

        if missing_fields:
            return error_response(
                f"Missing required fields: {', '.join(missing_fields)}",
                400,
                {'missing_fields': missing_fields}
            ), 400

        # Validate email format
        if not validate_email(data['email']):
            return error_response("Invalid email format", 400), 400

        # Validate username format
        if not validate_username(data['username']):
            return error_response(
                "Invalid username. Must be 3-50 alphanumeric characters",
                400
            ), 400

        session = get_session()
        try:
            # Check for duplicate username in org
            existing_user = session.query(User).filter(
                User.username == data['username'],
                User.org_id == org_id
            ).first()

            if existing_user:
                return error_response(
                    f"Username '{data['username']}' already exists in this organization",
                    409
                ), 409

            # Check for duplicate email in org
            existing_email = session.query(User).filter(
                User.email == data['email'],
                User.org_id == org_id
            ).first()

            if existing_email:
                return error_response(
                    f"Email '{data['email']}' already exists in this organization",
                    409
                ), 409

            # Create user
            user = User(
                username=data['username'],
                email=data['email'],
                org_id=org_id
            )

            session.add(user)
            session.commit()
            session.refresh(user)

            return jsonify(serialize_user(user)), 201

        except IntegrityError as e:
            session.rollback()
            return error_response(f"Database integrity error: {str(e)}", 400), 400
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()


class UserResource(Resource):
    """Individual user endpoint - Get, Update, Delete user."""

    method_decorators = [combined_auth]

    def get(self, org_id, user_id):
        """Get user details."""
        session = get_session()
        try:
            user = queries.get_user_by_id(session, user_id, org_id)

            if not user:
                return error_response(
                    f"User {user_id} not found in organization {org_id}",
                    404
                ), 404

            return jsonify(serialize_user(user))

        finally:
            session.close()

    def put(self, org_id, user_id):
        """Update user."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        session = get_session()
        try:
            user = queries.get_user_by_id(session, user_id, org_id)

            if not user:
                return error_response(
                    f"User {user_id} not found in organization {org_id}",
                    404
                ), 404

            # Update allowed fields
            if 'email' in data:
                if not validate_email(data['email']):
                    return error_response("Invalid email format", 400), 400

                # Check for duplicate email
                existing = session.query(User).filter(
                    User.email == data['email'],
                    User.org_id == org_id,
                    User.id != user_id
                ).first()

                if existing:
                    return error_response(
                        f"Email '{data['email']}' already exists in this organization",
                        409
                    ), 409

                user.email = data['email']

            if 'username' in data:
                if not validate_username(data['username']):
                    return error_response(
                        "Invalid username. Must be 3-50 alphanumeric characters",
                        400
                    ), 400

                # Check for duplicate username
                existing = session.query(User).filter(
                    User.username == data['username'],
                    User.org_id == org_id,
                    User.id != user_id
                ).first()

                if existing:
                    return error_response(
                        f"Username '{data['username']}' already exists in this organization",
                        409
                    ), 409

                user.username = data['username']

            session.commit()
            session.refresh(user)

            return jsonify(serialize_user(user))

        except IntegrityError as e:
            session.rollback()
            return error_response(f"Database integrity error: {str(e)}", 400), 400
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()

    def delete(self, org_id, user_id):
        """Delete user."""
        session = get_session()
        try:
            user = queries.get_user_by_id(session, user_id, org_id)

            if not user:
                return error_response(
                    f"User {user_id} not found in organization {org_id}",
                    404
                ), 404

            # Check if user has posts or comments
            post_count = queries.count_posts_by_user(session, user_id, org_id)
            comment_count = queries.count_comments_by_user(session, user_id, org_id)

            if post_count > 0 or comment_count > 0:
                return error_response(
                    f"Cannot delete user with existing posts ({post_count}) or comments ({comment_count})",
                    409
                ), 409

            session.delete(user)
            session.commit()

            return '', 204

        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()
