# Experiment 1.811: API Error Handling for Data Integrity

**Date**: November 1, 2025
**Series**: Database-First Architecture (Phase 3: API Layer - Error Boundaries)
**Prerequisite**: Experiments 1.800-1.810 (complete database foundation + REST API)

---

## Objective

Implement comprehensive error handling for a REST API that gracefully handles database constraint violations, validation errors, and edge cases. This tests whether error-focused API development favors specification-driven (Method 2) or test-driven (Method 3) approaches.

**Research Question**: After 1.810 showed Methods 2 AND 3 both achieve 100/100, do error-focused tasks favor specification (enumerate all failures upfront) or TDD (test failure scenarios first)?

---

## Context

**Why this experiment**:
- Error handling is critical for production APIs
- Database constraints generate many error scenarios
- Completes Phase 3 (API Layer) of database-first architecture
- Tests whether comprehensive error documentation (M2) or error-first testing (M3) is superior

**Builds on**:
- **1.800-1.804**: Complete database foundation (models, migrations, seeding, queries, transactions)
- **1.810**: REST API implementation (all 4 methods achieved working APIs)

**Research Context**:
- 1.810 result: Methods 2 AND 3 both achieved 100/100 (tie)
- Hypothesis: Error-focused work might favor one approach over the other
- Method 2 advantage: Can enumerate all error scenarios upfront
- Method 3 advantage: Test-first forces comprehensive error handling

---

## Requirements

### Core Error Handling Categories (100 points total)

#### 1. **Database Constraint Violations** (25 points)

Handle all SQLAlchemy constraint violations gracefully:

**Unique Constraint Violations**:
- Duplicate username: `IntegrityError: UNIQUE constraint failed: users.username`
- Duplicate email: `IntegrityError: UNIQUE constraint failed: users.email`
- Return: `409 Conflict` with descriptive message

**Foreign Key Violations**:
- Invalid author_id in posts: `IntegrityError: FOREIGN KEY constraint failed`
- Invalid post_id in comments: `IntegrityError: FOREIGN KEY constraint failed`
- Return: `400 Bad Request` with field-specific error

**Check Constraint Violations**:
- Invalid email format: `IntegrityError: CHECK constraint failed: valid_email`
- Invalid username format: `IntegrityError: CHECK constraint failed: valid_username`
- Empty post title: `IntegrityError: CHECK constraint failed: title_not_empty`
- Return: `400 Bad Request` with validation details

**Not Null Violations**:
- Missing required fields
- Return: `400 Bad Request` with missing field list

#### 2. **Validation Errors** (20 points)

Handle application-level validation failures:

**Format Validation**:
- Email format validation (before database)
- Username format validation (alphanumeric, 3-50 chars)
- Post title length (1-200 chars)
- Return: `400 Bad Request` with field errors

**Business Rule Validation**:
- Cannot publish empty post
- Cannot comment on draft post
- Cannot delete post with comments (referential integrity)
- Return: `422 Unprocessable Entity` with rule violation

**Multi-Tenant Validation**:
- org_id mismatch (header vs path)
- User attempting to create resource in different org
- Return: `403 Forbidden` with security message

#### 3. **Resource Not Found Errors** (15 points)

Handle missing resources gracefully:

**404 Not Found**:
- User not found: `GET /users/999999`
- Post not found: `GET /posts/999999`
- Comment not found: `GET /comments/999999`
- Return: `404 Not Found` with resource type and ID

**Cross-Org 404**:
- Resource exists but in different org
- Return: `404 Not Found` (not 403 - avoid information leakage)

#### 4. **Transaction Rollback Errors** (20 points)

Handle partial transaction failures:

**Atomic Operation Failures**:
- User creation fails after welcome post created
- Post deletion fails after comments deleted
- All-or-nothing guarantee
- Return: `500 Internal Server Error` with rollback notification

**Concurrent Modification**:
- Optimistic locking conflicts
- Version mismatch errors
- Return: `409 Conflict` with retry suggestion

#### 5. **Error Response Format** (20 points)

Consistent, comprehensive error responses:

**Error Response Schema**:
```json
{
  "error": {
    "type": "ValidationError",
    "message": "User validation failed",
    "status_code": 400,
    "fields": {
      "email": ["Invalid email format"],
      "username": ["Username too short (minimum 3 characters)"]
    },
    "timestamp": "2025-11-01T10:30:00Z",
    "request_id": "uuid-here"
  }
}
```

**Error Types**:
- `ValidationError` (400)
- `NotFoundError` (404)
- `ConflictError` (409)
- `ForbiddenError` (403)
- `UnprocessableEntityError` (422)
- `InternalServerError` (500)

---

## Functional Requirements

### Error Handler Structure

```python
# errors.py - Centralized error handling

from flask import jsonify
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import uuid

class APIError(Exception):
    """Base API error class."""
    status_code = 500

    def __init__(self, message, status_code=None, payload=None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.payload = payload

    def to_dict(self):
        """Convert error to JSON response format."""
        rv = {
            "error": {
                "type": self.__class__.__name__,
                "message": self.message,
                "status_code": self.status_code,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "request_id": str(uuid.uuid4())
            }
        }
        if self.payload:
            rv["error"]["fields"] = self.payload
        return rv

class ValidationError(APIError):
    status_code = 400

class NotFoundError(APIError):
    status_code = 404

class ConflictError(APIError):
    status_code = 409

# ... more error classes

@app.errorhandler(IntegrityError)
def handle_integrity_error(error):
    """Handle SQLAlchemy IntegrityError."""
    # Parse error message to determine type
    error_msg = str(error.orig)

    if "UNIQUE constraint failed" in error_msg:
        # Extract field name from error
        field = extract_field_from_error(error_msg)
        return ConflictError(
            f"Duplicate {field}",
            payload={field: [f"{field.capitalize()} already exists"]}
        ).to_dict(), 409

    elif "FOREIGN KEY constraint failed" in error_msg:
        return ValidationError(
            "Invalid foreign key reference",
            payload={"reference": ["Referenced resource does not exist"]}
        ).to_dict(), 400

    elif "CHECK constraint failed" in error_msg:
        constraint = extract_constraint_from_error(error_msg)
        return ValidationError(
            f"Constraint violation: {constraint}",
            payload={constraint: [f"{constraint} validation failed"]}
        ).to_dict(), 400

    else:
        return InternalServerError("Database error").to_dict(), 500
```

### Resource Example with Error Handling

```python
# resources/users.py

from flask_restful import Resource, reqparse
from errors import ValidationError, NotFoundError, ConflictError

class UserResource(Resource):
    def post(self, org_id):
        """Create user with comprehensive error handling."""
        parser = reqparse.RequestParser()
        parser.add_argument('username', required=True, type=str)
        parser.add_argument('email', required=True, type=str)
        parser.add_argument('full_name', type=str)

        try:
            # Parse request
            args = parser.parse_args()

            # Application-level validation
            if not validate_email(args['email']):
                raise ValidationError(
                    "Invalid email format",
                    payload={"email": ["Email format is invalid"]}
                )

            if not validate_username(args['username']):
                raise ValidationError(
                    "Invalid username",
                    payload={"username": ["Username must be 3-50 alphanumeric characters"]}
                )

            # Create user (may raise IntegrityError)
            user = User(
                org_id=org_id,
                username=args['username'],
                email=args['email'],
                full_name=args.get('full_name')
            )
            session.add(user)
            session.commit()

            return user_to_dict(user), 201

        except ValidationError:
            raise  # Re-raise custom errors

        except IntegrityError as e:
            session.rollback()
            # Will be handled by @app.errorhandler(IntegrityError)
            raise

        except Exception as e:
            session.rollback()
            raise InternalServerError(f"Unexpected error: {str(e)}")
```

---

## Technical Constraints

### Use Existing Foundation

**MUST reuse from previous experiments**:
- **API** (1.810): Use one of the 4 implementations as baseline
  - Recommended: Method 3's API (most efficient, 317 lines)
  - Add error handling on top of existing endpoints
- **Database** (1.800-1.804): All database layer components
- **Models**: Check constraints already defined

**Extend, Don't Rewrite**:
- Keep existing endpoints from 1.810
- Add comprehensive error handling
- Replace simple error handling with robust error boundaries

### Flask Error Handling

- Use Flask `@app.errorhandler()` decorators
- Custom exception classes
- Consistent JSON error responses
- HTTP status code compliance
- Request ID tracking for debugging

### Testing Requirements

- **Error scenario tests** (minimum 30 tests):
  - Constraint violation tests (10 tests)
  - Validation error tests (8 tests)
  - Not found error tests (5 tests)
  - Transaction rollback tests (4 tests)
  - Error response format tests (3 tests)
- **Negative testing focus**: Test failure scenarios, not just success
- **Error message validation**: Verify helpful, specific error messages

---

## Deliverables

### Required Files

1. **`errors.py`** - Centralized error handling classes and handlers
2. **`validators.py`** - Application-level validation functions
3. **`app.py`** - Extended from 1.810 with error handlers
4. **`resources/`** - Updated resources with error handling
5. **`test_error_handling.py`** - Comprehensive error scenario tests
6. **`ERROR_CATALOG.md`** - Documentation of all error scenarios (Method 2)
7. **`README.md`** - Error handling approach documentation
8. **`requirements.txt`** - Dependencies

### Baseline Files (Copy from 1.810)

Choose one method's implementation from 1.810:
- Recommended: Method 3 (most efficient)
- Alternative: Any of the 4 methods

Then extend with comprehensive error handling.

---

## Evaluation Criteria (100 points)

### 1. Constraint Violation Handling (25 points)
- Unique constraints (8 pts)
- Foreign key violations (8 pts)
- Check constraint violations (6 pts)
- Not null violations (3 pts)

### 2. Validation Error Handling (20 points)
- Format validation (7 pts)
- Business rule validation (7 pts)
- Multi-tenant validation (6 pts)

### 3. Resource Not Found Handling (15 points)
- 404 responses (8 pts)
- Cross-org 404 (7 pts - security critical)

### 4. Transaction Rollback Handling (20 points)
- Atomic operation failures (10 pts)
- Rollback verification (10 pts)

### 5. Error Response Quality (20 points)
- Consistent format (7 pts)
- Helpful messages (7 pts)
- Field-specific errors (6 pts)

---

## Success Criteria

✅ **Minimum viable**: All constraint violations return proper status codes with messages
✅ **Production-ready**: + field-specific errors, consistent format, request tracking
✅ **Exceptional**: + error catalog documentation, monitoring integration, error rate tracking

---

## Timeline

**Estimated time**: 3-4 hours (parallel execution across 4 methods)

**Phases**:
1. Setup baseline (15 min) - Copy API from 1.810
2. Error handling implementation (1.5-2 hours per method)
3. Testing (1-1.5 hours per method)
4. Documentation (30 min per method)

---

## Research Questions

### Primary Research Question

**Do error-focused tasks favor specification-driven (Method 2) or test-driven (Method 3) approaches?**

**Method 2 Hypothesis** (Specification wins):
- Can enumerate all error scenarios upfront
- Error catalog provides complete reference
- Comprehensive error documentation
- All failure modes specified before coding

**Method 3 Hypothesis** (TDD wins):
- Error tests written first ensure coverage
- Test-driven error handling prevents gaps
- Forces handling of edge cases
- Error scenarios discovered through testing

**Method 4 Hypothesis** (Adaptive competitive):
- Risk-based: High priority for error handling (test-first)
- Critical errors tested first, minor errors direct implementation

### Secondary Research Questions

1. **Does comprehensive error documentation (M2) catch more scenarios than error-first testing (M3)?**

2. **Do error-focused tests (M3) produce more maintainable error handlers?**

3. **Is error handling code efficiency different across methods?**

---

## Notes

**From 1.810 results**:
> Methods 2 AND 3 both achieved 100/100 (tie) for REST API implementation

**Critical question**:
> Will the tie continue for error-focused work, or does one approach have an advantage?

**Error handling complexity**:
> Database constraints generate dozens of error scenarios. Comprehensive handling requires systematic approach.

**Production importance**:
> Good error handling is the difference between debugging-friendly and frustrating APIs. Error messages must be helpful, not cryptic.

**Next experiment**: After 1.811, move to Phase 4 (CLI Layer - 1.820) or complete Phase 3 validation

---

**Status**: Ready for execution
**Parallel execution**: All 4 methods simultaneously
**Expected winner**: Method 2 OR Method 3 (both strong candidates)
**Watch for**: Whether specification or testing provides better error coverage
