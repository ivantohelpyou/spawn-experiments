# Error Catalog - API Error Handling

**Version**: 1.0
**Date**: November 1, 2025
**Method**: Specification-Driven Development (Method 2)

This document provides a comprehensive catalog of all error scenarios in the Blog API. Every error scenario is documented with its trigger, database behavior, HTTP response, and example JSON response.

---

## Table of Contents

1. [Error Response Format](#error-response-format)
2. [Database Constraint Violations](#database-constraint-violations)
3. [Validation Errors](#validation-errors)
4. [Resource Not Found Errors](#resource-not-found-errors)
5. [Multi-Tenant Security Errors](#multi-tenant-security-errors)
6. [Business Rule Violations](#business-rule-violations)
7. [Transaction Rollback Errors](#transaction-rollback-errors)
8. [HTTP Protocol Errors](#http-protocol-errors)
9. [Error Handling Flowchart](#error-handling-flowchart)

---

## Error Response Format

All errors follow a consistent JSON response format:

```json
{
  "error": {
    "type": "ErrorTypeName",
    "message": "Human-readable error description",
    "status_code": 400,
    "fields": {
      "field_name": ["Error message for this field"],
      "another_field": ["Error message"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "uuid-v4-here"
  }
}
```

**Field Descriptions**:
- `type`: Error class name (e.g., ValidationError, NotFoundError)
- `message`: High-level error summary
- `status_code`: HTTP status code (matches response status)
- `fields`: Optional field-specific errors (for validation failures)
- `timestamp`: ISO 8601 UTC timestamp
- `request_id`: UUID v4 for request tracking

---

## Database Constraint Violations

### 1. Unique Constraint Violations (HTTP 409 Conflict)

#### 1.1 Duplicate Username

**Scenario**: Creating user with existing username
**Trigger**: `POST /orgs/{org_id}/users` with duplicate username
**Database Error**: `IntegrityError: UNIQUE constraint failed: users.username`
**HTTP Status**: 409 Conflict

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "johndoe",
  "email": "john2@example.com",
  "full_name": "John Doe 2"
}
```

**Response**:
```json
{
  "error": {
    "type": "ConflictError",
    "message": "Username already exists",
    "status_code": 409,
    "fields": {
      "username": ["Username 'johndoe' is already taken"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  }
}
```

#### 1.2 Duplicate Email

**Scenario**: Creating user with existing email
**Trigger**: `POST /orgs/{org_id}/users` with duplicate email
**Database Error**: `IntegrityError: UNIQUE constraint failed: users.email`
**HTTP Status**: 409 Conflict

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "newuser",
  "email": "existing@example.com",
  "full_name": "New User"
}
```

**Response**:
```json
{
  "error": {
    "type": "ConflictError",
    "message": "Email already exists",
    "status_code": 409,
    "fields": {
      "email": ["Email 'existing@example.com' is already registered"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "b2c3d4e5-f6g7-8901-bcde-f12345678901"
  }
}
```

#### 1.3 Duplicate Post Slug

**Scenario**: Creating post with existing slug
**Trigger**: `POST /orgs/{org_id}/posts` with duplicate slug
**Database Error**: `IntegrityError: UNIQUE constraint failed: posts.slug`
**HTTP Status**: 409 Conflict

**Example Request**:
```json
POST /orgs/1/posts
{
  "title": "My Post",
  "slug": "existing-slug",
  "content": "Post content",
  "author_id": 1
}
```

**Response**:
```json
{
  "error": {
    "type": "ConflictError",
    "message": "Post slug already exists",
    "status_code": 409,
    "fields": {
      "slug": ["Slug 'existing-slug' is already in use"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "c3d4e5f6-g7h8-9012-cdef-123456789012"
  }
}
```

#### 1.4 Duplicate Tag Name

**Scenario**: Creating tag with existing name
**Trigger**: `POST /orgs/{org_id}/tags` with duplicate name
**Database Error**: `IntegrityError: UNIQUE constraint failed: tags.name`
**HTTP Status**: 409 Conflict

**Example Request**:
```json
POST /orgs/1/tags
{
  "name": "python",
  "description": "Python programming"
}
```

**Response**:
```json
{
  "error": {
    "type": "ConflictError",
    "message": "Tag name already exists",
    "status_code": 409,
    "fields": {
      "name": ["Tag 'python' already exists"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "d4e5f6g7-h8i9-0123-defg-234567890123"
  }
}
```

---

### 2. Foreign Key Constraint Violations (HTTP 400 Bad Request)

#### 2.1 Invalid Author ID in Post Creation

**Scenario**: Creating post with non-existent author
**Trigger**: `POST /orgs/{org_id}/posts` with invalid author_id
**Database Error**: `IntegrityError: FOREIGN KEY constraint failed`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/posts
{
  "title": "My Post",
  "content": "Content",
  "author_id": 999999
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid foreign key reference",
    "status_code": 400,
    "fields": {
      "author_id": ["Author with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "e5f6g7h8-i9j0-1234-efgh-345678901234"
  }
}
```

#### 2.2 Invalid Post ID in Comment Creation

**Scenario**: Creating comment on non-existent post
**Trigger**: `POST /orgs/{org_id}/comments` with invalid post_id
**Database Error**: `IntegrityError: FOREIGN KEY constraint failed`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/comments
{
  "post_id": 999999,
  "author_id": 1,
  "content": "Great post!"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid foreign key reference",
    "status_code": 400,
    "fields": {
      "post_id": ["Post with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "f6g7h8i9-j0k1-2345-fghi-456789012345"
  }
}
```

#### 2.3 Invalid Author ID in Comment Creation

**Scenario**: Creating comment with non-existent author
**Trigger**: `POST /orgs/{org_id}/comments` with invalid author_id
**Database Error**: `IntegrityError: FOREIGN KEY constraint failed`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/comments
{
  "post_id": 1,
  "author_id": 999999,
  "content": "Great post!"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid foreign key reference",
    "status_code": 400,
    "fields": {
      "author_id": ["Author with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "g7h8i9j0-k1l2-3456-ghij-567890123456"
  }
}
```

#### 2.4 Invalid Post ID in Post-Tag Association

**Scenario**: Adding tag to non-existent post
**Trigger**: `POST /orgs/{org_id}/posts/{post_id}/tags` with invalid post_id
**Database Error**: `IntegrityError: FOREIGN KEY constraint failed`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid foreign key reference",
    "status_code": 400,
    "fields": {
      "post_id": ["Post with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "h8i9j0k1-l2m3-4567-hijk-678901234567"
  }
}
```

#### 2.5 Invalid Tag ID in Post-Tag Association

**Scenario**: Adding non-existent tag to post
**Trigger**: `POST /orgs/{org_id}/posts/{post_id}/tags` with invalid tag_id
**Database Error**: `IntegrityError: FOREIGN KEY constraint failed`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid foreign key reference",
    "status_code": 400,
    "fields": {
      "tag_id": ["Tag with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "i9j0k1l2-m3n4-5678-ijkl-789012345678"
  }
}
```

---

### 3. Check Constraint Violations (HTTP 400 Bad Request)

#### 3.1 Invalid Username Format

**Scenario**: Username contains uppercase or special characters
**Trigger**: `POST /orgs/{org_id}/users` with invalid username
**Database Error**: `IntegrityError: CHECK constraint failed: check_username_format`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "John-Doe!",
  "email": "john@example.com"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Username format validation failed",
    "status_code": 400,
    "fields": {
      "username": ["Username must contain only lowercase letters, numbers, and underscores"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "j0k1l2m3-n4o5-6789-jklm-890123456789"
  }
}
```

#### 3.2 Invalid Email Format

**Scenario**: Email doesn't match basic email pattern
**Trigger**: `POST /orgs/{org_id}/users` with invalid email
**Database Error**: `IntegrityError: CHECK constraint failed: check_email_format`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "johndoe",
  "email": "notanemail"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Email format validation failed",
    "status_code": 400,
    "fields": {
      "email": ["Email must be in valid format (e.g., user@domain.com)"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "k1l2m3n4-o5p6-7890-klmn-901234567890"
  }
}
```

#### 3.3 Invalid Post Slug Format

**Scenario**: Slug contains uppercase or invalid characters
**Trigger**: `POST /orgs/{org_id}/posts` with invalid slug
**Database Error**: `IntegrityError: CHECK constraint failed: check_slug_format`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/posts
{
  "title": "My Post",
  "slug": "My-Post-With-CAPS",
  "content": "Content",
  "author_id": 1
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Slug format validation failed",
    "status_code": 400,
    "fields": {
      "slug": ["Slug must contain only lowercase letters, numbers, and hyphens"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "l2m3n4o5-p6q7-8901-lmno-012345678901"
  }
}
```

#### 3.4 Negative View Count

**Scenario**: Setting negative view count on post
**Trigger**: `PATCH /orgs/{org_id}/posts/{id}` with negative view_count
**Database Error**: `IntegrityError: CHECK constraint failed: check_view_count_positive`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
PATCH /orgs/1/posts/1
{
  "view_count": -5
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "View count validation failed",
    "status_code": 400,
    "fields": {
      "view_count": ["View count must be zero or positive"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "m3n4o5p6-q7r8-9012-mnop-123456789012"
  }
}
```

#### 3.5 Invalid Comment Status

**Scenario**: Comment status not in valid values
**Trigger**: `POST /orgs/{org_id}/comments` with invalid status
**Database Error**: `IntegrityError: CHECK constraint failed: check_comment_status`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/comments
{
  "post_id": 1,
  "author_id": 1,
  "content": "Comment",
  "status": "invalid_status"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Comment status validation failed",
    "status_code": 400,
    "fields": {
      "status": ["Status must be one of: pending, approved, spam"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "n4o5p6q7-r8s9-0123-nopq-234567890123"
  }
}
```

#### 3.6 Invalid Tag Name Format

**Scenario**: Tag name contains invalid characters
**Trigger**: `POST /orgs/{org_id}/tags` with invalid name
**Database Error**: `IntegrityError: CHECK constraint failed: check_tag_name_format`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/tags
{
  "name": "Invalid Tag!",
  "description": "Description"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Tag name format validation failed",
    "status_code": 400,
    "fields": {
      "name": ["Tag name must contain only lowercase letters, numbers, and hyphens"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "o5p6q7r8-s9t0-1234-opqr-345678901234"
  }
}
```

---

### 4. Not Null Constraint Violations (HTTP 400 Bad Request)

#### 4.1 Missing Username

**Scenario**: Creating user without username
**Trigger**: `POST /orgs/{org_id}/users` without username
**Database Error**: `IntegrityError: NOT NULL constraint failed: users.username`
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/users
{
  "email": "user@example.com"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Missing required field",
    "status_code": 400,
    "fields": {
      "username": ["Username is required"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "p6q7r8s9-t0u1-2345-pqrs-456789012345"
  }
}
```

#### 4.2 Missing Email

**Scenario**: Creating user without email
**Trigger**: `POST /orgs/{org_id}/users` without email
**Database Error**: `IntegrityError: NOT NULL constraint failed: users.email`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Missing required field",
    "status_code": 400,
    "fields": {
      "email": ["Email is required"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "q7r8s9t0-u1v2-3456-qrst-567890123456"
  }
}
```

#### 4.3 Missing Post Title

**Scenario**: Creating post without title
**Trigger**: `POST /orgs/{org_id}/posts` without title
**Database Error**: `IntegrityError: NOT NULL constraint failed: posts.title`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Missing required field",
    "status_code": 400,
    "fields": {
      "title": ["Title is required"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "r8s9t0u1-v2w3-4567-rstu-678901234567"
  }
}
```

#### 4.4 Missing Post Content

**Scenario**: Creating post without content
**Trigger**: `POST /orgs/{org_id}/posts` without content
**Database Error**: `IntegrityError: NOT NULL constraint failed: posts.content`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Missing required field",
    "status_code": 400,
    "fields": {
      "content": ["Content is required"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "s9t0u1v2-w3x4-5678-stuv-789012345678"
  }
}
```

#### 4.5 Missing Comment Content

**Scenario**: Creating comment without content
**Trigger**: `POST /orgs/{org_id}/comments` without content
**Database Error**: `IntegrityError: NOT NULL constraint failed: comments.content`
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Missing required field",
    "status_code": 400,
    "fields": {
      "content": ["Content is required"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "t0u1v2w3-x4y5-6789-tuvw-890123456789"
  }
}
```

---

## Validation Errors

### 5. Pre-Database Format Validation (HTTP 400 Bad Request)

#### 5.1 Username Too Short

**Scenario**: Username less than 3 characters
**Trigger**: `POST /orgs/{org_id}/users` with short username
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "ab",
  "email": "user@example.com"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "username": ["Username must be at least 3 characters long"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "u1v2w3x4-y5z6-7890-uvwx-901234567890"
  }
}
```

#### 5.2 Username Too Long

**Scenario**: Username more than 50 characters
**Trigger**: `POST /orgs/{org_id}/users` with long username
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "username": ["Username must not exceed 50 characters"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "v2w3x4y5-z6a7-8901-vwxy-012345678901"
  }
}
```

#### 5.3 Email Format Invalid (Pre-Database)

**Scenario**: Email fails application validation before database
**Trigger**: `POST /orgs/{org_id}/users` with malformed email
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/users
{
  "username": "johndoe",
  "email": "invalid-email"
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "email": ["Invalid email format"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "w3x4y5z6-a7b8-9012-wxyz-123456789012"
  }
}
```

#### 5.4 Post Title Too Long

**Scenario**: Post title exceeds 200 characters
**Trigger**: `POST /orgs/{org_id}/posts` with long title
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "title": ["Title must not exceed 200 characters"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "x4y5z6a7-b8c9-0123-xyza-234567890123"
  }
}
```

#### 5.5 Post Title Empty (After Trim)

**Scenario**: Post title is only whitespace
**Trigger**: `POST /orgs/{org_id}/posts` with whitespace-only title
**HTTP Status**: 400 Bad Request

**Example Request**:
```json
POST /orgs/1/posts
{
  "title": "   ",
  "content": "Content",
  "author_id": 1
}
```

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "title": ["Title cannot be empty"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "y5z6a7b8-c9d0-1234-yzab-345678901234"
  }
}
```

#### 5.6 Comment Content Too Short

**Scenario**: Comment content less than 1 character
**Trigger**: `POST /orgs/{org_id}/comments` with empty content
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "fields": {
      "content": ["Comment content must not be empty"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "z6a7b8c9-d0e1-2345-zabc-456789012345"
  }
}
```

#### 5.7 Invalid JSON Request Body

**Scenario**: Malformed JSON in request
**Trigger**: Any endpoint with invalid JSON
**HTTP Status**: 400 Bad Request

**Response**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Invalid JSON in request body",
    "status_code": 400,
    "fields": {},
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "a7b8c9d0-e1f2-3456-abcd-567890123456"
  }
}
```

---

### 6. Business Rule Violations (HTTP 422 Unprocessable Entity)

#### 6.1 Cannot Publish Empty Post

**Scenario**: Attempting to publish post without content
**Trigger**: `POST /orgs/{org_id}/posts/{id}/publish` on empty post
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Cannot publish post without content",
    "status_code": 422,
    "fields": {
      "status": ["Post must have content before publishing"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "b8c9d0e1-f2g3-4567-bcde-678901234567"
  }
}
```

#### 6.2 Cannot Comment on Draft Post

**Scenario**: Creating comment on unpublished post
**Trigger**: `POST /orgs/{org_id}/comments` on draft post
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Cannot comment on draft post",
    "status_code": 422,
    "fields": {
      "post_id": ["Post must be published before accepting comments"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "c9d0e1f2-g3h4-5678-cdef-789012345678"
  }
}
```

#### 6.3 Cannot Delete Post with Comments

**Scenario**: Deleting post that has comments
**Trigger**: `DELETE /orgs/{org_id}/posts/{id}` on post with comments
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Cannot delete post with existing comments",
    "status_code": 422,
    "fields": {
      "comments": ["Post has 5 comments. Delete comments first or use force=true"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "d0e1f2g3-h4i5-6789-defg-890123456789"
  }
}
```

#### 6.4 Cannot Re-Publish Already Published Post

**Scenario**: Publishing already published post
**Trigger**: `POST /orgs/{org_id}/posts/{id}/publish` on published post
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Post is already published",
    "status_code": 422,
    "fields": {
      "status": ["Post was published on 2025-10-15T10:30:00Z"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "e1f2g3h4-i5j6-7890-efgh-901234567890"
  }
}
```

#### 6.5 Cannot Delete User with Published Posts

**Scenario**: Deleting user who has published posts
**Trigger**: `DELETE /orgs/{org_id}/users/{id}` on user with posts
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Cannot delete user with existing posts",
    "status_code": 422,
    "fields": {
      "posts": ["User has 10 published posts. Reassign or delete posts first"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "f2g3h4i5-j6k7-8901-fghi-012345678901"
  }
}
```

#### 6.6 Cannot Delete User with Comments

**Scenario**: Deleting user who has comments
**Trigger**: `DELETE /orgs/{org_id}/users/{id}` on user with comments
**HTTP Status**: 422 Unprocessable Entity

**Response**:
```json
{
  "error": {
    "type": "UnprocessableEntityError",
    "message": "Cannot delete user with existing comments",
    "status_code": 422,
    "fields": {
      "comments": ["User has 25 comments. Delete comments first"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "g3h4i5j6-k7l8-9012-ghij-123456789012"
  }
}
```

---

## Resource Not Found Errors

### 7. 404 Not Found Errors (HTTP 404 Not Found)

#### 7.1 User Not Found

**Scenario**: Requesting non-existent user
**Trigger**: `GET /orgs/{org_id}/users/{id}` with invalid ID
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "User not found",
    "status_code": 404,
    "fields": {
      "user_id": ["User with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "h4i5j6k7-l8m9-0123-hijk-234567890123"
  }
}
```

#### 7.2 Post Not Found

**Scenario**: Requesting non-existent post
**Trigger**: `GET /orgs/{org_id}/posts/{id}` with invalid ID
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "Post not found",
    "status_code": 404,
    "fields": {
      "post_id": ["Post with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "i5j6k7l8-m9n0-1234-ijkl-345678901234"
  }
}
```

#### 7.3 Comment Not Found

**Scenario**: Requesting non-existent comment
**Trigger**: `GET /orgs/{org_id}/comments/{id}` with invalid ID
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "Comment not found",
    "status_code": 404,
    "fields": {
      "comment_id": ["Comment with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "j6k7l8m9-n0o1-2345-jklm-456789012345"
  }
}
```

#### 7.4 Tag Not Found

**Scenario**: Requesting non-existent tag
**Trigger**: `GET /orgs/{org_id}/tags/{id}` with invalid ID
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "Tag not found",
    "status_code": 404,
    "fields": {
      "tag_id": ["Tag with ID 999999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "k7l8m9n0-o1p2-3456-klmn-567890123456"
  }
}
```

#### 7.5 Invalid Endpoint (Route Not Found)

**Scenario**: Accessing non-existent API endpoint
**Trigger**: `GET /orgs/{org_id}/invalid-endpoint`
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "Endpoint not found",
    "status_code": 404,
    "fields": {},
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "l8m9n0o1-p2q3-4567-lmno-678901234567"
  }
}
```

---

## Multi-Tenant Security Errors

### 8. Cross-Organization Access Violations

#### 8.1 User in Different Organization (404, Not 403)

**Scenario**: Accessing user from different org (security: return 404)
**Trigger**: `GET /orgs/1/users/999` where user exists in org 2
**HTTP Status**: 404 Not Found (prevents information leakage)

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "User not found",
    "status_code": 404,
    "fields": {
      "user_id": ["User with ID 999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "m9n0o1p2-q3r4-5678-mnop-789012345678"
  }
}
```

#### 8.2 Post in Different Organization (404, Not 403)

**Scenario**: Accessing post from different org
**Trigger**: `GET /orgs/1/posts/999` where post exists in org 2
**HTTP Status**: 404 Not Found

**Response**:
```json
{
  "error": {
    "type": "NotFoundError",
    "message": "Post not found",
    "status_code": 404,
    "fields": {
      "post_id": ["Post with ID 999 does not exist"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "n0o1p2q3-r4s5-6789-nopq-890123456789"
  }
}
```

#### 8.3 Org ID Mismatch in Header vs Path (403 Forbidden)

**Scenario**: Request with org_id header different from path
**Trigger**: Header `X-Org-ID: 2` with path `/orgs/1/users`
**HTTP Status**: 403 Forbidden

**Response**:
```json
{
  "error": {
    "type": "ForbiddenError",
    "message": "Organization ID mismatch",
    "status_code": 403,
    "fields": {
      "org_id": ["Header org_id (2) does not match path org_id (1)"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "o1p2q3r4-s5t6-7890-opqr-901234567890"
  }
}
```

#### 8.4 Creating Resource in Different Organization

**Scenario**: Creating user with org_id different from path
**Trigger**: `POST /orgs/1/users` with body `{"org_id": 2, ...}`
**HTTP Status**: 403 Forbidden

**Response**:
```json
{
  "error": {
    "type": "ForbiddenError",
    "message": "Cannot create resource in different organization",
    "status_code": 403,
    "fields": {
      "org_id": ["Cannot create resource in organization 2 while accessing org 1"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "p2q3r4s5-t6u7-8901-pqrs-012345678901"
  }
}
```

---

## Transaction Rollback Errors

### 9. Atomic Operation Failures (HTTP 500 Internal Server Error)

#### 9.1 Transaction Rollback - Generic

**Scenario**: Any operation fails midway through transaction
**Trigger**: Database error during multi-step operation
**HTTP Status**: 500 Internal Server Error

**Response**:
```json
{
  "error": {
    "type": "InternalServerError",
    "message": "Operation failed and was rolled back",
    "status_code": 500,
    "fields": {
      "transaction": ["Database transaction was rolled back due to error"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "q3r4s5t6-u7v8-9012-qrst-123456789012"
  }
}
```

#### 9.2 Concurrent Modification Conflict (409 Conflict)

**Scenario**: Two requests try to modify same resource simultaneously
**Trigger**: Optimistic locking failure
**HTTP Status**: 409 Conflict

**Response**:
```json
{
  "error": {
    "type": "ConflictError",
    "message": "Resource was modified by another request",
    "status_code": 409,
    "fields": {
      "version": ["Resource version mismatch. Please refresh and try again"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "r4s5t6u7-v8w9-0123-rstu-234567890123"
  }
}
```

#### 9.3 Database Connection Lost

**Scenario**: Database becomes unavailable mid-operation
**Trigger**: Database connection error
**HTTP Status**: 500 Internal Server Error

**Response**:
```json
{
  "error": {
    "type": "InternalServerError",
    "message": "Database connection lost",
    "status_code": 500,
    "fields": {
      "database": ["Unable to connect to database. Please try again"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "s5t6u7v8-w9x0-1234-stuv-345678901234"
  }
}
```

---

## HTTP Protocol Errors

### 10. HTTP Method and Protocol Errors

#### 10.1 Method Not Allowed (405)

**Scenario**: Using wrong HTTP method on endpoint
**Trigger**: `PUT /orgs/{org_id}/users` (only POST supported)
**HTTP Status**: 405 Method Not Allowed

**Response**:
```json
{
  "error": {
    "type": "MethodNotAllowedError",
    "message": "Method not allowed",
    "status_code": 405,
    "fields": {
      "method": ["PUT not allowed on this endpoint. Allowed: POST, GET"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "t6u7v8w9-x0y1-2345-tuvw-456789012345"
  }
}
```

#### 10.2 Unsupported Media Type (415)

**Scenario**: Sending non-JSON content type
**Trigger**: Request with `Content-Type: text/plain`
**HTTP Status**: 415 Unsupported Media Type

**Response**:
```json
{
  "error": {
    "type": "UnsupportedMediaTypeError",
    "message": "Unsupported media type",
    "status_code": 415,
    "fields": {
      "content_type": ["Only application/json is supported"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "u7v8w9x0-y1z2-3456-uvwx-567890123456"
  }
}
```

#### 10.3 Request Timeout (408)

**Scenario**: Request takes too long to complete
**Trigger**: Long-running query exceeds timeout
**HTTP Status**: 408 Request Timeout

**Response**:
```json
{
  "error": {
    "type": "RequestTimeoutError",
    "message": "Request timeout",
    "status_code": 408,
    "fields": {
      "timeout": ["Request exceeded maximum allowed time (30 seconds)"]
    },
    "timestamp": "2025-11-01T10:30:00.000Z",
    "request_id": "v8w9x0y1-z2a3-4567-vwxy-678901234567"
  }
}
```

---

## Error Handling Flowchart

```
┌─────────────────────────────────────┐
│     Incoming API Request            │
└──────────────┬──────────────────────┘
               │
               ▼
      ┌────────────────┐
      │  Parse Request │
      └────────┬───────┘
               │
               ├──── [Invalid JSON] ──────────► ValidationError (400)
               │
               ▼
      ┌────────────────┐
      │  Validate Path │
      └────────┬───────┘
               │
               ├──── [Route Not Found] ───────► NotFoundError (404)
               ├──── [Method Not Allowed] ────► MethodNotAllowedError (405)
               │
               ▼
      ┌────────────────┐
      │ Multi-Tenant   │
      │ Security Check │
      └────────┬───────┘
               │
               ├──── [Org Mismatch] ──────────► ForbiddenError (403)
               │
               ▼
      ┌────────────────┐
      │ Pre-Database   │
      │ Validation     │
      └────────┬───────┘
               │
               ├──── [Format Error] ──────────► ValidationError (400)
               ├──── [Length Error] ──────────► ValidationError (400)
               ├──── [Type Error] ────────────► ValidationError (400)
               │
               ▼
      ┌────────────────┐
      │ Business Rule  │
      │ Validation     │
      └────────┬───────┘
               │
               ├──── [Rule Violation] ────────► UnprocessableEntityError (422)
               │
               ▼
      ┌────────────────┐
      │ Database       │
      │ Operation      │
      └────────┬───────┘
               │
               ├──── [UNIQUE Violation] ──────► ConflictError (409)
               ├──── [FOREIGN KEY Error] ─────► ValidationError (400)
               ├──── [CHECK Error] ───────────► ValidationError (400)
               ├──── [NOT NULL Error] ────────► ValidationError (400)
               ├──── [Connection Lost] ───────► InternalServerError (500)
               │
               ▼
      ┌────────────────┐
      │ Resource Check │
      └────────┬───────┘
               │
               ├──── [Not Found] ─────────────► NotFoundError (404)
               ├──── [Cross-Org Access] ──────► NotFoundError (404) [Security]
               │
               ▼
      ┌────────────────┐
      │ Success        │
      │ Response       │
      └────────────────┘
          (200-201)
```

---

## Error Coverage Matrix

| Category | Error Type | Count | HTTP Status |
|----------|-----------|-------|-------------|
| **Unique Constraints** | Duplicate username, email, slug, tag | 4 | 409 |
| **Foreign Keys** | Invalid author_id, post_id, tag_id | 5 | 400 |
| **Check Constraints** | Format violations (username, email, slug, etc.) | 6 | 400 |
| **Not Null** | Missing required fields | 5 | 400 |
| **Format Validation** | Length, format, type errors | 7 | 400 |
| **Business Rules** | Cannot publish empty, cannot delete with refs | 6 | 422 |
| **Not Found** | User, post, comment, tag, endpoint not found | 5 | 404 |
| **Multi-Tenant** | Cross-org access, org mismatch | 4 | 403/404 |
| **Transactions** | Rollback, concurrent modification, connection | 3 | 409/500 |
| **HTTP Protocol** | Method not allowed, media type, timeout | 3 | 405/408/415 |
| **TOTAL** | | **52** | |

---

## Implementation Checklist

### Error Classes (errors.py)
- [ ] APIError base class
- [ ] ValidationError (400)
- [ ] NotFoundError (404)
- [ ] ConflictError (409)
- [ ] ForbiddenError (403)
- [ ] UnprocessableEntityError (422)
- [ ] InternalServerError (500)
- [ ] MethodNotAllowedError (405)
- [ ] UnsupportedMediaTypeError (415)
- [ ] RequestTimeoutError (408)

### Error Handlers (app.py)
- [ ] @app.errorhandler(IntegrityError) - Parse and route constraint violations
- [ ] @app.errorhandler(ValidationError) - Application validation errors
- [ ] @app.errorhandler(404) - Not found errors
- [ ] @app.errorhandler(405) - Method not allowed
- [ ] @app.errorhandler(415) - Unsupported media type
- [ ] @app.errorhandler(Exception) - Catch-all for unexpected errors

### Validators (validators.py)
- [ ] validate_email(email) - Email format validation
- [ ] validate_username(username) - Username format and length
- [ ] validate_post_title(title) - Title length and content
- [ ] validate_slug(slug) - Slug format
- [ ] validate_org_access(org_id, resource) - Multi-tenant security
- [ ] extract_constraint_field(error_msg) - Parse constraint name from error

### Resource Updates
- [ ] Users resource - Add comprehensive error handling
- [ ] Posts resource - Add comprehensive error handling
- [ ] Comments resource - Add comprehensive error handling
- [ ] Tags resource - Add comprehensive error handling

### Tests (test_error_handling.py)
- [ ] Test all 52 error scenarios from catalog
- [ ] Verify correct HTTP status codes
- [ ] Verify error response format
- [ ] Verify field-specific error messages
- [ ] Verify request_id generation
- [ ] Verify timestamp format

---

**Total Error Scenarios Documented**: 52
**Expected Test Count**: 52+
**Expected Implementation Time**: 3-4 hours

This catalog drives all implementation and testing for Method 2's specification-driven approach.
