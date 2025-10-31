"""
Comment API Resources

METHOD 1: IMMEDIATE IMPLEMENTATION with business rule validation.
"""

from flask import request, jsonify
from flask_restful import Resource
from models import Comment, Post, User
from serializers import serialize_comment
from errors import ValidationError, UnprocessableEntityError, ForbiddenError, NotFoundError
from validators import validate_can_comment_on_post, validate_comment_content, validate_resource_exists


class PostCommentListResource(Resource):
    """Comments for a specific post."""

    def get(self, org_id, post_id):
        """
        List comments for a post.

        Implements:
        - test_list_comments_for_post
        """
        from app import db

        # SECURITY: Verify post belongs to org
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        # Get comments for this post
        comments = db.query(Comment).filter(
            Comment.post_id == post_id,
            Comment.org_id == org_id
        ).all()

        return jsonify({
            'comments': [serialize_comment(c) for c in comments]
        })

    def post(self, org_id, post_id):
        """
        Create comment on post with business rule validation.

        Business rules:
        - Cannot comment on draft posts (must be published)
        - Author must belong to same org
        - Content must be valid
        """
        from app import db

        # SECURITY: Verify post belongs to org
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        validate_resource_exists(post, 'post', post_id)

        # BUSINESS RULE: Check if post can accept comments
        validate_can_comment_on_post(post)

        data = request.get_json()

        if not data:
            raise ValidationError('Request body is required')

        if 'content' not in data:
            raise ValidationError(
                'Content is required',
                payload={'content': ['Content is required']}
            )
        if 'author_id' not in data:
            raise ValidationError(
                'Author ID is required',
                payload={'author_id': ['Author ID is required']}
            )

        # Validate content
        validate_comment_content(data['content'])

        # SECURITY: Verify author belongs to org
        author = db.query(User).filter(
            User.id == data['author_id'],
            User.org_id == org_id
        ).first()

        if not author:
            raise ForbiddenError(
                'Author does not belong to this organization',
                payload={'author_id': ['Author must belong to the same organization']}
            )

        # Create comment
        comment = Comment(
            content=data['content'],
            post_id=post_id,
            author_id=data['author_id'],
            org_id=org_id
        )

        db.add(comment)
        db.commit()

        return serialize_comment(comment), 201


class CommentResource(Resource):
    """Individual comment endpoint."""

    def put(self, org_id, comment_id):
        """
        Update comment.

        Implements:
        - test_update_comment_success
        """
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            api_abort(404, message=f'Comment {comment_id} not found in organization {org_id}')

        data = request.get_json()

        if not data:
            api_abort(400, message='Request body is required')

        if 'content' in data:
            comment.content = data['content']

        db.commit()

        return serialize_comment(comment)

    def delete(self, org_id, comment_id):
        """
        Delete comment.

        Implements:
        - test_delete_comment_success
        """
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            api_abort(404, message=f'Comment {comment_id} not found in organization {org_id}')

        db.delete(comment)
        db.commit()

        return '', 204


class CommentListResource(Resource):
    """All comments (not used in current spec but might be useful)."""

    def get(self, org_id):
        """List all comments in org."""
        from app import db

        comments = db.query(Comment).filter(Comment.org_id == org_id).all()

        return jsonify({
            'comments': [serialize_comment(c) for c in comments]
        })
