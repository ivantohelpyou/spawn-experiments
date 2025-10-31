"""
Serializers for converting model objects to JSON.

GREEN PHASE: Minimal serialization to pass tests.
"""

from datetime import datetime


def serialize_user(user):
    """
    Serialize User model to JSON dictionary.

    Returns all fields needed by tests.
    """
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'org_id': user.org_id,
        'created_at': user.created_at.isoformat() if user.created_at else None
    }


def serialize_post(post, include_relations=False):
    """
    Serialize Post model to JSON dictionary.

    Args:
        include_relations: If True, include author, comments, tags
    """
    result = {
        'id': post.id,
        'title': post.title,
        'slug': post.slug,
        'content': post.content,
        'published': post.published,
        'author_id': post.author_id,
        'org_id': post.org_id,
        'created_at': post.created_at.isoformat() if post.created_at else None,
        'published_at': post.published_at.isoformat() if post.published_at else None
    }

    if include_relations:
        # Include author details
        if post.author:
            result['author'] = {
                'id': post.author.id,
                'username': post.author.username,
                'email': post.author.email
            }

        # Include comments
        result['comments'] = [serialize_comment(c) for c in post.comments]

        # Include tags
        result['tags'] = [serialize_tag(t) for t in post.tags]

    return result


def serialize_comment(comment):
    """Serialize Comment model to JSON dictionary."""
    return {
        'id': comment.id,
        'content': comment.content,
        'post_id': comment.post_id,
        'author_id': comment.author_id,
        'org_id': comment.org_id,
        'created_at': comment.created_at.isoformat() if comment.created_at else None
    }


def serialize_tag(tag):
    """Serialize Tag model to JSON dictionary."""
    return {
        'id': tag.id,
        'name': tag.name
    }
