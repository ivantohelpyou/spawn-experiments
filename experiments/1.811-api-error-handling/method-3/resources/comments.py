"""
Comment API Resources

GREEN PHASE: Implementation written AFTER tests.
UPGRADED FOR ERROR HANDLING: Uses validators and comprehensive error handling.
"""

from flask import request, jsonify
from flask_restful import Resource
from models import Comment, Post
from serializers import serialize_comment
from errors import api_abort, NotFoundError
from validators import validate_comment_data, validate_comment_on_post


class PostCommentListResource(Resource):
    """Comments for a specific post."""

    def get(self, org_id, post_id):
        """List comments for a post."""
        from app import db

        # SECURITY: Verify post belongs to org
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            raise NotFoundError(f'Post {post_id} not found')

        # Get comments for this post
        comments = db.query(Comment).filter(
            Comment.post_id == post_id,
            Comment.org_id == org_id
        ).all()

        return jsonify({
            'comments': [serialize_comment(c) for c in comments]
        })

    def post(self, org_id, post_id):
        """Create comment on a post with validation."""
        from app import db

        # SECURITY: Verify post belongs to org
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(400, 'Post not found')

        # Business rule: Cannot comment on draft post
        validate_comment_on_post(post)

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # Validate comment data
        validate_comment_data(data)

        # Create comment
        comment = Comment(
            post_id=post_id,
            author_id=data['author_id'],
            content=data['content'],
            org_id=org_id,
            is_approved=data.get('is_approved', False)
        )

        db.add(comment)
        db.commit()

        return serialize_comment(comment), 201


class CommentListResource(Resource):
    """All comments in an organization."""

    def get(self, org_id):
        """List comments in organization."""
        from app import db

        # SECURITY: Filter by org_id
        comments = db.query(Comment).filter(Comment.org_id == org_id).all()

        return jsonify({
            'comments': [serialize_comment(c) for c in comments]
        })


class CommentResource(Resource):
    """Individual comment endpoint."""

    def get(self, org_id, comment_id):
        """Get comment details."""
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            raise NotFoundError(f'Comment {comment_id} not found')

        return serialize_comment(comment)

    def put(self, org_id, comment_id):
        """Update comment with validation."""
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            raise NotFoundError(f'Comment {comment_id} not found')

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # Validate and update
        if 'content' in data:
            validate_comment_data({'content': data['content']})
            comment.content = data['content']

        if 'is_approved' in data:
            comment.is_approved = data['is_approved']

        db.commit()

        return serialize_comment(comment)

    def delete(self, org_id, comment_id):
        """Delete comment."""
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            raise NotFoundError(f'Comment {comment_id} not found')

        db.delete(comment)
        db.commit()

        return '', 204
