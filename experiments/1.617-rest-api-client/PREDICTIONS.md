# Predictions: Experiment 1.617 - REST API Client

**Date**: 2025-10-29
**Experiment**: 1.617
**Task**: Build GitHub REST API client wrapper
**API**: GitHub REST API (5 endpoints minimum)

---

## Research Question

**Is REST API wrapping a "library wrapper" task or something different?**

---

## Hypotheses

### Hypothesis A: Library Wrapper Pattern (80% confidence)

**Prediction**: Method 4 (Adaptive TDD) wins 92-96/100

**Reasoning**:
1. **Library Wrapper pattern proven** - N=5, M4 wins 100% (92-98/100 scores)
2. **API wrapping = library wrapping** - Both wrap external interfaces
3. **Strategic testing crucial** - Error handling high-risk (rate limits, auth, timeouts)
4. **Well-defined API contracts** - GitHub API is mature, stable, documented
5. **No LLM complexity** - Pure API integration, deterministic responses

**Expected Score**: M4: 92-96/100

---

### Hypothesis B: Different Pattern (20% confidence)

**Prediction**: Method 2 (Specification-Driven) wins

**Reasoning**:
1. **Complex error landscape** - Many failure modes (429, 401, 403, 404, 500, timeout, network)
2. **Multiple endpoints** - Comprehensive specification helps coordinate
3. **Similar to LLM API wrapper** - M2 won 95/100 (1.616)
4. **Response normalization complexity** - 80+ fields → 9 fields requires design

**Expected Score**: M2: 88-92/100

---

## Detailed Method Predictions

### Method 1: Immediate Implementation

**Predicted Approach**:
```python
# Single file: github_client.py (~200-250 LOC)
class GitHubClient:
    def __init__(self, token=None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github+json"
        }

    def get_repository(self, repo):
        response = requests.get(
            f"{self.base_url}/repos/{repo}",
            headers=self.headers
        )

        if response.status_code == 404:
            raise NotFoundError(f"Repository {repo} not found")
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded")

        data = response.json()
        return {
            "name": data["name"],
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            ...
        }

    def get_user(self, username):
        # Similar pattern
        pass

    def list_issues(self, repo, state="open"):
        # Similar pattern
        pass
```

**Architecture**:
- Single class, no abstraction
- Direct API calls with requests
- Basic error handling (if/elif chains)
- Simple response normalization

**Testing**:
- Minimal tests (~8-10 tests)
- Focus on happy path
- May skip some edge cases
- Quick integration tests

**Time**: 20-25 minutes

**Predicted Score**: 72-76/100

**Strengths**:
- ✅ Very fast to implement
- ✅ Easy to understand
- ✅ All endpoints working

**Weaknesses**:
- ❌ Weak error handling (lose 10-12 points)
- ❌ No abstraction (lose 8-10 points)
- ❌ Minimal tests (lose 10-12 points)
- ❌ Some code duplication

---

### Method 2: Specification-Driven Development

**Predicted Approach**:

**Phase 1: Specification (25-30 min)**
```markdown
# SPECIFICATION.md (~800-1000 LOC)

## Architecture

### Request Handling Abstraction
- BaseEndpoint abstract class
- Specific endpoints inherit (RepositoryEndpoint, UserEndpoint, etc.)
- Centralized error handling
- Response normalization pipeline

### Exception Hierarchy
- GitHubAPIError (base)
  - RateLimitError (429)
  - NotFoundError (404)
  - AuthenticationError (401)
  - ForbiddenError (403)
  - ServerError (500+)
  - TimeoutError
  - NetworkError

### Response Normalization Strategy
- Field mapping for each endpoint
- Type conversion (str → int for star counts)
- Datetime parsing
- Default value handling

### Configuration Management
- Token sources: explicit, environment, config file
- Rate limit tracking
- Base URL configuration (for GitHub Enterprise)
```

**Phase 2: Implementation (30-35 min)**
```python
# github_client.py (~500-600 LOC)

class BaseEndpoint(ABC):
    """Abstract base for all GitHub API endpoints."""

    def __init__(self, client: "GitHubClient"):
        self.client = client

    @abstractmethod
    def execute(self) -> Union[dict, List[dict]]:
        """Execute API request."""
        pass

    @abstractmethod
    def normalize_response(self, data: dict) -> dict:
        """Normalize API response."""
        pass

    def _handle_error_response(self, response: requests.Response):
        """Centralized error handling."""
        if response.status_code == 404:
            raise NotFoundError(response.json().get("message", "Not found"))
        elif response.status_code == 401:
            raise AuthenticationError("Invalid or missing GitHub token")
        elif response.status_code == 403:
            raise ForbiddenError("Access forbidden")
        elif response.status_code == 429:
            reset_time = response.headers.get("X-RateLimit-Reset")
            raise RateLimitError(f"Rate limit exceeded. Resets at {reset_time}")
        elif response.status_code >= 500:
            raise ServerError(f"GitHub API error: {response.status_code}")
        elif response.status_code >= 400:
            raise GitHubAPIError(f"API error: {response.status_code}")

class RepositoryEndpoint(BaseEndpoint):
    """Handle repository operations."""

    def __init__(self, client, repo_name: str):
        super().__init__(client)
        self.repo_name = repo_name

    def execute(self) -> dict:
        response = self.client.session.get(
            f"{self.client.base_url}/repos/{self.repo_name}",
            timeout=self.client.timeout
        )

        if not response.ok:
            self._handle_error_response(response)

        return self.normalize_response(response.json())

    def normalize_response(self, data: dict) -> dict:
        return {
            "name": data["name"],
            "full_name": data["full_name"],
            "description": data.get("description", ""),
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "language": data.get("language", "Unknown"),
            "url": data["html_url"],
            "created_at": data["created_at"],
            "updated_at": data["updated_at"]
        }

class UserEndpoint(BaseEndpoint):
    # Similar structure
    pass

class GitHubClient:
    """Main GitHub API client."""

    def __init__(self,
                 token: Optional[str] = None,
                 timeout: int = 30,
                 base_url: str = "https://api.github.com"):
        self.token = token or self._load_token()
        self.timeout = timeout
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(self._get_default_headers())

    def _get_default_headers(self) -> dict:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def get_repository(self, repo: str) -> dict:
        """Delegate to RepositoryEndpoint."""
        endpoint = RepositoryEndpoint(self, repo)
        return endpoint.execute()

    def get_user(self, username: str) -> dict:
        endpoint = UserEndpoint(self, username)
        return endpoint.execute()
```

**Testing**:
- Comprehensive test suite (20/20 tests)
- All error scenarios covered
- Mocked API responses
- Integration tests with real API

**Time**: 55-65 minutes

**Predicted Score**: 90-94/100

**Strengths**:
- ✅ Comprehensive specification (800+ LOC)
- ✅ Perfect BaseEndpoint abstraction
- ✅ Complete exception hierarchy
- ✅ Centralized error handling
- ✅ Excellent documentation
- ✅ All tests passing

**Weaknesses**:
- ❌ Slight over-engineering for 5 endpoints (lose 2-3 points)
- ❌ Takes longer (55-65 min)
- ❌ More complex than needed

---

### Method 3: Classic TDD

**Predicted Approach**:

**Phase 1: Write ALL tests first (25-30 min)**
```python
# test_github_client.py (~400-500 LOC)

import pytest
from github_client import GitHubClient, NotFoundError, RateLimitError

# Test 1: Repository endpoint
def test_get_repository_success():
    client = GitHubClient(token="test_token")
    repo = client.get_repository("torvalds/linux")
    assert repo["name"] == "linux"
    assert "stars" in repo

# Test 2: Repository not found
@patch('requests.get')
def test_get_repository_not_found(mock_get):
    mock_get.return_value.status_code = 404
    mock_get.return_value.json.return_value = {"message": "Not Found"}

    client = GitHubClient(token="test")
    with pytest.raises(NotFoundError):
        client.get_repository("nonexistent/repo")

# Test 3: Rate limit
@patch('requests.get')
def test_rate_limit_error(mock_get):
    mock_get.return_value.status_code = 429
    mock_get.return_value.headers = {"X-RateLimit-Reset": "1698765432"}

    client = GitHubClient(token="test")
    with pytest.raises(RateLimitError):
        client.get_repository("owner/repo")

# Test 4: User endpoint
def test_get_user_success():
    client = GitHubClient(token="test_token")
    user = client.get_user("torvalds")
    assert user["login"] == "torvalds"

# Test 5: Authentication error
@patch('requests.get')
def test_authentication_error(mock_get):
    mock_get.return_value.status_code = 401
    mock_get.return_value.json.return_value = {"message": "Bad credentials"}

    client = GitHubClient(token="invalid")
    with pytest.raises(AuthenticationError):
        client.get_repository("owner/repo")

# ... 15 more tests covering all endpoints and error cases
```

**Phase 2: Implement code to pass tests (25-30 min)**
```python
# github_client.py (~350-450 LOC)
# Implements minimal code to pass each test
# May not have clean endpoint abstraction
# Focus on making tests pass incrementally
```

**Testing**:
- Full test suite (20 tests)
- Tests written before code
- May have 16-18/20 passing initially
- Good coverage but some gaps

**Time**: 50-60 minutes

**Predicted Score**: 82-86/100

**Strengths**:
- ✅ True TDD (tests written FIRST)
- ✅ High test count (20 tests)
- ✅ Tests drive implementation
- ✅ Catches basic errors

**Weaknesses**:
- ❌ Weaker abstraction (7/10 vs M2's 10/10)
- ❌ Some tests may fail (lose 2-3 points)
- ❌ Less comprehensive error handling than M2
- ❌ May miss some edge cases

---

### Method 4: Adaptive TDD (Strategic Testing)

**Predicted Approach**:

**Phase 1: Risk Analysis (5-7 min)**
```markdown
# RISK_ANALYSIS.md

HIGH RISK (75% of test effort):
1. **Error Handling** (25% of score)
   - Rate limiting (429) - CRITICAL for production
   - Authentication (401) - Common issue
   - Not found (404) - Most common error
   - Server errors (500+) - API downtime
   - Network/timeout errors - External dependency
   - Impact: 25/100 points

2. **Authentication** (10% of score)
   - Token management (env, config, explicit)
   - Missing token handling
   - Invalid token detection
   - Impact: 10/100 points

3. **Response Normalization** (10% of score)
   - 80+ fields → 9 fields extraction
   - Type conversion (str → int)
   - Missing field handling
   - Impact: 10/100 points

MEDIUM RISK (20% of test effort):
4. **Endpoint Coverage** (15% of score)
   - 5 endpoints must work
   - Different response formats
   - Query parameters

5. **Configuration** (5% of score)
   - Base URL configuration
   - Timeout settings

LOW RISK (5% of test effort):
6. **Basic HTTP requests** (straightforward)
   - GET requests
   - Header setting

**Test Allocation**:
- 15 tests HIGH RISK (75%)
- 4 tests MEDIUM RISK (20%)
- 1 test LOW RISK (5%)
- Total: 20 strategic tests
```

**Phase 2: Strategic Test Writing (20-25 min)**
```python
# test_github_client.py (~300-400 LOC)
# Focus on HIGH RISK areas first

# HIGH RISK: Error Handling (10 tests)
@patch('requests.get')
def test_rate_limit_with_reset_time(mock_get):
    """CRITICAL: Rate limiting is #1 production issue"""
    mock_get.return_value.status_code = 429
    mock_get.return_value.headers = {
        "X-RateLimit-Limit": "5000",
        "X-RateLimit-Remaining": "0",
        "X-RateLimit-Reset": "1698765432"
    }

    client = GitHubClient(token="test")
    with pytest.raises(RateLimitError) as exc_info:
        client.get_repository("owner/repo")

    assert "1698765432" in str(exc_info.value)

@patch('requests.get')
def test_authentication_error_401(mock_get):
    """HIGH RISK: Auth errors common"""
    mock_get.return_value.status_code = 401
    # Test implementation

@patch('requests.get')
def test_not_found_404(mock_get):
    """HIGH RISK: Most common error"""
    # Test implementation

@patch('requests.get')
def test_forbidden_403(mock_get):
    """HIGH RISK: Permission errors"""
    # Test implementation

@patch('requests.get')
def test_server_error_500(mock_get):
    """HIGH RISK: API downtime"""
    # Test implementation

@patch('requests.get')
def test_timeout_error(mock_get):
    """HIGH RISK: External dependency"""
    mock_get.side_effect = requests.Timeout()
    # Test implementation

@patch('requests.get')
def test_network_error(mock_get):
    """HIGH RISK: Network failures"""
    mock_get.side_effect = requests.ConnectionError()
    # Test implementation

# HIGH RISK: Authentication (3 tests)
def test_token_from_environment():
    """HIGH RISK: Token management"""
    # Test implementation

def test_token_from_config_file():
    """HIGH RISK: Config loading"""
    # Test implementation

def test_missing_token_for_authenticated_endpoint():
    """HIGH RISK: Missing auth"""
    # Test implementation

# HIGH RISK: Response Normalization (2 tests)
def test_repository_response_normalization():
    """HIGH RISK: Field extraction"""
    # Test full 80+ field response → 9 fields

def test_user_response_normalization():
    """HIGH RISK: Different format"""
    # Test user format

# MEDIUM RISK: Endpoint Coverage (4 tests)
def test_get_repository_success(): pass
def test_get_user_success(): pass
def test_list_issues_success(): pass
def test_search_repositories_success(): pass

# LOW RISK: Basic Functionality (1 test)
def test_client_initialization(): pass
```

**Phase 3: Implementation (20-25 min)**
```python
# github_client.py (~400-500 LOC)

# HIGH RISK: Comprehensive error handling
class ErrorHandler:
    """Centralized error handling (HIGH RISK focus)."""

    @staticmethod
    def handle_response(response: requests.Response):
        """Handle all error scenarios."""
        if response.status_code == 429:
            reset_time = response.headers.get("X-RateLimit-Reset", "unknown")
            remaining = response.headers.get("X-RateLimit-Remaining", "0")
            raise RateLimitError(
                f"Rate limit exceeded. "
                f"{remaining} requests remaining. "
                f"Resets at {reset_time}"
            )
        elif response.status_code == 401:
            raise AuthenticationError(
                "Invalid or missing GitHub token. "
                "Check your token at https://github.com/settings/tokens"
            )
        elif response.status_code == 403:
            raise ForbiddenError("Access forbidden. Check repository visibility.")
        elif response.status_code == 404:
            raise NotFoundError(response.json().get("message", "Not found"))
        elif response.status_code >= 500:
            raise ServerError(
                f"GitHub API error {response.status_code}. Try again later."
            )

# HIGH RISK: Token management
class TokenManager:
    """Centralized token management (HIGH RISK focus)."""

    @staticmethod
    def get_token(explicit_token: Optional[str] = None) -> Optional[str]:
        """Get token from multiple sources."""
        if explicit_token:
            return explicit_token

        # Environment variable
        if env_token := os.getenv("GITHUB_TOKEN"):
            return env_token

        # Config file
        config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"
        if os.path.exists(config_path):
            with open(config_path) as f:
                config = json.load(f)
                return config.get("github", {}).get("token")

        return None

# HIGH RISK: Response normalization
class ResponseNormalizer:
    """Normalize API responses (HIGH RISK focus)."""

    @staticmethod
    def normalize_repository(data: dict) -> dict:
        """Extract relevant fields from 80+ field response."""
        return {
            "name": data["name"],
            "full_name": data["full_name"],
            "description": data.get("description", ""),
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "language": data.get("language", "Unknown"),
            "url": data["html_url"],
            "created_at": data["created_at"],
            "updated_at": data["updated_at"]
        }

class GitHubClient:
    """Main client with risk-driven architecture."""

    def __init__(self, token: Optional[str] = None, timeout: int = 30):
        self.token = TokenManager.get_token(token)
        self.timeout = timeout
        self.base_url = "https://api.github.com"

    def get_repository(self, repo: str) -> dict:
        """Get repository with comprehensive error handling."""
        try:
            response = requests.get(
                f"{self.base_url}/repos/{repo}",
                headers=self._get_headers(),
                timeout=self.timeout
            )

            ErrorHandler.handle_response(response)

            return ResponseNormalizer.normalize_repository(response.json())

        except requests.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        except requests.ConnectionError as e:
            raise NetworkError(f"Network error: {e}")
```

**Testing**:
- Strategic test suite (20 tests)
- 100% focus on high-risk areas
- All tests pass (20/20)
- Efficient coverage

**Time**: 45-55 minutes

**Predicted Score**: 92-96/100

**Strengths**:
- ✅ Excellent error handling (25/25 points)
- ✅ Clean architecture driven by risk analysis
- ✅ Strategic test coverage (20/20 points)
- ✅ All tests passing
- ✅ Efficient time use
- ✅ Production-ready error messages

**Weaknesses**:
- ❌ May be slightly less comprehensive than M2 (lose 1-2 points)
- ❌ Less detailed specification

---

## Predicted Rankings

### Primary Hypothesis (80% confidence): Library Wrapper Pattern

**Expected Rankings**:
1. **Method 4**: 92-96/100 (strategic testing + clean architecture)
2. **Method 2**: 90-94/100 (comprehensive but slightly over-engineered)
3. **Method 3**: 82-86/100 (good tests but weaker abstraction)
4. **Method 1**: 72-76/100 (works but minimal quality)

**Gap**: M4 wins by 2-6 points (similar to library wrapper experiments)

---

### Alternative Hypothesis (20% confidence): Different Pattern

**Expected Rankings**:
1. **Method 2**: 90-94/100 (comprehensive specification wins)
2. **Method 4**: 88-92/100 (strategic but less comprehensive)
3. **Method 3**: 82-86/100 (same as above)
4. **Method 1**: 72-76/100 (same as above)

**Gap**: M2 wins by 2-6 points

---

## Key Differentiators to Watch

### 1. Error Handling (25 points)

**M4 Advantage**:
- Risk analysis identifies rate limiting as CRITICAL
- Strategic tests ensure comprehensive coverage
- Production-ready error messages

**M2 Advantage**:
- Specification phase ensures ALL error scenarios covered
- Centralized ErrorHandler class
- May catch edge cases M4 misses

**Expected**: M4 and M2 tie (24-25/25), M3 gets 20-22/25, M1 gets 14-16/25

---

### 2. Abstraction (10 points)

**M2 Advantage**:
- BaseEndpoint pattern designed upfront
- Perfect separation of concerns
- Clean inheritance hierarchy

**M4 Advantage**:
- Pragmatic classes (ErrorHandler, TokenManager, ResponseNormalizer)
- Risk-driven design
- Clean but less abstract

**Expected**: M2 gets 10/10, M4 gets 9/10, M3 gets 6/10, M1 gets 3/10

---

### 3. Test Coverage (20 points)

**M4 Advantage**:
- Strategic coverage of high-risk areas
- All critical scenarios tested
- Efficient (20 strategic tests)

**M2 Advantage**:
- Comprehensive coverage of ALL scenarios
- May test low-value edge cases
- Thorough (20 comprehensive tests)

**M3 Advantage**:
- TDD ensures good coverage
- Tests written first
- May be 18-19/20 tests passing

**Expected**: M2 gets 20/20, M4 gets 19-20/20, M3 gets 17-18/20, M1 gets 9-11/20

---

## Score Breakdown Predictions

### Method 1: Immediate (72-76/100)

| Category | Predicted Score | Max | Reasoning |
|----------|----------------|-----|-----------|
| API Coverage | 25-27 | 30 | All endpoints work, basic features |
| Error Handling | 14-16 | 25 | Basic error handling, misses edge cases |
| Code Quality | 14-16 | 25 | No abstraction, minimal docs |
| Test Coverage | 9-11 | 20 | Few tests, happy path focus |
| **TOTAL** | **72-76** | 100 | Works but minimal quality |

---

### Method 2: Specification-Driven (90-94/100)

| Category | Predicted Score | Max | Reasoning |
|----------|----------------|-----|-----------|
| API Coverage | 29-30 | 30 | Complete, comprehensive |
| Error Handling | 24-25 | 25 | All scenarios covered |
| Code Quality | 23-24 | 25 | Excellent BaseEndpoint abstraction |
| Test Coverage | 20 | 20 | Complete coverage |
| **TOTAL** | **90-94** | 100 | Comprehensive excellence |

---

### Method 3: Classic TDD (82-86/100)

| Category | Predicted Score | Max | Reasoning |
|----------|----------------|-----|-----------|
| API Coverage | 27-28 | 30 | Complete functionality |
| Error Handling | 20-22 | 25 | Good but may miss edge cases |
| Code Quality | 17-19 | 25 | Decent abstraction, test-driven |
| Test Coverage | 17-18 | 20 | Good but not complete |
| **TOTAL** | **82-86** | 100 | Solid TDD execution |

---

### Method 4: Adaptive TDD (92-96/100)

| Category | Predicted Score | Max | Reasoning |
|----------|----------------|-----|-----------|
| API Coverage | 28-30 | 30 | Complete, strategic focus |
| Error Handling | 25 | 25 | Strategic testing ensures coverage |
| Code Quality | 22-23 | 25 | Clean risk-driven architecture |
| Test Coverage | 19-20 | 20 | Strategic, all critical areas |
| **TOTAL** | **92-96** | 100 | Strategic excellence |

---

## What This Experiment Will Resolve

### If Method 4 Wins (Expected - 80% confidence):

✅ **Library Wrapper pattern extends to REST APIs**
- API wrapping = library wrapping
- Strategic testing + clean architecture optimal
- Pattern confidence: N=5 → N=6 (ROBUST → VERY STRONG)

✅ **spawn-solutions Guidance**:
- Use Method 4 for ALL API client wrappers
- Apply same principles as library wrappers
- Strategic error handling critical

✅ **Pattern Confidence Update**:
- Library Wrapper → VERY STRONG (N=6, 100% consistency)
- Average M4 score: 94.0/100 across all library/API wrappers

---

### If Method 2 Wins (Unexpected - 20% confidence):

✅ **REST APIs have hidden complexity**
- Multi-endpoint APIs require comprehensive specification
- Complex error handling favors upfront design
- spawn-solutions guidance: Use M2 for complex API clients

✅ **Pattern Split**:
- Simple library wrappers → M4
- Complex REST APIs → M2
- Need more experiments to map boundary

---

### If Gap is Small (<3 points):

✅ **Context-dependent within API domain**
- Simple APIs (few endpoints) → M4 optimal
- Complex APIs (many endpoints) → M2 optimal
- Requires more experiments to map spectrum

---

## Expected Winner

**Primary Prediction (80% confidence)**: Method 4 wins 92-96/100

**Reasoning**:
1. **Library Wrapper pattern proven** (N=5, 100% consistency)
2. **API wrapping is library wrapping** (wrap external interface)
3. **Strategic testing excels at error handling** (rate limits, timeouts)
4. **Well-defined API contracts** (GitHub API is mature)
5. **Similar to previous wrappers** (XGBoost: M4 98/100, Prophet: M4 96/100)

**Alternative (20% confidence)**: Method 2 wins 90-94/100

**Reasoning**:
1. **Multiple endpoints** benefit from comprehensive specification
2. **Complex error landscape** (7+ error types)
3. **Similar to LLM API wrapper** (M2: 95/100)

---

## Cost & Time Predictions

**Cost**: $0 (GitHub API is free)

**Time**:
| Method | Predicted Time |
|--------|---------------|
| Method 1 | 20-25 min |
| Method 2 | 55-65 min |
| Method 3 | 50-60 min |
| Method 4 | 45-55 min |

**Total Parallel Execution**: 65 minutes (longest method)
**Evaluation**: 30-40 minutes
**Total Experiment**: ~100 minutes

---

## Success Metrics

**Pattern Validation**:
- If M4 wins: Library Wrapper pattern extends to REST APIs ✓
- If M2 wins: REST APIs are different domain ✓
- Either way: API integration methodology established ✓

**spawn-solutions Impact**:
- Guidance for ALL API client wrappers
- Critical for service evaluation (Tier 2/3)
- Informs future API experiments

---

**Status**: Predictions complete, ready for execution
**Next**: Execute all 4 methods in parallel
