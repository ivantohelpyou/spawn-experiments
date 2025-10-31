"""
Flask REST API Application
Multi-tenant blog system following API specification.

Method 2: Specification-Driven Development
All endpoints implemented per API_SPECIFICATION.md
"""

from flask import Flask
from flask_restful import Api

from middleware import handle_errors
from resources import (
    UserListResource,
    UserResource,
    PostListResource,
    PostResource,
    PostPublishResource,
    CommentListResource,
    CommentResource,
    PostCommentListResource,
    SearchResource,
    PostsByUserResource,
    CommentsByPostResource,
    TopCommentersResource
)


def create_app():
    """
    Create and configure Flask application.

    Returns:
        Flask app instance
    """
    app = Flask(__name__)
    app.config['RESTFUL_JSON'] = {'ensure_ascii': False}

    # Initialize Flask-RESTful API
    api = Api(app, catch_all_404s=True)

    # Register error handlers
    handle_errors(app)

    # ========================================
    # User Management API (5 endpoints)
    # ========================================
    api.add_resource(
        UserListResource,
        '/api/v1/orgs/<int:org_id>/users'
    )
    api.add_resource(
        UserResource,
        '/api/v1/orgs/<int:org_id>/users/<int:user_id>'
    )

    # ========================================
    # Post Management API (6 endpoints)
    # ========================================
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

    # ========================================
    # Comment Management API (4 endpoints)
    # ========================================
    api.add_resource(
        PostCommentListResource,
        '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/comments'
    )
    api.add_resource(
        CommentListResource,
        '/api/v1/orgs/<int:org_id>/comments'
    )
    api.add_resource(
        CommentResource,
        '/api/v1/orgs/<int:org_id>/comments/<int:comment_id>'
    )

    # ========================================
    # Search & Analytics API (4 endpoints)
    # ========================================
    api.add_resource(
        SearchResource,
        '/api/v1/orgs/<int:org_id>/search'
    )
    api.add_resource(
        PostsByUserResource,
        '/api/v1/orgs/<int:org_id>/analytics/posts/by-user'
    )
    api.add_resource(
        CommentsByPostResource,
        '/api/v1/orgs/<int:org_id>/analytics/comments/by-post'
    )
    api.add_resource(
        TopCommentersResource,
        '/api/v1/orgs/<int:org_id>/analytics/top-commenters'
    )

    return app


if __name__ == '__main__':
    app = create_app()
    print("=" * 60)
    print("Multi-Tenant Blog REST API")
    print("Method 2: Specification-Driven Development")
    print("=" * 60)
    print("\nRegistered Endpoints:")
    print("\nUser Management:")
    print("  GET    /api/v1/orgs/{org_id}/users")
    print("  POST   /api/v1/orgs/{org_id}/users")
    print("  GET    /api/v1/orgs/{org_id}/users/{user_id}")
    print("  PUT    /api/v1/orgs/{org_id}/users/{user_id}")
    print("  DELETE /api/v1/orgs/{org_id}/users/{user_id}")
    print("\nPost Management:")
    print("  GET    /api/v1/orgs/{org_id}/posts")
    print("  POST   /api/v1/orgs/{org_id}/posts")
    print("  GET    /api/v1/orgs/{org_id}/posts/{post_id}")
    print("  PUT    /api/v1/orgs/{org_id}/posts/{post_id}")
    print("  DELETE /api/v1/orgs/{org_id}/posts/{post_id}")
    print("  POST   /api/v1/orgs/{org_id}/posts/{post_id}/publish")
    print("\nComment Management:")
    print("  GET    /api/v1/orgs/{org_id}/posts/{post_id}/comments")
    print("  POST   /api/v1/orgs/{org_id}/posts/{post_id}/comments")
    print("  GET    /api/v1/orgs/{org_id}/comments/{comment_id}")
    print("  PUT    /api/v1/orgs/{org_id}/comments/{comment_id}")
    print("  DELETE /api/v1/orgs/{org_id}/comments/{comment_id}")
    print("\nSearch & Analytics:")
    print("  GET    /api/v1/orgs/{org_id}/search")
    print("  GET    /api/v1/orgs/{org_id}/analytics/posts/by-user")
    print("  GET    /api/v1/orgs/{org_id}/analytics/comments/by-post")
    print("  GET    /api/v1/orgs/{org_id}/analytics/top-commenters")
    print("\n" + "=" * 60)
    print("Total Endpoints: 19")
    print("=" * 60)
    print("\nStarting server on http://localhost:5000")
    print("Use X-API-Key header for authentication\n")

    app.run(debug=True, port=5000)
