"""
Post management REST API resources.

Provides CRUD operations for posts with publish workflow and multi-tenant security.
"""

from flask import request, jsonify, g
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from models import Post
from database import get_session
from serializers import (
    serialize_post, paginate_response, error_response,
    validate_post_status
)
from middleware.auth import combined_auth
import queries
import transactions


class PostListResource(Resource):
    """Post collection endpoint - List and Create posts."""

    method_decorators = [combined_auth]

    def get(self, org_id):
        """List posts in organization (paginated, filtered)."""
        # Parse query params
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')  # Optional filter
        author_id = request.args.get('author_id', type=int)  # Optional filter

        # Validate pagination params
        if page < 1 or per_page < 1 or per_page > 100:
            return error_response("Invalid pagination parameters", 400), 400

        # Validate status filter
        if status and not validate_post_status(status):
            return error_response(
                f"Invalid status. Must be one of: draft, published, archived",
                400
            ), 400

        session = get_session()
        try:
            # Get posts based on filters
            if status:
                posts = queries.get_posts_by_status(session, org_id, status)
            elif author_id:
                posts = queries.get_posts_by_user(session, author_id, org_id)
            else:
                posts = queries.get_all_posts(session, org_id)

            # Calculate pagination
            total = len(posts)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_posts = posts[start:end]

            # Serialize without comments/tags for list view
            response = paginate_response(
                paginated_posts, page, per_page, total,
                lambda p: serialize_post(p, include_comments=False, include_tags=False)
            )

            return jsonify(response)

        finally:
            session.close()

    def post(self, org_id):
        """Create new post."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        # Validate required fields
        required_fields = ['title', 'content', 'author_id']
        missing_fields = [f for f in required_fields if f not in data]

        if missing_fields:
            return error_response(
                f"Missing required fields: {', '.join(missing_fields)}",
                400,
                {'missing_fields': missing_fields}
            ), 400

        # Validate status if provided
        status = data.get('status', 'draft')
        if not validate_post_status(status):
            return error_response(
                f"Invalid status. Must be one of: draft, published, archived",
                400
            ), 400

        session = get_session()
        try:
            # Validate author exists and belongs to org
            author = queries.get_user_by_id(session, data['author_id'], org_id)
            if not author:
                return error_response(
                    f"Author {data['author_id']} not found in organization {org_id}",
                    404
                ), 404

            # Create post using transaction pattern
            post = transactions.create_post_with_tags(
                session,
                title=data['title'],
                content=data['content'],
                author_id=data['author_id'],
                org_id=org_id,
                status=status,
                tag_names=data.get('tags', [])
            )

            return jsonify(serialize_post(post, include_tags=True)), 201

        except ValueError as e:
            session.rollback()
            return error_response(str(e), 400), 400
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()


class PostResource(Resource):
    """Individual post endpoint - Get, Update, Delete post."""

    method_decorators = [combined_auth]

    def get(self, org_id, post_id):
        """Get post details with comments and tags."""
        session = get_session()
        try:
            post = queries.get_post_with_details(session, post_id, org_id)

            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            return jsonify(serialize_post(post, include_comments=True, include_tags=True))

        finally:
            session.close()

    def put(self, org_id, post_id):
        """Update post."""
        data = request.get_json()

        if not data:
            return error_response("Request body is required", 400), 400

        session = get_session()
        try:
            post = queries.get_post_by_id(session, post_id, org_id)

            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            # Update allowed fields
            if 'title' in data:
                post.title = data['title']

            if 'content' in data:
                post.content = data['content']

            if 'status' in data:
                if not validate_post_status(data['status']):
                    return error_response(
                        f"Invalid status. Must be one of: draft, published, archived",
                        400
                    ), 400
                post.status = data['status']

                # Set published_at when transitioning to published
                if data['status'] == 'published' and not post.published_at:
                    post.published_at = datetime.utcnow()

            session.commit()
            session.refresh(post)

            return jsonify(serialize_post(post, include_tags=True))

        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()

    def delete(self, org_id, post_id):
        """Delete post."""
        session = get_session()
        try:
            post = queries.get_post_by_id(session, post_id, org_id)

            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            # Use transaction for cascading delete
            transactions.delete_post_cascade(session, post_id, org_id)

            return '', 204

        except ValueError as e:
            return error_response(str(e), 404), 404
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()


class PostPublishResource(Resource):
    """Post publish endpoint - Change post status to published."""

    method_decorators = [combined_auth]

    def post(self, org_id, post_id):
        """Publish a post (change status from draft to published)."""
        session = get_session()
        try:
            post = queries.get_post_by_id(session, post_id, org_id)

            if not post:
                return error_response(
                    f"Post {post_id} not found in organization {org_id}",
                    404
                ), 404

            # Validate current status
            if post.status == 'published':
                return error_response("Post is already published", 400), 400

            if post.status == 'archived':
                return error_response("Cannot publish archived post", 400), 400

            # Publish post using transaction
            transactions.publish_post(session, post_id, org_id)
            session.refresh(post)

            return jsonify({
                'message': 'Post published successfully',
                'post': serialize_post(post)
            }), 200

        except ValueError as e:
            return error_response(str(e), 400), 400
        except Exception as e:
            session.rollback()
            return error_response(f"Internal server error: {str(e)}", 500), 500
        finally:
            session.close()
