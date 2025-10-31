"""
Search & Analytics API Resources

RISK ASSESSMENT:
- GET /search - MEDIUM (uses proven query library)
- GET /analytics/posts/by-user - MEDIUM (aggregation)
- GET /analytics/comments/by-post - MEDIUM (aggregation)
- GET /analytics/top-commenters - MEDIUM (aggregation)
"""

from flask import request, jsonify, current_app
from flask_restful import Resource
from middleware.auth import require_org_auth
from models import User, Post, Comment
from sqlalchemy import func


class SearchResource(Resource):
    """Search posts endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: Search posts by title/content.
        Direct implementation - uses proven query patterns.
        """
        query = request.args.get('q', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))

        if not query:
            return ({
                'error': 'Bad Request',
                'message': 'Query parameter "q" is required'
            }), 400

        db_session = current_app.db_session

        # Search in title and content
        posts = db_session.query(Post).filter(
            Post.org_id == org_id,
            (Post.title.ilike(f'%{query}%')) | (Post.content.ilike(f'%{query}%'))
        ).all()

        # Paginate
        total = len(posts)
        start = (page - 1) * per_page
        end = start + per_page
        posts_page = posts[start:end]

        # Serialize
        from serializers import serialize_post
        posts_data = [serialize_post(p) for p in posts_page]

        return ({
            'results': posts_data,
            'query': query,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })


class PostsByUserAnalyticsResource(Resource):
    """Posts by user analytics endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: Post count by user.
        Direct implementation - simple aggregation.
        """
        db_session = current_app.db_session

        # Aggregate posts by user
        results = db_session.query(
            User.id,
            User.username,
            func.count(Post.id).label('post_count')
        ).outerjoin(Post, Post.author_id == User.id).filter(
            User.org_id == org_id
        ).group_by(User.id, User.username).all()

        data = [
            {
                'user_id': r[0],
                'username': r[1],
                'post_count': r[2]
            }
            for r in results
        ]

        return ({'analytics': data})


class CommentsByPostAnalyticsResource(Resource):
    """Comments by post analytics endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: Comment count by post.
        Direct implementation - simple aggregation.
        """
        db_session = current_app.db_session

        # Aggregate comments by post
        results = db_session.query(
            Post.id,
            Post.title,
            func.count(Comment.id).label('comment_count')
        ).outerjoin(Comment, Comment.post_id == Post.id).filter(
            Post.org_id == org_id
        ).group_by(Post.id, Post.title).all()

        data = [
            {
                'post_id': r[0],
                'post_title': r[1],
                'comment_count': r[2]
            }
            for r in results
        ]

        return ({'analytics': data})


class TopCommentersResource(Resource):
    """Top commenters analytics endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: Top commenters by comment count.
        Direct implementation - simple aggregation with limit.
        """
        limit = int(request.args.get('limit', 10))

        db_session = current_app.db_session

        # Aggregate comments by user
        results = db_session.query(
            User.id,
            User.username,
            User.full_name,
            func.count(Comment.id).label('comment_count')
        ).join(Comment, Comment.author_id == User.id).filter(
            User.org_id == org_id
        ).group_by(User.id, User.username, User.full_name).order_by(
            func.count(Comment.id).desc()
        ).limit(limit).all()

        data = [
            {
                'user_id': r[0],
                'username': r[1],
                'full_name': r[2],
                'comment_count': r[3]
            }
            for r in results
        ]

        return ({'top_commenters': data, 'limit': limit})
