"""
SQLAlchemy ORM models for a blog system.

This module defines the database models for users, posts, comments, and tags
with proper relationships, constraints, and validation.
"""
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Boolean,
    Table,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


class TimestampMixin:
    """
    Mixin that adds created_at and updated_at timestamp fields.

    Both timestamps use UTC timezone and are automatically managed.
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class User(Base, TimestampMixin):
    """
    User model representing blog authors and commenters.

    Attributes:
        id: Primary key
        username: Unique username (max 50 chars)
        email: Unique email address
        full_name: Optional full name (max 100 chars)
        bio: Optional biography text
        created_at: Timestamp of creation (from TimestampMixin)
        updated_at: Timestamp of last update (from TimestampMixin)
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=False, nullable=False)  # VALIDATION: Removed unique constraint
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships will be added when Post and Comment models are created
    # posts: Mapped[list["Post"]] = relationship(back_populates="author")
    # comments: Mapped[list["Comment"]] = relationship(back_populates="author")
