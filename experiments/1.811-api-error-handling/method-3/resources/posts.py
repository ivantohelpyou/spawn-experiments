"""
Post API Resources

GREEN PHASE: Implementation written AFTER tests.
UPGRADED FOR ERROR HANDLING: Uses validators and comprehensive error handling.
"""

from flask import request, jsonify
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
from models import Post, User
from serializers import serialize_post
from errors import api_abort, NotFoundError, ForbiddenError
from validators import validate_post_data, validate_post_title, validate_publish_post, validate_view_count, validate_org_id_match
from datetime import datetime


class PostListResource(Resource):
    """Post collection endpoint."""

    def get(self, org_id):
        """List posts in organization (paginated, filtered)."""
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
        """Create new post with validation."""
        from app import db

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # Validate required fields
        required = ['title', 'slug', 'content', 'author_id']
        for field in required:
            if field not in data:
                api_abort(400, f'{field.capitalize()} is required')

        # SECURITY: Verify author belongs to this org
        author = db.query(User).filter(
            User.id == data['author_id'],
            User.org_id == org_id
        ).first()

        if not author:
            raise ForbiddenError('Author does not belong to this organization')

        # Validate post data
        validate_post_data(data)

        # Create post
        post = Post(
            title=data['title'],
            slug=data['slug'],
            content=data['content'],
            author_id=data['author_id'],
            org_id=org_id,
            published=data.get('published', False)
        )

        db.add(post)
        db.commit()

        return serialize_post(post), 201


class PostResource(Resource):
    """Individual post endpoint."""

    def get(self, org_id, post_id):
        """Get post with related data."""
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            raise NotFoundError(f'Post {post_id} not found')

        return serialize_post(post)

    def put(self, org_id, post_id):
        """Update post with validation."""
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            raise NotFoundError(f'Post {post_id} not found')

        data = request.get_json()

        if not data:
            api_abort(400, 'Request body is required')

        # Validate updates
        if 'title' in data:
            validate_post_title(data['title'])
            post.title = data['title']

        if 'content' in data:
            post.content = data['content']

        if 'slug' in data:
            post.slug = data['slug']

        if 'view_count' in data:
            validate_view_count(data['view_count'])
            post.view_count = data['view_count']

        if 'published' in data:
            # Validate publishing business rule
            temp_post = {
                'content': post.content if 'content' not in data else data['content'],
                'published': data['published']
            }
            validate_publish_post(temp_post)
            post.published = data['published']

        db.commit()

        return serialize_post(post)

    def delete(self, org_id, post_id):
        """Delete post."""
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            raise NotFoundError(f'Post {post_id} not found')

        db.delete(post)
        db.commit()

        return '', 204


class PostPublishResource(Resource):
    """Post publish workflow endpoint."""

    def post(self, org_id, post_id):
        """Publish a draft post with validation."""
        from app import db

        # SECURITY: Filter by both post_id AND org_id
        post = db.query(Post).filter(
            Post.id == post_id,
            Post.org_id == org_id
        ).first()

        if not post:
            raise NotFoundError(f'Post {post_id} not found')

        # Validate can publish
        validate_publish_post({'content': post.content, 'published': True})

        post.published = True
        post.published_at = datetime.utcnow()

        db.commit()

        return serialize_post(post)
