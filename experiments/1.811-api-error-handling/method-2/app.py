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
    Register comprehensive error handlers following ERROR_CATALOG.md specification.

    Method 2: Specification-Driven Development
    All error handlers implement the specification from ERROR_CATALOG.md.
    """
    from werkzeug.exceptions import HTTPException
    from sqlalchemy.exc import IntegrityError, OperationalError
    from errors import (
        APIError, ValidationError, NotFoundError, ConflictError,
        ForbiddenError, UnprocessableEntityError, InternalServerError,
        MethodNotAllowedError, UnsupportedMediaTypeError, RequestTimeoutError,
        parse_integrity_error
    )

    # Custom API Error classes
    @app.errorhandler(APIError)
    def handle_api_error(error):
        """
        Handle all custom APIError exceptions.

        Returns error in ERROR_CATALOG.md format with:
        - type, message, status_code
        - fields (field-specific errors)
        - timestamp, request_id
        """
        return jsonify(error.to_dict()), error.status_code

    # Database Integrity Errors (Constraint Violations)
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        """
        Handle SQLAlchemy IntegrityError - database constraint violations.

        Parses error and routes to appropriate response based on constraint type:
        - UNIQUE constraints -> 409 Conflict
        - FOREIGN KEY constraints -> 400 Bad Request
        - CHECK constraints -> 400 Bad Request
        - NOT NULL constraints -> 400 Bad Request

        See ERROR_CATALOG.md Section 2: Database Constraint Violations
        """
        # Rollback the session
        if db:
            db.rollback()

        # Parse and return appropriate error
        error_dict, status_code = parse_integrity_error(error)
        return jsonify(error_dict), status_code

    # Database Operational Errors
    @app.errorhandler(OperationalError)
    def handle_operational_error(error):
        """
        Handle SQLAlchemy OperationalError - database connection issues.

        See ERROR_CATALOG.md Section 9.3: Database Connection Lost
        """
        if db:
            db.rollback()

        error_response = InternalServerError(
            "Database connection lost",
            fields={"database": ["Unable to connect to database. Please try again"]}
        ).to_dict()
        return jsonify(error_response), 500

    # HTTP Protocol Errors
    @app.errorhandler(404)
    def handle_not_found(error):
        """
        Handle 404 Not Found - invalid endpoints or missing resources.

        See ERROR_CATALOG.md Section 7.5: Invalid Endpoint (Route Not Found)
        """
        error_response = NotFoundError(
            "Endpoint not found",
            fields={}
        ).to_dict()
        return jsonify(error_response), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """
        Handle 405 Method Not Allowed - wrong HTTP method.

        See ERROR_CATALOG.md Section 10.1: Method Not Allowed
        """
        error_response = MethodNotAllowedError(
            "Method not allowed",
            fields={"method": [f"Method not allowed on this endpoint"]}
        ).to_dict()
        return jsonify(error_response), 405

    @app.errorhandler(415)
    def handle_unsupported_media_type(error):
        """
        Handle 415 Unsupported Media Type - non-JSON content.

        See ERROR_CATALOG.md Section 10.2: Unsupported Media Type
        """
        error_response = UnsupportedMediaTypeError(
            "Unsupported media type",
            fields={"content_type": ["Only application/json is supported"]}
        ).to_dict()
        return jsonify(error_response), 415

    @app.errorhandler(408)
    def handle_request_timeout(error):
        """
        Handle 408 Request Timeout - request took too long.

        See ERROR_CATALOG.md Section 10.3: Request Timeout
        """
        error_response = RequestTimeoutError(
            "Request timeout",
            fields={"timeout": ["Request exceeded maximum allowed time (30 seconds)"]}
        ).to_dict()
        return jsonify(error_response), 408

    # Werkzeug HTTP Exceptions (fallback)
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """
        Fallback handler for other HTTP exceptions.

        Converts Werkzeug exceptions to our standard format.
        """
        # Map status code to appropriate error class
        error_class_map = {
            400: ValidationError,
            403: ForbiddenError,
            404: NotFoundError,
            405: MethodNotAllowedError,
            409: ConflictError,
            422: UnprocessableEntityError,
            500: InternalServerError,
        }

        error_class = error_class_map.get(error.code, APIError)
        error_response = error_class(
            error.description if error.description else str(error),
            status_code=error.code
        ).to_dict()
        return jsonify(error_response), error.code

    # Catch-all for unexpected errors
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        """
        Catch-all handler for unexpected errors.

        Returns 500 with generic message to avoid leaking implementation details.
        """
        # Log the actual error for debugging (in production, use proper logging)
        app.logger.error(f"Unexpected error: {str(error)}")

        if db:
            db.rollback()

        error_response = InternalServerError(
            "An unexpected error occurred",
            fields={"error": ["Internal server error. Please try again or contact support"]}
        ).to_dict()
        return jsonify(error_response), 500

    # JSON parsing errors
    @app.errorhandler(400)
    def handle_bad_request(error):
        """
        Handle 400 Bad Request - malformed requests.

        See ERROR_CATALOG.md Section 5.7: Invalid JSON Request Body
        """
        error_response = ValidationError(
            "Invalid request",
            fields={}
        ).to_dict()
        return jsonify(error_response), 400


if __name__ == '__main__':
    app = create_app()
    init_db()
    app.run(debug=True)
