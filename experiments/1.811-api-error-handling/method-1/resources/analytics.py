"""
Analytics API Resources

GREEN PHASE: Search and analytics endpoints.
"""

from flask import request, jsonify, abort
from flask_restful import Resource
from sqlalchemy import func, or_
from models import Post, Comment, User


class SearchResource(Resource):
    """Search posts by title/content."""

    def get(self, org_id):
        """
        Search posts in organization.

        Implements:
        - test_search_posts_success
        - test_search_posts_no_results
        """
        from app import db

        query_string = request.args.get('q', '')

        if not query_string:
            return jsonify({'results': []})

        # SECURITY: Filter by org_id
        # Search in title and content
        posts = db.query(Post).filter(
            Post.org_id == org_id,
            or_(
                Post.title.ilike(f'%{query_string}%'),
                Post.content.ilike(f'%{query_string}%')
            )
        ).all()

        from serializers import serialize_post

        return jsonify({
            'results': [serialize_post(post) for post in posts]
        })


class PostsByUserResource(Resource):
    """Post count by user analytics."""

    def get(self, org_id):
        """
        Get post count by user.

        Implements:
        - test_posts_by_user_analytics
        """
        from app import db

        # SECURITY: Filter by org_id
        results = db.query(
            User.id.label('user_id'),
            User.username.label('username'),
            func.count(Post.id).label('post_count')
        ).outerjoin(
            Post, (Post.author_id == User.id) & (Post.org_id == org_id)
        ).filter(
            User.org_id == org_id
        ).group_by(
            User.id, User.username
        ).all()

        analytics = [
            {
                'user_id': r.user_id,
                'username': r.username,
                'post_count': r.post_count
            }
            for r in results
        ]

        return jsonify({'analytics': analytics})


class CommentsByPostResource(Resource):
    """Comment count by post analytics."""

    def get(self, org_id):
        """
        Get comment count by post.

        Implements:
        - test_comments_by_post_analytics
        """
        from app import db

        # SECURITY: Filter by org_id
        results = db.query(
            Post.id.label('post_id'),
            Post.title.label('post_title'),
            func.count(Comment.id).label('comment_count')
        ).outerjoin(
            Comment, (Comment.post_id == Post.id) & (Comment.org_id == org_id)
        ).filter(
            Post.org_id == org_id
        ).group_by(
            Post.id, Post.title
        ).all()

        analytics = [
            {
                'post_id': r.post_id,
                'post_title': r.post_title,
                'comment_count': r.comment_count
            }
            for r in results
        ]

        return jsonify({'analytics': analytics})


class TopCommentersResource(Resource):
    """Top commenters analytics."""

    def get(self, org_id):
        """
        Get top commenters by comment count.

        Implements:
        - test_top_commenters_analytics
        """
        from app import db

        limit = request.args.get('limit', 10, type=int)

        # SECURITY: Filter by org_id
        results = db.query(
            User.id.label('user_id'),
            User.username.label('username'),
            func.count(Comment.id).label('comment_count')
        ).join(
            Comment, (Comment.author_id == User.id) & (Comment.org_id == org_id)
        ).filter(
            User.org_id == org_id
        ).group_by(
            User.id, User.username
        ).order_by(
            func.count(Comment.id).desc()
        ).limit(limit).all()

        analytics = [
            {
                'user_id': r.user_id,
                'username': r.username,
                'comment_count': r.comment_count
            }
            for r in results
        ]

        return jsonify({'analytics': analytics})
