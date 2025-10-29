# GitHub API Client - Method 1 (Immediate Implementation)

Simple, fast Python wrapper for GitHub REST API.

## Quick Start

```python
from github_client import GitHubClient

# Create client from config file
client = GitHubClient.from_config()

# Or with explicit token
client = GitHubClient(token="ghp_your_token_here")

# Get repository details
repo = client.get_repository("torvalds/linux")
print(f"{repo['name']}: {repo['stars']} stars")

# Get user profile
user = client.get_user("torvalds")
print(f"{user['name']}: {user['followers']} followers")

# List issues
issues = client.list_issues("owner/repo", state="open", limit=10)
for issue in issues:
    print(f"#{issue['number']}: {issue['title']}")

# Search repositories
repos = client.search_repositories("language:python stars:>1000", limit=5)
for repo in repos:
    print(f"{repo['full_name']}: {repo['stars']} stars")
```

## Installation

```bash
pip install requests pytest pytest-mock
```

## Features

- **5 Core Endpoints**: Get repository, get user, list issues, get authenticated user, search repositories
- **Clean Interface**: Simple, Pythonic API
- **Error Handling**: Rate limiting, 404, authentication, network errors
- **Response Normalization**: Simplifies GitHub's 80+ field responses to 9 essential fields
- **Multiple Auth Options**: Explicit token, environment variable, or config file

## Error Handling

```python
from github_client import (
    NotFoundError,
    RateLimitError,
    AuthenticationError,
    ForbiddenError,
    ServerError
)

try:
    repo = client.get_repository("owner/repo")
except NotFoundError:
    print("Repository not found")
except RateLimitError as e:
    print(f"Rate limit exceeded: {e}")
except AuthenticationError:
    print("Invalid token")
```

## Running Tests

```bash
# Run all tests
pytest test_github_client.py -v

# Run only mocked tests (fast)
pytest test_github_client.py -v -k "not real"

# Run only integration tests (real API calls)
pytest test_github_client.py -v -k "real"
```

## Running Demo

```bash
python demo.py
```

## Authentication

### Option 1: Config File (Recommended)
```python
client = GitHubClient.from_config()
```

### Option 2: Environment Variable
```bash
export GITHUB_TOKEN="ghp_your_token"
```
```python
client = GitHubClient()
```

### Option 3: Explicit Token
```python
client = GitHubClient(token="ghp_your_token")
```

## Response Format

Normalized responses contain only essential fields:

### Repository
```python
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

### User
```python
{
    "login": "username",
    "name": "Full Name",
    "bio": "Bio text",
    "followers": 100,
    "following": 50,
    "public_repos": 25,
    "url": "https://github.com/username",
    "created_at": "2015-01-01T00:00:00Z"
}
```

### Issue
```python
{
    "number": 1,
    "title": "Issue title",
    "state": "open",
    "user": "username",
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2020-01-02T00:00:00Z",
    "comments": 5,
    "url": "https://github.com/owner/repo/issues/1"
}
```

## Implementation Approach

**Method 1: Immediate Implementation**
- Built quickly, prioritized getting it working
- Simple if/elif error handling (no complex base classes)
- Basic response normalization
- Focus on happy path
- Minimal testing with mocks
- Target: 20-25 minutes

## API Coverage

- `get_repository(repo)` - Get repository details
- `get_user(username)` - Get user profile
- `list_issues(repo, state, limit)` - List repository issues
- `get_authenticated_user()` - Get current user
- `search_repositories(query, limit)` - Search repositories
