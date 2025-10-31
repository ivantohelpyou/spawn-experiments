"""
Flask REST API Application

METHOD 3: PURE TDD - GREEN PHASE
=================================
This code is written AFTER tests to make them pass.
Implementation follows test requirements exactly.
"""

from flask import Flask, jsonify
from flask_restful import Api
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from models import Base
import os


# Global database session
db = None


def create_app(config=None):
    """
    Create and configure Flask application.

    GREEN Phase: Minimal implementation to pass test fixtures.
    """
    app = Flask(__name__)

    # Default configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'sqlite:///blog.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Override with test config if provided
    if config:
        app.config.update(config)

    # Initialize database
    engine = create_engine(
        app.config['SQLALCHEMY_DATABASE_URI'],
        echo=False
    )

    # Create scoped session
    session_factory = sessionmaker(bind=engine)
    global db
    db = scoped_session(session_factory)

    # Store session in app context for access in resources
    app.db = db
    app.engine = engine

    # Initialize API with custom error handler
    api = Api(app)

    # Custom error response format for Flask-RESTful
    @api.representation('application/json')
    def output_json(data, code, headers=None):
        """Custom JSON output that ensures 'error' field exists."""
        from flask import make_response

        # If this is an error response and doesn't have 'error' field, add it
        if code >= 400 and isinstance(data, dict) and 'error' not in data:
            error_names = {
                400: 'Bad Request',
                403: 'Forbidden',
                404: 'Not Found',
                405: 'Method Not Allowed',
                409: 'Conflict',
                500: 'Internal Server Error'
            }
            data['error'] = error_names.get(code, 'Error')

        response = make_response(jsonify(data), code)
        if headers:
            response.headers.extend(headers)
        return response

    # Register resources
    from resources.users import UserListResource, UserResource
    from resources.posts import PostListResource, PostResource, PostPublishResource
    from resources.comments import CommentListResource, CommentResource, PostCommentListResource
    from resources.analytics import SearchResource, PostsByUserResource, CommentsByPostResource, TopCommentersResource

    # User endpoints
    api.add_resource(UserListResource, '/api/v1/orgs/<int:org_id>/users')
    api.add_resource(UserResource, '/api/v1/orgs/<int:org_id>/users/<int:user_id>')

    # Post endpoints
    api.add_resource(PostListResource, '/api/v1/orgs/<int:org_id>/posts')
    api.add_resource(PostResource, '/api/v1/orgs/<int:org_id>/posts/<int:post_id>')
    api.add_resource(PostPublishResource, '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/publish')

    # Comment endpoints
    api.add_resource(PostCommentListResource, '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/comments')
    api.add_resource(CommentResource, '/api/v1/orgs/<int:org_id>/comments/<int:comment_id>')

    # Analytics endpoints
    api.add_resource(SearchResource, '/api/v1/orgs/<int:org_id>/search')
    api.add_resource(PostsByUserResource, '/api/v1/orgs/<int:org_id>/analytics/posts/by-user')
    api.add_resource(CommentsByPostResource, '/api/v1/orgs/<int:org_id>/analytics/comments/by-post')
    api.add_resource(TopCommentersResource, '/api/v1/orgs/<int:org_id>/analytics/top-commenters')

    # Error handlers
    register_error_handlers(app)

    # Teardown - close session after request
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db.remove()

    return app


def init_db():
    """
    Initialize database tables.

    GREEN Phase: Called by test fixtures to set up test database.
    """
    from app import db
    engine = db.get_bind()
    Base.metadata.create_all(engine)


def register_error_handlers(app):
    """
    Register comprehensive error handlers for consistent error responses.

    METHOD 1: IMMEDIATE IMPLEMENTATION
    Handles:
    - SQLAlchemy IntegrityError (constraints)
    - SQLAlchemy DataError (type mismatches)
    - Custom APIError exceptions
    - HTTP exceptions
    - Generic exceptions
    """
    from werkzeug.exceptions import HTTPException
    from sqlalchemy.exc import IntegrityError, DataError
    from errors import (
        APIError,
        handle_integrity_error,
        handle_api_error,
        handle_data_error,
        handle_generic_exception
    )

    # Handle SQLAlchemy IntegrityError (constraint violations)
    @app.errorhandler(IntegrityError)
    def handle_db_integrity_error(error):
        """Handle database constraint violations."""
        app.db.rollback()  # Rollback failed transaction
        return handle_integrity_error(error)

    # Handle SQLAlchemy DataError (type mismatches, etc.)
    @app.errorhandler(DataError)
    def handle_db_data_error(error):
        """Handle database data errors."""
        app.db.rollback()  # Rollback failed transaction
        return handle_data_error(error)

    # Handle custom APIError exceptions
    @app.errorhandler(APIError)
    def handle_custom_api_error(error):
        """Handle custom API errors."""
        return handle_api_error(error)

    # Handle HTTP exceptions
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle all HTTP exceptions with consistent format."""
        response = {
            'error': error.name,
            'message': error.description if error.description else str(error)
        }
        return jsonify(response), error.code

    # Handle unexpected exceptions
    @app.errorhandler(Exception)
    def handle_unexpected_exception(error):
        """Handle unexpected exceptions."""
        app.db.rollback()  # Rollback any pending transaction
        return handle_generic_exception(error)


if __name__ == '__main__':
    app = create_app()
    init_db()
    app.run(debug=True)
