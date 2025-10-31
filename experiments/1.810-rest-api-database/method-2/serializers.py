"""
Request/Response Serializers
Converts between database models and JSON according to API specification.
"""

from datetime import datetime
from typing import Dict, List, Any, Optional


def serialize_user(user, include_stats=False) -> Dict[str, Any]:
    """
    Serialize User model to JSON response.

    Args:
        user: User model instance
        include_stats: Whether to include post/comment counts

    Returns:
        Dictionary matching User schema in specification
    """
    data = {
        'id': user.id,
        'org_id': user.org_id,
        'username': user.username,
        'email': user.email,
        'full_name': user.full_name,
        'bio': user.bio,
        'created_at': user.created_at.isoformat() if user.created_at else None,
        'updated_at': user.updated_at.isoformat() if user.updated_at else None,
    }

    if include_stats:
        # Count posts and comments
        post_count = len([p for p in user.posts]) if hasattr(user, 'posts') else 0
        comment_count = len([c for c in user.comments]) if hasattr(user, 'comments') else 0
        data['stats'] = {
            'post_count': post_count,
            'comment_count': comment_count
        }

    return data


def serialize_user_brief(user) -> Dict[str, Any]:
    """
    Serialize User model to brief JSON (for nested resources).

    Returns:
        Dictionary with id, username, full_name only
    """
    return {
        'id': user.id,
        'username': user.username,
        'full_name': user.full_name
    }


def serialize_post(post, include_comments=False, include_author=True) -> Dict[str, Any]:
    """
    Serialize Post model to JSON response.

    Args:
        post: Post model instance
        include_comments: Whether to include comments array
        include_author: Whether to include author object

    Returns:
        Dictionary matching Post schema in specification
    """
    data = {
        'id': post.id,
        'org_id': post.org_id,
        'author_id': post.author_id,
        'title': post.title,
        'content': post.content,
        'status': post.status,
        'created_at': post.created_at.isoformat() if post.created_at else None,
        'updated_at': post.updated_at.isoformat() if post.updated_at else None,
        'published_at': post.published_at.isoformat() if post.published_at else None,
    }

    # Add tags
    if hasattr(post, 'tags'):
        data['tags'] = [tag.name for tag in post.tags]
    else:
        data['tags'] = []

    # Add author if requested
    if include_author and hasattr(post, 'author') and post.author:
        data['author'] = serialize_user_brief(post.author)

    # Add comments if requested
    if include_comments and hasattr(post, 'comments'):
        data['comments'] = [serialize_comment(c, include_author=True) for c in post.comments]

    return data


def serialize_post_brief(post, include_comment_count=False) -> Dict[str, Any]:
    """
    Serialize Post model to brief JSON (for list views).

    Returns:
        Dictionary with id, title, author, status, tags, created_at
    """
    data = {
        'id': post.id,
        'title': post.title,
        'status': post.status,
        'created_at': post.created_at.isoformat() if post.created_at else None,
    }

    # Add author
    if hasattr(post, 'author') and post.author:
        data['author'] = {
            'id': post.author.id,
            'username': post.author.username
        }

    # Add tags
    if hasattr(post, 'tags'):
        data['tags'] = [tag.name for tag in post.tags]
    else:
        data['tags'] = []

    # Add comment count if requested
    if include_comment_count:
        comment_count = len([c for c in post.comments]) if hasattr(post, 'comments') else 0
        data['comment_count'] = comment_count

    return data


def serialize_comment(comment, include_author=True) -> Dict[str, Any]:
    """
    Serialize Comment model to JSON response.

    Args:
        comment: Comment model instance
        include_author: Whether to include author object

    Returns:
        Dictionary matching Comment schema in specification
    """
    data = {
        'id': comment.id,
        'post_id': comment.post_id,
        'author_id': comment.author_id,
        'content': comment.content,
        'created_at': comment.created_at.isoformat() if comment.created_at else None,
    }

    # Add author if requested
    if include_author and hasattr(comment, 'author') and comment.author:
        data['author'] = serialize_user_brief(comment.author)

    return data


def serialize_pagination(page: int, per_page: int, total: int) -> Dict[str, Any]:
    """
    Serialize pagination metadata.

    Args:
        page: Current page number (1-indexed)
        per_page: Items per page
        total: Total number of items

    Returns:
        Dictionary with pagination info
    """
    pages = (total + per_page - 1) // per_page  # Ceiling division
    return {
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': pages
    }


def validate_user_input(data: Dict[str, Any], is_update=False) -> Dict[str, List[str]]:
    """
    Validate user input according to specification.

    Args:
        data: Request data
        is_update: Whether this is an update operation (makes fields optional)

    Returns:
        Dictionary of field errors (empty if valid)
    """
    errors = {}

    # Username validation (required for create)
    if not is_update and 'username' not in data:
        errors['username'] = 'This field is required'
    elif 'username' in data:
        username = data['username']
        if not isinstance(username, str) or len(username) < 3 or len(username) > 50:
            errors['username'] = 'Must be 3-50 characters'
        elif not username.replace('_', '').isalnum():
            errors['username'] = 'Must be alphanumeric with underscores only'

    # Email validation (required for create)
    if not is_update and 'email' not in data:
        errors['email'] = 'This field is required'
    elif 'email' in data:
        email = data['email']
        if not isinstance(email, str) or '@' not in email:
            errors['email'] = 'Must be a valid email address'

    # Full name validation (optional)
    if 'full_name' in data:
        full_name = data['full_name']
        if full_name and len(full_name) > 100:
            errors['full_name'] = 'Must be at most 100 characters'

    # Bio validation (optional)
    if 'bio' in data:
        bio = data['bio']
        if bio and len(bio) > 500:
            errors['bio'] = 'Must be at most 500 characters'

    return errors


def validate_post_input(data: Dict[str, Any], is_update=False) -> Dict[str, List[str]]:
    """
    Validate post input according to specification.

    Args:
        data: Request data
        is_update: Whether this is an update operation

    Returns:
        Dictionary of field errors (empty if valid)
    """
    errors = {}

    # Title validation (required for create)
    if not is_update and 'title' not in data:
        errors['title'] = 'This field is required'
    elif 'title' in data:
        title = data['title']
        if not isinstance(title, str) or len(title) < 1 or len(title) > 200:
            errors['title'] = 'Must be 1-200 characters'

    # Content validation (required for create)
    if not is_update and 'content' not in data:
        errors['content'] = 'This field is required'
    elif 'content' in data:
        content = data['content']
        if not isinstance(content, str) or len(content) < 1:
            errors['content'] = 'This field is required'

    # Author validation (required for create)
    if not is_update and 'author_id' not in data:
        errors['author_id'] = 'This field is required'

    # Status validation (optional)
    if 'status' in data:
        status = data['status']
        if status not in ['draft', 'published']:
            errors['status'] = 'Must be "draft" or "published"'

    # Tags validation (optional)
    if 'tags' in data:
        tags = data['tags']
        if not isinstance(tags, list):
            errors['tags'] = 'Must be an array of strings'
        elif not all(isinstance(tag, str) for tag in tags):
            errors['tags'] = 'All tags must be strings'

    return errors


def validate_comment_input(data: Dict[str, Any], is_update=False) -> Dict[str, List[str]]:
    """
    Validate comment input according to specification.

    Args:
        data: Request data
        is_update: Whether this is an update operation

    Returns:
        Dictionary of field errors (empty if valid)
    """
    errors = {}

    # Content validation (required)
    if not is_update and 'content' not in data:
        errors['content'] = 'This field is required'
    elif 'content' in data:
        content = data['content']
        if not isinstance(content, str) or len(content) < 1 or len(content) > 1000:
            errors['content'] = 'Must be 1-1000 characters'

    # Author validation (required for create)
    if not is_update and 'author_id' not in data:
        errors['author_id'] = 'This field is required'

    return errors
