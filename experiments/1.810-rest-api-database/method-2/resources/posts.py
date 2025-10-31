"""
Post Management API Resources
Implements endpoints as per API specification.
"""

from datetime import datetime
from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.orm import joinedload

from models import Post, User, Tag
from database import get_db_session
from serializers import (
    serialize_post, serialize_post_brief, serialize_pagination,
    validate_post_input
)
from middleware import require_auth


class PostListResource(Resource):
    """Post collection endpoint."""

    @require_auth
    def get(self, org_id, authenticated_org_id):
        """
        List posts in organization (paginated, filtered).

        GET /api/v1/orgs/{org_id}/posts
        """
        session = get_db_session()

        try:
            # Parse query parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            status = request.args.get('status')
            author_id = request.args.get('author_id', type=int)
            tag = request.args.get('tag')
            sort = request.args.get('sort', 'created_at')
            order = request.args.get('order', 'desc')

            # Validate pagination
            if page < 1:
                page = 1
            if per_page < 1 or per_page > 100:
                per_page = 20

            # Build query - MUST filter by org_id
            query = session.query(Post).filter(Post.org_id == org_id)

            # Apply filters
            if status:
                query = query.filter(Post.status == status)
            if author_id:
                query = query.filter(Post.author_id == author_id)
            if tag:
                query = query.join(Post.tags).filter(Tag.name == tag)

            # Eager load relationships
            query = query.options(
                joinedload(Post.author),
                joinedload(Post.tags),
                joinedload(Post.comments)
            )

            # Apply sorting
            sort_column = getattr(Post, sort, Post.created_at)
            if order == 'asc':
                query = query.order_by(sort_column.asc())
            else:
                query = query.order_by(sort_column.desc())

            # Get total count
            total = query.count()

            # Apply pagination
            offset = (page - 1) * per_page
            posts = query.offset(offset).limit(per_page).all()

            # Serialize response
            return ({
                'posts': [serialize_post_brief(p, include_comment_count=True) for p in posts],
                'pagination': serialize_pagination(page, per_page, total)
            })

        finally:
            session.close()

    @require_auth
    def post(self, org_id, authenticated_org_id):
        """
        Create new post.

        POST /api/v1/orgs/{org_id}/posts
        """
        session = get_db_session()

        try:
            # Parse request body
            data = request.get_json()
            if not data:
                return ({
                    'error': 'Bad Request',
                    'message': 'Request body is required'
                }), 400

            # Validate input
            errors = validate_post_input(data, is_update=False)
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

            # Create post
            post = Post(
                org_id=org_id,
                author_id=data['author_id'],
                title=data['title'],
                content=data['content'],
                status=data.get('status', 'draft')
            )

            session.add(post)
            session.flush()  # Get post.id

            # Add tags if provided
            if 'tags' in data and data['tags']:
                for tag_name in data['tags']:
                    # Get or create tag
                    tag = session.query(Tag).filter(Tag.name == tag_name).first()
                    if not tag:
                        tag = Tag(name=tag_name)
                        session.add(tag)
                        session.flush()
                    post.tags.append(tag)

            session.commit()
            session.refresh(post)

            # Reload with relationships
            post = session.query(Post).filter(
                Post.id == post.id,
                Post.org_id == org_id
            ).options(
                joinedload(Post.author),
                joinedload(Post.tags)
            ).first()

            return (serialize_post(post, include_comments=False)), 201

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()


class PostResource(Resource):
    """Individual post endpoint."""

    @require_auth
    def get(self, org_id, post_id, authenticated_org_id):
        """
        Get post with comments and tags.

        GET /api/v1/orgs/{org_id}/posts/{post_id}
        """
        session = get_db_session()

        try:
            # Get post with org validation and eager loading
            post = session.query(Post).filter(
                Post.id == post_id,
                Post.org_id == org_id
            ).options(
                joinedload(Post.author),
                joinedload(Post.tags),
                joinedload(Post.comments).joinedload('author')
            ).first()

            if not post:
                return ({
                    'error': 'Not Found',
                    'message': 'Post not found'
                }), 404

            return (serialize_post(post, include_comments=True))

        finally:
            session.close()

    @require_auth
    def put(self, org_id, post_id, authenticated_org_id):
        """
        Update post.

        PUT /api/v1/orgs/{org_id}/posts/{post_id}
        """
        session = get_db_session()

        try:
            # Get post with org validation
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
            errors = validate_post_input(data, is_update=True)
            if errors:
                return ({
                    'error': 'Validation Error',
                    'message': 'Invalid input',
                    'details': errors
                }), 400

            # Update fields
            if 'title' in data:
                post.title = data['title']
            if 'content' in data:
                post.content = data['content']

            # Update tags if provided
            if 'tags' in data:
                # Clear existing tags
                post.tags = []
                session.flush()

                # Add new tags
                for tag_name in data['tags']:
                    tag = session.query(Tag).filter(Tag.name == tag_name).first()
                    if not tag:
                        tag = Tag(name=tag_name)
                        session.add(tag)
                        session.flush()
                    post.tags.append(tag)

            session.commit()
            session.refresh(post)

            # Reload with relationships
            post = session.query(Post).filter(
                Post.id == post.id,
                Post.org_id == org_id
            ).options(
                joinedload(Post.author),
                joinedload(Post.tags)
            ).first()

            return (serialize_post(post, include_comments=False))

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()

    @require_auth
    def delete(self, org_id, post_id, authenticated_org_id):
        """
        Delete post.

        DELETE /api/v1/orgs/{org_id}/posts/{post_id}
        """
        session = get_db_session()

        try:
            # Get post with org validation
            post = session.query(Post).filter(
                Post.id == post_id,
                Post.org_id == org_id
            ).first()

            if not post:
                return ({
                    'error': 'Not Found',
                    'message': 'Post not found'
                }), 404

            # Delete post (cascades to comments)
            session.delete(post)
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


class PostPublishResource(Resource):
    """Post publish workflow endpoint."""

    @require_auth
    def post(self, org_id, post_id, authenticated_org_id):
        """
        Publish post (status transition).

        POST /api/v1/orgs/{org_id}/posts/{post_id}/publish
        """
        session = get_db_session()

        try:
            # Get post with org validation
            post = session.query(Post).filter(
                Post.id == post_id,
                Post.org_id == org_id
            ).first()

            if not post:
                return ({
                    'error': 'Not Found',
                    'message': 'Post not found'
                }), 404

            # Check if already published
            if post.status == 'published':
                return ({
                    'error': 'Bad Request',
                    'message': 'Post is already published'
                }), 400

            # Transition to published
            post.status = 'published'
            post.published_at = datetime.utcnow()

            session.commit()
            session.refresh(post)

            return ({
                'id': post.id,
                'status': post.status,
                'published_at': post.published_at.isoformat()
            })

        except Exception as e:
            session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

        finally:
            session.close()
