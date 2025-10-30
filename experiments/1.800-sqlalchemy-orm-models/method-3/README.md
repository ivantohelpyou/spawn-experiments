# SQLAlchemy ORM Blog System - Method 3 (TDD)

A complete blog system implementation using SQLAlchemy 2.0+ ORM models, built with strict Test-Driven Development (TDD) methodology.

## Overview

This implementation demonstrates a clean, well-tested database layer for a blog application with proper relationships, constraints, and validation.

## Models

### User
- **Purpose**: Represents blog authors and commenters
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `username`: Unique, max 50 characters
  - `email`: Unique, valid email format
  - `full_name`: Optional, max 100 characters
  - `bio`: Optional text field
  - `created_at`: Auto-set on creation (UTC)
  - `updated_at`: Auto-update on modification (UTC)
- **Relationships**:
  - One-to-many with Post (author)
  - One-to-many with Comment (author)

### Post
- **Purpose**: Blog articles
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `title`: Required, max 200 characters
  - `slug`: Unique, URL-friendly identifier
  - `content`: Required text field
  - `author_id`: Foreign key to User (required)
  - `published`: Boolean, default False
  - `published_at`: Timestamp (nullable)
  - `view_count`: Integer, default 0, non-negative (CHECK constraint)
  - `created_at`: Auto-set on creation (UTC)
  - `updated_at`: Auto-update on modification (UTC)
- **Relationships**:
  - Many-to-one with User (author)
  - One-to-many with Comment (CASCADE delete)
  - Many-to-many with Tag

### Comment
- **Purpose**: Comments on blog posts
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `post_id`: Foreign key to Post (required)
  - `author_id`: Foreign key to User (required)
  - `content`: Required, max 1000 characters
  - `is_approved`: Boolean, default False
  - `created_at`: Auto-set on creation (UTC)
  - `updated_at`: Auto-update on modification (UTC)
- **Relationships**:
  - Many-to-one with Post (CASCADE delete when post deleted)
  - Many-to-one with User (author)

### Tag
- **Purpose**: Categorization tags for posts
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `name`: Unique, max 30 characters
  - `slug`: Unique, URL-friendly identifier
  - `created_at`: Auto-set on creation (UTC)
- **Relationships**:
  - Many-to-many with Post

### PostTag (Association Table)
- **Purpose**: Many-to-many relationship between Post and Tag
- **Fields**:
  - `post_id`: Foreign key to Post (CASCADE delete)
  - `tag_id`: Foreign key to Tag (CASCADE delete)
  - `created_at`: Timestamp
- **Constraints**:
  - Composite primary key (post_id, tag_id)

## Key Features

### Database Constraints
- **Unique Constraints**: Usernames, emails, post slugs, tag names/slugs
- **Foreign Keys**: Proper relationships with referential integrity
- **Check Constraints**: `view_count >= 0` enforced at database level
- **Cascade Deletes**: Comments deleted when post is deleted

### Timestamps
- Automatic `created_at` timestamp on record creation
- Automatic `updated_at` timestamp on record modification
- All timestamps use UTC timezone

### Type Hints
- Full type annotations using SQLAlchemy 2.0 `Mapped` syntax
- Optional fields properly typed with `Optional[]`

## Setup

### Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running Tests

```bash
# Run all tests
pytest test_models.py -v

# Run specific test
pytest test_models.py::test_user_unique_username -v

# Run with coverage
pytest test_models.py --cov=models --cov-report=html
```

## Usage Example

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Post, Tag, Comment

# Create database engine
engine = create_engine('sqlite:///blog.db')

# Create all tables
Base.metadata.create_all(engine)

# Create session
Session = sessionmaker(bind=engine)
session = Session()

# Create a user
user = User(
    username='johndoe',
    email='john@example.com',
    full_name='John Doe',
    bio='Software developer and blogger'
)
session.add(user)
session.commit()

# Create a post
post = Post(
    title='My First Post',
    slug='my-first-post',
    content='This is my first blog post!',
    author_id=user.id,
    published=True
)
session.add(post)
session.commit()

# Create tags
python_tag = Tag(name='Python', slug='python')
web_tag = Tag(name='Web Development', slug='web-development')
session.add_all([python_tag, web_tag])
session.commit()

# Add tags to post
post.tags.extend([python_tag, web_tag])
session.commit()

# Create a comment
comment = Comment(
    post_id=post.id,
    author_id=user.id,
    content='Great post!',
    is_approved=True
)
session.add(comment)
session.commit()

# Query examples
# Get all published posts
published_posts = session.query(Post).filter(Post.published == True).all()

# Get user's posts
user_posts = session.query(Post).filter(Post.author_id == user.id).all()

# Get post with tags
post_with_tags = session.query(Post).filter(Post.id == 1).first()
print(f"Tags: {[tag.name for tag in post_with_tags.tags]}")

session.close()
```

## Test Coverage

The test suite covers:

1. **Unique Constraints**:
   - Duplicate username rejection
   - Duplicate email rejection
   - Duplicate post slug rejection
   - Duplicate tag name/slug rejection

2. **Foreign Key Relationships**:
   - Post requires valid author
   - Comment requires valid post and author

3. **Check Constraints**:
   - `view_count` must be non-negative

4. **Cascade Behavior**:
   - Deleting post cascades to comments
   - Many-to-many relationships work correctly

5. **Timestamp Auto-Population**:
   - `created_at` set automatically
   - `updated_at` set and updated automatically

## TDD Development Process

This project was built using strict Red-Green-Refactor TDD:

1. **RED**: Write failing test for constraint/relationship
2. **GREEN**: Implement minimum code to pass test
3. **REFACTOR**: Clean up if needed
4. **Repeat**: Continue with next feature

Each TDD cycle was committed atomically to git, creating a clear development history.

## Architecture Highlights

### Clean Design
- Minimal code duplication
- Clear separation of concerns
- No over-engineering

### SQLAlchemy 2.0 Best Practices
- Declarative base with type hints
- `Mapped` type annotations
- Proper use of `relationship()` with `back_populates`
- Explicit CASCADE configurations

### Database-Level Enforcement
- Constraints enforced in database, not just application
- Proper foreign key relationships
- CHECK constraints for business rules

## Requirements

- Python 3.10+
- SQLAlchemy 2.0+
- pytest 7.4+ (for testing)

## License

This is experimental code for methodology research.

## Development Methodology

**Method**: Test-Driven Development (TDD)
**Approach**: Red-Green-Refactor with atomic commits
**Focus**: Database constraints, relationships, and data integrity
