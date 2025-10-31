# Experiment 1.803: Database Queries (CRUD/ORM Patterns)

**Date**: November 1, 2025
**Series**: Database-First Architecture (Phase 2: Data Access Layer)
**Prerequisite**: Experiments 1.800 (Models), 1.801 (Migrations), 1.802 (Seeding)

---

## Objective

Implement safe, efficient data retrieval patterns for the blog system database, focusing on multi-tenant queries, search functionality, and analytics. This completes the data access layer before API development.

**Research Question**: Which methodology produces optimal query patterns with proper filtering, performance, and multi-tenant safety?

---

## Context

**Why this experiment**:
- Can't build REST APIs (1.810) without query layer
- Multi-tenant filtering (org_id) is production-critical
- Search and analytics are common use cases
- Completes CRUD operations (Create via seeding ✅, now Read)

**Builds on**:
- **1.800**: SQLAlchemy ORM models (User, Post, Comment, Tag)
- **1.801**: Multi-tenancy migration (org_id column added)
- **1.802**: Realistic seeded data with foreign key integrity

**Baseline to use**: Method 2's models + Method 3's migrations + Method 3's seeding (per 1.802 report)

---

## Requirements

### Core Query Patterns (20 points each)

#### 1. **Multi-Tenant Filtering** (20 points)
Implement safe org-scoped queries that automatically filter by org_id:

- `get_user_by_id(user_id, org_id)` - Single user lookup
- `get_users_by_org(org_id, limit=50)` - List users in organization
- `get_posts_by_org(org_id, limit=50)` - List posts in organization
- **Security critical**: Must ALWAYS filter by org_id (prevent cross-org data leaks)
- **Error handling**: Handle missing org_id gracefully

**Why it matters**: Multi-tenancy is the #1 security requirement. Cross-org data leaks are catastrophic.

#### 2. **Relationship Queries (JOINs)** (20 points)
Implement queries that traverse relationships:

- `get_user_with_posts(user_id, org_id)` - User with their posts (eager loading)
- `get_post_with_comments(post_id, org_id)` - Post with all comments (eager loading)
- `get_post_with_tags(post_id, org_id)` - Post with tags (many-to-many)
- **Performance**: Use eager loading (avoid N+1 queries)
- **Filtering**: Respect org_id in all joins

**Why it matters**: JOINs are essential for APIs. N+1 queries kill performance.

#### 3. **Search Functionality** (20 points)
Implement text search across entities:

- `search_posts_by_title(query, org_id, limit=20)` - Search post titles
- `search_posts_by_content(query, org_id, limit=20)` - Search post content
- `search_users_by_username(query, org_id, limit=20)` - Search usernames
- **Pattern matching**: Support case-insensitive partial matches (LIKE/ILIKE)
- **Security**: Always scope by org_id

**Why it matters**: Search is a fundamental feature. Must be fast and secure.

#### 4. **Analytics & Aggregations** (20 points)
Implement reporting queries:

- `get_post_count_by_user(org_id)` - Posts per user (GROUP BY)
- `get_comment_count_by_post(org_id)` - Comments per post (GROUP BY)
- `get_user_activity_stats(user_id, org_id)` - Total posts, comments for user
- `get_top_commenters(org_id, limit=10)` - Most active commenters (ORDER BY count)
- **Aggregations**: COUNT, SUM, AVG, GROUP BY, ORDER BY

**Why it matters**: Analytics drive dashboards. Aggregations must be efficient.

#### 5. **Pagination & Sorting** (20 points)
Implement pagination support:

- `get_posts_paginated(org_id, page=1, per_page=10, sort_by='created_at', order='desc')`
- Support sorting by: created_at, updated_at, title
- Support ordering: asc, desc
- Return: (items, total_count, page, per_page, total_pages)
- **Performance**: Use OFFSET/LIMIT efficiently

**Why it matters**: APIs need pagination. Returning 10K rows is not acceptable.

---

## Functional Requirements

### Query Library Structure

```python
# queries.py - Core query functions

def get_user_by_id(session, user_id: int, org_id: int) -> Optional[User]:
    """Get user by ID, scoped to organization."""
    pass

def get_users_by_org(session, org_id: int, limit: int = 50) -> List[User]:
    """Get all users in an organization."""
    pass

def get_user_with_posts(session, user_id: int, org_id: int) -> Optional[User]:
    """Get user with their posts (eager loaded)."""
    pass

def search_posts_by_title(session, query: str, org_id: int, limit: int = 20) -> List[Post]:
    """Search posts by title (case-insensitive partial match)."""
    pass

def get_post_count_by_user(session, org_id: int) -> List[Tuple[str, int]]:
    """Get post count per user [(username, count), ...]."""
    pass

def get_posts_paginated(
    session,
    org_id: int,
    page: int = 1,
    per_page: int = 10,
    sort_by: str = 'created_at',
    order: str = 'desc'
) -> Dict:
    """Get paginated posts with total count."""
    pass

# ... more query functions
```

### Error Handling

- Handle `NoResultFound` gracefully
- Handle `MultipleResultsFound` for single-result queries
- Validate org_id is provided (security)
- Handle invalid sort fields
- Handle database connection errors

### Testing Requirements

Each query function must have tests for:
- ✅ **Happy path**: Query returns expected results
- ✅ **Empty results**: Query returns empty list/None appropriately
- ✅ **Multi-tenant isolation**: Cannot access other org's data
- ✅ **Edge cases**: Missing data, invalid IDs, boundary conditions
- ✅ **Performance**: No N+1 queries (verify SQL with echo=True)

---

## Technical Constraints

### Use Existing Foundation
- **Models**: From 1.800 (User, Post, Comment, Tag, relationships)
- **Schema**: From 1.801 (with org_id multi-tenancy column)
- **Data**: From 1.802 (realistic seeded data)
- **Database**: SQLite (same as 1.800-1.802)

### SQLAlchemy ORM
- Use SQLAlchemy Core or ORM (your choice)
- Use session-based queries
- Use proper relationship loading (eager vs lazy)
- Avoid raw SQL (use SQLAlchemy query API)

### No Framework Required
- Pure Python + SQLAlchemy
- No Flask/FastAPI yet (that's 1.810)
- Focus on query patterns, not API layer

---

## Deliverables

### Required Files

1. **`queries.py`** - Core query functions (all 5 categories)
2. **`test_queries.py`** - Comprehensive test suite
3. **`demo.py`** - Interactive demo showing all query patterns
4. **`README.md`** - Usage documentation
5. **`requirements.txt`** - Dependencies

### Baseline Files (Copy from previous experiments)
- **`models.py`** - From 1.800 Method 2 (best models)
- **`migrations/`** - From 1.801 Method 3 (best migrations)
- **`seed_database.py`** - From 1.802 Method 3 (best seeding)

---

## Evaluation Criteria (100 points)

### 1. Multi-Tenant Security (25 points)
- **Critical**: All queries filter by org_id (25 pts)
- **Failure**: Cross-org data leak = 0 points (automatic fail)
- **Validation**: Test cannot access other org's data

### 2. Query Completeness (20 points)
- All 5 categories implemented (4 pts each)
- Each category has all required queries
- Functions have proper signatures

### 3. Performance (20 points)
- No N+1 queries (10 pts)
- Proper use of eager loading (5 pts)
- Efficient pagination (5 pts)

### 4. Test Coverage (20 points)
- Tests for all query functions (10 pts)
- Multi-tenant isolation tests (5 pts)
- Edge case handling (5 pts)

### 5. Code Quality (15 points)
- Clean, readable code (5 pts)
- Proper error handling (5 pts)
- Type hints (5 pts)

---

## Success Criteria

✅ **Minimum viable**: All 5 query categories working, multi-tenant safe, tests passing
✅ **Production-ready**: + comprehensive error handling, performance optimized
✅ **Exceptional**: + audit logging, query monitoring, caching strategy

---

## Timeline

**Estimated time**: 4-6 hours (parallel execution across 4 methods)

**Phases**:
1. Setup baseline (30 min) - Copy models, migrations, seeding
2. Implementation (2-3 hours per method)
3. Testing (1 hour per method)
4. Demo & documentation (30 min per method)

---

## Notes

**From 1.802 report**:
> "Use standardized baseline (Method 2's models + Method 3's migrations + Method 3's seeding)"

**Critical insight**:
> Multi-tenant queries are the #1 security requirement. Any query that doesn't filter by org_id is a critical vulnerability.

**Performance note**:
> APIs will call these queries thousands of times per minute. N+1 queries or missing indexes can bring down production.

**Next experiment**: 1.804 (Transactions) will use these queries for complex multi-step operations

---

**Status**: Ready for execution
**Parallel execution**: All 4 methods simultaneously
**Expected winner**: Method 3 (TDD) or Method 4 (Adaptive TDD) based on 1.800-1.802 patterns
