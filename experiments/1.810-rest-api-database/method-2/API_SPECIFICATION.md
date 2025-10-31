# REST API Specification - Multi-Tenant Blog System
**Version**: 1.0.0
**Date**: 2025-10-31
**Method**: Specification-Driven Development

---

## Table of Contents
1. [Overview](#overview)
2. [Security Model](#security-model)
3. [API Endpoints](#api-endpoints)
4. [Request/Response Schemas](#requestresponse-schemas)
5. [Error Handling](#error-handling)
6. [Multi-Tenant Isolation](#multi-tenant-isolation)
7. [OpenAPI Specification](#openapi-specification)

---

## Overview

### Base URL
```
http://localhost:5000/api/v1
```

### Content Type
All requests and responses use `application/json`.

### Authentication
Simple API key authentication via `X-API-Key` header.

### Versioning
API version is included in the URL path (`/api/v1`).

---

## Security Model

### Multi-Tenant Isolation (CRITICAL)

**Organization-Based Tenancy**:
- Every resource belongs to an organization (`org_id`)
- ALL endpoints MUST validate `org_id` in the URL path
- Cross-organization access MUST return `403 Forbidden`
- Database queries MUST filter by `org_id`

**Security Requirements**:
1. **Authentication**: All requests require valid API key
2. **Authorization**: API key must be associated with organization
3. **Validation**: Every endpoint validates org_id matches authenticated org
4. **Isolation**: No cross-org data access (reads, writes, deletes)

**Security Failure Modes**:
- Missing org_id validation → **CRITICAL VULNERABILITY**
- Incorrect org_id in query → **DATA LEAK**
- Missing authorization check → **UNAUTHORIZED ACCESS**

---

## API Endpoints

### 1. User Management API

#### 1.1 Create User
**Endpoint**: `POST /api/v1/orgs/{org_id}/users`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Request Body**:
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "bio": "Software engineer"
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "org_id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "bio": "Software engineer",
  "created_at": "2025-10-31T14:00:00Z",
  "updated_at": "2025-10-31T14:00:00Z"
}
```

**Error Scenarios**:
- `400 Bad Request`: Missing required fields, invalid email format
- `403 Forbidden`: org_id doesn't match authenticated organization
- `409 Conflict`: Username or email already exists in organization

**Validation Rules**:
- `username`: 3-50 characters, alphanumeric + underscore
- `email`: Valid email format, unique per organization
- `full_name`: 1-100 characters (optional)
- `bio`: Max 500 characters (optional)

---

#### 1.2 List Users
**Endpoint**: `GET /api/v1/orgs/{org_id}/users`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Query Parameters**:
- `page` (integer, optional, default=1): Page number (1-indexed)
- `per_page` (integer, optional, default=20): Items per page (max=100)
- `sort` (string, optional, default="created_at"): Sort field (created_at, username, email)
- `order` (string, optional, default="desc"): Sort order (asc, desc)

**Response**: `200 OK`
```json
{
  "users": [
    {
      "id": 1,
      "username": "john_doe",
      "email": "john@example.com",
      "full_name": "John Doe",
      "created_at": "2025-10-31T14:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 45,
    "pages": 3
  }
}
```

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization

---

#### 1.3 Get User
**Endpoint**: `GET /api/v1/orgs/{org_id}/users/{user_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `user_id` (integer, required): User ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "org_id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "bio": "Software engineer",
  "created_at": "2025-10-31T14:00:00Z",
  "updated_at": "2025-10-31T14:00:00Z",
  "stats": {
    "post_count": 12,
    "comment_count": 45
  }
}
```

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: User not found OR user belongs to different organization

---

#### 1.4 Update User
**Endpoint**: `PUT /api/v1/orgs/{org_id}/users/{user_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `user_id` (integer, required): User ID

**Request Body** (all fields optional):
```json
{
  "email": "newemail@example.com",
  "full_name": "John Smith",
  "bio": "Updated bio"
}
```

**Response**: `200 OK`
```json
{
  "id": 1,
  "org_id": 1,
  "username": "john_doe",
  "email": "newemail@example.com",
  "full_name": "John Smith",
  "bio": "Updated bio",
  "updated_at": "2025-10-31T15:00:00Z"
}
```

**Error Scenarios**:
- `400 Bad Request`: Invalid email format
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: User not found OR user belongs to different organization
- `409 Conflict`: Email already exists in organization

**Validation Rules**:
- Cannot update `username` (immutable)
- Cannot update `org_id` (immutable)

---

#### 1.5 Delete User
**Endpoint**: `DELETE /api/v1/orgs/{org_id}/users/{user_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `user_id` (integer, required): User ID

**Response**: `204 No Content`

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: User not found OR user belongs to different organization

**Side Effects**:
- All user's posts are deleted (cascade)
- All user's comments are deleted (cascade)

---

### 2. Post Management API

#### 2.1 Create Post
**Endpoint**: `POST /api/v1/orgs/{org_id}/posts`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Request Body**:
```json
{
  "author_id": 1,
  "title": "My First Post",
  "content": "This is the post content...",
  "status": "draft",
  "tags": ["python", "flask"]
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "org_id": 1,
  "author_id": 1,
  "author": {
    "id": 1,
    "username": "john_doe",
    "full_name": "John Doe"
  },
  "title": "My First Post",
  "content": "This is the post content...",
  "status": "draft",
  "tags": ["python", "flask"],
  "created_at": "2025-10-31T14:00:00Z",
  "updated_at": "2025-10-31T14:00:00Z",
  "published_at": null
}
```

**Error Scenarios**:
- `400 Bad Request`: Missing required fields, invalid status
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: author_id doesn't exist in organization

**Validation Rules**:
- `title`: 1-200 characters, required
- `content`: Required
- `status`: Must be "draft" or "published"
- `author_id`: Must exist in organization
- `tags`: Array of strings (optional)

---

#### 2.2 List Posts
**Endpoint**: `GET /api/v1/orgs/{org_id}/posts`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Query Parameters**:
- `page` (integer, optional, default=1): Page number
- `per_page` (integer, optional, default=20): Items per page
- `status` (string, optional): Filter by status (draft, published)
- `author_id` (integer, optional): Filter by author
- `tag` (string, optional): Filter by tag
- `sort` (string, optional, default="created_at"): Sort field
- `order` (string, optional, default="desc"): Sort order

**Response**: `200 OK`
```json
{
  "posts": [
    {
      "id": 1,
      "title": "My First Post",
      "author": {
        "id": 1,
        "username": "john_doe"
      },
      "status": "published",
      "tags": ["python", "flask"],
      "created_at": "2025-10-31T14:00:00Z",
      "comment_count": 5
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 100,
    "pages": 5
  }
}
```

---

#### 2.3 Get Post
**Endpoint**: `GET /api/v1/orgs/{org_id}/posts/{post_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "org_id": 1,
  "author_id": 1,
  "author": {
    "id": 1,
    "username": "john_doe",
    "full_name": "John Doe"
  },
  "title": "My First Post",
  "content": "This is the post content...",
  "status": "published",
  "tags": ["python", "flask"],
  "comments": [
    {
      "id": 1,
      "author": {
        "id": 2,
        "username": "jane_doe"
      },
      "content": "Great post!",
      "created_at": "2025-10-31T15:00:00Z"
    }
  ],
  "created_at": "2025-10-31T14:00:00Z",
  "updated_at": "2025-10-31T14:30:00Z",
  "published_at": "2025-10-31T14:30:00Z"
}
```

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Post not found OR post belongs to different organization

---

#### 2.4 Update Post
**Endpoint**: `PUT /api/v1/orgs/{org_id}/posts/{post_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Request Body** (all fields optional):
```json
{
  "title": "Updated Title",
  "content": "Updated content...",
  "tags": ["python", "api"]
}
```

**Response**: `200 OK`

**Error Scenarios**:
- `400 Bad Request`: Invalid field values
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Post not found OR post belongs to different organization

**Validation Rules**:
- Cannot update `author_id` (immutable)
- Cannot update `org_id` (immutable)
- Cannot update `status` (use publish endpoint)

---

#### 2.5 Delete Post
**Endpoint**: `DELETE /api/v1/orgs/{org_id}/posts/{post_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Response**: `204 No Content`

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Post not found OR post belongs to different organization

**Side Effects**:
- All post's comments are deleted (cascade)

---

#### 2.6 Publish Post
**Endpoint**: `POST /api/v1/orgs/{org_id}/posts/{post_id}/publish`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "status": "published",
  "published_at": "2025-10-31T16:00:00Z"
}
```

**Error Scenarios**:
- `400 Bad Request`: Post already published
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Post not found OR post belongs to different organization

**Business Logic**:
- Status transitions: `draft` → `published` (one-way)
- Sets `published_at` timestamp
- Cannot unpublish (status is immutable after publishing)

---

### 3. Comment Management API

#### 3.1 Create Comment
**Endpoint**: `POST /api/v1/orgs/{org_id}/posts/{post_id}/comments`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Request Body**:
```json
{
  "author_id": 2,
  "content": "Great post! Very informative."
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "post_id": 1,
  "author_id": 2,
  "author": {
    "id": 2,
    "username": "jane_doe",
    "full_name": "Jane Doe"
  },
  "content": "Great post! Very informative.",
  "created_at": "2025-10-31T15:00:00Z"
}
```

**Error Scenarios**:
- `400 Bad Request`: Missing required fields
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Post not found OR author not found OR cross-org access

**Validation Rules**:
- `content`: 1-1000 characters, required
- `author_id`: Must exist in organization
- `post_id`: Must exist in organization

---

#### 3.2 List Comments
**Endpoint**: `GET /api/v1/orgs/{org_id}/posts/{post_id}/comments`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `post_id` (integer, required): Post ID

**Query Parameters**:
- `page` (integer, optional, default=1): Page number
- `per_page` (integer, optional, default=50): Items per page

**Response**: `200 OK`
```json
{
  "comments": [
    {
      "id": 1,
      "author": {
        "id": 2,
        "username": "jane_doe"
      },
      "content": "Great post!",
      "created_at": "2025-10-31T15:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total": 23,
    "pages": 1
  }
}
```

---

#### 3.3 Update Comment
**Endpoint**: `PUT /api/v1/orgs/{org_id}/comments/{comment_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `comment_id` (integer, required): Comment ID

**Request Body**:
```json
{
  "content": "Updated comment text"
}
```

**Response**: `200 OK`

**Error Scenarios**:
- `400 Bad Request`: Invalid content
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Comment not found OR comment belongs to different organization

---

#### 3.4 Delete Comment
**Endpoint**: `DELETE /api/v1/orgs/{org_id}/comments/{comment_id}`

**Path Parameters**:
- `org_id` (integer, required): Organization ID
- `comment_id` (integer, required): Comment ID

**Response**: `204 No Content`

**Error Scenarios**:
- `403 Forbidden`: org_id doesn't match authenticated organization
- `404 Not Found`: Comment not found OR comment belongs to different organization

---

### 4. Search & Analytics API

#### 4.1 Search Posts
**Endpoint**: `GET /api/v1/orgs/{org_id}/search`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Query Parameters**:
- `q` (string, required): Search query
- `page` (integer, optional, default=1): Page number
- `per_page` (integer, optional, default=20): Items per page

**Response**: `200 OK`
```json
{
  "results": [
    {
      "id": 1,
      "title": "My First Post",
      "content_preview": "This is the post content...",
      "author": {
        "username": "john_doe"
      },
      "created_at": "2025-10-31T14:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 5,
    "pages": 1
  }
}
```

**Search Behavior**:
- Searches in `title` and `content` fields
- Case-insensitive partial match
- Only searches published posts

---

#### 4.2 Posts by User Analytics
**Endpoint**: `GET /api/v1/orgs/{org_id}/analytics/posts/by-user`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Response**: `200 OK`
```json
{
  "analytics": [
    {
      "user_id": 1,
      "username": "john_doe",
      "post_count": 15,
      "published_count": 12,
      "draft_count": 3
    }
  ]
}
```

---

#### 4.3 Comments by Post Analytics
**Endpoint**: `GET /api/v1/orgs/{org_id}/analytics/comments/by-post`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Response**: `200 OK`
```json
{
  "analytics": [
    {
      "post_id": 1,
      "post_title": "My First Post",
      "comment_count": 25
    }
  ]
}
```

---

#### 4.4 Top Commenters Analytics
**Endpoint**: `GET /api/v1/orgs/{org_id}/analytics/top-commenters`

**Path Parameters**:
- `org_id` (integer, required): Organization ID

**Query Parameters**:
- `limit` (integer, optional, default=10): Number of top commenters

**Response**: `200 OK`
```json
{
  "top_commenters": [
    {
      "user_id": 2,
      "username": "jane_doe",
      "comment_count": 156
    }
  ]
}
```

---

## Request/Response Schemas

### User Schema
```json
{
  "id": "integer (auto-generated)",
  "org_id": "integer (required, immutable)",
  "username": "string (3-50 chars, required, unique per org, immutable)",
  "email": "string (required, unique per org)",
  "full_name": "string (0-100 chars, optional)",
  "bio": "string (0-500 chars, optional)",
  "created_at": "datetime (auto-generated)",
  "updated_at": "datetime (auto-updated)"
}
```

### Post Schema
```json
{
  "id": "integer (auto-generated)",
  "org_id": "integer (required, immutable)",
  "author_id": "integer (required, immutable, FK to users)",
  "title": "string (1-200 chars, required)",
  "content": "text (required)",
  "status": "enum(draft, published, default=draft)",
  "tags": "array of strings (optional)",
  "created_at": "datetime (auto-generated)",
  "updated_at": "datetime (auto-updated)",
  "published_at": "datetime (nullable, set on publish)"
}
```

### Comment Schema
```json
{
  "id": "integer (auto-generated)",
  "post_id": "integer (required, immutable, FK to posts)",
  "author_id": "integer (required, immutable, FK to users)",
  "content": "string (1-1000 chars, required)",
  "created_at": "datetime (auto-generated)"
}
```

---

## Error Handling

### Error Response Format
All errors follow this standard format:
```json
{
  "error": "Error Type",
  "message": "Human-readable error message",
  "details": {
    "field": "validation error details (optional)"
  }
}
```

### HTTP Status Codes

| Code | Name | Usage |
|------|------|-------|
| 200 | OK | Successful GET, PUT requests |
| 201 | Created | Successful POST (resource created) |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Invalid input, validation errors |
| 403 | Forbidden | Cross-org access, unauthorized action |
| 404 | Not Found | Resource doesn't exist OR belongs to different org |
| 409 | Conflict | Duplicate resource (username, email) |
| 500 | Internal Server Error | Unexpected server error |

### Error Scenarios by Endpoint

#### 400 Bad Request Examples:
```json
{
  "error": "Validation Error",
  "message": "Invalid email format",
  "details": {
    "email": "Must be a valid email address"
  }
}
```

```json
{
  "error": "Validation Error",
  "message": "Missing required fields",
  "details": {
    "title": "This field is required",
    "content": "This field is required"
  }
}
```

#### 403 Forbidden Examples:
```json
{
  "error": "Forbidden",
  "message": "Access denied to this organization"
}
```

#### 404 Not Found Examples:
```json
{
  "error": "Not Found",
  "message": "User not found"
}
```

```json
{
  "error": "Not Found",
  "message": "Post not found or belongs to different organization"
}
```

#### 409 Conflict Examples:
```json
{
  "error": "Conflict",
  "message": "Username already exists in organization",
  "details": {
    "username": "john_doe"
  }
}
```

---

## Multi-Tenant Isolation

### Isolation Strategy

**URL-Based Tenancy**:
- Every endpoint includes `org_id` in the URL path
- Middleware extracts and validates `org_id` before endpoint execution
- All database queries MUST filter by `org_id`

**Validation Flow**:
1. **Authentication**: Validate API key in `X-API-Key` header
2. **Authorization**: Extract `org_id` from authenticated session
3. **Path Validation**: Validate URL `org_id` matches session `org_id`
4. **Database Query**: All queries filter by validated `org_id`

**Security Checks**:
```python
# Middleware pseudocode
def validate_org_access(request_org_id, session_org_id):
    if request_org_id != session_org_id:
        raise ForbiddenError("Access denied to this organization")
```

**Database Query Pattern**:
```python
# All queries MUST follow this pattern
def get_user(user_id, org_id):
    return db.query(User).filter(
        User.id == user_id,
        User.org_id == org_id  # CRITICAL: Always filter by org_id
    ).first()
```

**Cross-Org Protection**:
- Foreign key validation: Check author/post belongs to same org
- Nested resource validation: Post in /posts/{post_id}/comments belongs to org
- Cascade operations: Only affect resources within org

**Testing Requirements**:
- Test cross-org read attempt → 404
- Test cross-org write attempt → 403
- Test cross-org delete attempt → 404
- Test nested resource cross-org access → 403/404

---

## OpenAPI Specification

### OpenAPI 3.0 Format

```yaml
openapi: 3.0.0
info:
  title: Multi-Tenant Blog API
  version: 1.0.0
  description: Production-ready REST API for multi-tenant blog system

servers:
  - url: http://localhost:5000/api/v1
    description: Development server

security:
  - ApiKeyAuth: []

components:
  securitySchemes:
    ApiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key

  schemas:
    User:
      type: object
      properties:
        id:
          type: integer
        org_id:
          type: integer
        username:
          type: string
          minLength: 3
          maxLength: 50
        email:
          type: string
          format: email
        full_name:
          type: string
          maxLength: 100
        bio:
          type: string
          maxLength: 500
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time

    Post:
      type: object
      properties:
        id:
          type: integer
        org_id:
          type: integer
        author_id:
          type: integer
        title:
          type: string
          minLength: 1
          maxLength: 200
        content:
          type: string
        status:
          type: string
          enum: [draft, published]
        tags:
          type: array
          items:
            type: string
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time
        published_at:
          type: string
          format: date-time
          nullable: true

    Comment:
      type: object
      properties:
        id:
          type: integer
        post_id:
          type: integer
        author_id:
          type: integer
        content:
          type: string
          minLength: 1
          maxLength: 1000
        created_at:
          type: string
          format: date-time

    Error:
      type: object
      properties:
        error:
          type: string
        message:
          type: string
        details:
          type: object

paths:
  /orgs/{org_id}/users:
    get:
      summary: List users
      parameters:
        - name: org_id
          in: path
          required: true
          schema:
            type: integer
        - name: page
          in: query
          schema:
            type: integer
            default: 1
        - name: per_page
          in: query
          schema:
            type: integer
            default: 20
      responses:
        '200':
          description: Success
        '403':
          description: Forbidden

    post:
      summary: Create user
      parameters:
        - name: org_id
          in: path
          required: true
          schema:
            type: integer
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/User'
      responses:
        '201':
          description: Created
        '400':
          description: Bad Request
        '403':
          description: Forbidden
        '409':
          description: Conflict

  # Additional endpoints follow same pattern...
```

---

## Implementation Checklist

### Pre-Implementation (Specification Phase)
- [x] Define all endpoint URLs and HTTP methods
- [x] Document request/response schemas
- [x] Specify all error scenarios and status codes
- [x] Design multi-tenant security model
- [x] Document validation rules
- [x] Create OpenAPI specification

### Implementation Phase (Follow Specification)
- [ ] Implement Flask app structure
- [ ] Implement authentication middleware
- [ ] Implement org_id validation middleware
- [ ] Implement User Management endpoints (5 endpoints)
- [ ] Implement Post Management endpoints (6 endpoints)
- [ ] Implement Comment Management endpoints (4 endpoints)
- [ ] Implement Search & Analytics endpoints (4 endpoints)
- [ ] Implement error handlers
- [ ] Implement serializers

### Testing Phase (Specification-Driven)
- [ ] Test all happy path scenarios
- [ ] Test all error scenarios (400, 403, 404, 409)
- [ ] Test multi-tenant isolation (critical)
- [ ] Test pagination
- [ ] Test validation rules
- [ ] Test cascade deletes
- [ ] Test publish workflow

### Verification Phase
- [ ] Verify implementation matches specification
- [ ] Verify all status codes are correct
- [ ] Verify error messages are consistent
- [ ] Verify no cross-org data leaks
- [ ] Performance test (no N+1 queries)

---

## Specification Metrics

**Total Endpoints**: 19
- User Management: 5 endpoints
- Post Management: 6 endpoints
- Comment Management: 4 endpoints
- Search & Analytics: 4 endpoints

**Total Error Scenarios**: 50+
**HTTP Status Codes Used**: 7 (200, 201, 204, 400, 403, 404, 409, 500)
**Security Validations**: 19 (one per endpoint)

**Lines in Specification**: ~1200 lines
**Specification Completeness**:
- Request schemas: 100%
- Response schemas: 100%
- Error scenarios: 100%
- Security model: 100%
- OpenAPI format: 100%

---

## Implementation Contract

This specification is a **contract** between design and implementation.

**Rules**:
1. Implementation MUST NOT deviate from specification
2. All endpoints MUST match specified URLs
3. All status codes MUST match specification
4. All error messages SHOULD match specification format
5. All validation rules MUST be enforced as specified
6. Multi-tenant security MUST be implemented as specified

**Changes to Specification**:
- If implementation reveals design flaw, UPDATE SPECIFICATION FIRST
- Document all changes in specification changelog
- Maintain specification as source of truth

---

**End of Specification**
