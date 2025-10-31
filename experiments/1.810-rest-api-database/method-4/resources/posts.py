"""
Post Management API Resources

RISK ASSESSMENT:
- GET /posts - MEDIUM (query library, pagination)
- GET /posts/{id} - MEDIUM (eager loading)
- POST /posts - MEDIUM (simple creation)
- PUT /posts/{id} - MEDIUM (simple update)
- DELETE /posts/{id} - HIGH (cascading deletes)
- POST /posts/{id}/publish - HIGH (workflow/state transition)
"""

from flask import request, jsonify, current_app
from flask_restful import Resource
from middleware.auth import require_org_auth, validate_resource_ownership
from serializers import serialize_post
from models import Post, Comment
from queries import get_posts_by_org, get_post_by_id
from datetime import datetime


class PostListResource(Resource):
    """Post collection endpoint."""

    @require_org_auth
    def get(self, org_id):
        """
        MEDIUM RISK: List posts in organization (paginated).
        Direct implementation - uses proven query library.
        """
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')  # Filter by status

        db_session = current_app.db_session

        # Use proven query library from 1.803
        posts = get_posts_by_org(db_session, org_id, status=status)

        # Paginate
        total = len(posts)
        start = (page - 1) * per_page
        end = start + per_page
        posts_page = posts[start:end]

        # Serialize
        posts_data = [serialize_post(p) for p in posts_page]

        return ({
            'posts': posts_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })

    @require_org_auth
    def post(self, org_id):
        """
        MEDIUM RISK: Create new post.
        Direct implementation - simple creation.
        """
        data = request.get_json()

        # Validate required fields
        required_fields = ['title', 'content', 'author_id']
        for field in required_fields:
            if field not in data:
                return ({
                    'error': 'Bad Request',
                    'message': f'Missing required field: {field}'
                }), 400

        db_session = current_app.db_session

        # Generate slug from title
        slug = data.get('slug', data['title'].lower().replace(' ', '-'))

        # Create post
        post = Post(
            title=data['title'],
            slug=slug,
            content=data['content'],
            author_id=data['author_id'],
            org_id=org_id,
            status=data.get('status', 'draft')
        )

        db_session.add(post)

        try:
            db_session.commit()
            return ({'post': serialize_post(post)}), 201

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500


class PostResource(Resource):
    """Individual post endpoint."""

    @require_org_auth
    def get(self, org_id, post_id):
        """
        MEDIUM RISK: Get post details with comments and tags.
        Direct implementation - uses proven query library with eager loading.
        """
        db_session = current_app.db_session

        # Use proven query library from 1.803 (with eager loading)
        post = get_post_by_id(db_session, post_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        return ({
            'post': serialize_post(post, include_comments=True, include_tags=True)
        })

    @require_org_auth
    def put(self, org_id, post_id):
        """
        MEDIUM RISK: Update post.
        Direct implementation - simple field updates.
        """
        db_session = current_app.db_session
        post = get_post_by_id(db_session, post_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        data = request.get_json()

        # Update allowed fields
        allowed_fields = ['title', 'content', 'status']
        for field in allowed_fields:
            if field in data:
                setattr(post, field, data[field])

        try:
            db_session.commit()
            return ({'post': serialize_post(post)})

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500

    @require_org_auth
    def delete(self, org_id, post_id):
        """
        HIGH RISK: Delete post (cascading deletes).
        Test-first recommended for data integrity.
        """
        db_session = current_app.db_session
        post = get_post_by_id(db_session, post_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        try:
            # Delete post's comments (cascading)
            db_session.query(Comment).filter_by(post_id=post_id).delete()

            # Delete post
            db_session.delete(post)
            db_session.commit()

            return '', 204

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500


class PostPublishResource(Resource):
    """Post publish workflow endpoint."""

    @require_org_auth
    def post(self, org_id, post_id):
        """
        HIGH RISK: Publish post (state transition workflow).
        Test-first recommended for business logic validation.
        """
        db_session = current_app.db_session
        post = get_post_by_id(db_session, post_id, org_id)

        # Validate ownership
        error = validate_resource_ownership(post, org_id, 'post')
        if error:
            return error

        # Validate current status
        if post.status == 'published':
            return ({
                'error': 'Bad Request',
                'message': 'Post is already published'
            }), 400

        # Validate post has content
        if not post.title or not post.content:
            return ({
                'error': 'Bad Request',
                'message': 'Post must have title and content to be published'
            }), 400

        # Transition to published
        post.status = 'published'
        post.published_at = datetime.utcnow()

        try:
            db_session.commit()
            return ({
                'post': serialize_post(post),
                'message': 'Post published successfully'
            })

        except Exception as e:
            db_session.rollback()
            return ({
                'error': 'Internal Server Error',
                'message': str(e)
            }), 500
