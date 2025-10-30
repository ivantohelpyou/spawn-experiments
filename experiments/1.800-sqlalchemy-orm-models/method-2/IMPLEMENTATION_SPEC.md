# SQLAlchemy Blog ORM - Implementation Specification

**Method**: 2 (Specification-Driven Development)
**Date**: October 29, 2025
**Target**: SQLAlchemy 2.0+ / Python 3.10+

---

## 1. Architecture Overview

### 1.1 System Architecture

This implementation follows a **layered database-first architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────┐
│         Application Layer               │  (Future: API/CLI)
├─────────────────────────────────────────┤
│      ORM Models & Relationships         │  ← This Implementation
├─────────────────────────────────────────┤
│     SQLAlchemy ORM Engine (2.0+)        │
├─────────────────────────────────────────┤
│        Database (SQLite/Postgres)       │
└─────────────────────────────────────────┘
```

### 1.2 Design Principles

1. **Database-First Integrity**: Enforce constraints at database level, not just application level
2. **DRY (Don't Repeat Yourself)**: Use mixins for common patterns (timestamps, metadata)
3. **Type Safety**: Comprehensive type hints for all model fields
4. **Explicit Relationships**: Clear, documented foreign key relationships and cascade behaviors
5. **Testability**: All constraints must be testable and verifiable

### 1.3 Module Structure

```
method-2/
├── models.py              # All ORM models (User, Post, Comment, Tag, PostTag)
├── test_models.py         # Comprehensive test suite
├── requirements.txt       # Python dependencies
├── README.md             # Setup and usage documentation
├── IMPLEMENTATION_SPEC.md # This file
└── .venv/                # Python virtual environment
```

---

## 2. Data Model Specifications

### 2.1 Entity Relationship Diagram

```
User (1) ────── (N) Post (N) ────── (N) Tag
  │                   │
  │                   │
  │                   │
  └──── (1) ────── (N) Comment
```

**Relationships**:
- User → Post: One-to-Many (author relationship)
- User → Comment: One-to-Many (author relationship)
- Post → Comment: One-to-Many (comments on a post)
- Post ↔ Tag: Many-to-Many (via PostTag association table)

### 2.2 Model Specifications

#### 2.2.1 Base Mixin: TimestampMixin

**Purpose**: Provide standardized timestamp fields across all models

**Fields**:
- `created_at`: DateTime (UTC), auto-set on creation, non-nullable
- `updated_at`: DateTime (UTC), auto-update on modification, non-nullable

**Implementation**:
- Use SQLAlchemy `declarative_mixin` decorator
- Use `default=datetime.utcnow` for created_at
- Use `default=datetime.utcnow, onupdate=datetime.utcnow` for updated_at

**Rationale**: DRY principle - avoid duplicating timestamp logic across 5 models

---

#### 2.2.2 User Model

**Table Name**: `users`

**Fields**:

| Column      | Type          | Constraints                          | Description                    |
|-------------|---------------|--------------------------------------|--------------------------------|
| id          | Integer       | PK, Auto-increment                   | Primary key                    |
| username    | String(50)    | Unique, Not Null, CheckConstraint    | Unique username                |
| email       | String(120)   | Unique, Not Null, CheckConstraint    | Email address                  |
| full_name   | String(100)   | Nullable                             | Optional full name             |
| bio         | Text          | Nullable                             | User biography                 |
| created_at  | DateTime      | Not Null, Default=utcnow            | From TimestampMixin            |
| updated_at  | DateTime      | Not Null, Default/OnUpdate=utcnow   | From TimestampMixin            |

**Constraints**:
- `CHECK(username ~ '^[a-z0-9_]+$')`: Username must be lowercase alphanumeric + underscores
- `CHECK(email ~ '^[^@]+@[^@]+\.[^@]+$')`: Basic email format validation

**Relationships**:
- `posts`: One-to-Many → Post (backref='author')
- `comments`: One-to-Many → Comment (backref='author')

**Cascade Behavior**:
- **RESTRICT** deletion if user has published posts (enforced via foreign key)
- **RESTRICT** deletion if user has comments (enforced via foreign key)

**Indexes**:
- Index on `username` (for lookups)
- Index on `email` (for authentication)

**Design Decisions**:
- Username stored lowercase-only to simplify uniqueness checks
- Email validation at database level ensures data integrity even if application layer fails
- Bio stored as TEXT to allow longer content
- RESTRICT cascades protect against accidental data loss

---

#### 2.2.3 Post Model

**Table Name**: `posts`

**Fields**:

| Column        | Type          | Constraints                          | Description                    |
|---------------|---------------|--------------------------------------|--------------------------------|
| id            | Integer       | PK, Auto-increment                   | Primary key                    |
| title         | String(200)   | Not Null                             | Post title                     |
| slug          | String(250)   | Unique, Not Null, CheckConstraint    | URL-friendly slug              |
| content       | Text          | Not Null                             | Post content (markdown/html)   |
| author_id     | Integer       | FK(users.id), Not Null               | Foreign key to User            |
| published     | Boolean       | Default=False, Not Null              | Publication status             |
| published_at  | DateTime      | Nullable                             | Publication timestamp          |
| view_count    | Integer       | Default=0, CheckConstraint           | View counter                   |
| created_at    | DateTime      | Not Null, Default=utcnow            | From TimestampMixin            |
| updated_at    | DateTime      | Not Null, Default/OnUpdate=utcnow   | From TimestampMixin            |

**Constraints**:
- `CHECK(slug ~ '^[a-z0-9-]+$')`: Slug must be lowercase alphanumeric + hyphens
- `CHECK(view_count >= 0)`: View count cannot be negative

**Relationships**:
- `author`: Many-to-One → User
- `comments`: One-to-Many → Comment (cascade delete)
- `tags`: Many-to-Many → Tag (via PostTag association table)

**Cascade Behavior**:
- **CASCADE DELETE** to comments when post is deleted
- **RESTRICT** deletion of author if post is published

**Indexes**:
- Unique index on `slug` (for URL lookups)
- Index on `author_id` (for author queries)
- Index on `published` (for filtering published/draft posts)
- Composite index on `(published, created_at)` (for chronological queries)

**Design Decisions**:
- Slug separate from title allows URL stability even if title changes
- published_at separate from published flag allows scheduling future posts
- view_count with CHECK constraint prevents negative values
- CASCADE to comments is intentional - comments without posts are meaningless
- Content stored as TEXT for arbitrary length

---

#### 2.2.4 Comment Model

**Table Name**: `comments`

**Fields**:

| Column       | Type          | Constraints                          | Description                    |
|--------------|---------------|--------------------------------------|--------------------------------|
| id           | Integer       | PK, Auto-increment                   | Primary key                    |
| post_id      | Integer       | FK(posts.id), Not Null               | Foreign key to Post            |
| author_id    | Integer       | FK(users.id), Not Null               | Foreign key to User            |
| content      | String(1000)  | Not Null                             | Comment text                   |
| is_approved  | Boolean       | Default=False, Not Null              | Moderation status              |
| created_at   | DateTime      | Not Null, Default=utcnow            | From TimestampMixin            |
| updated_at   | DateTime      | Not Null, Default/OnUpdate=utcnow   | From TimestampMixin            |

**Constraints**:
- None beyond foreign keys (application-level check for unpublished posts)

**Relationships**:
- `post`: Many-to-One → Post
- `author`: Many-to-One → User

**Cascade Behavior**:
- **CASCADE DELETE** when post is deleted (enforced via FK)
- **RESTRICT** deletion of author if they have comments

**Indexes**:
- Index on `post_id` (for post-specific queries)
- Index on `author_id` (for user-specific queries)
- Composite index on `(post_id, created_at)` (for chronological comment display)

**Design Decisions**:
- 1000 character limit balances usability with preventing spam
- is_approved allows comment moderation workflow
- CASCADE from post deletion is intentional - orphaned comments are useless
- Application-level check for unpublished posts (not DB constraint) for flexibility

---

#### 2.2.5 Tag Model

**Table Name**: `tags`

**Fields**:

| Column      | Type          | Constraints                          | Description                    |
|-------------|---------------|--------------------------------------|--------------------------------|
| id          | Integer       | PK, Auto-increment                   | Primary key                    |
| name        | String(30)    | Unique (case-insensitive), Not Null  | Tag name                       |
| slug        | String(35)    | Unique, Not Null, CheckConstraint    | URL-friendly slug              |
| created_at  | DateTime      | Not Null, Default=utcnow            | From TimestampMixin            |

**Constraints**:
- `UNIQUE(LOWER(name))`: Case-insensitive uniqueness
- `CHECK(slug ~ '^[a-z0-9-]+$')`: Slug must be URL-safe

**Relationships**:
- `posts`: Many-to-Many → Post (via PostTag association table)

**Cascade Behavior**:
- **CASCADE DELETE** to PostTag associations when tag is deleted

**Indexes**:
- Unique index on `LOWER(name)` (case-insensitive lookups)
- Unique index on `slug`

**Design Decisions**:
- Short tag names (30 chars) encourage focused categorization
- Case-insensitive uniqueness prevents "Python" vs "python" duplicates
- No updated_at field - tags are immutable once created
- CASCADE to PostTag allows clean tag deletion

---

#### 2.2.6 PostTag Association Table

**Table Name**: `post_tags`

**Fields**:

| Column      | Type          | Constraints                          | Description                    |
|-------------|---------------|--------------------------------------|--------------------------------|
| post_id     | Integer       | FK(posts.id), PK component           | Foreign key to Post            |
| tag_id      | Integer       | FK(tags.id), PK component            | Foreign key to Tag             |
| created_at  | DateTime      | Not Null, Default=utcnow            | Association timestamp          |

**Constraints**:
- Composite primary key: `(post_id, tag_id)`

**Cascade Behavior**:
- **CASCADE DELETE** when post is deleted
- **CASCADE DELETE** when tag is deleted

**Indexes**:
- Implicit index on composite PK
- Index on `tag_id` (for reverse lookups)

**Design Decisions**:
- Association table pattern for many-to-many relationships
- created_at tracks when tag was applied to post
- No updated_at - associations are immutable
- CASCADE from both sides allows clean deletions

---

## 3. Technical Implementation Patterns

### 3.1 SQLAlchemy 2.0 Patterns

**Declarative Base**:
```python
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass
```

**Type Annotations** (SQLAlchemy 2.0 style):
```python
from sqlalchemy.orm import Mapped, mapped_column

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
```

**Relationship Definitions**:
```python
from sqlalchemy.orm import relationship

class Post(Base):
    # Many-to-One
    author: Mapped["User"] = relationship(back_populates="posts")

    # One-to-Many
    comments: Mapped[List["Comment"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan"
    )
```

### 3.2 Constraint Implementation

**Check Constraints**:
```python
from sqlalchemy import CheckConstraint

__table_args__ = (
    CheckConstraint('view_count >= 0', name='check_view_count_non_negative'),
)
```

**Foreign Key Constraints**:
```python
author_id: Mapped[int] = mapped_column(
    ForeignKey('users.id', ondelete='RESTRICT')
)
```

**Unique Constraints**:
```python
username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
```

### 3.3 Timestamp Pattern

**Mixin Implementation**:
```python
from datetime import datetime
from sqlalchemy import DateTime
from sqlalchemy.orm import declared_attr, Mapped, mapped_column

class TimestampMixin:
    @declared_attr
    def created_at(cls) -> Mapped[datetime]:
        return mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    @declared_attr
    def updated_at(cls) -> Mapped[datetime]:
        return mapped_column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False
        )
```

### 3.4 Session Management

**Engine Creation**:
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

engine = create_engine('sqlite:///blog.db', echo=True)
Base.metadata.create_all(engine)
```

**Session Context**:
```python
with Session(engine) as session:
    # Work with session
    session.commit()
```

---

## 4. Validation Strategy

### 4.1 Database-Level Constraints

All validation enforced at DB level:

1. **Type Constraints**: Column types (String, Integer, Boolean, DateTime)
2. **Null Constraints**: NOT NULL requirements
3. **Unique Constraints**: Username, email, slug uniqueness
4. **Check Constraints**: Username format, email format, slug format, view_count >= 0
5. **Foreign Key Constraints**: Referential integrity with cascade rules

### 4.2 Application-Level Helpers

Utility functions for data preparation:

```python
def generate_slug(text: str) -> str:
    """Generate URL-safe slug from text."""
    # Convert to lowercase, replace spaces with hyphens, remove special chars
    pass

def validate_username(username: str) -> bool:
    """Validate username format before DB insertion."""
    pass

def validate_email(email: str) -> bool:
    """Validate email format before DB insertion."""
    pass
```

**Rationale**: Helper functions allow early feedback to users, but database constraints are the ultimate authority.

---

## 5. Testing Strategy

### 5.1 Test Categories

**Constraint Violation Tests** (30% of tests):
- Duplicate username/email
- Invalid username format
- Invalid email format
- Negative view_count
- Invalid slug format
- Duplicate tag names (case-insensitive)

**Relationship Integrity Tests** (30% of tests):
- Creating posts with authors
- Deleting users with published posts (should fail)
- Deleting posts cascades to comments
- Many-to-many tag assignments
- Orphaned foreign keys (should fail)

**Data Integrity Tests** (25% of tests):
- Timestamps auto-populate on creation
- updated_at changes on modification
- Slug generation and uniqueness
- published_at set correctly

**Edge Case Tests** (15% of tests):
- Empty strings vs NULL
- Very long content fields
- Concurrent inserts (uniqueness)
- Transaction rollback behavior

### 5.2 Test Database Setup

```python
@pytest.fixture
def test_db():
    """Create in-memory SQLite database for tests."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

@pytest.fixture
def session(test_db):
    """Create session for each test."""
    with Session(test_db) as session:
        yield session
        session.rollback()
```

### 5.3 Test Coverage Goals

- 100% of all constraints tested
- 100% of all relationships tested
- 100% of all cascade behaviors tested
- All edge cases documented and tested

---

## 6. Design Decisions & Rationale

### 6.1 Why SQLAlchemy 2.0 Style?

**Decision**: Use `Mapped` type annotations and `mapped_column`

**Rationale**:
- Better IDE support (type checking, autocomplete)
- Clearer relationship definitions
- Future-proof (SQLAlchemy 2.0+ is the current standard)
- More Pythonic syntax

### 6.2 Why TimestampMixin?

**Decision**: Use a mixin class instead of copy-pasting timestamp fields

**Rationale**:
- DRY principle - 5 models need timestamps
- Consistency - all timestamps use same pattern
- Maintainability - change once, apply everywhere
- Testability - test mixin once, trust inheritance

### 6.3 Why Database-Level Constraints?

**Decision**: Implement validation at database level, not just application level

**Rationale**:
- Defense in depth - multiple layers of protection
- Data integrity even if app layer bypassed (SQL console, migration scripts)
- Clear contract - database schema is source of truth
- Easier debugging - constraint violations are explicit
- Cross-application consistency - other apps using same DB get same constraints

### 6.4 Why Separate Slug from Title/Name?

**Decision**: Store slug separately from title/name fields

**Rationale**:
- URL stability - slug doesn't change when title edited
- SEO benefits - URLs remain consistent
- Flexibility - custom slugs for ambiguous titles
- Uniqueness - can validate slug uniqueness independently

### 6.5 Why CASCADE vs RESTRICT?

**Decision Matrix**:

| Parent → Child | Cascade Type | Rationale |
|----------------|--------------|-----------|
| Post → Comment | CASCADE      | Comments without posts are meaningless |
| Post ↔ Tag     | CASCADE      | Association only, not the tag itself |
| User → Post    | RESTRICT     | Prevent accidental data loss |
| User → Comment | RESTRICT     | Preserve comment history |

**Rationale**: Balance data integrity with preventing accidental deletions

### 6.6 Why is_approved for Comments?

**Decision**: Include is_approved boolean on comments (default False)

**Rationale**:
- Common requirement for blog systems (spam prevention)
- Simple boolean better than enum (APPROVED/PENDING/REJECTED) for MVP
- Can expand to full moderation workflow later
- Default False is safe (opt-in approval)

---

## 7. Quality Constraints

### 7.1 Code Quality Requirements

1. **Type Hints**: All model fields must have type annotations
2. **Docstrings**: All models must have class docstrings
3. **Naming**: Follow PEP 8 conventions (snake_case for columns/tables)
4. **Comments**: Complex relationships must have explanatory comments
5. **Line Length**: Max 100 characters per line
6. **Imports**: Grouped and sorted (stdlib, third-party, local)

### 7.2 Documentation Requirements

1. **README.md**: Setup instructions, usage examples
2. **IMPLEMENTATION_SPEC.md**: This document
3. **Inline Comments**: For non-obvious design decisions
4. **Test Docstrings**: Each test explains what it validates

### 7.3 Testing Requirements

1. **Coverage**: >90% code coverage
2. **Independence**: Each test can run in isolation
3. **Speed**: Full test suite <5 seconds
4. **Clarity**: Test names explain what they test
5. **Fixtures**: Reusable test data setup

---

## 8. Acceptance Criteria

### 8.1 Correctness (30 points)

- [ ] All 5 models defined with correct fields (10 pts)
- [ ] All relationships configured with proper cascade behavior (10 pts)
- [ ] All constraints enforced at database level (10 pts)

### 8.2 Architecture (25 points)

- [ ] TimestampMixin properly implemented and reused (8 pts)
- [ ] Clear separation of concerns (models, tests, utils) (10 pts)
- [ ] No code duplication (7 pts)

### 8.3 Code Quality (25 points)

- [ ] Type hints on all model fields (8 pts)
- [ ] Docstrings on all model classes (8 pts)
- [ ] Clean, readable code (9 pts)

### 8.4 Testing (20 points)

- [ ] All constraints tested (8 pts)
- [ ] All cascade behaviors tested (6 pts)
- [ ] All relationships tested (6 pts)

**Target Score**: 85-95/100

---

## 9. Implementation Checklist

### Phase 1: Core Models
- [ ] Create Base declarative class
- [ ] Implement TimestampMixin
- [ ] Implement User model
- [ ] Implement Post model
- [ ] Implement Comment model
- [ ] Implement Tag model
- [ ] Implement PostTag association table

### Phase 2: Relationships
- [ ] Configure User → Post relationship
- [ ] Configure User → Comment relationship
- [ ] Configure Post → Comment relationship with cascade
- [ ] Configure Post ↔ Tag many-to-many relationship

### Phase 3: Constraints
- [ ] Add username format check constraint
- [ ] Add email format check constraint
- [ ] Add slug format check constraints
- [ ] Add view_count >= 0 check constraint
- [ ] Add unique constraints (username, email, slugs)
- [ ] Add foreign key constraints with proper ondelete behavior

### Phase 4: Testing
- [ ] Set up test fixtures (test_db, session)
- [ ] Write constraint violation tests
- [ ] Write relationship integrity tests
- [ ] Write cascade behavior tests
- [ ] Write timestamp auto-population tests

### Phase 5: Documentation
- [ ] Complete README.md with setup instructions
- [ ] Add usage examples
- [ ] Document all design decisions
- [ ] Add inline comments for complex logic

---

## 10. Risk Analysis

### 10.1 Potential Issues

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Over-engineering | High | Medium | Keep implementation minimal, avoid premature abstraction |
| Constraint syntax errors | Medium | Low | Test each constraint individually |
| Cascade behavior bugs | Low | High | Comprehensive cascade tests |
| Performance issues | Low | Low | SQLite in-memory for tests is fast |

### 10.2 Specification-Driven Method Risks

**Known Weakness**: Tendency to over-engineer solutions

**Mitigation Strategy**:
1. Stick to explicit requirements (no extra features)
2. Avoid multi-file architecture unless necessary
3. No custom base classes beyond TimestampMixin
4. No utility modules unless explicitly needed
5. Simple is better than clever

---

## 11. Success Metrics

### 11.1 Quantitative Metrics

- Test coverage: >90%
- All constraints enforced at DB level: 100%
- All relationships bidirectional: 100%
- Code duplication: 0 instances
- Type hint coverage: 100%
- Docstring coverage: 100%

### 11.2 Qualitative Metrics

- Code readability: Can a junior developer understand it?
- Maintainability: Can fields/constraints be added easily?
- Testability: Are all behaviors verifiable?
- Documentation: Can someone set up and use without help?

---

## 12. References

### 12.1 SQLAlchemy Documentation

- SQLAlchemy 2.0 Unified Tutorial
- ORM Mapped Class Configuration
- Relationship Configuration
- Constraints and Indexes

### 12.2 Design Patterns

- Declarative Mixin Pattern
- Association Table Pattern
- Timestamp Pattern
- Soft Delete Pattern (not used, but considered)

---

**Document Version**: 1.0
**Last Updated**: October 29, 2025
**Status**: Ready for Implementation
