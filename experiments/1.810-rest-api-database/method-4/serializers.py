"""
LOW RISK - Serialization Helpers (Direct Implementation)
Simple JSON conversion - no complex logic required.

RISK ASSESSMENT:
- Simple dict conversion = LOW risk
- No business logic
- Direct implementation appropriate
"""


def serialize_user(user):
    """Serialize User model to JSON-compatible dict."""
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'full_name': user.full_name,
        'org_id': user.org_id,
        'created_at': user.created_at.isoformat() if user.created_at else None,
        'updated_at': user.updated_at.isoformat() if user.updated_at else None
    }


def serialize_post(post, include_comments=False, include_tags=False):
    """Serialize Post model to JSON-compatible dict."""
    data = {
        'id': post.id,
        'title': post.title,
        'content': post.content,
        'status': post.status,
        'author_id': post.author_id,
        'org_id': post.org_id,
        'published_at': post.published_at.isoformat() if post.published_at else None,
        'created_at': post.created_at.isoformat() if post.created_at else None,
        'updated_at': post.updated_at.isoformat() if post.updated_at else None
    }

    if include_comments and hasattr(post, 'comments'):
        data['comments'] = [serialize_comment(c) for c in post.comments]

    if include_tags and hasattr(post, 'tags'):
        data['tags'] = [serialize_tag(t) for t in post.tags]

    return data


def serialize_comment(comment):
    """Serialize Comment model to JSON-compatible dict."""
    return {
        'id': comment.id,
        'content': comment.content,
        'author_id': comment.author_id,
        'post_id': comment.post_id,
        'org_id': comment.org_id,
        'created_at': comment.created_at.isoformat() if comment.created_at else None,
        'updated_at': comment.updated_at.isoformat() if comment.updated_at else None
    }


def serialize_tag(tag):
    """Serialize Tag model to JSON-compatible dict."""
    return {
        'id': tag.id,
        'name': tag.name,
        'org_id': tag.org_id,
        'created_at': tag.created_at.isoformat() if tag.created_at else None
    }


def serialize_organization(org):
    """Serialize Organization model to JSON-compatible dict."""
    return {
        'id': org.id,
        'name': org.name,
        'domain': org.domain,
        'created_at': org.created_at.isoformat() if org.created_at else None
    }


def paginate_response(items, page, per_page, total):
    """Create paginated response structure."""
    return {
        'items': items,
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': (total + per_page - 1) // per_page
    }
