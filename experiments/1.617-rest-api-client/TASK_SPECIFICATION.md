# Task Specification: REST API Client Wrapper

**Experiment**: 1.617
**Date**: 2025-10-29
**API**: GitHub REST API
**Purpose**: Test if Library Wrapper pattern extends to REST API clients

---

## Problem Statement

Build a Python wrapper for the GitHub REST API that provides a clean, Pythonic interface for common operations.

**Key Question**: Is REST API wrapping a "library wrapper" task (M4 optimal) or something else?

**Scope**: API mechanics ONLY, NOT application logic

---

## Core Requirements

### 1. Unified GitHub Client Interface

**Single class** for all GitHub operations:
```python
client = GitHubClient(token="ghp_...")
repo = client.get_repository("owner/repo")
user = client.get_user("username")
issues = client.list_issues("owner/repo")
```

---

### 2. Supported Endpoints (5 minimum)

**Required Operations**:
1. **Get Repository** - Fetch repo details
   ```python
   repo = client.get_repository("anthropics/anthropic-sdk-python")
   # Returns: {"name": "anthropic-sdk-python", "stars": 1234, ...}
   ```

2. **Get User** - Fetch user profile
   ```python
   user = client.get_user("torvalds")
   # Returns: {"login": "torvalds", "name": "Linus Torvalds", ...}
   ```

3. **List Repository Issues** - Get issues for a repo
   ```python
   issues = client.list_issues("owner/repo", state="open")
   # Returns: [{"number": 1, "title": "Bug", ...}, ...]
   ```

4. **Get Authenticated User** - Get current user
   ```python
   user = client.get_authenticated_user()
   # Returns: {"login": "your-username", ...}
   ```

5. **Search Repositories** - Search GitHub
   ```python
   repos = client.search_repositories("language:python stars:>1000")
   # Returns: [{"name": "repo1", ...}, {"name": "repo2", ...}]
   ```

---

### 3. Error Handling

**Required Error Scenarios**:
- **Rate Limiting (429)** - Handle rate limit exceeded
- **Not Found (404)** - Resource doesn't exist
- **Unauthorized (401)** - Invalid or missing token
- **Forbidden (403)** - No permission
- **Network Error** - Connection failed
- **Timeout** - Request timed out
- **Server Error (500, 502, 503)** - GitHub API down

**Custom Exception Hierarchy**:
```python
class GitHubAPIError(Exception):
    """Base exception"""
    pass

class RateLimitError(GitHubAPIError):
    """Rate limit exceeded (429)"""
    pass

class NotFoundError(GitHubAPIError):
    """Resource not found (404)"""
    pass

class AuthenticationError(GitHubAPIError):
    """Invalid token (401)"""
    pass

class ForbiddenError(GitHubAPIError):
    """No permission (403)"""
    pass

class ServerError(GitHubAPIError):
    """GitHub API error (500+)"""
    pass
```

---

### 4. Response Normalization

**Problem**: GitHub API returns large JSON responses with many fields

**Solution**: Extract only relevant fields

**Example**:
```python
# GitHub API returns 80+ fields for a repository
# Wrapper returns simplified format:
{
    "name": "repo-name",
    "full_name": "owner/repo-name",
    "description": "Description text",
    "stars": 1234,
    "forks": 567,
    "language": "Python",
    "url": "https://github.com/owner/repo-name",
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2025-10-29T00:00:00Z"
}
```

---

### 5. Authentication

**API Token Management**:
```python
# Option 1: Explicit token
client = GitHubClient(token="ghp_...")

# Option 2: Load from environment
# Reads from GITHUB_TOKEN env var
client = GitHubClient()

# Option 3: Load from config file
# Reads from /home/ivanadamin/spawn-experiments/api-keys.json
client = GitHubClient.from_config()
```

**Note**: GitHub API allows unauthenticated requests (60/hour) but authenticated gets 5000/hour

---

### 6. Configuration

**Default Parameters**:
```python
DEFAULT_TIMEOUT = 30  # seconds
DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_API_VERSION = "2022-11-28"
```

---

## API Design

### Core Class

```python
class GitHubClient:
    """
    Python wrapper for GitHub REST API.

    Provides clean, Pythonic interface for common GitHub operations.
    """

    def __init__(self,
                 token: Optional[str] = None,
                 timeout: int = 30,
                 base_url: str = "https://api.github.com"):
        """
        Initialize GitHub API client.

        Args:
            token: GitHub personal access token (optional)
            timeout: Request timeout in seconds
            base_url: API base URL (for testing/GitHub Enterprise)

        Raises:
            AuthenticationError: If token is invalid
        """
        pass

    def get_repository(self, repo: str) -> dict:
        """
        Get repository details.

        Args:
            repo: Repository in format "owner/repo"

        Returns:
            Dictionary with repository details

        Raises:
            NotFoundError: Repository doesn't exist
            RateLimitError: Rate limit exceeded
            AuthenticationError: Invalid token
        """
        pass

    def get_user(self, username: str) -> dict:
        """
        Get user profile.

        Args:
            username: GitHub username

        Returns:
            Dictionary with user details

        Raises:
            NotFoundError: User doesn't exist
            RateLimitError: Rate limit exceeded
        """
        pass

    def list_issues(self,
                    repo: str,
                    state: str = "open",
                    limit: int = 30) -> List[dict]:
        """
        List issues for a repository.

        Args:
            repo: Repository in format "owner/repo"
            state: Issue state ("open", "closed", "all")
            limit: Maximum issues to return

        Returns:
            List of issue dictionaries

        Raises:
            NotFoundError: Repository doesn't exist
            RateLimitError: Rate limit exceeded
        """
        pass

    def get_authenticated_user(self) -> dict:
        """
        Get currently authenticated user.

        Returns:
            Dictionary with user details

        Raises:
            AuthenticationError: No valid token
            RateLimitError: Rate limit exceeded
        """
        pass

    def search_repositories(self,
                           query: str,
                           limit: int = 30) -> List[dict]:
        """
        Search repositories.

        Args:
            query: Search query (e.g., "language:python stars:>1000")
            limit: Maximum results to return

        Returns:
            List of repository dictionaries

        Raises:
            RateLimitError: Rate limit exceeded
            ServerError: Search service error
        """
        pass

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "GitHubClient":
        """
        Create client from config file.

        Args:
            config_path: Path to api-keys.json (optional)

        Returns:
            Configured GitHubClient instance
        """
        pass
```

---

## Test Cases (20 total)

### Endpoint Tests (10 tests)

**TC1: Get repository (real API call)**
- Input: `client.get_repository("torvalds/linux")`
- Expected: Returns repo details with name, stars, etc.
- **Testing**: **1 REAL API CALL** (well-known public repo)

**TC2: Get repository - not found (mocked)**
- Input: `client.get_repository("nonexistent/repo")`
- Expected: Raises NotFoundError
- **Testing**: Mocked 404 response

**TC3: Get user (real API call)**
- Input: `client.get_user("torvalds")`
- Expected: Returns user details
- **Testing**: **1 REAL API CALL** (well-known user)

**TC4: Get user - not found (mocked)**
- Input: `client.get_user("this_username_does_not_exist_12345")`
- Expected: Raises NotFoundError
- **Testing**: Mocked 404 response

**TC5: List issues (real API call)**
- Input: `client.list_issues("octocat/Hello-World", state="all")`
- Expected: Returns list of issues
- **Testing**: **1 REAL API CALL** (GitHub's demo repo)

**TC6: List issues - with state filter (mocked)**
- Input: `client.list_issues("owner/repo", state="closed")`
- Expected: Passes correct query parameter
- **Testing**: Mocked

**TC7: Get authenticated user (real API call with token)**
- Input: `client.get_authenticated_user()`
- Expected: Returns current user details
- **Testing**: **1 REAL API CALL** (requires token)

**TC8: Search repositories (real API call)**
- Input: `client.search_repositories("language:python stars:>10000")`
- Expected: Returns list of popular Python repos
- **Testing**: **1 REAL API CALL**

**TC9: Response normalization - repository (mocked)**
- Input: Full GitHub API response (80+ fields)
- Expected: Returns simplified 9-field format
- **Testing**: Mocked

**TC10: Response normalization - user (mocked)**
- Input: Full GitHub API response (50+ fields)
- Expected: Returns simplified format
- **Testing**: Mocked

---

### Error Handling Tests (7 tests)

**TC11: Rate limit exceeded (mocked)**
- Input: Mock 429 response with rate limit headers
- Expected: Raises RateLimitError with reset time
- **Testing**: Mocked

**TC12: Unauthorized - invalid token (mocked)**
- Input: Request with invalid token
- Expected: Raises AuthenticationError
- **Testing**: Mocked 401

**TC13: Forbidden - no permission (mocked)**
- Input: Request to private repo without permission
- Expected: Raises ForbiddenError
- **Testing**: Mocked 403

**TC14: Timeout (mocked)**
- Input: Mock slow API response
- Expected: Raises TimeoutError
- **Testing**: Mocked

**TC15: Network error (mocked)**
- Input: Mock connection failure
- Expected: Raises ConnectionError
- **Testing**: Mocked

**TC16: Server error 500 (mocked)**
- Input: Mock 500 response
- Expected: Raises ServerError
- **Testing**: Mocked

**TC17: Server error 503 (mocked)**
- Input: Mock 503 response
- Expected: Raises ServerError
- **Testing**: Mocked

---

### Configuration Tests (3 tests)

**TC18: Authentication with explicit token**
- Input: `GitHubClient(token="ghp_test")`
- Expected: Sets authorization header
- **Testing**: Mocked

**TC19: Authentication from environment**
- Input: `GitHubClient()` with GITHUB_TOKEN env var
- Expected: Reads token from environment
- **Testing**: No API call

**TC20: Load from config file (real API call)**
- Input: `GitHubClient.from_config()`
- Expected: Reads token from api-keys.json, makes request
- **Testing**: **1 REAL API CALL**

---

### Real API Calls Summary

**Total Real API Calls**: 6 (well under rate limit!)
1. Get repository (torvalds/linux)
2. Get user (torvalds)
3. List issues (octocat/Hello-World)
4. Get authenticated user
5. Search repositories
6. Config file loading test

**Cost**: $0 (GitHub API is free)
**Rate Limit**: 60/hour unauthenticated, 5000/hour authenticated

---

## Success Criteria

**Minimum Viable Product**:
- ✅ Support 5 endpoints
- ✅ Clean Pythonic interface
- ✅ Error handling (rate limit, 404, auth, network)
- ✅ Response normalization
- ✅ Authentication (explicit, env, config)
- ✅ 14+ tests passing (mocked)
- ✅ 4-6 integration tests passing (real API)

**High-Quality Implementation**:
- ✅ All 20 tests passing
- ✅ Custom exception hierarchy
- ✅ Clean separation of concerns
- ✅ Comprehensive error handling
- ✅ Good documentation

---

## NOT in Scope

❌ Pagination support (nice-to-have, not required)
❌ Retry logic with exponential backoff (nice-to-have)
❌ Webhooks (different task)
❌ GraphQL API (different API entirely)
❌ Caching (future enhancement)
❌ Rate limit auto-handling (nice-to-have)
❌ All 100+ GitHub endpoints (just 5 required)

---

## Evaluation Rubric (100 points)

### API Coverage (30 points)
- **Endpoint support** (15 pts): All 5 endpoints working?
- **Features** (15 pts): Error handling, normalization, auth?

### Error Handling (25 points)
- **Error scenarios** (15 pts): Rate limit, 404, 401, timeout, network, 500?
- **Edge cases** (10 pts): Invalid repo format, missing token?

### Code Quality (25 points)
- **Abstraction** (10 pts): Clean API design, exception hierarchy?
- **Architecture** (8 pts): Separation of concerns, request handling?
- **Documentation** (7 pts): Docstrings, examples, README?

### Test Coverage (20 points)
- **Test quantity** (10 pts): 14+ tests?
- **Test quality** (10 pts): Mocked + integration, strategic?

---

## GitHub API Reference

**Base URL**: `https://api.github.com`

**Authentication Header**:
```
Authorization: token ghp_...
```

**Required Headers**:
```
Accept: application/vnd.github+json
X-GitHub-Api-Version: 2022-11-28
```

**Example Endpoints**:
- GET `/repos/{owner}/{repo}` - Get repository
- GET `/users/{username}` - Get user
- GET `/repos/{owner}/{repo}/issues` - List issues
- GET `/user` - Get authenticated user
- GET `/search/repositories?q={query}` - Search repos

**Rate Limit Headers** (returned in every response):
```
X-RateLimit-Limit: 5000
X-RateLimit-Remaining: 4999
X-RateLimit-Reset: 1698765432
```

---

## Implementation Notes

### Method 1 (Immediate) Likely Approach:
```python
class GitHubClient:
    def get_repository(self, repo):
        response = requests.get(
            f"{self.base_url}/repos/{repo}",
            headers=self._get_headers()
        )
        if response.status_code == 404:
            raise NotFoundError(f"Repository {repo} not found")
        return self._normalize_repo(response.json())
```

### Method 2 (Specification-Driven) Likely Approach:
```python
# Complete specification with error handling strategy
class BaseEndpoint(ABC):
    @abstractmethod
    def execute(self) -> dict: pass

class RepositoryEndpoint(BaseEndpoint):
    def execute(self): ...

class GitHubClient:
    def __init__(self):
        self.session = requests.Session()
        self.error_handler = ErrorHandler()
```

### Method 4 (Adaptive TDD) Likely Approach:
```python
# Risk analysis identifies:
# HIGH RISK: Error handling (rate limits critical)
# HIGH RISK: Auth token management
# MEDIUM RISK: Response parsing
# LOW RISK: Basic GET requests

# Tests focus on high-risk areas first
```

---

## Testing Strategy

**Mocked Tests** (14 tests, $0 cost):
- Use `unittest.mock.patch` or `pytest-mock`
- Mock `requests.get()` and `requests.post()`
- Test error scenarios without hitting API

**Integration Tests** (6 tests, $0 cost):
- Real GitHub API calls
- Use well-known public resources (torvalds/linux, octocat)
- Very cheap (free API, no usage costs)

**Example Mocked Test**:
```python
@patch('requests.get')
def test_repository_not_found(mock_get):
    mock_get.return_value.status_code = 404
    mock_get.return_value.json.return_value = {
        "message": "Not Found"
    }

    client = GitHubClient(token="test")
    with pytest.raises(NotFoundError):
        client.get_repository("nonexistent/repo")
```

---

## Expected Patterns

### Hypothesis A (80% confidence): Library Wrapper Pattern

**Prediction**: Method 4 (Adaptive TDD) wins 92-96/100

**Reasoning**:
1. **Similar to library wrappers** - Library Wrapper pattern: N=5, M4 wins 100%
2. **Strategic testing critical** - Error handling (rate limits, auth) is high-risk
3. **API contracts are well-defined** - GitHub API is mature, documented
4. **No LLM complexity** - Pure API integration, deterministic

**Expected Score**: M4: 92-96/100 (similar to XGBoost wrapper 98/100)

---

### Hypothesis B (20% confidence): Different Pattern

**Prediction**: Method 2 (Specification-Driven) wins

**Reasoning**:
1. **Complex error landscape** - Many failure modes (rate limit, auth, network)
2. **Multiple endpoints** - Comprehensive specification helps
3. **Similar to LLM API wrapper (1.616)** - M2 won 95/100

**Expected Score**: M2: 88-92/100

---

## Key Differentiators to Watch

### 1. Error Handling Complexity
- Many error types (429, 401, 403, 404, 500, timeout, network)
- M4 risk analysis should identify this
- M2 specification should cover all cases

### 2. Response Normalization
- GitHub returns 80+ fields per repo
- Need to extract only relevant fields
- Tests should validate normalization

### 3. Authentication Patterns
- Multiple ways to provide token
- Config file, env var, explicit
- Edge cases: missing token, invalid token

---

## What We'll Learn

### If Method 4 Wins (Expected):
✅ **Library Wrapper pattern extends to REST APIs**
- API wrapping = library wrapping
- Strategic testing + clean architecture optimal
- spawn-solutions guidance: Use M4 for API clients

### If Method 2 Wins (Unexpected):
✅ **REST APIs have hidden complexity**
- Complex error handling requires comprehensive specification
- Multiple endpoints benefit from upfront design
- spawn-solutions guidance: Use M2 for complex API clients

### Either Way:
✅ **API integration methodology established**
- First experiment in critical domain (zero data)
- Informs ALL future API wrapper experiments
- Critical for spawn-solutions service evaluation

---

## API Key Setup

**GitHub Personal Access Token**:

1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `public_repo`, `read:user`
4. Generate and copy token
5. Add to `api-keys.json`:

```json
{
  "github": {
    "token": "ghp_...",
    "username": "your-username"
  }
}
```

**Alternative**: Export as environment variable
```bash
export GITHUB_TOKEN="ghp_..."
```

---

**Status**: Ready for execution
**Cost**: $0 (GitHub API is free)
**Time Estimate**: 2-3 hours (parallel execution)
**Next**: Write PREDICTIONS.md, then execute!
