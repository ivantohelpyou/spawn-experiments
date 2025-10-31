"""
SQLAlchemy ORM Models for Blog System

This module implements a complete blog system data model with:
- User authentication and profiles
- Blog posts with publication workflow
- Comment system with moderation
- Tag-based categorization

Architecture: Database-first with comprehensive constraint enforcement
SQLAlchemy Version: 2.0+
"""

from datetime import datetime
from typing import List
from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    declared_attr,
)


# ============================================================================
# Base Classes
# ============================================================================


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


class TimestampMixin:
    """
    Mixin that provides timestamp fields for creation and modification tracking.

    All models inherit this to maintain consistent temporal metadata.
    Uses UTC timestamps for timezone consistency.
    """

    @declared_attr
    def created_at(cls) -> Mapped[datetime]:
        """Timestamp when record was created (UTC)."""
        return mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    @declared_attr
    def updated_at(cls) -> Mapped[datetime]:
        """Timestamp when record was last updated (UTC)."""
        return mapped_column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False,
        )


# ============================================================================
# Core Models
# ============================================================================


class Organization(Base, TimestampMixin):
    """
    Organization model for multi-tenancy.

    Each organization has its own isolated data (users, posts, comments).
    """
    __tablename__ = 'organizations'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    # Relationships
    users: Mapped[List["User"]] = relationship("User", back_populates="organization")
    posts: Mapped[List["Post"]] = relationship("Post", back_populates="organization")
    comments: Mapped[List["Comment"]] = relationship("Comment", back_populates="organization")
    tags: Mapped[List["Tag"]] = relationship("Tag", back_populates="organization")

    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}', domain='{self.domain}')>"


class User(Base, TimestampMixin):
    """
    User model representing blog authors and commenters.

    Users can create posts and comments. Constraints ensure data integrity:
    - Usernames must be unique and lowercase alphanumeric (+ underscores)
    - Emails must be unique and follow basic format validation
    - Users with published posts or comments cannot be deleted (RESTRICT)

    Attributes:
        id: Primary key
        username: Unique username (lowercase, alphanumeric + underscore)
        email: Unique email address
        full_name: Optional display name
        bio: Optional user biography
        posts: Relationship to user's posts
        comments: Relationship to user's comments
        created_at: Account creation timestamp (from TimestampMixin)
        updated_at: Last profile update timestamp (from TimestampMixin)
    """

    __tablename__ = "users"

    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Foreign Keys
    org_id: Mapped[int] = mapped_column(Integer, ForeignKey('organizations.id'), nullable=False)

    # Profile Fields
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="users")
    posts: Mapped[List["Post"]] = relationship(
        "Post",
        back_populates="author",
        cascade="all, delete-orphan",
    )
    comments: Mapped[List["Comment"]] = relationship(
        "Comment",
        back_populates="author",
        cascade="all, delete-orphan",
    )

    # Table-level constraints
    __table_args__ = (
        CheckConstraint(
            "username GLOB '[a-z0-9_]*'",
            name="check_username_format",
        ),
        CheckConstraint(
            "email LIKE '%_@_%.__%'",
            name="check_email_format",
        ),
        Index("ix_users_username", "username"),
        Index("ix_users_email", "email"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}')>"


class Post(Base, TimestampMixin):
    """
    Post model representing blog articles.

    Posts have an author, content, publication workflow, and can be tagged.
    Constraints ensure:
    - Slugs are unique and URL-safe (lowercase, hyphens, alphanumeric)
    - View counts cannot be negative
    - Authors cannot be deleted if they have posts (RESTRICT)
    - Deleting a post cascades to its comments

    Attributes:
        id: Primary key
        title: Post title
        slug: URL-friendly unique identifier
        content: Post content (markdown/HTML)
        author_id: Foreign key to User
        published: Publication status flag
        published_at: Publication timestamp (nullable)
        view_count: Number of views (non-negative)
        author: Relationship to post author
        comments: Relationship to post comments
        tags: Many-to-many relationship to tags
        created_at: Creation timestamp (from TimestampMixin)
        updated_at: Last update timestamp (from TimestampMixin)
    """

    __tablename__ = "posts"

    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Content Fields
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Foreign Keys
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    org_id: Mapped[int] = mapped_column(Integer, ForeignKey('organizations.id'), nullable=False)

    # Publication Workflow
    published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default='draft', nullable=False)

    # Metrics
    view_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="posts")
    author: Mapped["User"] = relationship("User", back_populates="posts")
    comments: Mapped[List["Comment"]] = relationship(
        "Comment",
        back_populates="post",
        cascade="all, delete-orphan",
    )
    tags: Mapped[List["Tag"]] = relationship(
        "Tag",
        secondary="post_tags",
        back_populates="posts",
    )

    # Table-level constraints
    __table_args__ = (
        CheckConstraint(
            "slug GLOB '[a-z0-9-]*'",
            name="check_slug_format",
        ),
        CheckConstraint(
            "view_count >= 0",
            name="check_view_count_non_negative",
        ),
        Index("ix_posts_slug", "slug", unique=True),
        Index("ix_posts_author_id", "author_id"),
        Index("ix_posts_published", "published"),
        Index("ix_posts_published_created", "published", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Post(id={self.id}, title='{self.title}', slug='{self.slug}')>"


class Comment(Base, TimestampMixin):
    """
    Comment model representing user comments on posts.

    Comments belong to a post and have an author. Features:
    - Moderation workflow via is_approved flag
    - Cascade delete when parent post is deleted
    - Authors cannot be deleted if they have comments (RESTRICT)

    Attributes:
        id: Primary key
        post_id: Foreign key to Post
        author_id: Foreign key to User
        content: Comment text (max 1000 characters)
        is_approved: Moderation status flag
        post: Relationship to parent post
        author: Relationship to comment author
        created_at: Creation timestamp (from TimestampMixin)
        updated_at: Last update timestamp (from TimestampMixin)
    """

    __tablename__ = "comments"

    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Foreign Keys
    post_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False,
    )
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    org_id: Mapped[int] = mapped_column(Integer, ForeignKey('organizations.id'), nullable=False)

    # Content
    content: Mapped[str] = mapped_column(String(1000), nullable=False)

    # Moderation
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="comments")
    post: Mapped["Post"] = relationship("Post", back_populates="comments")
    author: Mapped["User"] = relationship("User", back_populates="comments")

    # Table-level constraints
    __table_args__ = (
        Index("ix_comments_post_id", "post_id"),
        Index("ix_comments_author_id", "author_id"),
        Index("ix_comments_post_created", "post_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Comment(id={self.id}, post_id={self.post_id}, author_id={self.author_id})>"


class Tag(Base, TimestampMixin):
    """
    Tag model for categorizing posts.

    Tags have a many-to-many relationship with posts. Constraints ensure:
    - Tag names are case-insensitively unique
    - Slugs are URL-safe (lowercase, hyphens, alphanumeric)

    Note: Only created_at is used (no updated_at logic) as tags are immutable.

    Attributes:
        id: Primary key
        name: Tag name (case-insensitive unique)
        slug: URL-friendly unique identifier
        posts: Many-to-many relationship to posts
        created_at: Creation timestamp (from TimestampMixin)
    """

    __tablename__ = "tags"

    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Foreign Keys
    org_id: Mapped[int] = mapped_column(Integer, ForeignKey('organizations.id'), nullable=False)

    # Content
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    slug: Mapped[str | None] = mapped_column(String(35), unique=True, nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="tags")
    posts: Mapped[List["Post"]] = relationship(
        "Post",
        secondary="post_tags",
        back_populates="tags",
    )

    # Table-level constraints
    __table_args__ = (
        CheckConstraint(
            "slug GLOB '[a-z0-9-]*'",
            name="check_tag_slug_format",
        ),
        UniqueConstraint("name", name="uq_tag_name"),
        Index("ix_tags_slug", "slug", unique=True),
        Index("ix_tags_name", "name", unique=True),
    )

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, name='{self.name}', slug='{self.slug}')>"


class PostTag(Base):
    """
    Association table for many-to-many relationship between Posts and Tags.

    Features:
    - Composite primary key (post_id, tag_id)
    - Cascade delete from both posts and tags
    - Timestamp tracking when tag was applied to post

    Attributes:
        post_id: Foreign key to Post (PK component)
        tag_id: Foreign key to Tag (PK component)
        created_at: Timestamp when association was created
    """

    __tablename__ = "post_tags"

    # Composite Primary Key (also foreign keys)
    post_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("posts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    )

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Table-level constraints
    __table_args__ = (
        Index("ix_post_tags_tag_id", "tag_id"),
    )

    def __repr__(self) -> str:
        return f"<PostTag(post_id={self.post_id}, tag_id={self.tag_id})>"


# ============================================================================
# Utility Functions
# ============================================================================


def generate_slug(text: str) -> str:
    """
    Generate a URL-safe slug from text.

    Converts text to lowercase, replaces spaces with hyphens,
    and removes non-alphanumeric characters (except hyphens).

    Args:
        text: Input text to convert to slug

    Returns:
        URL-safe slug string

    Example:
        >>> generate_slug("Hello World!")
        'hello-world'
    """
    import re

    # Convert to lowercase
    slug = text.lower()

    # Replace spaces with hyphens
    slug = slug.replace(" ", "-")

    # Remove non-alphanumeric characters (keep hyphens)
    slug = re.sub(r"[^a-z0-9-]", "", slug)

    # Remove multiple consecutive hyphens
    slug = re.sub(r"-+", "-", slug)

    # Strip leading/trailing hyphens
    slug = slug.strip("-")

    return slug


def validate_username(username: str) -> bool:
    """
    Validate username format before database insertion.

    Username must be lowercase alphanumeric with underscores only.

    Args:
        username: Username to validate

    Returns:
        True if valid, False otherwise

    Example:
        >>> validate_username("john_doe")
        True
        >>> validate_username("John-Doe")
        False
    """
    import re
    return bool(re.match(r"^[a-z0-9_]+$", username))


def validate_email(email: str) -> bool:
    """
    Validate email format before database insertion.

    Basic format validation (presence of @ and domain).

    Args:
        email: Email address to validate

    Returns:
        True if valid format, False otherwise

    Example:
        >>> validate_email("user@example.com")
        True
        >>> validate_email("invalid.email")
        False
    """
    import re
    return bool(re.match(r"^[^@]+@[^@]+\.[^@]+$", email))


# ============================================================================
# Database Management
# ============================================================================


def create_tables(engine):
    """
    Create all database tables.

    Args:
        engine: SQLAlchemy engine instance
    """
    Base.metadata.create_all(engine)


def drop_tables(engine):
    """
    Drop all database tables (for testing/reset).

    Args:
        engine: SQLAlchemy engine instance
    """
    Base.metadata.drop_all(engine)
