# Finding 18: Production Database Development Workflow

**Date**: November 1, 2025
**Based On**: Experiments 1.800-1.804 (Database-First Architecture)
**Purpose**: Practical guide for building industrial-strength database code
**Status**: Ready for Production Use

---

## Executive Summary

This guide translates findings from experiments 1.800-1.804 into a **production-ready workflow** for database development. It answers the critical question: **How do we use experimental findings to build real database applications?**

**Key Principle**: Use **specification for schema design** (1.800), then use **TDD for all operations** (1.801-1.804). Don't just copy experiment code—**extract patterns and adapt to your project**.

---

## Core Philosophy

### What to Extract from Experiments

**❌ DON'T**: Copy experiment code directly into production
**✅ DO**: Extract patterns, adapt to your needs

**What to extract**:
1. **Patterns** (transaction_scope, rollback-first testing)
2. **Test strategies** (62.5% rollback focus, multi-tenant safety)
3. **Workflows** (TDD cycle for database code)
4. **Architecture** (layered approach, validation-before-transaction)

**What NOT to extract**:
- Specific model implementations (use your domain)
- Test fixtures (create your own)
- Demo code (examples, not production code)

---

## Production Workflow: 5-Phase Approach

### Phase 1: Schema Design (Specification-Driven)

**Method**: Specification-Driven (Method 2 from 1.800)
**Why**: Schema changes are expensive, plan carefully upfront
**Time**: 20% of project

#### Workflow

**Step 1: Document Domain Models**

Create specification document before any code:

```markdown
# Database Schema Specification

## User Model
- id: Primary key (auto-increment)
- org_id: Foreign key to Organization (multi-tenant) - REQUIRED
- username: String(50), unique per org
- email: String(255), unique per org
- created_at: Timestamp
- updated_at: Timestamp

Indexes:
- (org_id, username) - Unique constraint
- (org_id, email) - Unique constraint

## Post Model
- id: Primary key
- org_id: Foreign key to Organization - REQUIRED
- author_id: Foreign key to User
- title: String(255), not null
- slug: String(255), unique per org
- content: Text
- published: Boolean, default False
- published_at: Timestamp, nullable
- created_at: Timestamp

Relationships:
- author: Many-to-One with User
- tags: Many-to-Many with Tag
- comments: One-to-Many with Comment

## Multi-Tenancy Strategy
ALL models MUST have org_id column.
ALL queries MUST filter by org_id.
```

**Step 2: Review with Team**

- Stakeholder review (product, engineering)
- Identify relationships and constraints
- Plan for future features (avoid migrations later)
- **Critical**: Design multi-tenancy (org_id) from start

**Step 3: Implement Models**

```python
# models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    org_id = Column(Integer, ForeignKey('organizations.id'), nullable=False, index=True)
    username = Column(String(50), nullable=False)
    email = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    # Relationships
    posts = relationship('Post', back_populates='author', cascade='all, delete-orphan')

    # Constraints
    __table_args__ = (
        UniqueConstraint('org_id', 'username', name='uq_user_org_username'),
        UniqueConstraint('org_id', 'email', name='uq_user_org_email'),
    )

# Validation helpers
def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_username(username: str) -> bool:
    """Validate username (3-50 chars, alphanumeric + underscore)."""
    if not username or len(username) < 3 or len(username) > 50:
        return False
    return bool(re.match(r'^[a-z0-9_]+$', username))
```

**Key decisions from 1.800**:
- ✅ Multi-tenancy (org_id) from start
- ✅ Unique constraints include org_id
- ✅ Relationships use cascade for deletes
- ✅ Validation helpers for format checking

---

### Phase 2: Migration Management (TDD)

**Method**: Pure TDD (Method 3 from 1.801)
**Why**: Schema evolution requires testing data preservation
**Time**: 10% of project

#### Workflow

**Step 1: Write Migration Test FIRST**

```python
# tests/test_migrations.py
import pytest
from sqlalchemy import create_engine, inspect
from alembic import command
from alembic.config import Config

def test_initial_migration_creates_tables():
    """Test initial migration creates all tables."""
    # Create empty database
    engine = create_engine('sqlite:///:memory:')

    # Run migration
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")

    # Verify tables exist
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    assert 'users' in tables
    assert 'posts' in tables
    assert 'comments' in tables
    assert 'tags' in tables

def test_add_published_at_column_preserves_data():
    """Test adding published_at preserves existing posts."""
    # Setup: Create posts WITHOUT published_at
    engine = create_engine('sqlite:///:memory:')
    # ... create initial schema
    # ... insert test data

    initial_posts = session.query(Post).all()
    initial_count = len(initial_posts)

    # Run migration that adds published_at
    command.upgrade(alembic_cfg, "+1")

    # Verify data preserved
    after_posts = session.query(Post).all()
    assert len(after_posts) == initial_count

    # Verify column added
    inspector = inspect(engine)
    columns = {col['name'] for col in inspector.get_columns('posts')}
    assert 'published_at' in columns
```

**Step 2: Generate Migration (RED)**

```bash
alembic revision --autogenerate -m "Add published_at column to posts"
```

**Step 3: Edit Migration to Pass Tests (GREEN)**

```python
# alembic/versions/xxxx_add_published_at.py
def upgrade():
    # Add column as nullable first
    op.add_column('posts', sa.Column('published_at', sa.DateTime(), nullable=True))

    # Backfill for published posts
    connection = op.get_bind()
    connection.execute("""
        UPDATE posts
        SET published_at = created_at
        WHERE published = 1
    """)

def downgrade():
    op.drop_column('posts', 'published_at')
```

**Step 4: Test Rollback**

```python
def test_migration_rollback_removes_column():
    """Test downgrade removes published_at column."""
    # Apply migration
    command.upgrade(alembic_cfg, "+1")

    # Verify column exists
    inspector = inspect(engine)
    columns_before = {col['name'] for col in inspector.get_columns('posts')}
    assert 'published_at' in columns_before

    # Rollback migration
    command.downgrade(alembic_cfg, "-1")

    # Verify column removed
    columns_after = {col['name'] for col in inspector.get_columns('posts')}
    assert 'published_at' not in columns_after
```

**Key lessons from 1.801**:
- ✅ Test data preservation
- ✅ Test rollback (downgrade)
- ✅ Backfill data when adding NOT NULL columns
- ✅ Test on staging data before production

---

### Phase 3: Data Seeding (TDD)

**Method**: Pure TDD (Method 3 from 1.802)
**Why**: Referential integrity must be tested
**Time**: 5% of project

#### Workflow

**Step 1: Write Seeding Tests FIRST**

```python
# tests/test_seeding.py
def test_seed_development_data_creates_complete_graph():
    """Test seeding creates users, posts, comments, tags with valid relationships."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Run seeding
    seed_development_data(session)

    # Verify users created
    users = session.query(User).all()
    assert len(users) >= 3

    # Verify all users have posts
    for user in users:
        assert len(user.posts) > 0

    # Verify all posts have authors
    posts = session.query(Post).all()
    for post in posts:
        assert post.author is not None
        assert post.author_id == post.author.id

    # Verify foreign key integrity
    for comment in session.query(Comment).all():
        assert comment.post_id is not None
        assert comment.author_id is not None
        assert session.query(Post).get(comment.post_id) is not None
        assert session.query(User).get(comment.author_id) is not None

def test_seed_is_idempotent():
    """Test seeding can be run multiple times safely."""
    session = create_test_session()

    # Run seeding twice
    seed_development_data(session)
    initial_count = session.query(User).count()

    seed_development_data(session)
    final_count = session.query(User).count()

    # Should not duplicate (idempotent)
    assert final_count == initial_count
```

**Step 2: Implement Seeding (GREEN)**

```python
# seed_database.py
def seed_development_data(session: Session):
    """Seed development database with realistic test data."""
    # Check if already seeded (idempotency)
    if session.query(User).filter_by(username='admin').first():
        print("Database already seeded")
        return

    # Create organization
    org = Organization(name='Development Org')
    session.add(org)
    session.flush()

    # Create users
    admin = User(
        org_id=org.id,
        username='admin',
        email='admin@example.com'
    )
    alice = User(
        org_id=org.id,
        username='alice',
        email='alice@example.com'
    )
    session.add_all([admin, alice])
    session.flush()

    # Create posts for each user
    post1 = Post(
        org_id=org.id,
        author_id=admin.id,
        title='Welcome Post',
        slug='welcome-post',
        content='Welcome to our blog!',
        published=True,
        published_at=datetime.utcnow()
    )
    session.add(post1)
    session.flush()

    # Create comments
    comment1 = Comment(
        org_id=org.id,
        post_id=post1.id,
        author_id=alice.id,
        content='Great post!'
    )
    session.add(comment1)

    session.commit()
    print(f"Seeded: {session.query(User).count()} users, "
          f"{session.query(Post).count()} posts")
```

**Key lessons from 1.802**:
- ✅ Test referential integrity
- ✅ Test idempotency (can run multiple times)
- ✅ Use realistic data (not just test1, test2)
- ✅ Flush to get IDs mid-transaction

---

### Phase 4: Query Library (TDD)

**Method**: Pure TDD (Method 3 from 1.803)
**Why**: Multi-tenant security requires test-first
**Time**: 25% of project

#### Workflow

**Step 1: Write Cross-Org Security Test FIRST**

```python
# tests/test_queries.py
def test_get_user_by_id_cannot_access_other_org():
    """SECURITY TEST: Verify cross-org isolation."""
    session = create_test_session()

    # Create user in org 1
    user_org1 = User(org_id=1, username='user1', email='user1@example.com')
    session.add(user_org1)
    session.commit()

    # Attempt to access from org 2
    result = get_user_by_id(session, user_id=user_org1.id, org_id=2)

    # MUST be None (cross-org protection)
    assert result is None, "SECURITY VIOLATION: Cross-org access possible"

def test_get_users_by_org_only_returns_org_users():
    """Test org_id filtering works correctly."""
    session = create_test_session()

    # Create users in different orgs
    user1_org1 = User(org_id=1, username='u1', email='u1@example.com')
    user2_org1 = User(org_id=1, username='u2', email='u2@example.com')
    user3_org2 = User(org_id=2, username='u3', email='u3@example.com')
    session.add_all([user1_org1, user2_org1, user3_org2])
    session.commit()

    # Query org 1
    org1_users = get_users_by_org(session, org_id=1)

    # Should only get org 1 users
    assert len(org1_users) == 2
    assert all(u.org_id == 1 for u in org1_users)
```

**Step 2: Implement Query with org_id Filter (GREEN)**

```python
# queries.py
from typing import Optional, List
from sqlalchemy.orm import Session
from models import User, Post, Comment

def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """
    Get user by ID, scoped to organization.

    SECURITY CRITICAL: Always filters by org_id to prevent cross-org access.
    """
    return session.query(User).filter_by(
        id=user_id,
        org_id=org_id  # TDD forced this security filter
    ).first()

def get_users_by_org(session: Session, org_id: int, limit: int = 50) -> List[User]:
    """Get all users in an organization."""
    return session.query(User).filter_by(
        org_id=org_id  # Always filter by org_id
    ).limit(limit).all()

def get_user_with_posts(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """Get user with their posts (eager loaded to avoid N+1)."""
    from sqlalchemy.orm import joinedload

    return session.query(User).options(
        joinedload(User.posts)
    ).filter_by(
        id=user_id,
        org_id=org_id  # Always filter by org_id
    ).first()
```

**Step 3: Test Success Scenarios**

```python
def test_get_user_by_id_returns_user_in_same_org():
    """Test successful user retrieval."""
    session = create_test_session()

    user = User(org_id=1, username='test', email='test@example.com')
    session.add(user)
    session.commit()

    # Should find user in same org
    result = get_user_by_id(session, user_id=user.id, org_id=1)

    assert result is not None
    assert result.id == user.id
    assert result.username == 'test'
```

**Key lessons from 1.803**:
- ✅ Write security test FIRST (cross-org protection)
- ✅ Every query MUST filter by org_id
- ✅ Use eager loading to prevent N+1 queries
- ✅ Test both success and security scenarios

---

### Phase 5: Transaction Patterns (TDD - Rollback-First)

**Method**: Pure TDD (Method 3 from 1.804)
**Why**: Atomicity requires rollback-first testing
**Time**: 40% of project
**Critical**: **62.5% of tests should be rollback tests**

#### Workflow

**Step 1: Write Rollback Test FIRST (Most Critical)**

```python
# tests/test_transactions.py
def test_create_user_with_welcome_rollback_on_invalid_email():
    """
    ROLLBACK TEST (Most Critical): Verify entire transaction rolls back.

    This is the FIRST test we write because atomicity is the primary concern.
    """
    session = create_test_session()

    # Record initial counts
    initial_user_count = session.query(User).count()
    initial_post_count = session.query(Post).count()
    initial_comment_count = session.query(Comment).count()

    # Attempt to create user with INVALID email
    with pytest.raises(ValueError, match="Invalid email"):
        create_user_with_welcome(
            session=session,
            org_id=1,
            username="testuser",
            email="INVALID_EMAIL"  # This should trigger validation error
        )

    # CRITICAL VERIFICATION: Zero records created
    assert session.query(User).count() == initial_user_count
    assert session.query(Post).count() == initial_post_count
    assert session.query(Comment).count() == initial_comment_count

def test_create_user_with_welcome_rollback_on_duplicate_username():
    """ROLLBACK TEST: Verify rollback on database constraint violation."""
    session = create_test_session()

    # Create existing user
    existing = User(org_id=1, username='existing', email='existing@example.com')
    session.add(existing)
    session.commit()

    initial_counts = get_counts(session)

    # Attempt to create user with duplicate username
    with pytest.raises(IntegrityError):
        create_user_with_welcome(
            session=session,
            org_id=1,
            username='existing',  # Duplicate!
            email='different@example.com'
        )

    # Verify no new records created
    assert get_counts(session) == initial_counts
```

**Step 2: Implement Transaction with Context Manager (GREEN)**

```python
# transactions.py
from contextlib import contextmanager
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import User, Post, Comment, validate_email, validate_username

@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for transaction handling with automatic rollback.

    This is the foundation of all transaction patterns.
    """
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise

def create_user_with_welcome(
    session: Session,
    org_id: int,
    username: str,
    email: str
) -> User:
    """
    Atomically create user with welcome post and comment.

    Transaction contains:
    1. User creation with validation
    2. Welcome post creation
    3. Welcome comment creation

    If ANY step fails, entire transaction rolls back - no partial data.
    """
    # Validate BEFORE transaction (fail fast)
    if not validate_username(username):
        raise ValueError(f"Invalid username format: {username}")
    if not validate_email(email):
        raise ValueError(f"Invalid email format: {email}")

    with transaction_scope(session):
        # Step 1: Create user
        user = User(
            org_id=org_id,
            username=username,
            email=email
        )
        session.add(user)
        session.flush()  # Get user.id for relationships

        # Step 2: Create welcome post
        welcome_post = Post(
            org_id=org_id,
            author_id=user.id,
            title="Welcome!",
            slug=f"welcome-{username}",
            content=f"Welcome to the platform, {username}!",
            published=True,
            published_at=datetime.utcnow()
        )
        session.add(welcome_post)
        session.flush()  # Get post.id for comment

        # Step 3: Create welcome comment
        welcome_comment = Comment(
            org_id=org_id,
            post_id=welcome_post.id,
            author_id=user.id,
            content="Thanks for joining!",
            is_approved=True
        )
        session.add(welcome_comment)

        # Transaction commits automatically on context exit
        # If any step failed, rollback is automatic

    session.refresh(user)
    return user
```

**Step 3: Write Additional Rollback Tests**

```python
def test_batch_import_complete_rollback_on_single_error():
    """
    CRITICAL: Verify entire batch rolls back if ANY record fails.

    This is the "batch import nightmare" scenario - if row 3 of 5 fails,
    rows 1-2 MUST NOT be committed.
    """
    session = create_test_session()

    users_data = [
        {"username": "user1", "email": "user1@example.com"},
        {"username": "user2", "email": "user2@example.com"},
        {"username": "user3", "email": "INVALID_EMAIL"},  # This fails!
        {"username": "user4", "email": "user4@example.com"},
    ]

    initial_counts = get_counts(session)

    with pytest.raises(ValueError):
        batch_import_users(session, org_id=1, users_data=users_data)

    # CRITICAL: ZERO users created (not 2 out of 4)
    assert get_counts(session) == initial_counts
```

**Step 4: Write Success Test (After Rollback Tests Pass)**

```python
def test_create_user_with_welcome_success():
    """
    SUCCESS TEST: Verify user registration creates all records atomically.

    This test comes AFTER rollback tests to ensure we handle success correctly.
    """
    session = create_test_session()

    initial_counts = get_counts(session)

    # Create user with welcome post and comment
    user = create_user_with_welcome(
        session=session,
        org_id=1,
        username="newuser",
        email="newuser@example.com"
    )

    # Verify all records created
    assert session.query(User).count() == initial_counts['users'] + 1
    assert session.query(Post).count() == initial_counts['posts'] + 1
    assert session.query(Comment).count() == initial_counts['comments'] + 1

    # Verify relationships
    assert user.username == "newuser"
    assert len(user.posts) == 1
    assert user.posts[0].title == "Welcome!"
    assert len(user.posts[0].comments) == 1
```

**Step 5: Refactor for Clarity**

```python
# Extract helper functions
def get_counts(session: Session) -> Dict[str, int]:
    """Get current counts of all models."""
    return {
        'users': session.query(User).count(),
        'posts': session.query(Post).count(),
        'comments': session.query(Comment).count(),
    }

# Use in tests
def test_rollback_example():
    initial = get_counts(session)
    # ... attempt transaction
    assert get_counts(session) == initial  # Verify rollback
```

**Key lessons from 1.804**:
- ✅ Write rollback tests FIRST (62.5% of tests)
- ✅ Validate BEFORE transaction (fail fast)
- ✅ Use context manager for automatic rollback
- ✅ Flush to get IDs mid-transaction
- ✅ Test atomicity explicitly

---

## How to Combine Experiment Code to 100/100

### Question: Should we use best-rated code generated?

**Answer**: **No, extract patterns instead of copying code.**

**Why not copy**:
- Experiment code is for specific test cases (blog system)
- Your domain is different (not user/post/comment)
- Direct copying creates tech debt
- Experiments optimize for research, not production

### Question: Should we combine into 100/100 version?

**Answer**: **Yes, combine strengths strategically.**

**Combination strategy**:

1. **Schema Design (Phase 1)**: Use Method 2's specification approach
   - Extract: Upfront planning workflow
   - Adapt: Document YOUR domain models
   - Retain: Multi-tenancy design from start

2. **Operations (Phases 2-5)**: Use Method 3's TDD approach
   - Extract: Rollback-first testing pattern
   - Extract: Transaction scope context manager
   - Extract: Multi-tenant query pattern
   - Adapt: Apply to YOUR operations

3. **Add Method 4's Risk Classification**:
   - Extract: CRITICAL vs HIGH vs MEDIUM test prioritization
   - Apply: Focus test effort on high-risk code
   - Benefit: Faster development for low-risk success paths

**Combined workflow (100/100 approach)**:

| Phase | Method | Why | Extract |
|-------|--------|-----|---------|
| Schema Design | Method 2 | Upfront planning optimal | Specification workflow |
| Migrations | Method 3 | TDD catches edge cases | Test-first migration |
| Seeding | Method 3 | TDD ensures integrity | Idempotency testing |
| Queries | Method 3 | TDD enforces security | Cross-org protection |
| Transactions | Method 3 + Method 4 | Rollback-first + Risk focus | 62.5% rollback tests |

**Result**: **Hybrid approach** combining Method 2 (schema) + Method 3 (operations) + Method 4 (risk classification) = **theoretical 100/100**

---

## Production Checklist

### Before Deploying to Production

#### Phase 1: Schema Design ✓
- [ ] All models documented
- [ ] Multi-tenancy (org_id) designed from start
- [ ] Relationships and constraints planned
- [ ] Unique constraints include org_id
- [ ] Team reviewed and approved schema

#### Phase 2: Migrations ✓
- [ ] Migration tests written (data preservation)
- [ ] Rollback tests written (downgrade works)
- [ ] Tested on staging data
- [ ] Backfill strategy for NOT NULL columns
- [ ] Migration run verified on production-like data

#### Phase 3: Seeding ✓
- [ ] Referential integrity tested
- [ ] Idempotency tested (can run multiple times)
- [ ] Realistic data (not test1, test2)
- [ ] Foreign keys validated

#### Phase 4: Queries ✓
- [ ] ALL queries filter by org_id
- [ ] Cross-org protection tested
- [ ] Eager loading used (no N+1 queries)
- [ ] Success scenarios tested
- [ ] Security violations tested

#### Phase 5: Transactions ✓
- [ ] **62.5% of tests are rollback tests** (critical)
- [ ] Rollback tests written FIRST
- [ ] All-or-nothing behavior verified
- [ ] Validation before transaction
- [ ] Context manager used
- [ ] Atomicity tested explicitly

#### Additional Production Requirements
- [ ] Logging added (transaction start/end)
- [ ] Metrics added (transaction duration)
- [ ] Error handling comprehensive
- [ ] Documentation complete
- [ ] Code review completed
- [ ] Load testing performed
- [ ] Backup/restore tested

---

## Common Production Patterns

### 1. Transaction Scope Pattern (All 4 methods converged)

```python
from contextlib import contextmanager
from sqlalchemy.orm import Session

@contextmanager
def transaction_scope(session: Session):
    """Context manager for transaction handling with automatic rollback."""
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise

# Usage
def create_user_atomic(session, org_id, username, email):
    with transaction_scope(session):
        user = User(org_id=org_id, username=username, email=email)
        session.add(user)
        session.flush()

        # More operations...

    return user  # Auto-commit or auto-rollback
```

### 2. Multi-Tenant Query Pattern (From 1.803)

```python
def get_user_by_id(session: Session, user_id: int, org_id: int):
    """SECURITY CRITICAL: Always filter by org_id."""
    return session.query(User).filter_by(
        id=user_id,
        org_id=org_id  # NEVER omit org_id filter
    ).first()
```

**Rule**: Every query MUST filter by org_id (no exceptions)

### 3. Validation-Before-Transaction Pattern (From 1.804)

```python
def create_user(session, org_id, username, email):
    # Validate BEFORE starting transaction (fail fast)
    if not validate_email(email):
        raise ValueError(f"Invalid email: {email}")

    # Only start transaction after validation passes
    with transaction_scope(session):
        user = User(org_id=org_id, username=username, email=email)
        session.add(user)

    return user
```

### 4. Rollback-First Testing Pattern (From 1.804)

```python
# Test structure for any transaction
class TestUserRegistration:
    # 1. ROLLBACK TESTS FIRST (62.5% of tests)
    def test_rollback_on_invalid_email(self): ...
    def test_rollback_on_duplicate_username(self): ...
    def test_rollback_on_constraint_violation(self): ...

    # 2. SUCCESS TESTS SECOND
    def test_success_creates_all_records(self): ...
    def test_success_with_optional_fields(self): ...

    # 3. EDGE CASES THIRD
    def test_idempotency(self): ...
```

**Rule**: Write rollback tests BEFORE success tests (62.5% ratio target)

---

## Code Review Guidelines

### What to Look For

**Schema Design (Phase 1)**:
- ✅ Multi-tenancy (org_id) in all models?
- ✅ Unique constraints include org_id?
- ✅ Relationships defined correctly?
- ✅ Cascades configured properly?

**Migrations (Phase 2)**:
- ✅ Data preservation tested?
- ✅ Rollback (downgrade) tested?
- ✅ Backfill strategy for NOT NULL columns?

**Queries (Phase 4)**:
- ✅ ALL queries filter by org_id?
- ✅ Cross-org protection tested?
- ✅ Eager loading used (no N+1)?

**Transactions (Phase 5)**:
- ✅ Rollback tests written FIRST?
- ✅ 62.5% of tests are rollback tests?
- ✅ Validation before transaction?
- ✅ Context manager used?
- ✅ Atomicity verified?

### Red Flags

❌ Query without org_id filter (security vulnerability)
❌ Success test before rollback test (wrong order)
❌ Transaction without context manager (manual commit/rollback = bugs)
❌ Migration without downgrade (can't rollback)
❌ <50% rollback tests (insufficient atomicity verification)

---

## Metrics for Success

### Development Metrics

**From experiments, expect**:
- **22% less code** compared to specification-driven
- **7.3% higher quality** (based on +6.65 point advantage)
- **Lower variance** (more predictable results)
- **100% test pass rate** (if following TDD discipline)

### Production Metrics

**Track these**:
- Transaction failure rate (should be <0.1%)
- Rollback frequency (should be low)
- Query performance (should have no N+1 queries)
- Cross-org access attempts (should be 0)
- Migration success rate (should be 100%)

---

## Troubleshooting

### Problem: Tests failing after rollback

**Symptom**: Rollback test passes but leaves database dirty

**Cause**: Not using transaction_scope correctly

**Fix**:
```python
# ❌ WRONG: Manual commit/rollback
def create_user(session, ...):
    user = User(...)
    session.add(user)
    session.commit()  # Manual commit

# ✅ RIGHT: Context manager
def create_user(session, ...):
    with transaction_scope(session):
        user = User(...)
        session.add(user)
```

### Problem: Cross-org data leaks

**Symptom**: User can see data from another organization

**Cause**: Query missing org_id filter

**Fix**:
```python
# ❌ WRONG: No org_id filter
def get_user(session, user_id):
    return session.query(User).filter_by(id=user_id).first()

# ✅ RIGHT: Always filter by org_id
def get_user(session, user_id, org_id):
    return session.query(User).filter_by(
        id=user_id,
        org_id=org_id  # Security filter
    ).first()
```

### Problem: N+1 query performance

**Symptom**: Slow query performance when loading relationships

**Cause**: Lazy loading (default behavior)

**Fix**:
```python
# ❌ WRONG: Lazy loading (N+1 queries)
user = session.query(User).filter_by(id=user_id).first()
for post in user.posts:  # N+1: One query per post
    print(post.title)

# ✅ RIGHT: Eager loading
from sqlalchemy.orm import joinedload

user = session.query(User).options(
    joinedload(User.posts)  # Load posts in single query
).filter_by(id=user_id).first()
for post in user.posts:  # No additional queries
    print(post.title)
```

---

## Summary: Production Workflow

**5-Phase Approach**:

1. **Schema Design** (20% time, Method 2 Specification)
   - Document all models before code
   - Design multi-tenancy from start
   - Review with team

2. **Migrations** (10% time, Method 3 TDD)
   - Write test FIRST (data preservation)
   - Generate migration
   - Test rollback

3. **Seeding** (5% time, Method 3 TDD)
   - Test referential integrity FIRST
   - Implement idempotent seeding
   - Use realistic data

4. **Queries** (25% time, Method 3 TDD)
   - Write cross-org security test FIRST
   - Implement with org_id filter
   - Test success scenarios

5. **Transactions** (40% time, Method 3 TDD)
   - Write rollback test FIRST (62.5% rollback target)
   - Implement with context manager
   - Write success tests SECOND

**Key Principles**:
- ✅ Specify schema, test operations
- ✅ Rollback tests before success tests
- ✅ Every query filters by org_id
- ✅ Validate before transaction
- ✅ Use context manager for atomicity

**Expected Results**:
- 22% less code than specification-driven
- 7.3% higher quality
- More predictable results (lower variance)
- Better security (multi-tenant safety enforced)
- Higher atomicity (rollback-first testing)

---

**Status**: Ready for Production Use
**Confidence**: Very High (based on N=4 ROBUST pattern)
**Recommendation**: Adopt in all database projects
