"""
Flask-RESTful API for Multi-Tenant Blog System
Method 4: Adaptive TDD (Risk-Based Testing)

RISK ASSESSMENT:
- CRITICAL: Multi-tenant security (test-first MANDATORY)
- HIGH: Complex workflows, transactions (test-first RECOMMENDED)
- MEDIUM: Standard CRUD (selective testing)
- LOW: Serialization (light testing)
"""

from flask import Flask, jsonify
from flask_restful import Api
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from models import Base

# Import resources
from resources.users import UserListResource, UserResource
from resources.posts import PostListResource, PostResource, PostPublishResource
from resources.comments import PostCommentListResource, CommentResource
from resources.analytics import (
    SearchResource,
    PostsByUserAnalyticsResource,
    CommentsByPostAnalyticsResource,
    TopCommentersResource
)


def create_app(db_uri='sqlite:///blog.db'):
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_uri

    # Setup database
    engine = create_engine(db_uri)
    Base.metadata.create_all(engine)
    Session = scoped_session(sessionmaker(bind=engine))
    app.db_session = Session()

    # Setup routes
    setup_routes(app)

    # Error handlers
    setup_error_handlers(app)

    return app


def setup_routes(app):
    """Setup API routes."""
    api = Api(app)

    # User Management
    api.add_resource(
        UserListResource,
        '/api/v1/orgs/<int:org_id>/users'
    )
    api.add_resource(
        UserResource,
        '/api/v1/orgs/<int:org_id>/users/<int:user_id>'
    )

    # Post Management
    api.add_resource(
        PostListResource,
        '/api/v1/orgs/<int:org_id>/posts'
    )
    api.add_resource(
        PostResource,
        '/api/v1/orgs/<int:org_id>/posts/<int:post_id>'
    )
    api.add_resource(
        PostPublishResource,
        '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/publish'
    )

    # Comment Management
    api.add_resource(
        PostCommentListResource,
        '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/comments'
    )
    api.add_resource(
        CommentResource,
        '/api/v1/orgs/<int:org_id>/comments/<int:comment_id>'
    )

    # Search & Analytics
    api.add_resource(
        SearchResource,
        '/api/v1/orgs/<int:org_id>/search'
    )
    api.add_resource(
        PostsByUserAnalyticsResource,
        '/api/v1/orgs/<int:org_id>/analytics/posts/by-user'
    )
    api.add_resource(
        CommentsByPostAnalyticsResource,
        '/api/v1/orgs/<int:org_id>/analytics/comments/by-post'
    )
    api.add_resource(
        TopCommentersResource,
        '/api/v1/orgs/<int:org_id>/analytics/top-commenters'
    )


def setup_error_handlers(app):
    """Setup error handlers."""

    @app.errorhandler(404)
    def not_found(error):
        return ({
            'error': 'Not Found',
            'message': 'Resource not found'
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        return ({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }), 500


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
