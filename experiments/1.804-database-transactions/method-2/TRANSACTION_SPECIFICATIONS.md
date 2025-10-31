# Transaction Specifications - Database Transaction Patterns

**Experiment**: 1.804 - Database Transactions
**Method**: 2 (Specification-Driven Development)
**Date**: October 31, 2025
**Author**: Method 2 - Spec-First Approach

---

## Table of Contents

1. [ACID Properties and Guarantees](#acid-properties-and-guarantees)
2. [Transaction Architecture](#transaction-architecture)
3. [Transaction Patterns (All 4)](#transaction-patterns-all-4)
4. [Rollback Scenarios and Handling](#rollback-scenarios-and-handling)
5. [Error Recovery Strategies](#error-recovery-strategies)
6. [Multi-Tenant Safety Architecture](#multi-tenant-safety-architecture)
7. [Testing Strategy for Atomicity](#testing-strategy-for-atomicity)
8. [Example Transaction Flows](#example-transaction-flows)
9. [Implementation Guidelines](#implementation-guidelines)

---

## ACID Properties and Guarantees

### Overview

This implementation provides ACID guarantees for all transaction patterns:

- **Atomicity**: All-or-nothing execution. If any step fails, entire transaction rolls back.
- **Consistency**: Database moves from one valid state to another. All constraints maintained.
- **Isolation**: Transactions execute independently (SQLite serializable isolation).
- **Durability**: Committed transactions persist (SQLite file-based storage).

### Atomicity Guarantees

**Critical Requirement**: Partial commits are NOT ALLOWED. This is the most important property.

**Implementation Strategy**:
1. All operations within a transaction scope
2. Explicit commit only after ALL steps succeed
3. Explicit rollback on ANY error
4. Verification tests for rollback completeness

**Verification Method**:
```
For each transaction:
1. Record initial database state (counts, specific records)
2. Execute transaction that will fail
3. Verify database state EXACTLY matches initial state
4. Verify ZERO records were partially committed
```

### Consistency Guarantees

**Database Constraints Enforced**:
- Foreign key constraints (post_id references posts.id)
- Unique constraints (username, email per org)
- Not null constraints (required fields)
- Multi-tenant constraints (org_id consistency)

**Transaction-Level Consistency**:
- All records in transaction have same org_id
- Referenced records exist before creating relationships
- Cascading operations maintain referential integrity

### Isolation Guarantees

**SQLite Isolation Level**: SERIALIZABLE (default)

**Implications**:
- Transactions execute as if serial (one at a time)
- No dirty reads, non-repeatable reads, or phantom reads
- Lock contention handled by SQLite automatically

**Concurrency Handling**:
- Database locks prevent concurrent modifications
- Read operations do not block other reads
- Write operations acquire exclusive locks

### Durability Guarantees

**SQLite Durability**:
- Commits are written to disk immediately
- WAL mode provides crash recovery
- Transactions survive process crashes

---

## Transaction Architecture

### Core Components

#### 1. Transaction Context Manager

**Purpose**: Provide automatic commit/rollback handling

**Design**:
```python
@contextmanager
def transaction_scope(session):
    """
    Context manager for safe transaction handling.

    Behavior:
    - On success: Automatically commits
    - On exception: Automatically rolls back and re-raises
    - On exit: Ensures transaction is complete

    Usage:
        with transaction_scope(session) as txn:
            # All operations here are atomic
            perform_operation_1()
            perform_operation_2()
            perform_operation_3()
        # Committed if all succeed, rolled back if any fail
    """
```

**Error Handling Flow**:
```
1. Enter context: Begin transaction (implicit in SQLAlchemy)
2. Execute operations
3. Success path: commit() → close transaction
4. Exception path: rollback() → raise exception → close transaction
5. Cleanup: Session state reset
```

#### 2. Transaction Functions

**Design Pattern**: Each transaction pattern is a standalone function

**Signature Pattern**:
```python
def transaction_name(session, org_id, *args, **kwargs) -> Result:
    """
    Brief description of transaction.

    Args:
        session: SQLAlchemy session (required)
        org_id: Organization ID for multi-tenancy (required)
        *args: Transaction-specific parameters

    Returns:
        Primary created/modified object

    Raises:
        ValueError: Validation errors
        IntegrityError: Database constraint violations
        PermissionError: Cross-org access attempts
        TransactionError: Transaction-specific errors

    Transaction Steps:
        1. Step 1 description
        2. Step 2 description
        3. Step 3 description

    Rollback Scenarios:
        - Scenario 1: Description
        - Scenario 2: Description
    """
```

#### 3. Transaction States

**State Definitions**:
- **PENDING**: Transaction started, not committed
- **COMMITTED**: Transaction successfully completed and persisted
- **ROLLED_BACK**: Transaction failed and all changes reverted
- **ERROR**: Transaction in error state (should roll back)

**State Transitions**:
```
PENDING → COMMITTED (on success)
PENDING → ROLLED_BACK (on failure)
PENDING → ERROR (on exception, then ROLLED_BACK)
```

---

## Transaction Patterns (All 4)

### Pattern 1: User Registration Transaction

**Purpose**: Atomically create new user with welcome content

**Business Logic**:
New users must have a complete welcome experience. Creating a user without welcome content is an invalid state.

#### Specification

**Function Signature**:
```python
def create_user_with_welcome(
    session: Session,
    org_id: int,
    username: str,
    email: str,
    bio: str = None
) -> User
```

**Transaction Steps** (ATOMIC):
1. **Validate Input**:
   - username: 3-50 chars, alphanumeric + underscore
   - email: Valid email format
   - org_id: Exists and valid

2. **Create User Record**:
   - INSERT INTO users (org_id, username, email, bio)
   - Flush to get user.id

3. **Create Welcome Post**:
   - INSERT INTO posts (org_id, user_id, title, content, status)
   - title: "Welcome to the platform!"
   - content: "Welcome {username}! This is your first post."
   - status: "published"
   - Flush to get post.id

4. **Create Welcome Comment**:
   - INSERT INTO comments (org_id, post_id, user_id, content)
   - content: "Welcome aboard! Start exploring."

5. **Commit Transaction**:
   - All 3 records committed together
   - Or all 3 rolled back on any error

**Return Value**: Created User object (with id populated)

**Rollback Scenarios**:

| Scenario | Trigger | Expected Behavior |
|----------|---------|-------------------|
| Invalid email | Email validation fails | ValueError raised, zero records created |
| Duplicate username | Unique constraint violation | IntegrityError raised, zero records created |
| Invalid org_id | Foreign key violation | IntegrityError raised, zero records created |
| Post creation fails | Database error | All changes rolled back, zero records created |
| Comment creation fails | Database error | All changes rolled back, zero records created |

**Success Criteria**:
- User record exists with correct org_id
- Welcome post exists with user_id reference
- Welcome comment exists with post_id and user_id references
- All 3 records have same org_id
- User can be queried and found

**Failure Criteria** (CRITICAL):
- If ANY step fails, ZERO records committed
- Database state identical to pre-transaction state
- No orphaned records (post without user, comment without post)

---

### Pattern 2: Post Publication Transaction

**Purpose**: Atomically publish draft post with tags and notification

**Business Logic**:
Publishing a post is a formal action that includes tag categorization and notification. Partial publishing creates inconsistent state.

#### Specification

**Function Signature**:
```python
def publish_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int,
    tag_ids: List[int],
    notification_message: str = None
) -> Post
```

**Transaction Steps** (ATOMIC):
1. **Validate and Fetch Post**:
   - Query post by post_id
   - Verify post exists
   - Verify post.org_id == org_id (multi-tenant safety)
   - Verify post.status == 'draft'

2. **Validate Tags**:
   - Query all tags by tag_ids
   - Verify all tags exist
   - Verify all tags.org_id == org_id

3. **Update Post Status**:
   - Set post.status = 'published'
   - Set post.published_at = datetime.now(UTC)
   - Flush changes

4. **Assign Tags** (Many-to-Many):
   - For each tag_id:
     - Add tag to post.tags relationship
   - SQLAlchemy handles post_tags junction table

5. **Create Notification Comment**:
   - INSERT INTO comments (org_id, post_id, user_id, content)
   - user_id: post.user_id (author commenting)
   - content: notification_message or "Post published!"

6. **Commit Transaction**:
   - Post updated, tags assigned, comment created
   - Or all changes rolled back

**Return Value**: Updated Post object (status='published')

**Rollback Scenarios**:

| Scenario | Trigger | Expected Behavior |
|----------|---------|-------------------|
| Post not found | Query returns None | ValueError raised, no changes |
| Cross-org post | post.org_id != org_id | PermissionError raised, no changes |
| Already published | post.status != 'draft' | ValueError raised, no changes |
| Invalid tag_id | Tag not found | ValueError raised, post stays draft |
| Cross-org tag | tag.org_id != org_id | PermissionError raised, post stays draft |
| Comment creation fails | Database error | All changes rolled back, post stays draft |

**Success Criteria**:
- Post status changed to 'published'
- Post has published_at timestamp
- All specified tags assigned to post
- Notification comment created
- Query shows post with tags

**Failure Criteria** (CRITICAL):
- If ANY step fails, post remains in 'draft' status
- No tags assigned if transaction fails
- No notification comment if transaction fails
- published_at remains NULL if transaction fails

---

### Pattern 3: Batch Import Transaction

**Purpose**: Atomically import multiple users with their posts

**Business Logic**:
Batch imports must be all-or-nothing. Partial imports create data inconsistencies and require manual cleanup.

#### Specification

**Function Signature**:
```python
def batch_import_users_and_posts(
    session: Session,
    org_id: int,
    users_data: List[Dict[str, Any]]
) -> Dict[str, Any]
```

**Input Data Structure**:
```python
users_data = [
    {
        "username": "alice",
        "email": "alice@example.com",
        "bio": "Alice's bio",
        "posts": [
            {"title": "Post 1", "content": "Content 1", "tag_ids": [1, 2]},
            {"title": "Post 2", "content": "Content 2", "tag_ids": [3]}
        ]
    },
    # ... more users
]
```

**Transaction Steps** (ATOMIC):
1. **Validation Phase** (BEFORE any inserts):
   - For each user:
     - Validate username (3-50 chars)
     - Validate email (format + uniqueness)
     - Validate posts list (at least 1 post)
   - For each post:
     - Validate title (not empty)
     - Validate content (not empty)
     - Validate tag_ids (all exist in org)
   - If ANY validation fails: raise ValueError immediately

2. **User Creation Phase**:
   - For each user_data in users_data:
     - Create User(org_id, username, email, bio)
     - Add to session
     - Flush to get user.id
     - Store user for post creation

3. **Post Creation Phase**:
   - For each user:
     - For each post_data in user.posts:
       - Create Post(org_id, user.id, title, content, status='published')
       - Add to session
       - Flush to get post.id

4. **Tag Assignment Phase**:
   - For each post:
     - For each tag_id in post_data.tag_ids:
       - Fetch tag from database
       - Add tag to post.tags

5. **Statistics Generation**:
   - Count total users created
   - Count total posts created
   - Count total tags assigned

6. **Commit Transaction**:
   - All users, posts, and tag assignments committed
   - Or everything rolled back

**Return Value**: Statistics dictionary
```python
{
    "users_created": int,
    "posts_created": int,
    "tags_assigned": int,
    "success": True
}
```

**Rollback Scenarios**:

| Scenario | Trigger | Expected Behavior |
|----------|---------|-------------------|
| Invalid email in row 1 | Validation fails | ValueError raised, zero records created |
| Invalid email in row 5 | Validation fails | ValueError raised, zero records created (including valid rows 1-4) |
| Duplicate username in batch | Validation fails | ValueError raised, zero records created |
| Duplicate username in DB | IntegrityError | All changes rolled back, zero records created |
| Invalid tag_id | Tag not found | ValueError raised, zero records created |
| Missing required field | Validation fails | ValueError raised, zero records created |
| Database constraint violation | IntegrityError | All changes rolled back, zero records created |

**Success Criteria**:
- ALL users created with correct count
- ALL posts created with correct count
- ALL tags assigned correctly
- Statistics match actual database state
- Can query all created users and posts

**Failure Criteria** (CRITICAL):
- If ANY validation fails, ZERO users created
- If ANY user creation fails, ZERO posts created
- If ANY post creation fails, ALL changes rolled back
- No partial batches (not "5 of 10 users created")

---

### Pattern 4: Cascading Delete Transaction

**Purpose**: Atomically delete user and all their content

**Business Logic**:
User deletion must remove all traces. Partial deletion creates orphaned records and violates referential integrity.

#### Specification

**Function Signature**:
```python
def delete_user_cascade(
    session: Session,
    user_id: int,
    org_id: int,
    delete_comments_on_others_posts: bool = True
) -> Dict[str, int]
```

**Transaction Steps** (ATOMIC):
1. **Validate and Fetch User**:
   - Query user by user_id
   - Verify user exists
   - Verify user.org_id == org_id (multi-tenant safety)

2. **Count Items to Delete** (for statistics):
   - Count user's comments
   - Count user's posts
   - Count comments on user's posts (by others)

3. **Delete Comments by User**:
   - Query all comments where user_id = user_id
   - Delete all (both on own posts and others' posts)

4. **Delete Posts by User** (CASCADE):
   - Query all posts where user_id = user_id
   - For each post:
     - Delete comments on post (cascade)
     - Delete post_tags entries (cascade)
     - Delete post itself

5. **Delete User Record**:
   - DELETE FROM users WHERE id = user_id

6. **Commit Transaction**:
   - All deletions committed together
   - Or everything rolled back

**Return Value**: Deletion statistics
```python
{
    "user_deleted": 1,
    "posts_deleted": int,
    "comments_deleted": int,
    "tags_unlinked": int
}
```

**Rollback Scenarios**:

| Scenario | Trigger | Expected Behavior |
|----------|---------|-------------------|
| User not found | Query returns None | ValueError raised, no changes |
| Cross-org user | user.org_id != org_id | PermissionError raised, no changes |
| Foreign key violation | Constraint error | IntegrityError caught, all rolled back |
| Comment delete fails | Database error | All changes rolled back, user still exists |
| Post delete fails | Database error | All changes rolled back, user still exists |

**Success Criteria**:
- User record deleted
- All user's posts deleted
- All user's comments deleted (on all posts)
- All comments on user's posts deleted
- All post_tags entries removed
- Statistics match actual deletions
- Cannot query deleted user

**Failure Criteria** (CRITICAL):
- If ANY deletion fails, user still exists
- No orphaned posts (posts without user)
- No orphaned comments (comments without user/post)
- Database remains in consistent state

---

## Rollback Scenarios and Handling

### Rollback Categories

#### 1. Validation Errors (Pre-Insert)

**Trigger**: Invalid input data detected before database operations

**Examples**:
- Invalid email format
- Username too short/long
- Missing required fields
- Invalid data types

**Handling Strategy**:
```python
# Validate BEFORE starting database operations
def create_user_with_welcome(session, org_id, username, email):
    # Validation first (no DB changes yet)
    if not validate_email(email):
        raise ValueError(f"Invalid email: {email}")
    if not validate_username(username):
        raise ValueError(f"Invalid username: {username}")

    # Now start transaction
    with transaction_scope(session):
        user = User(...)  # Database operations
```

**Expected Behavior**:
- Raise exception immediately
- No database operations performed
- No rollback needed (nothing to roll back)

#### 2. Constraint Violations (During Insert)

**Trigger**: Database constraint violations (unique, foreign key, not null)

**Examples**:
- Duplicate username/email
- Foreign key reference doesn't exist
- Not null field left empty

**Handling Strategy**:
```python
with transaction_scope(session):
    try:
        user = User(org_id=org_id, username=username, email=email)
        session.add(user)
        session.flush()  # Constraint violation happens here
    except IntegrityError as e:
        # transaction_scope automatically rolls back
        raise  # Re-raise for caller to handle
```

**Expected Behavior**:
- IntegrityError raised by SQLAlchemy
- Context manager catches exception
- session.rollback() called automatically
- All changes reverted
- Exception re-raised to caller

#### 3. Business Logic Errors (Mid-Transaction)

**Trigger**: Business rules violated during transaction execution

**Examples**:
- Post already published (can't publish twice)
- User doesn't own post (can't publish)
- Tag doesn't exist

**Handling Strategy**:
```python
with transaction_scope(session):
    post = session.query(Post).filter_by(id=post_id, org_id=org_id).first()
    if not post:
        raise ValueError(f"Post {post_id} not found in org {org_id}")
    if post.status != 'draft':
        raise ValueError(f"Post {post_id} already published")

    # Continue transaction...
```

**Expected Behavior**:
- ValueError raised with descriptive message
- Context manager catches exception
- session.rollback() called automatically
- All changes reverted (post not modified)
- Exception re-raised to caller

#### 4. Partial Failure (Multi-Step)

**Trigger**: Later steps in transaction fail after earlier steps succeed

**Examples**:
- User created, but welcome post creation fails
- Post published, but tag assignment fails
- Batch import: user 5 of 10 fails

**Handling Strategy**:
```python
with transaction_scope(session):
    # Step 1: Success
    user = User(...)
    session.add(user)
    session.flush()  # Gets user.id

    # Step 2: Success
    post = Post(user_id=user.id, ...)
    session.add(post)
    session.flush()  # Gets post.id

    # Step 3: FAILURE
    comment = Comment(post_id=999999, ...)  # Invalid post_id
    session.add(comment)
    # IntegrityError raised, entire transaction rolled back
```

**Expected Behavior**:
- Exception raised on failing step
- Context manager catches exception
- session.rollback() called automatically
- ALL changes reverted (user AND post deleted)
- Database state identical to pre-transaction
- Zero records committed

**CRITICAL TEST**: Verify earlier steps rolled back too

#### 5. Cross-Organization Access (Security)

**Trigger**: Attempt to access/modify data from another organization

**Examples**:
- User in org 1 tries to publish post in org 2
- Batch import uses tags from wrong org
- Delete user from different org

**Handling Strategy**:
```python
with transaction_scope(session):
    post = session.query(Post).filter_by(id=post_id).first()
    if not post:
        raise ValueError(f"Post {post_id} not found")
    if post.org_id != org_id:
        raise PermissionError(f"Cannot access post from org {post.org_id}")

    # Continue transaction...
```

**Expected Behavior**:
- PermissionError raised immediately
- Context manager catches exception
- session.rollback() called automatically
- No changes to database
- Security violation logged

### Rollback Verification Method

**For every transaction test**:

```python
def test_transaction_rollback():
    # 1. Record initial state
    initial_users = session.query(User).count()
    initial_posts = session.query(Post).count()
    initial_comments = session.query(Comment).count()

    # 2. Execute failing transaction
    with pytest.raises(ExpectedError):
        transaction_function(session, ...)

    # 3. Verify state unchanged
    assert session.query(User).count() == initial_users
    assert session.query(Post).count() == initial_posts
    assert session.query(Comment).count() == initial_comments

    # 4. Verify specific records not created
    user = session.query(User).filter_by(username="test").first()
    assert user is None  # Not created
```

---

## Error Recovery Strategies

### Error Classification

#### Recoverable Errors

**Definition**: Errors that can be retried or handled gracefully

**Examples**:
- Duplicate username (user can choose different name)
- Validation errors (user can correct input)
- Post not found (query error, user can retry)

**Recovery Strategy**:
```python
def safe_create_user(session, org_id, username, email, max_retries=3):
    """
    Attempt user creation with retry logic.
    """
    for attempt in range(max_retries):
        try:
            return create_user_with_welcome(session, org_id, username, email)
        except IntegrityError as e:
            if "UNIQUE constraint failed" in str(e) and attempt < max_retries - 1:
                # Duplicate username, try appending number
                username = f"{username}_{attempt + 1}"
                continue
            else:
                raise

    raise TransactionError("Max retries exceeded")
```

#### Non-Recoverable Errors

**Definition**: Errors indicating serious problems requiring intervention

**Examples**:
- Database connection lost
- Disk full
- Permission denied on database file
- Corrupt database

**Recovery Strategy**:
```python
def critical_error_handler(session, error):
    """
    Handle non-recoverable errors.
    """
    # 1. Log error with full context
    logger.critical(f"Non-recoverable error: {error}", exc_info=True)

    # 2. Ensure rollback (safety)
    try:
        session.rollback()
    except Exception:
        pass  # Already broken

    # 3. Close session
    session.close()

    # 4. Notify administrators
    send_alert(f"Database transaction failure: {error}")

    # 5. Raise to caller
    raise
```

### Idempotency

**Definition**: Transaction can be safely retried without side effects

**Implementation Strategy**:

```python
def idempotent_create_user(session, org_id, username, email):
    """
    Idempotent user creation.

    If user already exists, return existing user.
    Otherwise, create new user.
    """
    # Check if user exists
    existing = session.query(User).filter_by(
        org_id=org_id,
        username=username
    ).first()

    if existing:
        # Already created (retry scenario)
        return existing

    # Create new user
    return create_user_with_welcome(session, org_id, username, email)
```

**Benefits**:
- Safe to retry on network errors
- Safe to retry on timeout
- No duplicate data created

### Transaction Retry Logic

**Use Case**: Transient database errors (locks, timeouts)

**Implementation**:
```python
def retry_transaction(func, max_retries=3, backoff=1.0):
    """
    Retry transaction with exponential backoff.
    """
    for attempt in range(max_retries):
        try:
            return func()
        except SQLAlchemyError as e:
            if attempt == max_retries - 1:
                raise

            # Log retry
            logger.warning(f"Transaction failed (attempt {attempt + 1}): {e}")

            # Exponential backoff
            time.sleep(backoff * (2 ** attempt))

    raise TransactionError("Max retries exceeded")
```

---

## Multi-Tenant Safety Architecture

### Principles

1. **Org ID Validation**: Every transaction MUST validate org_id
2. **Cross-Org Protection**: Transactions CANNOT modify other orgs' data
3. **Explicit Filtering**: All queries MUST filter by org_id
4. **Fail Secure**: Unknown org_id raises PermissionError

### Implementation Pattern

**Standard Query Pattern**:
```python
# CORRECT: Filter by org_id
post = session.query(Post).filter_by(
    id=post_id,
    org_id=org_id  # REQUIRED
).first()

# INCORRECT: No org_id filter (security vulnerability)
post = session.query(Post).filter_by(id=post_id).first()
```

**Validation Pattern**:
```python
def publish_post_with_tags(session, post_id, org_id, tag_ids):
    with transaction_scope(session):
        # Fetch with org_id filter
        post = session.query(Post).filter_by(
            id=post_id,
            org_id=org_id
        ).first()

        if not post:
            # Could be: doesn't exist, or wrong org
            raise ValueError(f"Post {post_id} not found in org {org_id}")

        # Validate tags belong to org
        tags = session.query(Tag).filter(
            Tag.id.in_(tag_ids),
            Tag.org_id == org_id
        ).all()

        if len(tags) != len(tag_ids):
            raise ValueError("Some tags not found in org")

        # Continue transaction...
```

### Multi-Tenant Test Cases

**Required Tests**:
1. Cannot publish post from another org
2. Cannot delete user from another org
3. Cannot assign tags from another org
4. Cannot import users into another org
5. Cannot read data from another org

**Example Test**:
```python
def test_cross_org_protection():
    # Create post in org 1
    post_org1 = create_post(session, org_id=1, user_id=user1.id, ...)

    # Try to publish from org 2
    with pytest.raises(PermissionError):
        publish_post_with_tags(session, post_id=post_org1.id, org_id=2, tag_ids=[])

    # Verify post unchanged
    session.refresh(post_org1)
    assert post_org1.status == 'draft'
    assert post_org1.org_id == 1
```

---

## Testing Strategy for Atomicity

### Test Categories

#### 1. Success Path Tests (Baseline)

**Purpose**: Verify transaction works when everything is correct

**Example**:
```python
def test_create_user_with_welcome_success():
    initial_users = session.query(User).count()

    user = create_user_with_welcome(
        session, org_id=1, username="alice", email="alice@example.com"
    )

    assert user.id is not None
    assert user.username == "alice"
    assert session.query(User).count() == initial_users + 1

    # Verify welcome post created
    post = session.query(Post).filter_by(user_id=user.id).first()
    assert post is not None
    assert "Welcome" in post.title

    # Verify welcome comment created
    comment = session.query(Comment).filter_by(post_id=post.id).first()
    assert comment is not None
```

#### 2. Rollback Tests (Critical)

**Purpose**: Verify NOTHING committed when transaction fails

**Example**:
```python
def test_create_user_rollback_on_invalid_email():
    initial_users = session.query(User).count()
    initial_posts = session.query(Post).count()
    initial_comments = session.query(Comment).count()

    with pytest.raises(ValueError):
        create_user_with_welcome(
            session, org_id=1, username="alice", email="INVALID"
        )

    # CRITICAL: Verify ZERO changes
    assert session.query(User).count() == initial_users
    assert session.query(Post).count() == initial_posts
    assert session.query(Comment).count() == initial_comments
```

#### 3. Partial Failure Tests (Most Critical)

**Purpose**: Verify earlier steps rolled back when later steps fail

**Example**:
```python
def test_batch_import_rollback_on_row_5():
    """
    Critical test: If row 5 of 10 fails, rows 1-4 must roll back too.
    """
    users_data = [
        {"username": "user1", "email": "user1@example.com", "posts": [...]},
        {"username": "user2", "email": "user2@example.com", "posts": [...]},
        {"username": "user3", "email": "user3@example.com", "posts": [...]},
        {"username": "user4", "email": "user4@example.com", "posts": [...]},
        {"username": "user5", "email": "INVALID_EMAIL", "posts": [...]},  # FAILS
        {"username": "user6", "email": "user6@example.com", "posts": [...]},
    ]

    initial_users = session.query(User).count()

    with pytest.raises(ValueError):
        batch_import_users_and_posts(session, org_id=1, users_data=users_data)

    # CRITICAL: Zero users created (not 4 out of 6)
    assert session.query(User).count() == initial_users

    # Verify specific users not created
    assert session.query(User).filter_by(username="user1").first() is None
    assert session.query(User).filter_by(username="user4").first() is None
```

#### 4. Constraint Violation Tests

**Purpose**: Verify constraint violations trigger rollback

**Example**:
```python
def test_duplicate_username_rollback():
    # Create first user
    user1 = create_user_with_welcome(
        session, org_id=1, username="alice", email="alice@example.com"
    )

    initial_count = session.query(User).count()

    # Try to create duplicate
    with pytest.raises(IntegrityError):
        create_user_with_welcome(
            session, org_id=1, username="alice", email="different@example.com"
        )

    # Verify count unchanged
    assert session.query(User).count() == initial_count
```

#### 5. Multi-Tenant Safety Tests

**Purpose**: Verify cross-org access blocked

**Example**:
```python
def test_cannot_publish_cross_org_post():
    post = create_post(session, org_id=1, user_id=user1.id, ...)

    with pytest.raises(PermissionError):
        publish_post_with_tags(session, post_id=post.id, org_id=2, tag_ids=[])

    session.refresh(post)
    assert post.status == 'draft'  # Not published
```

### Test Coverage Requirements

**Minimum Coverage**:
- 100% of transaction functions tested
- 100% of rollback scenarios tested
- 100% of validation errors tested
- 100% of constraint violations tested
- 100% of multi-tenant scenarios tested

**Test Count Estimate**:
- Pattern 1 (User Registration): 5 tests (1 success, 4 rollback)
- Pattern 2 (Post Publication): 6 tests (1 success, 5 rollback)
- Pattern 3 (Batch Import): 7 tests (1 success, 6 rollback)
- Pattern 4 (Cascading Delete): 5 tests (1 success, 4 rollback)
- Total: ~23-25 tests minimum

---

## Example Transaction Flows

### Flow 1: Successful User Registration

```
1. Call create_user_with_welcome(session, org_id=1, username="alice", email="alice@example.com")
2. Enter transaction_scope context
3. Validate username: ✓ (3-50 chars)
4. Validate email: ✓ (valid format)
5. Create User(org_id=1, username="alice", email="alice@example.com")
6. session.add(user)
7. session.flush() → user.id = 1
8. Create Post(org_id=1, user_id=1, title="Welcome...", content="...")
9. session.add(post)
10. session.flush() → post.id = 1
11. Create Comment(org_id=1, post_id=1, user_id=1, content="Welcome!")
12. session.add(comment)
13. Exit transaction_scope (no exception)
14. session.commit() ← ALL changes persisted
15. Return user object
```

**Database State After**:
- users table: 1 new row (alice)
- posts table: 1 new row (Welcome post)
- comments table: 1 new row (Welcome comment)

### Flow 2: Failed User Registration (Invalid Email)

```
1. Call create_user_with_welcome(session, org_id=1, username="alice", email="INVALID")
2. Enter transaction_scope context
3. Validate username: ✓ (3-50 chars)
4. Validate email: ✗ (invalid format)
5. Raise ValueError("Invalid email: INVALID")
6. Exception caught by transaction_scope
7. session.rollback() ← ALL changes reverted (none yet)
8. Re-raise ValueError
9. Exception propagates to caller
```

**Database State After**:
- users table: unchanged
- posts table: unchanged
- comments table: unchanged

### Flow 3: Partial Failure (Post Creation Fails)

```
1. Call create_user_with_welcome(session, org_id=1, username="alice", email="alice@example.com")
2. Enter transaction_scope context
3. Validate: ✓
4. Create User → SUCCESS
5. session.add(user)
6. session.flush() → user.id = 1
7. Create Post with invalid org_id → FAILURE
8. IntegrityError raised
9. Exception caught by transaction_scope
10. session.rollback() ← User creation REVERTED
11. Re-raise IntegrityError
```

**Database State After**:
- users table: unchanged (user rolled back)
- posts table: unchanged
- comments table: unchanged

**CRITICAL**: User creation was successful (step 6), but rolled back (step 10)

### Flow 4: Successful Batch Import

```
1. Call batch_import_users_and_posts(session, org_id=1, users_data=[...])
2. Enter transaction_scope context
3. Validate all users: ✓
4. Validate all posts: ✓
5. Validate all tags: ✓
6. Create User 1 → flush → user1.id = 1
7. Create User 2 → flush → user2.id = 2
8. Create User 3 → flush → user3.id = 3
9. Create Post 1 for User 1 → flush → post1.id = 1
10. Create Post 2 for User 1 → flush → post2.id = 2
11. Create Post 3 for User 2 → flush → post3.id = 3
12. (Continue for all posts...)
13. Assign tags to posts
14. Generate statistics
15. Exit transaction_scope (no exception)
16. session.commit() ← ALL users and posts persisted
17. Return statistics
```

**Database State After**:
- users table: 3 new rows
- posts table: 6+ new rows
- post_tags table: multiple new rows
- ALL committed together

### Flow 5: Failed Batch Import (Row 5 Fails)

```
1. Call batch_import_users_and_posts(session, org_id=1, users_data=[...])
2. Enter transaction_scope context
3. Validate users 1-4: ✓
4. Validate user 5: ✗ (invalid email)
5. Raise ValueError("Invalid email in row 5")
6. Exception caught by transaction_scope
7. session.rollback() ← Nothing committed yet
8. Re-raise ValueError
```

**Database State After**:
- users table: unchanged (rows 1-4 NOT created)
- posts table: unchanged
- ALL-OR-NOTHING behavior preserved

---

## Implementation Guidelines

### Code Structure

**File Organization**:
```
method-2/
├── models.py              # From 1.800 method-2
├── queries.py             # From 1.803 method-3
├── seed_database.py       # From 1.802 method-3
├── transactions.py        # NEW: Transaction patterns
├── test_transactions.py   # NEW: Comprehensive tests
├── demo.py                # NEW: Interactive demo
├── README.md              # NEW: Documentation
└── requirements.txt       # Dependencies
```

### transactions.py Structure

```python
"""
Database Transaction Patterns

Implements 4 atomic transaction patterns:
1. User Registration (create user + welcome content)
2. Post Publication (publish + tags + notification)
3. Batch Import (multiple users + posts)
4. Cascading Delete (user + all content)

All transactions guarantee ACID properties:
- Atomicity: All-or-nothing execution
- Consistency: Valid state transitions only
- Isolation: Serializable (SQLite default)
- Durability: Commits persisted to disk
"""

from contextlib import contextmanager
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from datetime import datetime, timezone
import re

# Import models
from models import User, Post, Comment, Tag

# ============================================================================
# Transaction Context Manager
# ============================================================================

@contextmanager
def transaction_scope(session: Session):
    """
    Context manager for safe transaction handling.

    Provides automatic commit on success, rollback on error.
    """
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise

# ============================================================================
# Validation Functions
# ============================================================================

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_username(username: str) -> bool:
    """Validate username (3-50 chars, alphanumeric + underscore)."""
    if not username or len(username) < 3 or len(username) > 50:
        return False
    return bool(re.match(r'^[a-zA-Z0-9_]+$', username))

# ============================================================================
# Transaction Pattern 1: User Registration
# ============================================================================

def create_user_with_welcome(
    session: Session,
    org_id: int,
    username: str,
    email: str,
    bio: str = None
) -> User:
    """
    Atomically create user with welcome post and comment.

    [Full docstring from spec...]
    """
    pass  # Implementation follows spec exactly

# ============================================================================
# Transaction Pattern 2: Post Publication
# ============================================================================

def publish_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int,
    tag_ids: List[int],
    notification_message: str = None
) -> Post:
    """
    Atomically publish post with tags and notification.

    [Full docstring from spec...]
    """
    pass  # Implementation follows spec exactly

# ============================================================================
# Transaction Pattern 3: Batch Import
# ============================================================================

def batch_import_users_and_posts(
    session: Session,
    org_id: int,
    users_data: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Atomically import batch of users with their posts.

    [Full docstring from spec...]
    """
    pass  # Implementation follows spec exactly

# ============================================================================
# Transaction Pattern 4: Cascading Delete
# ============================================================================

def delete_user_cascade(
    session: Session,
    user_id: int,
    org_id: int
) -> Dict[str, int]:
    """
    Atomically delete user and all their content.

    [Full docstring from spec...]
    """
    pass  # Implementation follows spec exactly
```

### Testing Guidelines

**Test File Structure**:
```python
"""
Comprehensive Transaction Tests

Tests all 4 transaction patterns with focus on:
- Success scenarios
- Rollback scenarios (CRITICAL)
- Partial failure scenarios (MOST CRITICAL)
- Multi-tenant safety
- Constraint violations
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from transactions import *
from models import Base, User, Post, Comment, Tag

@pytest.fixture
def session():
    """Create test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

# Pattern 1 Tests
def test_create_user_success(session):
    """Test successful user creation."""
    pass

def test_create_user_rollback_invalid_email(session):
    """Test rollback on invalid email (CRITICAL)."""
    pass

# ... more tests following spec
```

### Demo Guidelines

**demo.py Structure**:
```python
"""
Interactive Transaction Demo

Demonstrates all 4 transaction patterns with:
- Visual output showing each step
- Success scenarios
- Intentional failure scenarios (rollback)
- Multi-tenant scenarios
"""

def demo_user_registration():
    """Demo Pattern 1: User Registration."""
    print("\n" + "="*60)
    print("DEMO 1: User Registration Transaction")
    print("="*60)

    # Success scenario
    print("\nScenario 1: Successful registration")
    # ...

    # Failure scenario
    print("\nScenario 2: Rollback on invalid email")
    # ...

def main():
    """Run all demos."""
    demo_user_registration()
    demo_post_publication()
    demo_batch_import()
    demo_cascading_delete()

if __name__ == "__main__":
    main()
```

---

## Summary

This specification defines comprehensive transaction patterns with:

1. **ACID Guarantees**: All properties enforced and tested
2. **4 Transaction Patterns**: Complete specifications for each
3. **Rollback Handling**: Every failure scenario specified
4. **Error Recovery**: Strategies for all error types
5. **Multi-Tenant Safety**: Cross-org protection built in
6. **Testing Strategy**: Focus on atomicity and rollback
7. **Example Flows**: Detailed execution paths
8. **Implementation Guidelines**: Clear structure for coding

**Key Principle**: Specifications drive implementation. Every line of code must trace to a specification requirement.

**Success Criteria**: Implementation matches spec exactly, all rollback tests pass.

---

**Document Status**: Complete and ready for implementation
**Next Step**: Implement transactions.py following this specification
**Validation**: All tests must pass before declaring success
