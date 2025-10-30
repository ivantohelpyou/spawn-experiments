# SQLAlchemy ORM Models - Method 4 (Adaptive TDD)

This implementation uses Test-Driven Development with Adaptive Validation to create SQLAlchemy ORM models for a blog system.

## Adaptive TDD Approach

The "adaptive" aspect means:
- **ALL code is test-driven** (no exceptions)
- **Validation is selective**: Only complex/critical features undergo buggy-implementation testing
- Features validated with buggy implementations:
  - User uniqueness constraints
  - Post cascade delete behavior
  - Many-to-many relationship operations

## Models

### User
- Fields: `id`, `username`, `email`, `full_name`, `bio`, `created_at`, `updated_at`
- Constraints: Unique username and email
- Relationships: One-to-many with Posts and Comments

### Post
- Fields: `id`, `title`, `slug`, `content`, `author_id`, `published`, `published_at`, `view_count`, `created_at`, `updated_at`
- Constraints: Unique slug, non-negative view_count
- Relationships: Many-to-one with User, one-to-many with Comments, many-to-many with Tags

### Comment
- Fields: `id`, `post_id`, `author_id`, `content`, `is_approved`, `created_at`, `updated_at`
- Relationships: Many-to-one with Post and User
- Cascade: Deleted when post is deleted

### Tag
- Fields: `id`, `name`, `slug`, `created_at`
- Constraints: Unique name and slug
- Relationships: Many-to-many with Posts

## Setup

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest test_models.py -v
```

## Test Coverage

All tests passed (14/14):
- User model constraints and relationships
- Post model constraints, relationships, and cascade behavior
- Comment model creation and cascade delete
- Tag model constraints
- Many-to-many Post-Tag relationships
- Cascade delete behavior for associations

## Key Features

- **Timestamp Mixin**: Reusable mixin for `created_at` and `updated_at` fields
- **Proper Cascades**: Posts and Comments cascade delete with their owners
- **Database Constraints**: Enforced at database level (unique, check constraints)
- **Type Hints**: Full type annotations using SQLAlchemy 2.0 Mapped types
- **Comprehensive Tests**: All constraints, relationships, and edge cases tested

## Development Methodology

Method 4 (Adaptive TDD) Process:
1. **RED**: Write failing test
2. **VALIDATE** (for complex features): Write buggy implementation, verify test fails
3. **GREEN**: Write correct implementation
4. **REFACTOR**: Clean up code

This approach ensures:
- Complete test coverage (100% of code is tested)
- High-quality tests (validated against intentional bugs)
- Efficient workflow (validation only where complexity warrants it)
