"""
Flask-RESTful API for multi-tenant blog system.

Production-ready REST API with comprehensive error handling,
authentication, and multi-tenant security.
"""

from flask import Flask, jsonify
from flask_restful import Api

from resources.users import UserListResource, UserResource
from resources.posts import PostListResource, PostResource, PostPublishResource
from resources.comments import CommentListResource, CommentResource
from resources.analytics import (
    SearchResource,
    PostsByUserAnalyticsResource,
    CommentsByPostAnalyticsResource,
    TopCommentersResource
)


def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)

    # Configuration
    app.config['PROPAGATE_EXCEPTIONS'] = True
    app.config['RESTFUL_JSON'] = {
        'ensure_ascii': False
    }

    # Initialize Flask-RESTful API
    api = Api(app, catch_all_404s=True)

    # Register User resources
    api.add_resource(
        UserListResource,
        '/api/v1/orgs/<int:org_id>/users'
    )
    api.add_resource(
        UserResource,
        '/api/v1/orgs/<int:org_id>/users/<int:user_id>'
    )

    # Register Post resources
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

    # Register Comment resources
    api.add_resource(
        CommentListResource,
        '/api/v1/orgs/<int:org_id>/posts/<int:post_id>/comments'
    )
    api.add_resource(
        CommentResource,
        '/api/v1/orgs/<int:org_id>/comments/<int:comment_id>'
    )

    # Register Analytics resources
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

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource was not found',
            'status_code': 404
        }), 404

    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 errors."""
        return jsonify({
            'error': 'Bad Request',
            'message': str(error),
            'status_code': 400
        }), 400

    @app.errorhandler(403)
    def forbidden(error):
        """Handle 403 errors."""
        return jsonify({
            'error': 'Forbidden',
            'message': 'You do not have permission to access this resource',
            'status_code': 403
        }), 403

    @app.errorhandler(409)
    def conflict(error):
        """Handle 409 errors."""
        return jsonify({
            'error': 'Conflict',
            'message': str(error),
            'status_code': 409
        }), 409

    @app.errorhandler(500)
    def internal_server_error(error):
        """Handle 500 errors."""
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'status_code': 500
        }), 500

    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'service': 'blog-api',
            'version': '1.0.0'
        })

    # API documentation endpoint
    @app.route('/')
    def index():
        """API documentation root."""
        return jsonify({
            'service': 'Blog API',
            'version': 'v1',
            'endpoints': {
                'users': {
                    'list': 'GET /api/v1/orgs/{org_id}/users',
                    'create': 'POST /api/v1/orgs/{org_id}/users',
                    'get': 'GET /api/v1/orgs/{org_id}/users/{user_id}',
                    'update': 'PUT /api/v1/orgs/{org_id}/users/{user_id}',
                    'delete': 'DELETE /api/v1/orgs/{org_id}/users/{user_id}'
                },
                'posts': {
                    'list': 'GET /api/v1/orgs/{org_id}/posts',
                    'create': 'POST /api/v1/orgs/{org_id}/posts',
                    'get': 'GET /api/v1/orgs/{org_id}/posts/{post_id}',
                    'update': 'PUT /api/v1/orgs/{org_id}/posts/{post_id}',
                    'delete': 'DELETE /api/v1/orgs/{org_id}/posts/{post_id}',
                    'publish': 'POST /api/v1/orgs/{org_id}/posts/{post_id}/publish'
                },
                'comments': {
                    'list': 'GET /api/v1/orgs/{org_id}/posts/{post_id}/comments',
                    'create': 'POST /api/v1/orgs/{org_id}/posts/{post_id}/comments',
                    'get': 'GET /api/v1/orgs/{org_id}/comments/{comment_id}',
                    'update': 'PUT /api/v1/orgs/{org_id}/comments/{comment_id}',
                    'delete': 'DELETE /api/v1/orgs/{org_id}/comments/{comment_id}'
                },
                'analytics': {
                    'search': 'GET /api/v1/orgs/{org_id}/search?q={query}',
                    'posts_by_user': 'GET /api/v1/orgs/{org_id}/analytics/posts/by-user',
                    'comments_by_post': 'GET /api/v1/orgs/{org_id}/analytics/comments/by-post',
                    'top_commenters': 'GET /api/v1/orgs/{org_id}/analytics/top-commenters?limit=10'
                }
            },
            'authentication': 'Use Authorization: Bearer <api-key> or X-API-Key: <api-key>',
            'documentation': 'See README.md for detailed API documentation'
        })

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
