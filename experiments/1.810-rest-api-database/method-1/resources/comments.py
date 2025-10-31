"""
Comment management REST API resources.

Provides CRUD operations for comments with multi-tenant security.
"""

from flask import request, jsonify, g
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from models import Comment
from database import get_session
from serializers import serialize_comment, paginate_response, error_response
from middleware.auth import combined_auth
import queries
import transactions


class CommentListResource(Resource):
    """Comment collection endpoint - List comments for a post and Create comments."""

    method_decorators = [combined_auth]

    def get(self, org_id, post_id):
        """List comments for a post."""
        # Parse query params
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)

        # Validate pagination params
        if page < 1 or per_page < 1 or per_page > 100:
            return error_response("Invalid pagination parameters", 400), 400

        session = get_session()
        try:
            # Verify post exists and belongs to org
            post = queries.get_post_by_id(session, post_id, org_id)
            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            # Get comments for post
            comments = queries.get_comments_for_post(session, post_id, org_id)

            # Calculate pagination
            total = len(comments)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_comments = comments[start:end]

            response = paginate_response(
                paginated_comments, page, per_page, total, serialize_comment
            )

            return jsonify(response)

        finally:
            session.close()

    def post(self, org_id, post_id):
        """Add comment to a post."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        # Validate required fields
        required_fields = ['content', 'author_id']
        missing_fields = [f for f in required_fields if f not in data]

        if missing_fields:
            return error_response(
                f"Missing required fields: {', '.join(missing_fields)}",
                400,
                {'missing_fields': missing_fields}
            ), 400

        session = get_session()
        try:
            # Verify post exists and belongs to org
            post = queries.get_post_by_id(session, post_id, org_id)
            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            # Validate author exists and belongs to org
            author = queries.get_user_by_id(session, data['author_id'], org_id)
            if not author:
                return error_response(
                    f"Author {data['author_id']} not found in organization {org_id}",
                    404
                ), 404

            # Create comment using transaction pattern
            comment = transactions.add_comment_to_post(
                session,
                post_id=post_id,
                author_id=data['author_id'],
                content=data['content'],
                org_id=org_id
            )

            return jsonify(serialize_comment(comment)), 201

        except ValueError as e:
            session.rollback()
            return error_response(str(e), 400), 400
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()


class CommentResource(Resource):
    """Individual comment endpoint - Get, Update, Delete comment."""

    method_decorators = [combined_auth]

    def get(self, org_id, comment_id):
        """Get comment details."""
        session = get_session()
        try:
            comment = queries.get_comment_by_id(session, comment_id, org_id)

            if not comment:
                return error_response(
                    f"Comment {comment_id} not found in organization {org_id}",
                    404
                ), 404

            return jsonify(serialize_comment(comment))

        finally:
            session.close()

    def put(self, org_id, comment_id):
        """Update comment."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        if 'content' not in data:
            return error_response("Content field is required", 400), 400

        session = get_session()
        try:
            comment = queries.get_comment_by_id(session, comment_id, org_id)

            if not comment:
                return error_response(
                    f"Comment {comment_id} not found in organization {org_id}",
                    404
                ), 404

            # Update content
            comment.content = data['content']

            session.commit()
            session.refresh(comment)

            return jsonify(serialize_comment(comment))

        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()

    def delete(self, org_id, comment_id):
        """Delete comment."""
        session = get_session()
        try:
            comment = queries.get_comment_by_id(session, comment_id, org_id)

            if not comment:
                return error_response(
                    f"Comment {comment_id} not found in organization {org_id}",
                    404
                ), 404

            session.delete(comment)
            session.commit()

            return '', 204

        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()
