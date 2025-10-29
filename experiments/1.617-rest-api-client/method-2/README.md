# GitHub REST API Client

**Method**: Method 2 - Specification-Driven Development
**Pattern**: Library Wrapper
**Date**: 2025-10-29

A clean, Pythonic wrapper for the GitHub REST API with comprehensive error handling, response normalization, and multiple authentication methods.

---

## Features

- **5 Core Endpoints**: Repository details, user profiles, issues, authenticated user, repository search
- **Custom Exception Hierarchy**: 7+ exception types for precise error handling
- **Response Normalization**: Reduces 80+ field responses to 8-10 relevant fields
- **Multiple Authentication**: Explicit token, environment variable, or config file
- **Clean Abstraction**: BaseEndpoint pattern eliminates code duplication
- **Comprehensive Testing**: 20 tests (15 mocked, 5 integration)

---

## Installation

```bash
# Install dependencies
pip install requests pytest pytest-mock

# No package installation needed - use directly
python demo.py
```

---

## Quick Start

```python
from github_client import GitHubClient

# Create client (loads token from config file)
client = GitHubClient.from_config()

# Get repository details
repo = client.get_repository("torvalds/linux")
print(f"{repo['name']}: {repo['stars']} stars")

# Get user profile
user = client.get_user("torvalds")
print(f"{user['name']}: {user['followers']} followers")

# List repository issues
issues = client.list_issues("owner/repo", state="open")
for issue in issues:
    print(f"#{issue['number']}: {issue['title']}")

# Get authenticated user
user = client.get_authenticated_user()
print(f"Logged in as: {user['login']}")

# Search repositories
repos = client.search_repositories("language:python stars:>1000")
for repo in repos:
    print(f"{repo['full_name']}: {repo['stars']} stars")
```

---

## Authentication

### Method 1: Explicit Token

```python
client = GitHubClient(token="ghp_your_token_here")
```

### Method 2: Environment Variable

```bash
export GITHUB_TOKEN="ghp_your_token_here"
```

```python
client = GitHubClient()  # Reads from GITHUB_TOKEN
```

### Method 3: Config File

Create `/home/ivanadamin/spawn-experiments/api-keys.json`:

```json
{
    "github": {
        "token": "ghp_your_token_here",
        "base_url": "https://api.github.com"
    }
}
```

```python
client = GitHubClient.from_config()
```

**Get a GitHub Token**:
1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `public_repo`, `read:user`
4. Generate and copy token

---

## API Reference

### GitHubClient

Main interface for GitHub API operations.

```python
client = GitHubClient(
    token=None,           # GitHub token (optional)
    timeout=30,           # Request timeout in seconds
    base_url="https://api.github.com"  # API base URL
)
```

#### get_repository(repo: str) -> dict

Get repository details.

```python
repo = client.get_repository("owner/repo")

# Returns:
{
    "name": "repo",
    "full_name": "owner/repo",
    "description": "Repository description",
    "stars": 1234,
    "forks": 567,
    "language": "Python",
    "url": "https://github.com/owner/repo",
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2025-10-29T00:00:00Z"
}
```

**Raises**:
- `NotFoundError`: Repository doesn't exist
- `RateLimitError`: Rate limit exceeded
- `AuthenticationError`: Invalid token (for private repos)

#### get_user(username: str) -> dict

Get user profile.

```python
user = client.get_user("username")

# Returns:
{
    "login": "username",
    "name": "User Name",
    "bio": "User bio",
    "company": "Company Name",
    "location": "City, Country",
    "public_repos": 50,
    "followers": 1000,
    "following": 100,
    "created_at": "2015-01-01T00:00:00Z"
}
```

**Raises**:
- `NotFoundError`: User doesn't exist
- `RateLimitError`: Rate limit exceeded

#### list_issues(repo: str, state: str = "open", limit: int = 30) -> List[dict]

List repository issues.

```python
issues = client.list_issues("owner/repo", state="open", limit=10)

# Returns:
[
    {
        "number": 123,
        "title": "Issue title",
        "state": "open",
        "author": "username",
        "created_at": "2025-10-29T12:00:00Z",
        "updated_at": "2025-10-29T13:00:00Z",
        "comments": 5,
        "url": "https://github.com/owner/repo/issues/123"
    },
    ...
]
```

**Parameters**:
- `state`: "open", "closed", or "all"
- `limit`: Maximum issues to return (1-100)

**Raises**:
- `NotFoundError`: Repository doesn't exist
- `RateLimitError`: Rate limit exceeded

#### get_authenticated_user() -> dict

Get currently authenticated user (requires token).

```python
user = client.get_authenticated_user()

# Returns:
{
    "login": "your-username",
    "name": "Your Name",
    "email": "you@example.com",
    "bio": "Your bio",
    "company": "Your Company",
    "location": "Your Location",
    "public_repos": 50,
    "followers": 100,
    "following": 50
}
```

**Raises**:
- `AuthenticationError`: No valid token
- `RateLimitError`: Rate limit exceeded

#### search_repositories(query: str, limit: int = 30) -> List[dict]

Search repositories.

```python
repos = client.search_repositories("language:python stars:>1000", limit=10)

# Returns: List of repository dictionaries (same format as get_repository)
```

**Query Examples**:
- `"language:python stars:>1000"` - Python repos with 1000+ stars
- `"deep learning in:name,description"` - Repos about deep learning
- `"user:torvalds"` - Repos by user torvalds

**Parameters**:
- `limit`: Maximum results to return (1-100)

**Raises**:
- `RateLimitError`: Rate limit exceeded
- `ServerError`: Search service error

---

## Error Handling

### Exception Hierarchy

```
GitHubAPIError (base)
├── RateLimitError (429)
├── NotFoundError (404)
├── AuthenticationError (401)
├── ForbiddenError (403)
├── ServerError (500+)
├── TimeoutError
└── NetworkError
```

### Error Handling Examples

#### Rate Limit

```python
from github_client import RateLimitError
import time

try:
    repo = client.get_repository("owner/repo")
except RateLimitError as e:
    print(f"Rate limited until: {e.reset_time}")
    print(f"Limit: {e.limit}, Remaining: {e.remaining}")

    # Wait until reset
    wait_time = e.reset_time - time.time()
    time.sleep(wait_time)
```

#### Not Found

```python
from github_client import NotFoundError

try:
    repo = client.get_repository("nonexistent/repo")
except NotFoundError:
    print("Repository not found")
```

#### Authentication

```python
from github_client import AuthenticationError

try:
    user = client.get_authenticated_user()
except AuthenticationError:
    print("Invalid or missing token")
```

#### Catch All Errors

```python
from github_client import GitHubAPIError

try:
    repo = client.get_repository("owner/repo")
except GitHubAPIError as e:
    print(f"API error: {e}")
    print(f"Status code: {e.status_code}")
```

---

## Response Normalization

GitHub API returns verbose responses (50-80+ fields per resource). This client normalizes responses to 8-10 relevant fields.

### Before (GitHub API)

```json
{
    "id": 123456,
    "node_id": "MDEwOlJlcG9zaXRvcnkxMjM0NTY=",
    "name": "repo",
    "full_name": "owner/repo",
    "owner": { /* 30+ fields */ },
    "private": false,
    "html_url": "https://github.com/owner/repo",
    "description": "Description",
    "fork": false,
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2025-10-29T00:00:00Z",
    "pushed_at": "2025-10-29T00:00:00Z",
    "git_url": "git://github.com/owner/repo.git",
    "ssh_url": "git@github.com:owner/repo.git",
    /* ... 60+ more fields */
}
```

### After (Normalized)

```json
{
    "name": "repo",
    "full_name": "owner/repo",
    "description": "Description",
    "stars": 1234,
    "forks": 567,
    "language": "Python",
    "url": "https://github.com/owner/repo",
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2025-10-29T00:00:00Z"
}
```

**Benefits**:
- Simpler client code
- Reduced memory usage
- Consistent interface
- Easier testing

---

## Rate Limiting

GitHub API has rate limits:
- **Unauthenticated**: 60 requests/hour
- **Authenticated**: 5,000 requests/hour

**Tip**: Always use authentication for production applications.

When rate limited, the client raises `RateLimitError` with:
- `reset_time`: Unix timestamp when limit resets
- `limit`: Maximum requests per hour
- `remaining`: Requests remaining (will be 0)

---

## Architecture

### Design Pattern: BaseEndpoint Abstraction

```python
BaseEndpoint (Abstract)
├── Common request handling
├── Error handling
├── Header management
└── Response validation

Concrete Endpoints:
├── RepositoryEndpoint
├── UserEndpoint
├── IssuesEndpoint
├── AuthenticatedUserEndpoint
└── SearchEndpoint
```

### Key Design Principles

1. **DRY (Don't Repeat Yourself)**: BaseEndpoint eliminates duplication
2. **Single Responsibility**: Each endpoint handles one resource type
3. **Open/Closed**: Easy to add new endpoints without modifying existing code
4. **Dependency Inversion**: Endpoints depend on abstraction, not concretions

---

## Testing

### Run Tests

```bash
# Run all tests
pytest test_github_client.py -v

# Run specific test category
pytest test_github_client.py -v -k "error"
pytest test_github_client.py -v -k "normalization"
pytest test_github_client.py -v -k "integration"

# Run with coverage
pytest test_github_client.py --cov=github_client --cov-report=html
```

### Test Coverage

- **Error Handling**: 8 tests (7 mocked + 1 in integration)
- **Response Normalization**: 3 tests (all mocked)
- **Configuration**: 3 tests (2 mocked + 1 integration)
- **Validation**: 2 tests (all mocked)
- **Integration**: 5 tests (all real API calls)

**Total**: 20 tests

### Integration Tests

Integration tests use real GitHub API:
- `torvalds/linux` - Well-known public repository
- `torvalds` - Well-known user
- `octocat/Hello-World` - GitHub's demo repository
- Authenticated user endpoint (requires valid token)
- Repository search

**Cost**: $0 (GitHub API is free)

---

## Demo

Run the interactive demo:

```bash
python demo.py
```

Demonstrates:
1. Get repository details
2. Get user profile
3. List issues
4. Get authenticated user
5. Search repositories
6. Error handling
7. Authentication methods
8. Response normalization
9. Rate limiting

---

## Development Method: Specification-Driven

This implementation follows **Method 2: Specification-Driven Development**.

### Approach

1. **Phase 1: Complete Specification** (25-30 min)
   - Write comprehensive SPECIFICATION.md
   - Design exception hierarchy
   - Define BaseEndpoint abstraction
   - Plan all endpoints and normalization
   - Document error handling strategy

2. **Phase 2: Implementation** (30-35 min)
   - Implement according to specification
   - No design decisions during coding
   - Specification serves as blueprint

### Benefits

- **No Code Duplication**: BaseEndpoint pattern eliminates repetition
- **Consistent Error Handling**: All endpoints use same strategy
- **Clear Architecture**: Specification serves as blueprint
- **Easier Testing**: Well-defined interfaces
- **Better Maintainability**: Clear structure for adding endpoints

---

## Configuration

### Default Settings

```python
DEFAULT_TIMEOUT = 30  # seconds
DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_API_VERSION = "2022-11-28"
```

### Custom Configuration

```python
# Custom timeout
client = GitHubClient(token="ghp_...", timeout=60)

# GitHub Enterprise
client = GitHubClient(
    token="ghp_...",
    base_url="https://github.company.com/api/v3"
)
```

---

## Common Use Cases

### Get Repository Statistics

```python
repo = client.get_repository("owner/repo")
print(f"Stars: {repo['stars']}")
print(f"Forks: {repo['forks']}")
print(f"Language: {repo['language']}")
```

### Find Popular Repositories

```python
repos = client.search_repositories("language:python stars:>10000", limit=10)
for repo in repos:
    print(f"{repo['full_name']}: {repo['stars']} stars")
```

### Monitor Repository Issues

```python
issues = client.list_issues("owner/repo", state="open")
print(f"Open issues: {len(issues)}")

for issue in issues:
    if issue['comments'] == 0:
        print(f"Needs attention: #{issue['number']} - {issue['title']}")
```

### Get User Statistics

```python
user = client.get_user("username")
print(f"Repos: {user['public_repos']}")
print(f"Followers: {user['followers']}")
print(f"Following: {user['following']}")
```

---

## Troubleshooting

### "Token required" Error

Make sure you have a valid GitHub token:

```python
# Check if token is set
client = GitHubClient.from_config()
print(f"Token: {client.token[:10]}...")  # Should show token prefix
```

### Rate Limit Exceeded

Use authenticated requests (5000/hour vs 60/hour):

```python
# Authenticated (5000 requests/hour)
client = GitHubClient(token="ghp_...")

# vs Unauthenticated (60 requests/hour)
client = GitHubClient()  # No token
```

### Repository Not Found

Check the repository format (must be "owner/repo"):

```python
# Correct
repo = client.get_repository("torvalds/linux")

# Wrong - will raise ValueError
repo = client.get_repository("linux")
```

---

## Contributing

This is an experimental implementation for pattern testing. Not open for contributions.

---

## License

MIT License - Experimental code for research purposes.

---

## Files

- `github_client.py` - Main implementation (~600 lines)
- `test_github_client.py` - Test suite (~400 lines, 20 tests)
- `demo.py` - Interactive demo (~200 lines)
- `README.md` - Documentation (this file)
- `SPECIFICATION.md` - Complete architectural specification (~1000 lines)

---

## Comparison to Other Methods

**Method 1 (Immediate)**: Write code directly without specification
**Method 2 (Specification-Driven)**: This implementation - design first, then implement
**Method 4 (Adaptive TDD)**: Test-driven with risk analysis

Expected outcome: Method 2 produces cleaner, more maintainable code with less duplication.

---

## GitHub API Documentation

Official documentation: https://docs.github.com/en/rest

Endpoints used:
- GET `/repos/{owner}/{repo}` - Get repository
- GET `/users/{username}` - Get user
- GET `/repos/{owner}/{repo}/issues` - List issues
- GET `/user` - Get authenticated user
- GET `/search/repositories` - Search repositories

---

## Summary

This GitHub REST API client provides a clean, Pythonic interface for common GitHub operations with:

- Simple, intuitive API
- Comprehensive error handling
- Response normalization
- Multiple authentication methods
- Full test coverage
- Clean architecture

Perfect for building GitHub integrations, monitoring tools, and automation scripts.
