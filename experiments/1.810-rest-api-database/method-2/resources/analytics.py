"""
Search & Analytics API Resources
Implements endpoints as per API specification.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from models import Post, User, Comment
from database import get_db_session
from serializers import serialize_post_brief, serialize_pagination
from middleware import require_auth


class SearchResource(Resource):
    """Search posts endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        Search posts by title/content.

        GET /api/v1/orgs/{org_id}/search?q=query
        """
        session = get_db_session()

        try:
            # Parse query parameters
            q = request.args.get('q')
            if not q:
                return ({
                    'error': 'Bad Request',
                    'message': 'Search query parameter "q" is required'
                }), 400

            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)

            # Validate pagination
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 20

            # Build search query - MUST filter by org_id
            # Search in title and content (case-insensitive)
            search_pattern = f"%{q}%"
            query = session.query(Post).filter(
                Post.org_id == org_id,
                Post.status == 'published',  # Only search published posts
                or_(
                    Post.title.ilike(search_pattern),
                    Post.content.ilike(search_pattern)
                )
            ).options(
                joinedload(Post.author)
            ).order_by(Post.created_at.desc())

            # Get total count
            total = query.count()

            # Apply pagination
            offset = (page - 1) * per_page
            posts = query.offset(offset).limit(per_page).all()

            # Serialize results with content preview
            results = []
            for post in posts:
                result = {
                    'id': post.id,
                    'title': post.title,
                    'content_preview': post.content[:200] + '...' if len(post.content) > 200 else post.content,
                    'author': {
                        'username': post.author.username
                    } if post.author else None,
                    'created_at': post.created_at.isoformat() if post.created_at else None
                }
                results.append(result)

            return ({
                'results': results,
                'pagination': serialize_pagination(page, per_page, total)
            })

        finally:
            session.close()


class PostsByUserResource(Resource):
    """Posts by user analytics endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        Get post count by user.

        GET /api/v1/orgs/{org_id}/analytics/posts/by-user
        """
        session = get_db_session()

        try:
            # Query post counts by user
            results = session.query(
                User.id.label('user_id'),
                User.username,
                func.count(Post.id).label('post_count'),
                func.sum(func.case([(Post.status == 'published', 1)], else_=0)).label('published_count'),
                func.sum(func.case([(Post.status == 'draft', 1)], else_=0)).label('draft_count')
            ).outerjoin(
                Post, User.id == Post.author_id
            ).filter(
                User.org_id == org_id
            ).group_by(
                User.id, User.username
            ).order_by(
                func.count(Post.id).desc()
            ).all()

            # Serialize results
            analytics = []
            for row in results:
                analytics.append({
                    'user_id': row.user_id,
                    'username': row.username,
                    'post_count': row.post_count,
                    'published_count': row.published_count or 0,
                    'draft_count': row.draft_count or 0
                })

            return ({'analytics': analytics})

        finally:
            session.close()


class CommentsByPostResource(Resource):
    """Comments by post analytics endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        Get comment count by post.

        GET /api/v1/orgs/{org_id}/analytics/comments/by-post
        """
        session = get_db_session()

        try:
            # Query comment counts by post
            results = session.query(
                Post.id.label('post_id'),
                Post.title.label('post_title'),
                func.count(Comment.id).label('comment_count')
            ).outerjoin(
                Comment, Post.id == Comment.post_id
            ).filter(
                Post.org_id == org_id
            ).group_by(
                Post.id, Post.title
            ).order_by(
                func.count(Comment.id).desc()
            ).all()

            # Serialize results
            analytics = []
            for row in results:
                analytics.append({
                    'post_id': row.post_id,
                    'post_title': row.post_title,
                    'comment_count': row.comment_count
                })

            return ({'analytics': analytics})

        finally:
            session.close()


class TopCommentersResource(Resource):
    """Top commenters analytics endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        Get top commenters in organization.

        GET /api/v1/orgs/{org_id}/analytics/top-commenters?limit=10
        """
        session = get_db_session()

        try:
            # Parse query parameters
            limit = request.args.get('limit', 10, type=int)
            if limit < 1 or limit > 100:
                limit = 10

            # Query top commenters
            # Join comments to posts to filter by org_id
            results = session.query(
                User.id.label('user_id'),
                User.username,
                func.count(Comment.id).label('comment_count')
            ).join(
                Comment, User.id == Comment.author_id
            ).join(
                Post, Comment.post_id == Post.id
            ).filter(
                Post.org_id == org_id
            ).group_by(
                User.id, User.username
            ).order_by(
                func.count(Comment.id).desc()
            ).limit(limit).all()

            # Serialize results
            top_commenters = []
            for row in results:
                top_commenters.append({
                    'user_id': row.user_id,
                    'username': row.username,
                    'comment_count': row.comment_count
                })

            return ({'top_commenters': top_commenters})

        finally:
            session.close()
