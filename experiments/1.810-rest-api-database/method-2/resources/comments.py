"""
Comment Management API Resources
Implements endpoints as per API specification.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.orm import joinedload

from models import Comment, Post, User
from database import get_db_session
from serializers import (
    serialize_comment, serialize_pagination,
    validate_comment_input
)
from middleware import require_auth


class PostCommentListResource(Resource):
    """Comments for a specific post endpoint."""

    @require_auth
    def get(self, org_id, post_id, authenticated_org_id):
        """
        List comments for a post.

        GET /api/v1/orgs/{org_id}/posts/{post_id}/comments
        """
        session = get_db_session()

        try:
            # Validate post exists and belongs to org
            post = session.query(Post).filter(
                Post.id == post_id,
                Post.org_id == org_id
            ).first()
            if not post:
                return ({
                    'error': 'Not Found',
                    'message': 'Post not found'
                }), 404

            # Parse query parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)

            # Validate pagination
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 50

            # Build query
            query = session.query(Comment).filter(
                Comment.post_id == post_id
            ).options(
                joinedload(Comment.author)
            ).order_by(Comment.created_at.asc())

            # Get total count
            total = query.count()

            # Apply pagination
            offset = (page - 1) * per_page
            comments = query.offset(offset).limit(per_page).all()

            # Serialize response
            return ({
                'comments': [serialize_comment(c, include_author=True) for c in comments],
                'pagination': serialize_pagination(page, per_page, total)
            })

        finally:
            session.close()

    @require_auth
    def post(self, org_id, post_id, authenticated_org_id):
        """
        Create comment on post.

        POST /api/v1/orgs/{org_id}/posts/{post_id}/comments
        """
        session = get_db_session()

        try:
            # Validate post exists and belongs to org
            post = session.query(Post).filter(
                Post.id == post_id,
                Post.org_id == org_id
            ).first()
            if not post:
                return ({
                    'error': 'Not Found',
                    'message': 'Post not found'
                }), 404

            # Parse request body
            data = request.get_json()
            if not data:
                return ({
                    'error': 'Bad Request',
                    'message': 'Request body is required'
                }), 400

            # Validate input
            errors = validate_comment_input(data, is_update=False)
            if errors:
                return ({
                    'error': 'Validation Error',
                    'message': 'Invalid input',
                    'details': errors
                }), 400

            # Validate author exists in org
            author = session.query(User).filter(
                User.id == data['author_id'],
                User.org_id == org_id
            ).first()

            if not author:
                return ({
                    'error': 'Not Found',
                    'message': 'Author not found in organization'
                }), 404

            # Create comment
            comment = Comment(
                post_id=post_id,
                author_id=data['author_id'],
                content=data['content']
            )

            session.add(comment)
            session.commit()
            session.refresh(comment)

            # Reload with author
            comment = session.query(Comment).filter(
                Comment.id == comment.id
            ).options(joinedload(Comment.author)).first()

            return (serialize_comment(comment, include_author=True)), 201

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()


class CommentListResource(Resource):
    """Comment collection endpoint (for analytics)."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        List all comments in organization.

        GET /api/v1/orgs/{org_id}/comments
        """
        session = get_db_session()

        try:
            # Parse query parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)

            # Validate pagination
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 50

            # Build query - join to posts to filter by org_id
            query = session.query(Comment).join(
                Post, Comment.post_id == Post.id
            ).filter(
                Post.org_id == org_id
            ).options(
                joinedload(Comment.author)
            ).order_by(Comment.created_at.desc())

            # Get total count
            total = query.count()

            # Apply pagination
            offset = (page - 1) * per_page
            comments = query.offset(offset).limit(per_page).all()

            # Serialize response
            return ({
                'comments': [serialize_comment(c, include_author=True) for c in comments],
                'pagination': serialize_pagination(page, per_page, total)
            })

        finally:
            session.close()


class CommentResource(Resource):
    """Individual comment endpoint."""

    @require_auth
    def get(self, org_id, comment_id, authenticated_org_id):
        """
        Get comment details.

        GET /api/v1/orgs/{org_id}/comments/{comment_id}
        """
        session = get_db_session()

        try:
            # Get comment with org validation (via post)
            comment = session.query(Comment).join(
                Post, Comment.post_id == Post.id
            ).filter(
                Comment.id == comment_id,
                Post.org_id == org_id
            ).options(joinedload(Comment.author)).first()

            if not comment:
                return ({
                    'error': 'Not Found',
                    'message': 'Comment not found'
                }), 404

            return (serialize_comment(comment, include_author=True))

        finally:
            session.close()

    @require_auth
    def put(self, org_id, comment_id, authenticated_org_id):
        """
        Update comment.

        PUT /api/v1/orgs/{org_id}/comments/{comment_id}
        """
        session = get_db_session()

        try:
            # Get comment with org validation (via post)
            comment = session.query(Comment).join(
                Post, Comment.post_id == Post.id
            ).filter(
                Comment.id == comment_id,
                Post.org_id == org_id
            ).first()

            if not comment:
                return ({
                    'error': 'Not Found',
                    'message': 'Comment not found'
                }), 404

            # Parse request body
            data = request.get_json()
            if not data:
                return ({
                    'error': 'Bad Request',
                    'message': 'Request body is required'
                }), 400

            # Validate input
            errors = validate_comment_input(data, is_update=True)
            if errors:
                return ({
                    'error': 'Validation Error',
                    'message': 'Invalid input',
                    'details': errors
                }), 400

            # Update content
            if 'content' in data:
                comment.content = data['content']

            session.commit()
            session.refresh(comment)

            # Reload with author
            comment = session.query(Comment).filter(
                Comment.id == comment_id
            ).options(joinedload(Comment.author)).first()

            return (serialize_comment(comment, include_author=True))

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()

    @require_auth
    def delete(self, org_id, comment_id, authenticated_org_id):
        """
        Delete comment.

        DELETE /api/v1/orgs/{org_id}/comments/{comment_id}
        """
        session = get_db_session()

        try:
            # Get comment with org validation (via post)
            comment = session.query(Comment).join(
                Post, Comment.post_id == Post.id
            ).filter(
                Comment.id == comment_id,
                Post.org_id == org_id
            ).first()

            if not comment:
                return ({
                    'error': 'Not Found',
                    'message': 'Comment not found'
                }), 404

            # Delete comment
            session.delete(comment)
            session.commit()

            return '', 204

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()
