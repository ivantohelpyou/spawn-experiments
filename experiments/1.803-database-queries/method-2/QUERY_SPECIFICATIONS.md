# Query Specifications: Database Query Layer

**Experiment**: 1.803 - Database Queries
**Method**: 2 (Specification-Driven Development)
**Date**: October 31, 2025
**Author**: Specification-First Design Process

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Multi-Tenant Security Architecture](#multi-tenant-security-architecture)
3. [Query API Design](#query-api-design)
4. [Performance Optimization Strategy](#performance-optimization-strategy)
5. [Error Handling Patterns](#error-handling-patterns)
6. [Testing Strategy](#testing-strategy)
7. [SQL Query Examples](#sql-query-examples)

---

## Architecture Overview

### Design Philosophy

**Specification-First Approach**: This document serves as the single source of truth for implementation. Every function signature, error case, and performance optimization is defined here before any code is written.

**Core Principles**:
1. **Security by Default**: Every query MUST filter by org_id - no exceptions
2. **Performance by Design**: Eager loading and pagination built into specifications
3. **Fail-Safe Operations**: Explicit error handling for all edge cases
4. **Type Safety**: Full type hints for all function signatures
5. **Testability**: Each function designed with testing in mind

### Query Layer Responsibilities

The query layer sits between the ORM models and the application logic:

```
Application Logic (Future: REST APIs)
         ↓
   Query Layer (queries.py) ← WE ARE HERE
         ↓
   ORM Models (SQLAlchemy)
         ↓
   Database (SQLite)
```

**What this layer does**:
- Encapsulate all database access logic
- Enforce multi-tenant security at the query level
- Optimize query performance (eager loading, pagination)
- Handle errors consistently
- Provide a clean, type-safe API

**What this layer does NOT do**:
- Business logic (that's for the application layer)
- Authentication/authorization (that's for the auth layer)
- Data validation beyond database constraints
- HTTP request handling (that's for the API layer)

---

## Multi-Tenant Security Architecture

### Critical Security Requirement

**SECURITY POLICY**: Every query that returns user-facing data MUST filter by `org_id`.

**Rationale**: In a multi-tenant system, cross-organization data leaks are catastrophic. A single query missing `org_id` filtering can expose all organizations' data to any user.

### Security Design Pattern

All query functions follow this pattern:

```python
def query_function(session, <primary_key>, org_id: int, <other_params>) -> <return_type>:
    """
    Security: ALWAYS filters by org_id
    """
    # Validate org_id is provided
    if org_id is None:
        raise ValueError("org_id is required for all queries")

    # Build query with org_id filter
    query = session.query(Model).filter(
        Model.id == primary_key,
        Model.org_id == org_id  # CRITICAL: Always present
    )

    return query.one_or_none()
```

### Security Validation Rules

1. **org_id Parameter**: MUST be required (not optional) for all tenant-scoped queries
2. **org_id Position**: Place after session and primary keys, before optional params
3. **org_id Validation**: Raise ValueError if None (fail-fast)
4. **Filter Application**: Apply in WHERE clause, not Python filtering
5. **JOIN Security**: When joining tables, filter EACH table by org_id

### Exception: Administrative Queries

Some queries may need cross-org access (e.g., system admin dashboards). These:
- Have "admin" in the function name
- Are clearly documented as security-sensitive
- Should be restricted at the application layer
- Are NOT implemented in this experiment (future work)

---

## Query API Design

### Category 1: Multi-Tenant Filtering (Core Queries)

#### 1.1 Get User by ID

```python
def get_user_by_id(
    session: Session,
    user_id: int,
    org_id: int
) -> Optional[User]:
    """
    Get a single user by ID, scoped to organization.

    Args:
        session: SQLAlchemy database session
        user_id: Primary key of the user
        org_id: Organization ID (security filter)

    Returns:
        User object if found and belongs to org, None otherwise

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id to prevent cross-org access

    Performance:
        O(1) lookup by primary key + org_id index

    SQL Pattern:
        SELECT * FROM users WHERE id = ? AND org_id = ?

    Example:
        user = get_user_by_id(session, user_id=123, org_id=1)
        if user:
            print(f"Found: {user.username}")
        else:
            print("User not found or not in org")
    """
```

#### 1.2 Get Users by Organization

```python
def get_users_by_org(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[User]:
    """
    Get all users in an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of users to return (default: 50)

    Returns:
        List of User objects (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses org_id index, LIMIT to prevent large result sets

    SQL Pattern:
        SELECT * FROM users WHERE org_id = ? LIMIT ?

    Example:
        users = get_users_by_org(session, org_id=1, limit=100)
        print(f"Found {len(users)} users")
    """
```

#### 1.3 Get Posts by Organization

```python
def get_posts_by_org(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[Post]:
    """
    Get all posts in an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of posts to return (default: 50)

    Returns:
        List of Post objects (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses org_id index, LIMIT to prevent large result sets
        Orders by created_at DESC for most recent first

    SQL Pattern:
        SELECT * FROM posts WHERE org_id = ? ORDER BY created_at DESC LIMIT ?

    Example:
        posts = get_posts_by_org(session, org_id=1)
        for post in posts:
            print(f"{post.title} by {post.author.username}")
    """
```

#### 1.4 Get Post by ID

```python
def get_post_by_id(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get a single post by ID, scoped to organization.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object if found and belongs to org, None otherwise

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id to prevent cross-org access

    Performance:
        O(1) lookup by primary key + org_id index

    SQL Pattern:
        SELECT * FROM posts WHERE id = ? AND org_id = ?
    """
```

#### 1.5 Get Comments by Post

```python
def get_comments_by_post(
    session: Session,
    post_id: int,
    org_id: int,
    limit: int = 100
) -> List[Comment]:
    """
    Get all comments for a post, scoped to organization.

    Args:
        session: SQLAlchemy database session
        post_id: Post ID to get comments for
        org_id: Organization ID (security filter)
        limit: Maximum number of comments to return (default: 100)

    Returns:
        List of Comment objects (empty list if none found)

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on BOTH post and comments
        Verifies post exists and belongs to org

    Performance:
        Uses post_id index, org_id index
        Orders by created_at ASC for chronological display

    SQL Pattern:
        SELECT c.* FROM comments c
        JOIN posts p ON c.post_id = p.id
        WHERE c.post_id = ? AND c.org_id = ? AND p.org_id = ?
        ORDER BY c.created_at ASC LIMIT ?
    """
```

### Category 2: Relationship Queries (JOINs with Eager Loading)

#### 2.1 Get User with Posts (Eager Loading)

```python
def get_user_with_posts(
    session: Session,
    user_id: int,
    org_id: int
) -> Optional[User]:
    """
    Get user with all their posts eagerly loaded.

    Args:
        session: SQLAlchemy database session
        user_id: Primary key of the user
        org_id: Organization ID (security filter)

    Returns:
        User object with posts relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on both users and posts

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with LEFT JOIN

    SQL Pattern:
        SELECT users.*, posts.*
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        WHERE users.id = ? AND users.org_id = ?

    Example:
        user = get_user_with_posts(session, user_id=123, org_id=1)
        if user:
            print(f"{user.username} has {len(user.posts)} posts")
            for post in user.posts:
                print(f"  - {post.title}")
    """
```

#### 2.2 Get Post with Comments (Eager Loading)

```python
def get_post_with_comments(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with all comments eagerly loaded.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with comments relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on both posts and comments

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with LEFT JOIN

    SQL Pattern:
        SELECT posts.*, comments.*
        FROM posts
        LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
        WHERE posts.id = ? AND posts.org_id = ?

    Example:
        post = get_post_with_comments(session, post_id=456, org_id=1)
        if post:
            print(f"{post.title}: {len(post.comments)} comments")
    """
```

#### 2.3 Get Post with Tags (Many-to-Many)

```python
def get_post_with_tags(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with all tags eagerly loaded (many-to-many relationship).

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with tags relationship loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on posts (tags are org-scoped via association)

    Performance:
        Uses joinedload to prevent N+1 queries
        Single SQL query with JOIN through post_tags association table

    SQL Pattern:
        SELECT posts.*, tags.*
        FROM posts
        LEFT JOIN post_tags ON post_tags.post_id = posts.id
        LEFT JOIN tags ON tags.id = post_tags.tag_id
        WHERE posts.id = ? AND posts.org_id = ?

    Example:
        post = get_post_with_tags(session, post_id=456, org_id=1)
        if post:
            tag_names = [tag.name for tag in post.tags]
            print(f"Tags: {', '.join(tag_names)}")
    """
```

#### 2.4 Get Post with Full Details (Multiple Eager Loads)

```python
def get_post_with_full_details(
    session: Session,
    post_id: int,
    org_id: int
) -> Optional[Post]:
    """
    Get post with author, comments, and tags eagerly loaded.

    Args:
        session: SQLAlchemy database session
        post_id: Primary key of the post
        org_id: Organization ID (security filter)

    Returns:
        Post object with all relationships loaded, None if not found

    Raises:
        ValueError: If org_id is None

    Security:
        Filters by org_id on all entities

    Performance:
        Uses multiple joinedload statements
        Single query with multiple JOINs

    SQL Pattern:
        Complex query with multiple LEFT JOINs for all relationships

    Example:
        post = get_post_with_full_details(session, post_id=456, org_id=1)
        if post:
            print(f"Title: {post.title}")
            print(f"Author: {post.author.username}")
            print(f"Comments: {len(post.comments)}")
            print(f"Tags: {', '.join(t.name for t in post.tags)}")
    """
```

### Category 3: Search Functionality

#### 3.1 Search Posts by Title

```python
def search_posts_by_title(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts by title using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses ILIKE for case-insensitive search (SQLite: LIKE with COLLATE)
        Considers adding index on title column

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND title ILIKE ?
        ORDER BY created_at DESC LIMIT ?

    Example:
        posts = search_posts_by_title(session, "python", org_id=1, limit=10)
        # Matches: "Python Tutorial", "Learning Python", "python basics"
    """
```

#### 3.2 Search Posts by Content

```python
def search_posts_by_content(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts by content using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Content search can be slow on large datasets
        Consider full-text search for production (FTS5 for SQLite)

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND content ILIKE ?
        ORDER BY created_at DESC LIMIT ?

    Note:
        For production, consider implementing full-text search:
        - SQLite: FTS5 extension
        - PostgreSQL: tsvector/tsquery
        - External: Elasticsearch, Algolia
    """
```

#### 3.3 Search Users by Username

```python
def search_users_by_username(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[User]:
    """
    Search users by username using case-insensitive partial matching.

    Args:
        session: SQLAlchemy database session
        query: Search query string (partial match supported)
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of User objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace
        ValueError: If limit < 1 or limit > 1000

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses username index (assuming username is indexed)
        ILIKE may bypass index on some databases

    SQL Pattern:
        SELECT * FROM users
        WHERE org_id = ? AND username ILIKE ?
        ORDER BY username ASC LIMIT ?

    Example:
        users = search_users_by_username(session, "john", org_id=1)
        # Matches: "john", "johnny", "johnsmith"
    """
```

#### 3.4 Search Posts by Title or Content

```python
def search_posts_full_text(
    session: Session,
    query: str,
    org_id: int,
    limit: int = 20
) -> List[Post]:
    """
    Search posts in both title and content.

    Args:
        session: SQLAlchemy database session
        query: Search query string
        org_id: Organization ID (security filter)
        limit: Maximum results to return (default: 20)

    Returns:
        List of Post objects matching query (empty list if none found)

    Raises:
        ValueError: If org_id is None
        ValueError: If query is empty or only whitespace

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses OR condition, may be slower than single-field search

    SQL Pattern:
        SELECT * FROM posts
        WHERE org_id = ? AND (title ILIKE ? OR content ILIKE ?)
        ORDER BY created_at DESC LIMIT ?
    """
```

### Category 4: Analytics & Aggregations

#### 4.1 Get Post Count by User

```python
def get_post_count_by_user(
    session: Session,
    org_id: int
) -> List[Tuple[str, int]]:
    """
    Get post count for each user in the organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)

    Returns:
        List of tuples: [(username, post_count), ...] ordered by count DESC
        Empty list if no users/posts

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY aggregation
        Single query with COUNT and JOIN

    SQL Pattern:
        SELECT users.username, COUNT(posts.id) as post_count
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        WHERE users.org_id = ?
        GROUP BY users.id, users.username
        ORDER BY post_count DESC

    Example:
        results = get_post_count_by_user(session, org_id=1)
        for username, count in results:
            print(f"{username}: {count} posts")
    """
```

#### 4.2 Get Comment Count by Post

```python
def get_comment_count_by_post(
    session: Session,
    org_id: int,
    limit: int = 50
) -> List[Tuple[str, int]]:
    """
    Get comment count for each post in the organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Maximum number of posts to return (default: 50)

    Returns:
        List of tuples: [(post_title, comment_count), ...] ordered by count DESC
        Empty list if no posts

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY aggregation with LIMIT

    SQL Pattern:
        SELECT posts.title, COUNT(comments.id) as comment_count
        FROM posts
        LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
        WHERE posts.org_id = ?
        GROUP BY posts.id, posts.title
        ORDER BY comment_count DESC
        LIMIT ?

    Example:
        results = get_comment_count_by_post(session, org_id=1, limit=10)
        print("Top 10 most commented posts:")
        for title, count in results:
            print(f"  {title}: {count} comments")
    """
```

#### 4.3 Get User Activity Stats

```python
def get_user_activity_stats(
    session: Session,
    user_id: int,
    org_id: int
) -> Dict[str, Any]:
    """
    Get activity statistics for a specific user.

    Args:
        session: SQLAlchemy database session
        user_id: User ID to get stats for
        org_id: Organization ID (security filter)

    Returns:
        Dictionary with stats:
        {
            'user_id': int,
            'username': str,
            'post_count': int,
            'comment_count': int,
            'total_activity': int  # posts + comments
        }
        Returns None if user not found

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses two COUNT subqueries or separate queries

    SQL Pattern:
        SELECT
            users.id,
            users.username,
            COUNT(DISTINCT posts.id) as post_count,
            COUNT(DISTINCT comments.id) as comment_count
        FROM users
        LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
        LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
        WHERE users.id = ? AND users.org_id = ?
        GROUP BY users.id, users.username
    """
```

#### 4.4 Get Top Commenters

```python
def get_top_commenters(
    session: Session,
    org_id: int,
    limit: int = 10
) -> List[Tuple[str, int]]:
    """
    Get users with most comments (leaderboard).

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        limit: Number of top users to return (default: 10)

    Returns:
        List of tuples: [(username, comment_count), ...] ordered by count DESC

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses GROUP BY with ORDER BY and LIMIT

    SQL Pattern:
        SELECT users.username, COUNT(comments.id) as comment_count
        FROM users
        LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
        WHERE users.org_id = ?
        GROUP BY users.id, users.username
        ORDER BY comment_count DESC
        LIMIT ?
    """
```

#### 4.5 Get Organization Summary Stats

```python
def get_org_summary_stats(
    session: Session,
    org_id: int
) -> Dict[str, int]:
    """
    Get summary statistics for an organization.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)

    Returns:
        Dictionary with organization-wide stats:
        {
            'total_users': int,
            'total_posts': int,
            'total_comments': int,
            'total_tags': int
        }

    Raises:
        ValueError: If org_id is None

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses multiple COUNT queries (could optimize with subqueries)

    SQL Pattern:
        Four separate COUNT queries (simple, clear):
        SELECT COUNT(*) FROM users WHERE org_id = ?
        SELECT COUNT(*) FROM posts WHERE org_id = ?
        SELECT COUNT(*) FROM comments WHERE org_id = ?
        SELECT COUNT(*) FROM tags WHERE org_id = ?
    """
```

### Category 5: Pagination & Sorting

#### 5.1 Get Posts Paginated

```python
def get_posts_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict[str, Any]:
    """
    Get paginated posts with sorting support.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (created_at, updated_at, title)
        order: Sort order ('asc' or 'desc', default: 'desc')

    Returns:
        Dictionary with pagination metadata:
        {
            'items': List[Post],      # Post objects for this page
            'total_count': int,       # Total posts across all pages
            'page': int,              # Current page number
            'per_page': int,          # Items per page
            'total_pages': int,       # Total number of pages
            'has_next': bool,         # True if next page exists
            'has_prev': bool          # True if previous page exists
        }

    Raises:
        ValueError: If org_id is None
        ValueError: If page < 1
        ValueError: If per_page < 1 or per_page > 100
        ValueError: If sort_by not in allowed fields
        ValueError: If order not in ['asc', 'desc']

    Security:
        ALWAYS filters by org_id

    Performance:
        Uses COUNT for total, then OFFSET/LIMIT for page
        Two queries: one for count, one for data

    SQL Pattern:
        -- Count query
        SELECT COUNT(*) FROM posts WHERE org_id = ?

        -- Data query
        SELECT * FROM posts
        WHERE org_id = ?
        ORDER BY {sort_by} {order}
        LIMIT ? OFFSET ?

    Example:
        result = get_posts_paginated(
            session,
            org_id=1,
            page=2,
            per_page=10,
            sort_by='title',
            order='asc'
        )
        print(f"Page {result['page']} of {result['total_pages']}")
        for post in result['items']:
            print(f"  - {post.title}")
    """
```

#### 5.2 Get Users Paginated

```python
def get_users_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'username',
    order: str = 'asc'
) -> Dict[str, Any]:
    """
    Get paginated users with sorting support.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (username, email, created_at)
        order: Sort order ('asc' or 'desc', default: 'asc')

    Returns:
        Same structure as get_posts_paginated but with User objects

    Raises:
        Same validation as get_posts_paginated

    Security:
        ALWAYS filters by org_id
    """
```

#### 5.3 Get Comments Paginated

```python
def get_comments_paginated(
    session: Session,
    org_id: int,
    post_id: Optional[int] = None,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'asc'
) -> Dict[str, Any]:
    """
    Get paginated comments with optional post filter.

    Args:
        session: SQLAlchemy database session
        org_id: Organization ID (security filter)
        post_id: Optional post ID to filter by (default: all posts)
        page: Page number (1-indexed, default: 1)
        per_page: Items per page (default: 10, max: 100)
        sort_by: Field to sort by (created_at, updated_at)
        order: Sort order ('asc' or 'desc', default: 'asc')

    Returns:
        Same structure as get_posts_paginated but with Comment objects

    Raises:
        Same validation as get_posts_paginated

    Security:
        ALWAYS filters by org_id
        If post_id provided, also verifies post belongs to org
    """
```

---

## Performance Optimization Strategy

### 1. Eager Loading Strategy

**Problem**: N+1 Query Problem
```python
# BAD: N+1 queries (1 for users + N for each user's posts)
users = session.query(User).filter_by(org_id=1).all()
for user in users:  # 1 query
    print(len(user.posts))  # N queries (one per user)
```

**Solution**: Eager Loading with joinedload
```python
# GOOD: 2 queries total (or 1 with proper join)
users = session.query(User)\
    .filter_by(org_id=1)\
    .options(joinedload(User.posts))\
    .all()
for user in users:
    print(len(user.posts))  # No additional queries
```

**Implementation Rules**:
1. Use `joinedload` for one-to-many relationships (User.posts, Post.comments)
2. Use `joinedload` for many-to-one relationships (Post.author)
3. Use `subqueryload` for large collections (consider if > 100 items expected)
4. Use `selectinload` for many-to-many (Post.tags) in SQLAlchemy 1.2+

### 2. Pagination Strategy

**Why Pagination**:
- Prevents memory exhaustion (loading 100K records)
- Reduces network transfer time
- Improves user experience (faster page loads)
- Enables infinite scroll / load more patterns

**Implementation**:
```python
# Calculate offset from page number
offset = (page - 1) * per_page

# Get total count (for pagination metadata)
total_count = query.count()

# Get page of results
items = query.offset(offset).limit(per_page).all()

# Calculate total pages
total_pages = (total_count + per_page - 1) // per_page  # Ceiling division
```

**Performance Considerations**:
- OFFSET becomes slow for large offsets (page 1000 of 10K records)
- Consider cursor-based pagination for high-scale (use last_id instead of offset)
- Cache count queries for frequently accessed data

### 3. Index Strategy

**Critical Indexes** (should exist in schema):
```sql
-- Primary keys (automatic)
CREATE INDEX idx_users_id ON users(id);
CREATE INDEX idx_posts_id ON posts(id);
CREATE INDEX idx_comments_id ON comments(id);

-- Multi-tenant filtering (CRITICAL)
CREATE INDEX idx_users_org_id ON users(org_id);
CREATE INDEX idx_posts_org_id ON posts(org_id);
CREATE INDEX idx_comments_org_id ON comments(org_id);
CREATE INDEX idx_tags_org_id ON tags(org_id);

-- Foreign keys
CREATE INDEX idx_posts_author_id ON posts(author_id);
CREATE INDEX idx_comments_post_id ON comments(post_id);
CREATE INDEX idx_comments_author_id ON comments(author_id);

-- Search optimization
CREATE INDEX idx_posts_title ON posts(title);
CREATE INDEX idx_users_username ON users(username);

-- Sorting optimization
CREATE INDEX idx_posts_created_at ON posts(created_at);
CREATE INDEX idx_comments_created_at ON comments(created_at);

-- Compound indexes for common queries
CREATE INDEX idx_posts_org_created ON posts(org_id, created_at);
CREATE INDEX idx_users_org_username ON users(org_id, username);
```

### 4. Query Optimization Patterns

**Pattern 1: Filter Early**
```python
# GOOD: Filter at database level
query = session.query(Post).filter(Post.org_id == org_id, Post.published == True)

# BAD: Filter in Python
all_posts = session.query(Post).all()
filtered = [p for p in all_posts if p.org_id == org_id and p.published]
```

**Pattern 2: Project Only Needed Columns** (when appropriate)
```python
# If you only need username and email (not full object):
results = session.query(User.username, User.email).filter_by(org_id=org_id).all()
```

**Pattern 3: Use EXISTS for Existence Checks**
```python
# GOOD: EXISTS (stops at first match)
has_posts = session.query(
    session.query(Post).filter_by(author_id=user_id, org_id=org_id).exists()
).scalar()

# BAD: COUNT (scans all matches)
post_count = session.query(Post).filter_by(author_id=user_id, org_id=org_id).count()
has_posts = post_count > 0
```

### 5. Query Monitoring

**During Development**:
```python
# Enable SQL logging
engine = create_engine('sqlite:///blog.db', echo=True)

# This prints all SQL queries to console
# Use to verify:
# - Correct number of queries (no N+1)
# - Indexes are being used
# - Queries are properly filtered
```

**Production Monitoring** (future work):
- Log slow queries (> 100ms)
- Monitor query frequency
- Track average query time
- Alert on N+1 patterns

---

## Error Handling Patterns

### 1. Validation Errors

**org_id Validation** (CRITICAL):
```python
def validate_org_id(org_id: Optional[int]) -> None:
    """Validate org_id is provided (security requirement)."""
    if org_id is None:
        raise ValueError("org_id is required for multi-tenant queries")
```

**Limit Validation**:
```python
def validate_limit(limit: int, max_limit: int = 1000) -> None:
    """Validate limit is within acceptable range."""
    if limit < 1:
        raise ValueError(f"limit must be >= 1, got {limit}")
    if limit > max_limit:
        raise ValueError(f"limit must be <= {max_limit}, got {limit}")
```

**Page Validation**:
```python
def validate_page(page: int) -> None:
    """Validate page number is positive."""
    if page < 1:
        raise ValueError(f"page must be >= 1, got {page}")
```

**Sort Field Validation**:
```python
def validate_sort_field(sort_by: str, allowed_fields: List[str]) -> None:
    """Validate sort_by is an allowed field."""
    if sort_by not in allowed_fields:
        raise ValueError(
            f"sort_by must be one of {allowed_fields}, got '{sort_by}'"
        )
```

**Order Validation**:
```python
def validate_order(order: str) -> None:
    """Validate order is 'asc' or 'desc'."""
    if order not in ['asc', 'desc']:
        raise ValueError(f"order must be 'asc' or 'desc', got '{order}'")
```

**Search Query Validation**:
```python
def validate_search_query(query: str) -> None:
    """Validate search query is not empty."""
    if not query or not query.strip():
        raise ValueError("search query cannot be empty")
```

### 2. Database Errors

**Not Found** (return None, not error):
```python
# GOOD: Return None for single-result queries
user = session.query(User).filter_by(id=user_id, org_id=org_id).one_or_none()
if user is None:
    return None

# BAD: Let NoResultFound exception propagate
user = session.query(User).filter_by(id=user_id, org_id=org_id).one()  # Raises!
```

**Empty Results** (return empty list, not error):
```python
# GOOD: Return empty list for multi-result queries
posts = session.query(Post).filter_by(org_id=org_id).all()
# Returns [] if no results

# BAD: Check and raise
posts = session.query(Post).filter_by(org_id=org_id).all()
if not posts:
    raise ValueError("No posts found")  # Too aggressive
```

**Database Connection Errors** (let propagate to application layer):
```python
# Let SQLAlchemy exceptions propagate:
# - OperationalError: Database connection issues
# - IntegrityError: Constraint violations (shouldn't happen in reads)
# - ProgrammingError: SQL syntax errors (developer error)

# Application layer should catch and handle appropriately
```

### 3. Error Handling Example

```python
def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """Get user by ID with comprehensive error handling."""

    # Validation errors (ValueError)
    validate_org_id(org_id)

    # Query execution (database errors propagate)
    try:
        user = session.query(User)\
            .filter(User.id == user_id, User.org_id == org_id)\
            .one_or_none()
        return user
    except OperationalError as e:
        # Database connection error - let propagate to application layer
        raise
    except Exception as e:
        # Unexpected error - log and re-raise
        logger.error(f"Unexpected error in get_user_by_id: {e}")
        raise
```

---

## Testing Strategy

### 1. Test Categories

#### A. Happy Path Tests
- Query returns expected results
- Relationships are loaded correctly
- Pagination metadata is correct

#### B. Empty Result Tests
- Query with no matches returns empty list / None
- Pagination on empty set returns correct metadata

#### C. Multi-Tenant Isolation Tests (CRITICAL)
- Cannot access other org's data
- Filtering by wrong org_id returns nothing
- Cross-org data leaks are impossible

#### D. Edge Case Tests
- Boundary conditions (page 1, last page, beyond last page)
- Invalid inputs (negative IDs, invalid sort fields)
- Large datasets (pagination with many pages)

#### E. Performance Tests
- No N+1 queries (count SQL queries)
- Eager loading works correctly
- Queries complete in reasonable time

### 2. Test Fixture Strategy

**Setup**:
```python
@pytest.fixture
def db_session():
    """Create a fresh database for each test."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.fixture
def sample_data(db_session):
    """Create sample multi-tenant data."""
    # Organization 1
    user1_org1 = User(username='user1', email='user1@org1.com', org_id=1)
    user2_org1 = User(username='user2', email='user2@org1.com', org_id=1)

    # Organization 2
    user1_org2 = User(username='user1', email='user1@org2.com', org_id=2)

    # Posts for org 1
    post1_org1 = Post(title='Post 1', content='...', author=user1_org1, org_id=1)

    # Posts for org 2
    post1_org2 = Post(title='Post 1', content='...', author=user1_org2, org_id=2)

    db_session.add_all([user1_org1, user2_org1, user1_org2, post1_org1, post1_org2])
    db_session.commit()

    return {
        'org1': {'users': [user1_org1, user2_org1], 'posts': [post1_org1]},
        'org2': {'users': [user1_org2], 'posts': [post1_org2]}
    }
```

### 3. Test Template

```python
def test_get_user_by_id_happy_path(db_session, sample_data):
    """Test getting user by ID returns correct user."""
    user = sample_data['org1']['users'][0]

    result = get_user_by_id(db_session, user.id, org_id=1)

    assert result is not None
    assert result.id == user.id
    assert result.username == user.username
    assert result.org_id == 1

def test_get_user_by_id_not_found(db_session, sample_data):
    """Test getting non-existent user returns None."""
    result = get_user_by_id(db_session, user_id=99999, org_id=1)
    assert result is None

def test_get_user_by_id_multi_tenant_isolation(db_session, sample_data):
    """Test cannot access user from different org."""
    user_org2 = sample_data['org2']['users'][0]

    # Try to access org 2's user with org 1's ID
    result = get_user_by_id(db_session, user_org2.id, org_id=1)

    assert result is None  # CRITICAL: Must not return user from org 2

def test_get_user_by_id_missing_org_id(db_session):
    """Test missing org_id raises ValueError."""
    with pytest.raises(ValueError, match="org_id is required"):
        get_user_by_id(db_session, user_id=1, org_id=None)
```

### 4. Test Coverage Requirements

**Minimum Coverage**:
- All query functions have at least 3 tests (happy, not found, multi-tenant)
- All validation functions tested
- All error cases tested

**Target Coverage**: 95%+ line coverage

**Critical Coverage**: 100% coverage on security-related code (org_id filtering)

### 5. Performance Testing

```python
def test_get_user_with_posts_no_n_plus_one(db_session, sample_data):
    """Test eager loading prevents N+1 queries."""
    # Enable query logging
    import logging
    logging.basicConfig()
    logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

    user = sample_data['org1']['users'][0]

    # Should execute 1-2 queries total (not 1 + N)
    result = get_user_with_posts(db_session, user.id, org_id=1)

    # Access posts (should not trigger additional queries)
    post_count = len(result.posts)

    # Verify in logs that no additional queries were made
    assert post_count > 0
```

---

## SQL Query Examples

### Category 1: Multi-Tenant Filtering

#### Get User by ID
```sql
SELECT users.id, users.username, users.email, users.org_id, users.created_at
FROM users
WHERE users.id = ? AND users.org_id = ?
```

#### Get Users by Organization
```sql
SELECT users.id, users.username, users.email, users.org_id, users.created_at
FROM users
WHERE users.org_id = ?
LIMIT ?
```

#### Get Posts by Organization
```sql
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ?
ORDER BY posts.created_at DESC
LIMIT ?
```

### Category 2: Relationship Queries (JOINs)

#### Get User with Posts (Eager Loading)
```sql
SELECT users.id, users.username, users.email, users.org_id, users.created_at,
       posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM users
LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
WHERE users.id = ? AND users.org_id = ?
```

#### Get Post with Comments (Eager Loading)
```sql
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at,
       comments.id, comments.content, comments.author_id, comments.post_id, comments.org_id, comments.created_at
FROM posts
LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
WHERE posts.id = ? AND posts.org_id = ?
```

#### Get Post with Tags (Many-to-Many)
```sql
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at,
       tags.id, tags.name, tags.org_id
FROM posts
LEFT JOIN post_tags ON post_tags.post_id = posts.id
LEFT JOIN tags ON tags.id = post_tags.tag_id
WHERE posts.id = ? AND posts.org_id = ?
```

### Category 3: Search Functionality

#### Search Posts by Title
```sql
-- SQLite (case-insensitive with COLLATE)
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ? AND posts.title LIKE ? COLLATE NOCASE
ORDER BY posts.created_at DESC
LIMIT ?

-- PostgreSQL (use ILIKE)
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ? AND posts.title ILIKE ?
ORDER BY posts.created_at DESC
LIMIT ?
```

#### Search Posts by Content
```sql
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ? AND posts.content LIKE ? COLLATE NOCASE
ORDER BY posts.created_at DESC
LIMIT ?
```

#### Search Users by Username
```sql
SELECT users.id, users.username, users.email, users.org_id, users.created_at
FROM users
WHERE users.org_id = ? AND users.username LIKE ? COLLATE NOCASE
ORDER BY users.username ASC
LIMIT ?
```

### Category 4: Analytics & Aggregations

#### Get Post Count by User
```sql
SELECT users.username, COUNT(posts.id) as post_count
FROM users
LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
WHERE users.org_id = ?
GROUP BY users.id, users.username
ORDER BY post_count DESC
```

#### Get Comment Count by Post
```sql
SELECT posts.title, COUNT(comments.id) as comment_count
FROM posts
LEFT JOIN comments ON comments.post_id = posts.id AND comments.org_id = ?
WHERE posts.org_id = ?
GROUP BY posts.id, posts.title
ORDER BY comment_count DESC
LIMIT ?
```

#### Get User Activity Stats
```sql
SELECT
    users.id,
    users.username,
    COUNT(DISTINCT posts.id) as post_count,
    COUNT(DISTINCT comments.id) as comment_count
FROM users
LEFT JOIN posts ON posts.author_id = users.id AND posts.org_id = ?
LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
WHERE users.id = ? AND users.org_id = ?
GROUP BY users.id, users.username
```

#### Get Top Commenters
```sql
SELECT users.username, COUNT(comments.id) as comment_count
FROM users
LEFT JOIN comments ON comments.author_id = users.id AND comments.org_id = ?
WHERE users.org_id = ?
GROUP BY users.id, users.username
ORDER BY comment_count DESC
LIMIT ?
```

#### Get Organization Summary Stats
```sql
-- Four separate queries (simpler, more maintainable)
SELECT COUNT(*) FROM users WHERE org_id = ?;
SELECT COUNT(*) FROM posts WHERE org_id = ?;
SELECT COUNT(*) FROM comments WHERE org_id = ?;
SELECT COUNT(*) FROM tags WHERE org_id = ?;

-- Or single query with subqueries (more complex)
SELECT
    (SELECT COUNT(*) FROM users WHERE org_id = ?) as total_users,
    (SELECT COUNT(*) FROM posts WHERE org_id = ?) as total_posts,
    (SELECT COUNT(*) FROM comments WHERE org_id = ?) as total_comments,
    (SELECT COUNT(*) FROM tags WHERE org_id = ?) as total_tags;
```

### Category 5: Pagination & Sorting

#### Get Posts Paginated
```sql
-- Count query (for pagination metadata)
SELECT COUNT(*) FROM posts WHERE posts.org_id = ?

-- Data query (with sorting and pagination)
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ?
ORDER BY posts.created_at DESC
LIMIT ? OFFSET ?
```

#### Get Posts Paginated (with dynamic sorting)
```sql
-- sort_by='title', order='asc'
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ?
ORDER BY posts.title ASC
LIMIT ? OFFSET ?

-- sort_by='created_at', order='desc'
SELECT posts.id, posts.title, posts.content, posts.author_id, posts.org_id, posts.created_at
FROM posts
WHERE posts.org_id = ?
ORDER BY posts.created_at DESC
LIMIT ? OFFSET ?
```

---

## Implementation Guidelines

### Code Structure

```python
# queries.py

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, desc, asc
from models import User, Post, Comment, Tag

# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================

def validate_org_id(org_id: Optional[int]) -> None:
    """Validate org_id is provided (security requirement)."""
    if org_id is None:
        raise ValueError("org_id is required for multi-tenant queries")

def validate_limit(limit: int, max_limit: int = 1000) -> None:
    """Validate limit is within acceptable range."""
    if limit < 1:
        raise ValueError(f"limit must be >= 1, got {limit}")
    if limit > max_limit:
        raise ValueError(f"limit must be <= {max_limit}, got {limit}")

# ... more validation functions

# ============================================================================
# CATEGORY 1: MULTI-TENANT FILTERING
# ============================================================================

def get_user_by_id(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """Get user by ID, scoped to organization."""
    validate_org_id(org_id)

    return session.query(User)\
        .filter(User.id == user_id, User.org_id == org_id)\
        .one_or_none()

# ... more category 1 functions

# ============================================================================
# CATEGORY 2: RELATIONSHIP QUERIES
# ============================================================================

def get_user_with_posts(session: Session, user_id: int, org_id: int) -> Optional[User]:
    """Get user with posts eagerly loaded."""
    validate_org_id(org_id)

    return session.query(User)\
        .options(joinedload(User.posts))\
        .filter(User.id == user_id, User.org_id == org_id)\
        .one_or_none()

# ... more category 2 functions

# ... categories 3-5
```

### Type Hints

All functions must have complete type hints:
```python
def get_posts_paginated(
    session: Session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict[str, Any]:
    ...
```

### Docstrings

All functions must have comprehensive docstrings following the template in this spec.

### Error Handling

Follow the error handling patterns specified in this document.

---

## Design Rationale

### Why Specification-First?

**Advantages**:
1. **Complete Design**: All edge cases considered before coding
2. **Implementation Guide**: Specs serve as a roadmap for implementation
3. **Documentation**: Specs become the reference documentation
4. **Test Planning**: Test cases derived directly from specs
5. **Review Before Code**: Design can be reviewed without implementation bias

**Disadvantages**:
1. **Upfront Time**: Requires significant time before any code
2. **Spec Maintenance**: Specs can drift from implementation
3. **Over-Specification**: May specify unnecessary details

### Why Multi-Tenant Security is Critical

Cross-organization data leaks are catastrophic in multi-tenant systems:
- **Compliance violations**: GDPR, HIPAA, SOC 2 require data isolation
- **Customer trust**: One leak loses all customer trust
- **Competitive intelligence**: Competitors could see each other's data
- **Legal liability**: Can result in lawsuits and regulatory fines

Therefore, org_id filtering is non-negotiable and must be:
- **Enforced at query level**: Not application level (too easy to forget)
- **Required parameter**: Not optional (fail-fast if missing)
- **Applied to all JOINs**: Not just primary table

### Why Pagination is Essential

Without pagination:
- **Memory**: Loading 100K records consumes gigabytes of RAM
- **Network**: Transferring 100K records takes minutes
- **UI**: Users can't navigate 100K results
- **Performance**: Database struggles with massive result sets

Pagination enables:
- **Scalability**: Same code works for 10 or 10M records
- **UX**: Fast page loads, infinite scroll
- **Resource efficiency**: Only load what's needed

### Why Eager Loading Matters

N+1 queries are the most common ORM performance problem:
```python
# N+1 queries: 1 + N
users = session.query(User).all()  # 1 query
for user in users:
    print(len(user.posts))  # N queries (one per user)
```

With 100 users, this is 101 queries. With 10,000 users, it's 10,001 queries.

Eager loading solves this:
```python
# 1-2 queries total
users = session.query(User).options(joinedload(User.posts)).all()  # 1-2 queries
for user in users:
    print(len(user.posts))  # 0 additional queries
```

---

## Success Metrics

### Implementation Completeness
- [ ] All 17+ query functions implemented per spec
- [ ] All validation functions implemented
- [ ] All docstrings complete and accurate

### Security
- [ ] 100% of queries filter by org_id
- [ ] All multi-tenant isolation tests pass
- [ ] No cross-org data leaks possible

### Performance
- [ ] No N+1 queries detected
- [ ] Pagination works for large datasets
- [ ] All queries < 100ms (on sample dataset)

### Testing
- [ ] 95%+ test coverage
- [ ] All happy path tests pass
- [ ] All edge case tests pass
- [ ] All multi-tenant tests pass

### Documentation
- [ ] README documents all functions
- [ ] Examples for each query category
- [ ] Error handling documented

---

## Next Steps

1. **Review this specification** for completeness
2. **Copy baseline files** (models, migrations, seeding)
3. **Implement queries.py** following this spec exactly
4. **Write tests** based on testing strategy
5. **Create demo.py** showing all patterns
6. **Write README.md** based on this spec
7. **Measure and report** on success metrics

---

**End of Specification**

This document defines the complete query API for the blog system. Implementation should follow these specifications precisely to ensure security, performance, and maintainability.
