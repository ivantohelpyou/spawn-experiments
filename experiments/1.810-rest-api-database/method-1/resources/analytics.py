"""
Analytics and search REST API resources.

Provides search and aggregation endpoints with multi-tenant security.
"""

from flask import request, jsonify, g
from flask_restful import Resource

from database import get_session
from serializers import serialize_post, paginate_response, error_response
from middleware.auth import combined_auth
import queries


class SearchResource(Resource):
    """Search endpoint - Search posts by title/content."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """Search posts by query string."""
        # Parse query params
        query = request.args.get('q', '')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        if not query:
            return error_response("Search query 'q' is required", 400), 400

        if len(query) < 2:
            return error_response("Search query must be at least 2 characters", 400), 400

        # Validate pagination params
        if page < 1 or per_page < 1 or per_page > 100:
            return error_response("Invalid pagination parameters", 400), 400

        session = get_session()
        try:
            # Search posts using queries module
            posts = queries.search_posts(session, org_id, query)

            # Calculate pagination
            total = len(posts)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_posts = posts[start:end]

            response = paginate_response(
                paginated_posts, page, per_page, total,
                lambda p: serialize_post(p, include_comments=False, include_tags=False)
            )

            # Add search metadata
            response['search_query'] = query
            response['search_results_count'] = total

            return jsonify(response)

        finally:
            session.close()


class PostsByUserAnalyticsResource(Resource):
    """Analytics endpoint - Post count by user."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """Get post count by user (aggregation)."""
        session = get_session()
        try:
            # Use queries module for aggregation
            post_counts = queries.get_post_count_by_user(session, org_id)

            # Transform to list of dicts
            results = [
                {
                    'user_id': user_id,
                    'username': username,
                    'post_count': count
                }
                for user_id, username, count in post_counts
            ]

            return jsonify({
                'org_id': org_id,
                'analytics_type': 'posts_by_user',
                'results': results,
                'total_users': len(results)
            })

        finally:
            session.close()


class CommentsByPostAnalyticsResource(Resource):
    """Analytics endpoint - Comment count by post."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """Get comment count by post (aggregation)."""
        session = get_session()
        try:
            # Use queries module for aggregation
            comment_counts = queries.get_comment_count_by_post(session, org_id)

            # Transform to list of dicts
            results = [
                {
                    'post_id': post_id,
                    'post_title': title,
                    'comment_count': count
                }
                for post_id, title, count in comment_counts
            ]

            return jsonify({
                'org_id': org_id,
                'analytics_type': 'comments_by_post',
                'results': results,
                'total_posts': len(results)
            })

        finally:
            session.close()


class TopCommentersResource(Resource):
    """Analytics endpoint - Top commenters."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """Get top commenters (users with most comments)."""
        # Parse query params
        limit = request.args.get('limit', 10, type=int)

        # Validate limit
        if limit < 1 or limit > 100:
            return error_response("Limit must be between 1 and 100", 400), 400

        session = get_session()
        try:
            # Use queries module for aggregation
            top_commenters = queries.get_top_commenters(session, org_id, limit)

            # Transform to list of dicts
            results = [
                {
                    'user_id': user_id,
                    'username': username,
                    'comment_count': count
                }
                for user_id, username, count in top_commenters
            ]

            return jsonify({
                'org_id': org_id,
                'analytics_type': 'top_commenters',
                'limit': limit,
                'results': results
            })

        finally:
            session.close()
