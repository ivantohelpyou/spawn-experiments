# Experiment 1.810: REST API with Database Foundation

**Date**: November 1, 2025
**Series**: Database-First Architecture (Phase 3: API Layer - Business Logic)
**Prerequisite**: Experiments 1.800 (Models), 1.801 (Migrations), 1.802 (Seeding), 1.803 (Queries), 1.804 (Transactions)

---

## Objective

Build a production-ready Flask-RESTful CRUD API for the blog system, leveraging the proven database foundation from experiments 1.800-1.804. This tests whether having a stable, tested database layer changes API methodology preferences.

**Research Question**: Does the TDD advantage that dominates the database layer (N=4, 97.25/100 avg) persist for the API layer, or does variable business logic complexity favor adaptive approaches?

---

## Context

**Why this experiment**:
- Tests if proven database foundation changes upper layer methodology
- API layer has variable complexity (simple CRUD vs complex business logic)
- Phase 3 of database-first architecture viability study
- Critical for spawn-solutions API development guidance

**Builds on**:
- **1.800**: SQLAlchemy ORM models (User, Post, Comment, Tag)
- **1.801**: Multi-tenancy migration (org_id column added)
- **1.802**: Realistic seeded data with foreign key integrity
- **1.803**: Production-ready query library (multi-tenant safe)
- **1.804**: Transaction patterns (ACID-compliant)

**Hypothesis**: Method 4 (Adaptive TDD) might win API layer
- APIs have variable complexity (simple GET vs complex business logic)
- Adaptive approach could match variable risk profile
- Stable foundation might enable faster development
- **Test**: Does TDD advantage persist beyond database layer?

---

## Requirements

### Core REST API Endpoints (100 points total)

#### 1. **User Management API** (20 points)

**Endpoints**:
- `POST /api/v1/orgs/{org_id}/users` - Create user
- `GET /api/v1/orgs/{org_id}/users` - List users (paginated)
- `GET /api/v1/orgs/{org_id}/users/{user_id}` - Get user details
- `PUT /api/v1/orgs/{org_id}/users/{user_id}` - Update user
- `DELETE /api/v1/orgs/{org_id}/users/{user_id}` - Delete user

**Requirements**:
- Multi-tenant isolation (org_id validation)
- Input validation (email format, username constraints)
- Error handling (404, 400, 409 conflicts)
- Response format: JSON with proper HTTP status codes

#### 2. **Post Management API** (25 points)

**Endpoints**:
- `POST /api/v1/orgs/{org_id}/posts` - Create post
- `GET /api/v1/orgs/{org_id}/posts` - List posts (paginated, filtered)
- `GET /api/v1/orgs/{org_id}/posts/{post_id}` - Get post with comments/tags
- `PUT /api/v1/orgs/{org_id}/posts/{post_id}` - Update post
- `DELETE /api/v1/orgs/{org_id}/posts/{post_id}` - Delete post
- `POST /api/v1/orgs/{org_id}/posts/{post_id}/publish` - Publish post (status change)

**Requirements**:
- Use query library from 1.803 for data retrieval
- Status transitions (draft → published)
- Author validation (user must exist in org)
- Eager loading for comments/tags (no N+1)

#### 3. **Comment Management API** (15 points)

**Endpoints**:
- `POST /api/v1/orgs/{org_id}/posts/{post_id}/comments` - Add comment
- `GET /api/v1/orgs/{org_id}/posts/{post_id}/comments` - List comments
- `PUT /api/v1/orgs/{org_id}/comments/{comment_id}` - Update comment
- `DELETE /api/v1/orgs/{org_id}/comments/{comment_id}` - Delete comment

**Requirements**:
- Validate post exists and belongs to org
- Author validation
- Nested resource handling

#### 4. **Search & Analytics API** (15 points)

**Endpoints**:
- `GET /api/v1/orgs/{org_id}/search?q={query}` - Search posts by title/content
- `GET /api/v1/orgs/{org_id}/analytics/posts/by-user` - Post count by user
- `GET /api/v1/orgs/{org_id}/analytics/comments/by-post` - Comment count by post
- `GET /api/v1/orgs/{org_id}/analytics/top-commenters?limit=10` - Top commenters

**Requirements**:
- Use query library from 1.803 for aggregations
- Efficient queries (no full table scans)
- Pagination for search results

#### 5. **Multi-Tenant Security** (25 points - CRITICAL)

**Requirements**:
- **CRITICAL**: All endpoints must validate org_id
- No cross-org data access (automatic fail if violated)
- Use transaction patterns from 1.804 for atomic operations
- Authentication middleware (simple token-based or API key)
- Authorization checks (user belongs to org)

**Validation**:
- Test cannot access other org's data via API
- Test returns 403/404 for cross-org requests
- Test validates org_id in all query parameters

---

## Functional Requirements

### API Structure

```python
# app.py - Flask application setup

from flask import Flask
from flask_restful import Api

app = Flask(__name__)
api = Api(app)

# Register resources
api.add_resource(UserListResource, '/api/v1/orgs/<int:org_id>/users')
api.add_resource(UserResource, '/api/v1/orgs/<int:org_id>/users/<int:user_id>')
# ... more resources
```

### Resource Example

```python
# resources/users.py

from flask_restful import Resource, reqparse
from flask import jsonify

class UserListResource(Resource):
    """User collection endpoint."""

    def get(self, org_id):
        """List users in organization (paginated)."""
        # Validate org_id access (auth middleware)
        # Parse query params (page, per_page)
        # Use queries.get_users_by_org() from 1.803
        # Return paginated response
        pass

    def post(self, org_id):
        """Create new user."""
        # Validate org_id access
        # Parse request body
        # Validate input (email format, unique username)
        # Use transactions.create_user_with_welcome() from 1.804
        # Return 201 with user data
        pass

class UserResource(Resource):
    """Individual user endpoint."""

    def get(self, org_id, user_id):
        """Get user details."""
        # Use queries.get_user_by_id(user_id, org_id) from 1.803
        # Return 404 if not found
        pass

    def put(self, org_id, user_id):
        """Update user."""
        # Validate ownership
        # Update fields
        # Return updated user
        pass

    def delete(self, org_id, user_id):
        """Delete user."""
        # Validate ownership
        # Use transaction for cascading deletes
        # Return 204 No Content
        pass
```

### Error Handling

```python
# errors.py

from flask import jsonify

def handle_404(error):
    """Handle resource not found."""
    return jsonify({
        'error': 'Not Found',
        'message': str(error)
    }), 404

def handle_400(error):
    """Handle bad request."""
    return jsonify({
        'error': 'Bad Request',
        'message': str(error)
    }), 400

def handle_403(error):
    """Handle forbidden access."""
    return jsonify({
        'error': 'Forbidden',
        'message': 'Access denied to this organization'
    }), 403
```

---

## Technical Constraints

### Use Existing Foundation (CRITICAL)

**MUST reuse from previous experiments**:
- **Models** (1.800): User, Post, Comment, Tag models
- **Migrations** (1.801): Database schema with org_id
- **Seeding** (1.802): Test data generation
- **Queries** (1.803): Query library for data retrieval
- **Transactions** (1.804): Transaction patterns for atomic operations

**Baseline to use**:
- Method 2's models (best ORM design)
- Method 3's migrations (best migration handling)
- Method 3's seeding (best data generation)
- Method 3's queries (best query patterns)
- Method 3's transactions (best transaction handling)

### Flask-RESTful API

- Use Flask + Flask-RESTful
- SQLAlchemy session management
- Request/response serialization (JSON)
- HTTP status codes (200, 201, 204, 400, 403, 404, 409, 500)
- Content negotiation (application/json)

### Testing Requirements

- API integration tests (call actual endpoints)
- Multi-tenant isolation tests
- Error handling tests (4xx, 5xx codes)
- Transaction rollback tests (via API)
- Performance tests (no N+1 queries)
- Mock database for unit tests

---

## Deliverables

### Required Files

1. **`app.py`** - Flask application setup
2. **`resources/`** - REST resource classes
   - `users.py` - User endpoints
   - `posts.py` - Post endpoints
   - `comments.py` - Comment endpoints
   - `analytics.py` - Analytics endpoints
3. **`middleware/auth.py`** - Authentication/authorization
4. **`serializers.py`** - Request/response serialization
5. **`test_api.py`** - Comprehensive API integration tests
6. **`README.md`** - API documentation with examples
7. **`requirements.txt`** - Dependencies (Flask, Flask-RESTful, etc.)

### Baseline Files (Copy from previous experiments)

- **`models.py`** - From 1.800 Method 2
- **`migrations/`** - From 1.801 Method 3
- **`seed_database.py`** - From 1.802 Method 3
- **`queries.py`** - From 1.803 Method 3
- **`transactions.py`** - From 1.804 Method 3

---

## Evaluation Criteria (100 points)

### 1. Multi-Tenant Security (30 points - CRITICAL)
- **CRITICAL**: All endpoints validate org_id (30 pts)
- **Failure**: Cross-org data leak = 0 points (automatic fail)
- **Validation**: Tests prove no cross-org access via API

### 2. API Completeness (25 points)
- All 5 categories implemented (5 pts each)
- Proper REST conventions (verbs, status codes)
- Pagination, filtering, sorting support

### 3. Error Handling (20 points)
- Comprehensive error responses (10 pts)
- Proper HTTP status codes (5 pts)
- Validation error messages (5 pts)

### 4. Test Coverage (15 points)
- Integration tests for all endpoints (7 pts)
- Multi-tenant security tests (5 pts)
- Error handling tests (3 pts)

### 5. Code Quality (10 points)
- Clean resource design (3 pts)
- Reuses database layer correctly (4 pts)
- Documentation (3 pts)

---

## Success Criteria

✅ **Minimum viable**: All CRUD endpoints working, multi-tenant safe, tests passing
✅ **Production-ready**: + comprehensive error handling, authentication, documentation
✅ **Exceptional**: + rate limiting, caching, API versioning, OpenAPI spec

---

## Timeline

**Estimated time**: 4-6 hours (parallel execution across 4 methods)

**Phases**:
1. Setup baseline (30 min) - Copy models, migrations, seeding, queries, transactions
2. Implementation (2-3 hours per method)
3. Testing (1-2 hours per method)
4. Documentation (30 min per method)

---

## Research Questions

### Primary Research Question

**Does stable database foundation change API methodology preferences?**

**Current pattern**: Method 3 (TDD) dominates database layer (N=4, 97.25/100 avg)
- 1.801 Migrations: Method 3 - 98/100
- 1.802 Seeding: Method 3 - 94/100
- 1.803 Queries: Method 3 - 98/100
- 1.804 Transactions: Method 3 - 99/100

**Hypothesis**: Method 4 (Adaptive TDD) might win API layer
- APIs have variable complexity (simple CRUD vs complex business logic)
- Adaptive approach could match variable risk profile
- Stable foundation reduces database-specific concerns
- Business logic testing may differ from database testing

**Alternative hypothesis**: Method 3 (TDD) continues to win
- API testing benefits from test-first approach
- Integration tests catch endpoint issues early
- Request/response validation similar to database state validation
- TDD prevents over-engineering at API layer

### Secondary Research Questions

1. **Does stable foundation enable faster development?**
   - Compare development time vs previous API experiments
   - Measure time saved by reusing query/transaction layers

2. **Does business logic complexity affect methodology?**
   - Simple CRUD endpoints vs complex workflows
   - Compare simple GET vs multi-step POST operations

3. **Does test-first work for API integration tests?**
   - Writing API tests before implementation
   - Mock vs real database for testing

---

## Notes

**From 1.804 report**:
> "Next Experiment: 1.810 (REST API Layer) - Will TDD pattern extend beyond database layer?"
> "Pattern to Watch: Method 3's database dominance (N=4, 97.25 avg) suggests TDD may be optimal for **stateful systems** broadly, not just databases."

**Critical insight**:
> Multi-tenant security is the #1 API security requirement. Any endpoint that doesn't validate org_id is a critical vulnerability.

**Performance note**:
> APIs will be called thousands of times per minute. Reuse optimized query patterns from 1.803 to avoid N+1 queries and missing indexes.

**Database foundation advantage**:
> Having proven models, migrations, queries, and transactions reduces cognitive load. Focus on API-specific concerns: routing, serialization, error handling, authentication.

**Next experiment**: 1.811 (API Error Handling) will build on this to test comprehensive error scenarios

---

**Status**: Ready for execution
**Parallel execution**: All 4 methods simultaneously
**Expected winner**: Method 4 (Adaptive TDD) based on variable complexity hypothesis
**Dark horse**: Method 3 (Pure TDD) if stateful system pattern extends to APIs
**Watch for**: Whether stable foundation changes methodology rankings
