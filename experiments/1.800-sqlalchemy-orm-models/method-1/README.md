# SQLAlchemy ORM Models - Method 1 (Immediate Development)

**Methodology**: Immediate development approach - build working code quickly with minimal planning.

## Overview

This implementation provides SQLAlchemy ORM models for a blog system with:
- User management
- Blog posts with publishing workflow
- Comments with approval system
- Tag categorization with many-to-many relationships
- Comprehensive constraints and validation

## Features

### Models

1. **User** - Blog authors and commenters
   - Unique username and email
   - Optional full name and bio
   - Automatic timestamps (created_at, updated_at)
   - One-to-many relationships with Posts and Comments

2. **Post** - Blog articles
   - Title, slug, and content
   - Author relationship (foreign key to User)
   - Publishing status and published_at timestamp
   - View count with non-negative constraint
   - Many-to-many relationship with Tags
   - Automatic timestamps

3. **Comment** - Post comments
   - Content (max 1000 characters)
   - Author and Post relationships
   - Approval status (default: False)
   - Cascade delete when post is deleted
   - Automatic timestamps

4. **Tag** - Content categorization
   - Unique name and slug
   - Many-to-many relationship with Posts
   - Created timestamp

5. **PostTag** - Association table for Post-Tag relationship
   - Composite primary key (post_id, tag_id)
   - Cascade delete on both foreign keys
   - Created timestamp

### Key Features

- **Timestamp Mixin**: Reusable mixin for created_at/updated_at fields
- **Cascade Behavior**: Proper cascade deletes configured throughout
- **Constraints**: Database-level constraints for data integrity
  - Unique constraints (username, email, slug)
  - Check constraints (view_count >= 0)
  - Foreign key constraints with cascade behavior
- **Type Hints**: Full type annotations using SQLAlchemy 2.0 Mapped types

## Setup

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Creating Tables

```python
from models import get_engine, create_all_tables

# Create engine (default: SQLite)
engine = get_engine("sqlite:///blog.db")

# Create all tables
create_all_tables(engine)
```

### Creating Records

```python
from sqlalchemy.orm import Session
from models import User, Post, Tag

# Create session
with Session(engine) as session:
    # Create user
    user = User(
        username="johndoe",
        email="john@example.com",
        full_name="John Doe",
        bio="Software developer"
    )
    session.add(user)
    session.commit()

    # Create post
    post = Post(
        title="My First Post",
        slug="my-first-post",
        content="This is my first blog post!",
        author_id=user.id,
        published=True
    )
    session.add(post)
    session.commit()

    # Create and add tags
    tag = Tag(name="Python", slug="python")
    session.add(tag)
    session.commit()

    post.tags.append(tag)
    session.commit()
```

### Querying Records

```python
from sqlalchemy import select

with Session(engine) as session:
    # Get all published posts
    stmt = select(Post).where(Post.published == True)
    posts = session.scalars(stmt).all()

    # Get user's posts
    stmt = select(Post).where(Post.author_id == user.id)
    user_posts = session.scalars(stmt).all()

    # Get posts with specific tag
    stmt = select(Post).join(Post.tags).where(Tag.slug == "python")
    python_posts = session.scalars(stmt).all()
```

## Testing

Run the test suite:

```bash
pytest test_models.py -v
```

### Test Coverage

The test suite includes:

1. **Constraint Validation Tests**
   - Unique username/email enforcement
   - Negative view_count prevention
   - Duplicate slug prevention
   - Duplicate tag name/slug prevention

2. **Relationship Tests**
   - User-Post relationship
   - User-Comment relationship
   - Post-Comment relationship
   - Post-Tag many-to-many relationship

3. **Cascade Behavior Tests**
   - Deleting user cascades to posts
   - Deleting user cascades to comments
   - Deleting post cascades to comments
   - Deleting post removes associations but not tags

4. **Timestamp Tests**
   - Automatic timestamp population
   - Updated_at modification on changes

**Test Results**: 25/25 tests passing

## Database Schema

```
users
  - id (PK)
  - username (UNIQUE)
  - email (UNIQUE)
  - full_name
  - bio
  - created_at
  - updated_at

posts
  - id (PK)
  - title
  - slug (UNIQUE)
  - content
  - author_id (FK -> users.id)
  - published
  - published_at
  - view_count (CHECK >= 0)
  - created_at
  - updated_at

comments
  - id (PK)
  - post_id (FK -> posts.id, CASCADE)
  - author_id (FK -> users.id)
  - content
  - is_approved
  - created_at
  - updated_at

tags
  - id (PK)
  - name (UNIQUE)
  - slug (UNIQUE)
  - created_at

post_tags
  - post_id (PK, FK -> posts.id, CASCADE)
  - tag_id (PK, FK -> tags.id, CASCADE)
  - created_at
```

## Implementation Notes

### Method 1: Immediate Development

This implementation followed the "immediate development" methodology:

1. **Fast Start**: Jumped directly into coding without extensive planning
2. **Iterative**: Built core models first, then added relationships and constraints
3. **Test After**: Created comprehensive tests after models were complete
4. **Minimal Documentation**: Focused on getting working code first

### Strengths

- **Quick delivery**: Working implementation in minimal time
- **Practical**: Focused on what's needed, no over-engineering
- **Clear structure**: Simple, straightforward code organization

### Trade-offs

- **Less upfront design**: May need refactoring if requirements change significantly
- **Test-last approach**: Could miss edge cases during initial development

## Dependencies

- SQLAlchemy >= 2.0.0 - ORM and database toolkit
- pytest >= 7.4.0 - Testing framework

## License

This is an experimental implementation for methodology comparison purposes.
