"""
Comment Management API Resources

RISK ASSESSMENT:
- POST /posts/{id}/comments - MEDIUM (nested resource creation)
- GET /posts/{id}/comments - MEDIUM (simple query)
- PUT /comments/{id} - MEDIUM (simple update)
- DELETE /comments/{id} - MEDIUM (simple delete)
"""

from flask import request, jsonify, current_app
from flask_restful import Resource
from middleware.auth import require_org_auth, validate_resource_ownership
from serializers import serialize_comment
from models import Comment, Post
from queries import get_post_by_id, get_comments_by_post


class PostCommentListResource(Resource):
    """Post comments collection endpoint (nested resource)."""

    @require_org_auth
    def get(self, org_id, post_id):
        """
        MEDIUM RISK: List comments for a post.
        Direct implementation - uses proven query library.
        """
        db_session = current_app.db_session

        # Validate post exists and belongs to org
        post = get_post_by_id(db_session, post_id, org_id)
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        # Get comments using query library
        comments = get_comments_by_post(db_session, post_id, org_id)

        # Serialize
        comments_data = [serialize_comment(c) for c in comments]

        return ({'comments': comments_data})

    @require_org_auth
    def post(self, org_id, post_id):
        """
        MEDIUM RISK: Add comment to post.
        Direct implementation - simple creation.
        """
        db_session = current_app.db_session

        # Validate post exists and belongs to org
        post = get_post_by_id(db_session, post_id, org_id)
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        data = request.get_json()

        # Validate required fields
        required_fields = ['content', 'author_id']
        for field in required_fields:
            if field not in data:
                return ({
                    'error': 'Bad Request',
                    'message': f'Missing required field: {field}'
                }), 400

        # Create comment
        comment = Comment(
            content=data['content'],
            author_id=data['author_id'],
            post_id=post_id,
            org_id=org_id
        )

        db_session.add(comment)

        try:
            db_session.commit()
            return ({'comment': serialize_comment(comment)}), 201

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500


class CommentResource(Resource):
    """Individual comment endpoint."""

    @require_org_auth
    def put(self, org_id, comment_id):
        """
        MEDIUM RISK: Update comment.
        Direct implementation - simple field updates.
        """
        db_session = current_app.db_session

        comment = db_session.query(Comment).filter_by(
            id=comment_id,
            org_id=org_id
        ).first()

        # Validate ownership
        error = validate_resource_ownership(comment, org_id, 'comment')
        if error:
            return error

        data = request.get_json()

        # Update allowed fields
        if 'content' in data:
            comment.content = data['content']

        try:
            db_session.commit()
            return ({'comment': serialize_comment(comment)})

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

    @require_org_auth
    def delete(self, org_id, comment_id):
        """
        MEDIUM RISK: Delete comment.
        Direct implementation - simple delete.
        """
        db_session = current_app.db_session

        comment = db_session.query(Comment).filter_by(
            id=comment_id,
            org_id=org_id
        ).first()

        # Validate ownership
        error = validate_resource_ownership(comment, org_id, 'comment')
        if error:
            return error

        try:
            db_session.delete(comment)
            db_session.commit()
            return '', 204

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500
