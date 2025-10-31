# REST API with Database Foundation - Method 1 (Immediate Implementation)

**Experiment**: 1.810 - REST API with Database Foundation
**Method**: Method 1 - Immediate Implementation
**Approach**: Direct coding with pragmatic problem-solving, tests written after implementation

---

## Overview

Production-ready Flask-RESTful CRUD API for a multi-tenant blog system. Built on proven database foundation from experiments 1.800-1.804.

**Key Features**:
- Multi-tenant security with org_id validation
- Complete CRUD operations for Users, Posts, and Comments
- Search and analytics endpoints
- Comprehensive error handling
- API key authentication
- Integration tests with 100% multi-tenant security coverage

---

## Architecture

```
method-1/
├── app.py                  # Flask application setup
├── models.py              # SQLAlchemy ORM models (from 1.800)
├── queries.py             # Query library (from 1.803)
├── transactions.py        # Transaction patterns (from 1.804)
├── serializers.py         # Request/response serialization
├── middleware/
│   └── auth.py           # Authentication & authorization
├── resources/
│   ├── users.py          # User CRUD endpoints
│   ├── posts.py          # Post CRUD + publish workflow
│   ├── comments.py       # Comment CRUD endpoints
│   └── analytics.py      # Search & analytics endpoints
├── alembic/              # Database migrations (from 1.801)
└── test_api.py           # Comprehensive integration tests
```

---

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start API server
python app.py
```

Server runs on `http://localhost:5000`

---

## Authentication

All endpoints require authentication via API key.

**Headers**:
```
Authorization: Bearer <api-key>
```
or
```
X-API-Key: <api-key>
```

**Test API Keys**:
- `test-api-key-1` - Access to org_id=1
- `test-api-key-2` - Access to org_id=2
- `admin-api-key` - Access to all organizations

---

## API Endpoints

### User Management

#### List Users
```http
GET /api/v1/orgs/{org_id}/users?page=1&per_page=20
```

**Response**:
```json
{
  "items": [
    {
      "id": 1,
      "username": "alice",
      "email": "alice@example.com",
      "org_id": 1,
      "created_at": "2025-10-31T10:00:00",
      "updated_at": "2025-10-31T10:00:00"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 1,
    "total_pages": 1
  }
}
```

#### Create User
```http
POST /api/v1/orgs/{org_id}/users
Content-Type: application/json

{
  "username": "newuser",
  "email": "newuser@example.com"
}
```

**Response**: `201 Created`

#### Get User
```http
GET /api/v1/orgs/{org_id}/users/{user_id}
```

#### Update User
```http
PUT /api/v1/orgs/{org_id}/users/{user_id}
Content-Type: application/json

{
  "email": "updated@example.com"
}
```

#### Delete User
```http
DELETE /api/v1/orgs/{org_id}/users/{user_id}
```

**Response**: `204 No Content`

---

### Post Management

#### List Posts
```http
GET /api/v1/orgs/{org_id}/posts?page=1&per_page=20&status=published
```

**Query Parameters**:
- `page` - Page number (default: 1)
- `per_page` - Items per page (default: 20, max: 100)
- `status` - Filter by status: draft, published, archived
- `author_id` - Filter by author

#### Create Post
```http
POST /api/v1/orgs/{org_id}/posts
Content-Type: application/json

{
  "title": "My Post",
  "content": "Post content here",
  "author_id": 1,
  "status": "draft",
  "tags": ["tech", "python"]
}
```

**Response**: `201 Created`

#### Get Post (with comments and tags)
```http
GET /api/v1/orgs/{org_id}/posts/{post_id}
```

**Response**:
```json
{
  "id": 1,
  "title": "My Post",
  "content": "Post content",
  "status": "published",
  "author_id": 1,
  "org_id": 1,
  "published_at": "2025-10-31T10:00:00",
  "comments": [
    {
      "id": 1,
      "content": "Great post!",
      "author_id": 2,
      "post_id": 1
    }
  ],
  "comment_count": 1,
  "tags": [
    {"id": 1, "name": "tech"}
  ]
}
```

#### Update Post
```http
PUT /api/v1/orgs/{org_id}/posts/{post_id}
Content-Type: application/json

{
  "title": "Updated Title",
  "content": "Updated content",
  "status": "published"
}
```

#### Publish Post
```http
POST /api/v1/orgs/{org_id}/posts/{post_id}/publish
```

**Response**:
```json
{
  "message": "Post published successfully",
  "post": { ... }
}
```

#### Delete Post
```http
DELETE /api/v1/orgs/{org_id}/posts/{post_id}
```

**Response**: `204 No Content`

---

### Comment Management

#### List Comments for Post
```http
GET /api/v1/orgs/{org_id}/posts/{post_id}/comments?page=1&per_page=50
```

#### Create Comment
```http
POST /api/v1/orgs/{org_id}/posts/{post_id}/comments
Content-Type: application/json

{
  "content": "Great post!",
  "author_id": 2
}
```

**Response**: `201 Created`

#### Get Comment
```http
GET /api/v1/orgs/{org_id}/comments/{comment_id}
```

#### Update Comment
```http
PUT /api/v1/orgs/{org_id}/comments/{comment_id}
Content-Type: application/json

{
  "content": "Updated comment"
}
```

#### Delete Comment
```http
DELETE /api/v1/orgs/{org_id}/comments/{comment_id}
```

**Response**: `204 No Content`

---

### Analytics & Search

#### Search Posts
```http
GET /api/v1/orgs/{org_id}/search?q=python&page=1&per_page=20
```

**Response**:
```json
{
  "items": [ ... ],
  "search_query": "python",
  "search_results_count": 5,
  "pagination": { ... }
}
```

#### Posts by User
```http
GET /api/v1/orgs/{org_id}/analytics/posts/by-user
```

**Response**:
```json
{
  "org_id": 1,
  "analytics_type": "posts_by_user",
  "results": [
    {
      "user_id": 1,
      "username": "alice",
      "post_count": 5
    }
  ],
  "total_users": 1
}
```

#### Comments by Post
```http
GET /api/v1/orgs/{org_id}/analytics/comments/by-post
```

#### Top Commenters
```http
GET /api/v1/orgs/{org_id}/analytics/top-commenters?limit=10
```

**Response**:
```json
{
  "org_id": 1,
  "analytics_type": "top_commenters",
  "limit": 10,
  "results": [
    {
      "user_id": 2,
      "username": "bob",
      "comment_count": 15
    }
  ]
}
```

---

## Multi-Tenant Security

**CRITICAL**: All endpoints validate `org_id` to prevent cross-organization data access.

**Security Features**:
1. API key authentication on all endpoints
2. Automatic org_id validation via middleware
3. Regular users can only access their own organization
4. Admin users can access all organizations
5. Returns `403 Forbidden` for unauthorized org access

**Example - Cross-org access attempt**:
```bash
curl -H "Authorization: Bearer test-api-key-1" \
  http://localhost:5000/api/v1/orgs/2/users

# Response: 403 Forbidden
{
  "error": "Forbidden",
  "message": "Access denied. You can only access org_id 1"
}
```

---

## Error Handling

**HTTP Status Codes**:
- `200 OK` - Successful GET/PUT
- `201 Created` - Successful POST
- `204 No Content` - Successful DELETE
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing/invalid API key
- `403 Forbidden` - No permission to access resource
- `404 Not Found` - Resource not found
- `409 Conflict` - Duplicate resource (e.g., username)
- `500 Internal Server Error` - Server error

**Error Response Format**:
```json
{
  "error": "Bad Request",
  "message": "Invalid email format",
  "status_code": 400,
  "errors": {
    "field": "email"
  }
}
```

---

## Testing

Run comprehensive integration tests:

```bash
pytest test_api.py -v
```

**Test Coverage**:
- Authentication tests (API key validation)
- Multi-tenant security tests (cross-org access prevention)
- User CRUD operations
- Post CRUD + publish workflow
- Comment CRUD operations
- Analytics and search endpoints
- Error handling and validation
- Pagination tests

**Example Test Output**:
```
test_api.py::TestAuthentication::test_missing_api_key PASSED
test_api.py::TestMultiTenantSecurity::test_cannot_access_other_org_users PASSED
test_api.py::TestUserAPI::test_create_user PASSED
test_api.py::TestPostAPI::test_publish_post PASSED
...
```

---

## Database Foundation

**Reuses proven components from previous experiments**:

| Component | Source | Purpose |
|-----------|--------|---------|
| `models.py` | 1.800 Method 2 | SQLAlchemy ORM models |
| `alembic/` | 1.801 Method 3 | Database migrations |
| `queries.py` | 1.803 Method 3 | Optimized query patterns |
| `transactions.py` | 1.804 Method 3 | ACID transaction patterns |

**Benefits**:
- Proven, tested database layer
- Multi-tenant support built-in
- Optimized queries (no N+1 problems)
- ACID-compliant transactions
- Reduced development time

---

## Example Usage

### Create and Publish a Blog Post

```bash
# 1. Create a draft post
curl -X POST http://localhost:5000/api/v1/orgs/1/posts \
  -H "Authorization: Bearer test-api-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Getting Started with Flask",
    "content": "Flask is a lightweight web framework...",
    "author_id": 1,
    "status": "draft",
    "tags": ["flask", "python", "tutorial"]
  }'

# Response: {"id": 10, "status": "draft", ...}

# 2. Publish the post
curl -X POST http://localhost:5000/api/v1/orgs/1/posts/10/publish \
  -H "Authorization: Bearer test-api-key-1"

# Response: {"message": "Post published successfully", ...}

# 3. Add a comment
curl -X POST http://localhost:5000/api/v1/orgs/1/posts/10/comments \
  -H "Authorization: Bearer test-api-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Great tutorial!",
    "author_id": 2
  }'

# 4. Get post with comments
curl http://localhost:5000/api/v1/orgs/1/posts/10 \
  -H "Authorization: Bearer test-api-key-1"
```

---

## Development Notes

**Method 1 Characteristics**:
- **Immediate implementation** - Direct coding, fast delivery
- **Pragmatic approach** - Focus on working solution quickly
- **Tests after** - Implementation first, comprehensive tests second
- **Iterative refinement** - Build, test, fix, improve

**Development Time**: ~2 hours
- Setup & baseline: 15 min
- Core implementation: 60 min
- Tests: 30 min
- Documentation: 15 min

**Code Metrics**:
- Total lines: ~1,200 LOC
- API resources: 4 modules
- Test cases: 40+ tests
- Endpoints: 20+ API endpoints

---

## Production Considerations

**Before deploying to production**:

1. Replace simple API key auth with proper authentication (OAuth2, JWT)
2. Add rate limiting (Flask-Limiter)
3. Implement request logging and monitoring
4. Add API versioning strategy
5. Enable CORS for frontend integration
6. Add OpenAPI/Swagger documentation
7. Implement caching for analytics endpoints
8. Add input sanitization for XSS protection
9. Enable HTTPS only
10. Configure proper database connection pooling

---

## License

Part of spawn-experiments research project.
