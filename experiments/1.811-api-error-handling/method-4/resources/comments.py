"""
Comment API Resources

GREEN PHASE: Implementation for nested comment resources.
"""

from flask import request, jsonify
from flask_restful import Resource
from models import Comment, Post, User
from serializers import serialize_comment
from errors import api_abort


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
        Create comment on post.

        Implements:
        - test_create_comment_success
        - test_create_comment_post_not_found
        - test_cannot_comment_on_post_in_different_org (SECURITY)
        - test_cannot_comment_on_draft_post (BUSINESS RULE)
        """
        from app import db
        from validators import can_comment_on_post

        # SECURITY: Verify post belongs to org
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        # BUSINESS RULE: Cannot comment on unpublished post
        can_comment_on_post(post)

        data = request.get_json()

        if not data:
            api_abort(400, message='Request body is required')

        if 'content' not in data:
            api_abort(400, message='Content is required')
        if 'author_id' not in data:
            api_abort(400, message='Author ID is required')

        # SECURITY: Verify author belongs to org
        author = db.query(User).filter(
            User.id == data['author_id'],
            User.org_id == org_id
        ).first()

        if not author:
            api_abort(403, message='Author does not belong to this organization')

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

    def get(self, org_id, comment_id):
        """
        Get single comment.

        Implements:
        - test_comment_not_found_returns_404
        """
        from app import db

        # SECURITY: Filter by both comment_id AND org_id
        comment = db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.org_id == org_id
        ).first()

        if not comment:
            api_abort(404, message=f'Comment {comment_id} not found in organization {org_id}')

        return serialize_comment(comment)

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
