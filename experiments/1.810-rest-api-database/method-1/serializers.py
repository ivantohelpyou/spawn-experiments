"""
Request/Response serializers for REST API.

Provides serialization and deserialization for all API resources,
ensuring consistent JSON formatting and data validation.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional


def serialize_user(user) -> Dict[str, Any]:
    """Serialize a User model to JSON-compatible dict."""
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'org_id': user.org_id,
        'created_at': user.created_at.isoformat() if user.created_at else None,
        'updated_at': user.updated_at.isoformat() if user.updated_at else None
    }


def serialize_post(post, include_comments=False, include_tags=False) -> Dict[str, Any]:
    """Serialize a Post model to JSON-compatible dict."""
    data = {
        'id': post.id,
        'title': post.title,
        'content': post.content,
        'status': post.status,
        'author_id': post.author_id,
        'org_id': post.org_id,
        'created_at': post.created_at.isoformat() if post.created_at else None,
        'updated_at': post.updated_at.isoformat() if post.updated_at else None,
        'published_at': post.published_at.isoformat() if post.published_at else None
    }

    if include_comments and hasattr(post, 'comments'):
        data['comments'] = [serialize_comment(c) for c in post.comments]
        data['comment_count'] = len(post.comments)

    if include_tags and hasattr(post, 'tags'):
        data['tags'] = [serialize_tag(t) for t in post.tags]

    return data


def serialize_comment(comment) -> Dict[str, Any]:
    """Serialize a Comment model to JSON-compatible dict."""
    return {
        'id': comment.id,
        'content': comment.content,
        'post_id': comment.post_id,
        'author_id': comment.author_id,
        'org_id': comment.org_id,
        'created_at': comment.created_at.isoformat() if comment.created_at else None,
        'updated_at': comment.updated_at.isoformat() if comment.updated_at else None
    }


def serialize_tag(tag) -> Dict[str, Any]:
    """Serialize a Tag model to JSON-compatible dict."""
    return {
        'id': tag.id,
        'name': tag.name,
        'org_id': tag.org_id
    }


def paginate_response(items: List[Any], page: int, per_page: int, total: int,
                      serializer_func) -> Dict[str, Any]:
    """Create a paginated response with metadata."""
    return {
        'items': [serializer_func(item) for item in items],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': (total + per_page - 1) // per_page
        }
    }


def error_response(message: str, status_code: int,
                  errors: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a standardized error response."""
    response = {
        'error': True,
        'message': message,
        'status_code': status_code
    }
    if errors:
        response['errors'] = errors
    return response


def success_response(data: Any, message: Optional[str] = None) -> Dict[str, Any]:
    """Create a standardized success response."""
    response = {
        'success': True,
        'data': data
    }
    if message:
        response['message'] = message
    return response


def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_username(username: str) -> bool:
    """Validate username (alphanumeric, 3-50 chars)."""
    import re
    pattern = r'^[a-zA-Z0-9_]{3,50}$'
    return re.match(pattern, username) is not None


def validate_post_status(status: str) -> bool:
    """Validate post status."""
    return status in ['draft', 'published', 'archived']
