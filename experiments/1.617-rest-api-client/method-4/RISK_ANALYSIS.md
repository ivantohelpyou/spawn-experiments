# Risk Analysis: GitHub REST API Client

**Method**: Adaptive TDD / Strategic Testing (Method 4)
**Experiment**: 1.617 - REST API Client
**Date**: 2025-10-29

---

## Executive Summary

This risk analysis identifies critical areas requiring strategic test coverage for a GitHub REST API client wrapper. Analysis follows Method 4 framework: prioritize testing effort based on production failure risk.

**Risk Distribution**:
- HIGH RISK (75% of test effort): 15 tests
- MEDIUM RISK (20% of test effort): 4 tests
- LOW RISK (5% of test effort): 1 test
- **TOTAL**: 20 strategic tests

---

## HIGH RISK AREAS (75% of test effort = 15 tests)

### 1. Error Handling (10 tests) - 50% of total effort

**Risk Rating**: CRITICAL
**Production Impact**: High - API failures cause service degradation
**Scoring Weight**: 25 points (25% of total score)

#### Why High Risk?

1. **Rate Limiting (429) is #1 Production Issue**
   - GitHub enforces strict rate limits
   - Unauthenticated: 60 requests/hour
   - Authenticated: 5,000 requests/hour
   - Poor handling = cascading failures
   - Must extract reset time from headers

2. **Authentication Failures (401) Block All Operations**
   - Invalid/expired tokens common in production
   - Token rotation requires error detection
   - Must provide clear error messages

3. **Network Errors Common in Distributed Systems**
   - Timeouts happen regularly
   - Connection failures
   - Must handle gracefully

4. **GitHub API Downtime (500, 502, 503)**
   - Even GitHub has outages
   - Must detect and report clearly
   - Client shouldn't crash

5. **Multiple Error Codes to Handle**
   - 401: Authentication error
   - 403: Forbidden (permission issue)
   - 404: Not found
   - 429: Rate limit
   - 500, 502, 503: Server errors
   - Timeout errors
   - Network errors

#### Strategic Tests for Error Handling (10 tests):

```python
# Test 1: Rate limit with reset time (MOST CRITICAL)
def test_rate_limit_error_with_reset_time():
    """
    CRITICAL: Rate limiting is #1 production issue.
    Must extract X-RateLimit-Reset header.
    """
    # Mock 429 response with headers
    # Verify RateLimitError raised
    # Verify reset time extracted
    pass

# Test 2: Rate limit without reset time
def test_rate_limit_error_without_reset_time():
    """Handle 429 even if headers missing."""
    pass

# Test 3: Authentication error (401)
def test_authentication_error_401():
    """Invalid token must raise AuthenticationError."""
    pass

# Test 4: Not found (404)
def test_not_found_error_404():
    """Missing resources raise NotFoundError."""
    pass

# Test 5: Forbidden (403)
def test_forbidden_error_403():
    """Permission denied raises ForbiddenError."""
    pass

# Test 6: Server error (500)
def test_server_error_500():
    """GitHub API errors raise ServerError."""
    pass

# Test 7: Server error (503)
def test_server_error_503():
    """Service unavailable raises ServerError."""
    pass

# Test 8: Timeout error
def test_timeout_error():
    """Request timeouts handled gracefully."""
    pass

# Test 9: Network connection error
def test_network_connection_error():
    """Network failures raise appropriate error."""
    pass

# Test 10: Error message quality
def test_error_messages_are_informative():
    """Errors include context (repo name, endpoint, etc)."""
    pass
```

**Why These Tests Matter**:
- Production systems MUST handle API failures gracefully
- Error handling = 25% of evaluation score
- Poor error handling causes debugging nightmares
- These scenarios WILL happen in production

---

### 2. Authentication & Token Management (3 tests) - 15% of effort

**Risk Rating**: HIGH
**Production Impact**: High - Wrong token = zero functionality
**Scoring Weight**: 10 points (10% of total score)

#### Why High Risk?

1. **Multiple Token Sources**
   - Explicit token parameter
   - Environment variable (GITHUB_TOKEN)
   - Config file (api-keys.json)
   - Must handle missing token gracefully

2. **Token in Every Request**
   - Authorization header must be correct
   - Token validation happens on first request
   - Invalid token blocks all operations

3. **Security Concerns**
   - Token shouldn't leak in logs
   - Must handle gracefully when missing

#### Strategic Tests for Authentication (3 tests):

```python
# Test 11: Token from explicit parameter
def test_token_from_explicit_parameter():
    """
    Most common case: client = GitHubClient(token="ghp_...")
    Verify Authorization header set correctly.
    """
    pass

# Test 12: Token from environment variable
def test_token_from_environment_variable():
    """
    Production pattern: GITHUB_TOKEN env var.
    Verify client reads from os.environ.
    """
    pass

# Test 13: Token from config file
def test_token_from_config_file():
    """
    Client.from_config() must read api-keys.json.
    Verify correct token loaded.
    """
    pass
```

**Why These Tests Matter**:
- Authentication = 10% of evaluation score
- Token management errors common in production
- Multiple sources = multiple failure modes

---

### 3. Response Normalization (2 tests) - 10% of effort

**Risk Rating**: HIGH
**Production Impact**: Medium - Wrong data format breaks consumers
**Scoring Weight**: 10 points (10% of total score)

#### Why High Risk?

1. **GitHub API Returns 80+ Fields**
   - Repository response: 80+ fields
   - User response: 50+ fields
   - Overwhelming for users
   - Need to extract only relevant data

2. **Field Extraction Errors Common**
   - Missing fields cause KeyError
   - Wrong field names cause bugs
   - Must handle optional fields

3. **Normalization Required for Each Endpoint**
   - Repositories → 9 fields
   - Users → simplified format
   - Issues → simplified format
   - Search results → consistent format

#### Strategic Tests for Normalization (2 tests):

```python
# Test 14: Repository normalization
def test_repository_response_normalization():
    """
    CRITICAL: GitHub returns 80+ fields, we return 9.
    Verify correct fields extracted:
    - name, full_name, description
    - stars, forks, language
    - url, created_at, updated_at
    """
    pass

# Test 15: User normalization
def test_user_response_normalization():
    """
    GitHub returns 50+ fields, we simplify.
    Verify essential fields extracted.
    """
    pass
```

**Why These Tests Matter**:
- Normalization = 10% of evaluation score
- Wrong field names cause KeyError in production
- Users expect clean, consistent data

---

## MEDIUM RISK AREAS (20% of test effort = 4 tests)

### 4. Endpoint Coverage (4 tests) - 20% of effort

**Risk Rating**: MEDIUM
**Production Impact**: Medium - Must support all 5 endpoints
**Scoring Weight**: 15 points (15% of total score)

#### Why Medium Risk?

1. **5 Endpoints Required**
   - Get repository
   - Get user
   - List issues
   - Get authenticated user
   - Search repositories

2. **Each Has Different URL Pattern**
   - /repos/{owner}/{repo}
   - /users/{username}
   - /repos/{owner}/{repo}/issues
   - /user
   - /search/repositories?q={query}

3. **Different Response Structures**
   - Repositories return single object
   - Issues return list
   - Search returns nested structure

4. **Query Parameters Vary**
   - Issues: state, limit
   - Search: query, limit

#### Strategic Tests for Endpoints (4 tests):

```python
# Test 16: Get repository endpoint
def test_get_repository_endpoint():
    """
    Verify correct URL constructed: /repos/{owner}/{repo}
    Verify response normalization applied.
    """
    pass

# Test 17: List issues endpoint with parameters
def test_list_issues_with_state_parameter():
    """
    Verify query parameters passed correctly.
    ?state=open, ?state=closed, ?state=all
    """
    pass

# Test 18: Search repositories endpoint
def test_search_repositories_endpoint():
    """
    Verify search API called correctly.
    /search/repositories?q={query}
    Handle nested response structure.
    """
    pass

# Test 19: Get authenticated user endpoint
def test_get_authenticated_user_requires_token():
    """
    /user endpoint requires authentication.
    Verify token must be present.
    """
    pass
```

**Why These Tests Matter**:
- Endpoint coverage = 15% of evaluation score
- Each endpoint has different contract
- URL construction errors common

---

## LOW RISK AREAS (5% of test effort = 1 test)

### 5. Basic HTTP & Configuration (1 test) - 5% of effort

**Risk Rating**: LOW
**Production Impact**: Low - Basic functionality
**Scoring Weight**: 5 points (5% of remaining score)

#### Why Low Risk?

1. **HTTP GET Requests Are Simple**
   - requests library handles complexity
   - Standard pattern across endpoints
   - Well-tested library

2. **Configuration Is Straightforward**
   - Base URL rarely changes
   - Timeout has sensible default
   - Headers are standard

3. **Client Initialization Simple**
   - Few parameters
   - Defaults work well

#### Strategic Tests for Basic Functionality (1 test):

```python
# Test 20: Client initialization with configuration
def test_client_initialization_with_custom_config():
    """
    Verify client accepts custom configuration:
    - base_url (for testing/GitHub Enterprise)
    - timeout
    - token
    """
    pass
```

**Why This Test Matters**:
- Verifies basic client construction
- Configuration flexibility important
- But low failure risk in production

---

## Test Strategy Summary

### Total: 20 Strategic Tests

**HIGH RISK (15 tests = 75% effort)**:
1. Error Handling (10 tests)
   - Rate limiting with headers
   - Authentication errors (401)
   - Not found (404)
   - Forbidden (403)
   - Server errors (500, 503)
   - Timeout errors
   - Network errors
   - Error message quality

2. Authentication (3 tests)
   - Explicit token
   - Environment variable
   - Config file

3. Response Normalization (2 tests)
   - Repository normalization
   - User normalization

**MEDIUM RISK (4 tests = 20% effort)**:
4. Endpoint Coverage (4 tests)
   - Get repository
   - List issues with parameters
   - Search repositories
   - Get authenticated user

**LOW RISK (1 test = 5% effort)**:
5. Basic Configuration (1 test)
   - Client initialization

---

## Implementation Architecture (Driven by Risk Analysis)

### Core Classes Needed

Based on risk analysis, we need separate classes for high-risk areas:

```python
# 1. ErrorHandler - Handles HIGH RISK error scenarios
class ErrorHandler:
    """
    Centralizes error handling logic.
    Converts HTTP status codes to custom exceptions.
    Extracts rate limit reset times.
    """
    def handle_error(self, response):
        if response.status_code == 429:
            # Extract X-RateLimit-Reset header
            reset_time = response.headers.get('X-RateLimit-Reset')
            raise RateLimitError(f"Rate limit exceeded. Reset at {reset_time}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid or missing token")
        # ... etc

# 2. TokenManager - Handles HIGH RISK authentication
class TokenManager:
    """
    Manages token loading from multiple sources.
    Priority: explicit > environment > config file
    """
    def get_token(self):
        # Check explicit token first
        # Then environment variable
        # Then config file
        # Handle missing token gracefully

# 3. ResponseNormalizer - Handles HIGH RISK normalization
class ResponseNormalizer:
    """
    Normalizes GitHub API responses.
    Extracts only relevant fields.
    """
    def normalize_repository(self, raw_data):
        return {
            "name": raw_data["name"],
            "full_name": raw_data["full_name"],
            # ... 9 fields total
        }

# 4. GitHubClient - Orchestrates everything
class GitHubClient:
    """
    Main client class.
    Delegates to specialized classes.
    """
    def __init__(self, token=None, timeout=30, base_url="https://api.github.com"):
        self.token_manager = TokenManager(token)
        self.error_handler = ErrorHandler()
        self.normalizer = ResponseNormalizer()
        self.timeout = timeout
        self.base_url = base_url
```

### Why This Architecture?

1. **Separation of Concerns**
   - Each high-risk area in separate class
   - Easy to test in isolation
   - Clear responsibilities

2. **Testability**
   - Can mock ErrorHandler for endpoint tests
   - Can mock TokenManager for error tests
   - Can mock ResponseNormalizer independently

3. **Risk-Driven Design**
   - Architecture matches risk analysis
   - High-risk areas get dedicated classes
   - Low-risk areas stay in main client

---

## Mocking Strategy

All tests use mocking (no real API calls during testing):

```python
from unittest.mock import patch, Mock

@patch('requests.get')
def test_rate_limit_error(mock_get):
    """Mock HTTP response to test error handling."""
    # Create mock response
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.headers = {'X-RateLimit-Reset': '1698765432'}
    mock_get.return_value = mock_response

    # Test client behavior
    client = GitHubClient(token="test")
    with pytest.raises(RateLimitError) as exc_info:
        client.get_repository("owner/repo")

    # Verify reset time extracted
    assert "1698765432" in str(exc_info.value)
```

**Why Mocking**:
- Fast: 20 tests run in < 1 second
- Reliable: No network dependencies
- Complete coverage: Can test all error scenarios
- Cost: $0 (no real API calls)

---

## Success Criteria

**Test Coverage Goals**:
- 20 strategic tests written
- 100% of HIGH RISK areas covered
- 100% of MEDIUM RISK areas covered
- All tests passing
- All tests mocked (fast execution)

**Architecture Goals**:
- ErrorHandler class for HIGH RISK error handling
- TokenManager class for HIGH RISK authentication
- ResponseNormalizer class for HIGH RISK normalization
- Clean separation of concerns

**Score Prediction**:
- Error Handling (25 pts): 23-25 (comprehensive coverage)
- API Coverage (30 pts): 28-30 (all endpoints working)
- Code Quality (25 pts): 23-25 (clean architecture)
- Test Coverage (20 pts): 19-20 (strategic tests)
- **TOTAL**: 93-100 points

---

## Risk Mitigation Checklist

**Before Implementation**:
- [x] Identify all HIGH RISK areas
- [x] Identify all MEDIUM RISK areas
- [x] Plan 20 strategic tests
- [x] Design architecture based on risks

**During Implementation**:
- [ ] Write HIGH RISK tests first (15 tests)
- [ ] Implement code to pass HIGH RISK tests
- [ ] Write MEDIUM RISK tests (4 tests)
- [ ] Write LOW RISK tests (1 test)
- [ ] Verify all tests passing

**After Implementation**:
- [ ] Verify error handling comprehensive
- [ ] Verify authentication robust
- [ ] Verify normalization correct
- [ ] Verify all 5 endpoints working

---

## Timeline Estimate

**Phase 1: Risk Analysis** (COMPLETE)
- Time: 5-7 minutes
- Output: This document

**Phase 2: Strategic Test Writing** (NEXT)
- Time: 20-25 minutes
- Output: test_github_client.py (~300-400 LOC)
- Focus: HIGH RISK tests first

**Phase 3: Implementation** (FINAL)
- Time: 20-25 minutes
- Output: github_client.py (~400-500 LOC)
- Focus: Pass tests, clean architecture

**Total Time**: 45-57 minutes

---

## Conclusion

This risk analysis identifies error handling, authentication, and response normalization as HIGH RISK areas requiring 75% of testing effort. Strategic testing focuses on production failure modes rather than achieving 100% code coverage.

Method 4 (Adaptive TDD) predicts this approach will produce a robust, production-ready GitHub API client with comprehensive error handling and clean architecture.

**Next Step**: Write 20 strategic tests, starting with HIGH RISK areas.
