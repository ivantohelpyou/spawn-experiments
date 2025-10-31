"""
Post API Resources

METHOD 1: IMMEDIATE IMPLEMENTATION with comprehensive error handling.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
from models import Post, User
from serializers import serialize_post
from errors import ValidationError, UnprocessableEntityError, ForbiddenError
from validators import validate_post_title, validate_slug
from datetime import datetime


class PostListResource(Resource):
    """Post collection endpoint."""

    def get(self, org_id):
        """
        List posts in organization (paginated, filtered).

        Implements:
        - test_list_posts_success
        - test_list_posts_filter_by_status
        """
        from app import db

        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        # SECURITY: Filter by org_id
        query = db.query(Post).filter(Post.org_id == org_id)

        # Filter by published status if provided
        published = request.args.get('published')
        if published is not None:
            pub_bool = published.lower() == 'true'
            query = query.filter(Post.published == pub_bool)

        total = query.count()

        # Apply pagination
        offset = (page - 1) * per_page
        posts = query.offset(offset).limit(per_page).all()

        return jsonify({
            'posts': [serialize_post(post) for post in posts],
            'total': total,
            'page': page,
            'per_page': per_page
        })

    def post(self, org_id):
        """
        Create new post with validation.

        Validates:
        - Required fields
        - Title and slug format
        - Author belongs to org
        """
        from app import db

        data = request.get_json()

        if not data:
            raise ValidationError('Request body is required')

        # Validate required fields
        if 'title' not in data or not data['title']:
            raise ValidationError(
                'Title is required',
                payload={'title': ['Title is required']}
            )
        if 'slug' not in data or not data['slug']:
            raise ValidationError(
                'Slug is required',
                payload={'slug': ['Slug is required']}
            )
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

        # Validate formats
        validate_post_title(data['title'])
        validate_slug(data['slug'])

        # SECURITY: Verify author belongs to this org
        author = db.query(User).filter(
            User.id == data['author_id'],
            User.org_id == org_id
        ).first()

        if not author:
            raise ForbiddenError(
                'Author does not belong to this organization',
                payload={'author_id': ['Author must belong to the same organization']}
            )

        # Create post
        post = Post(
            title=data['title'],
            slug=data['slug'],
            content=data['content'],
            author_id=data['author_id'],
            org_id=org_id,  # Force org_id from URL
            published=data.get('published', False)
        )

        db.add(post)
        db.commit()

        return serialize_post(post), 201


class PostResource(Resource):
    """Individual post endpoint."""

    def get(self, org_id, post_id):
        """
        Get post with related data.

        SECURITY: Multi-tenant filtering.
        """
        from app import db
        from validators import validate_resource_exists

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        validate_resource_exists(post, 'post', post_id)

        return serialize_post(post)

    def put(self, org_id, post_id):
        """
        Update post.

        Implements:
        - test_update_post_success
        - test_get_post_not_found
        - test_cannot_access_posts_from_different_org (SECURITY)
        """
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        # Eager load related data to avoid N+1 queries
        post = db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.comments),
            joinedload(Post.tags)
        ).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        return serialize_post(post, include_relations=True)

    def put(self, org_id, post_id):
        """
        Update post.

        Implements:
        - test_update_post_success
        - test_cannot_update_post_in_different_org (SECURITY)
        """
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        data = request.get_json()

        if not data:
            api_abort(400, message='Request body is required')

        # Update allowed fields
        if 'title' in data:
            post.title = data['title']
        if 'content' in data:
            post.content = data['content']
        if 'published' in data:
            post.published = data['published']
        if 'slug' in data:
            post.slug = data['slug']

        db.commit()

        return serialize_post(post)

    def delete(self, org_id, post_id):
        """
        Delete post.

        Implements:
        - test_delete_post_success
        """
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        db.delete(post)
        db.commit()

        return '', 204


class PostPublishResource(Resource):
    """Post publish workflow endpoint."""

    def post(self, org_id, post_id):
        """
        Publish a draft post.

        Implements:
        - test_publish_post_success
        - test_publish_already_published_post
        """
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            api_abort(404, message=f'Post {post_id} not found in organization {org_id}')

        # Check if already published (idempotent)
        if post.published:
            # Return current state (idempotent behavior)
            return serialize_post(post)

        # Publish post
        post.published = True
        post.published_at = datetime.utcnow()

        db.commit()

        return serialize_post(post)
