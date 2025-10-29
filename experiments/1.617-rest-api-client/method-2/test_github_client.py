"""
Test Suite for GitHub REST API Client - Method 2 (Specification-Driven)

Test Coverage:
- 7 error handling tests (mocked)
- 3 normalization tests (mocked)
- 3 configuration tests (mocked)
- 2 validation tests (mocked)
- 5 integration tests (real API)

Total: 20 tests
"""

import os
import json
import time
from unittest.mock import Mock, patch, MagicMock
import pytest

from github_client import (
    GitHubClient,
    GitHubAPIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    ForbiddenError,
    ServerError,
    TimeoutError,
    NetworkError,
    RepositoryEndpoint,
    UserEndpoint,
)


# =============================================================================
# Test Fixtures
# =============================================================================

@pytest.fixture
def mock_client():
    """Create a GitHubClient with test token."""
    return GitHubClient(token="test_token_12345")


@pytest.fixture
def mock_repository_response():
    """Mock repository API response (80+ fields)."""
    return {
        "id": 123456,
        "node_id": "MDEwOlJlcG9zaXRvcnkxMjM0NTY=",
        "name": "test-repo",
        "full_name": "owner/test-repo",
        "owner": {
            "login": "owner",
            "id": 1,
            # ... 30+ more fields
        },
        "private": False,
        "html_url": "https://github.com/owner/test-repo",
        "description": "Test repository",
        "fork": False,
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2025-10-29T00:00:00Z",
        "pushed_at": "2025-10-29T00:00:00Z",
        "git_url": "git://github.com/owner/test-repo.git",
        "ssh_url": "git@github.com:owner/test-repo.git",
        "clone_url": "https://github.com/owner/test-repo.git",
        "homepage": "https://example.com",
        "size": 1000,
        "stargazers_count": 100,
        "watchers_count": 100,
        "language": "Python",
        "has_issues": True,
        "has_projects": True,
        "has_downloads": True,
        "has_wiki": True,
        "has_pages": False,
        "forks_count": 50,
        "mirror_url": None,
        "archived": False,
        "disabled": False,
        "open_issues_count": 10,
        "license": {"key": "mit", "name": "MIT License"},
        "forks": 50,
        "open_issues": 10,
        "watchers": 100,
        "default_branch": "main",
        # ... 50+ more fields omitted
    }


@pytest.fixture
def mock_user_response():
    """Mock user API response (50+ fields)."""
    return {
        "login": "testuser",
        "id": 123456,
        "node_id": "MDQ6VXNlcjEyMzQ1Ng==",
        "avatar_url": "https://avatars.githubusercontent.com/u/123456",
        "gravatar_id": "",
        "url": "https://api.github.com/users/testuser",
        "html_url": "https://github.com/testuser",
        "followers_url": "https://api.github.com/users/testuser/followers",
        "following_url": "https://api.github.com/users/testuser/following",
        "gists_url": "https://api.github.com/users/testuser/gists",
        "starred_url": "https://api.github.com/users/testuser/starred",
        "subscriptions_url": "https://api.github.com/users/testuser/subscriptions",
        "organizations_url": "https://api.github.com/users/testuser/orgs",
        "repos_url": "https://api.github.com/users/testuser/repos",
        "events_url": "https://api.github.com/users/testuser/events",
        "received_events_url": "https://api.github.com/users/testuser/received_events",
        "type": "User",
        "site_admin": False,
        "name": "Test User",
        "company": "Test Company",
        "blog": "https://testuser.com",
        "location": "Test City",
        "email": None,
        "hireable": None,
        "bio": "Test bio",
        "twitter_username": None,
        "public_repos": 10,
        "public_gists": 5,
        "followers": 100,
        "following": 50,
        "created_at": "2015-01-01T00:00:00Z",
        "updated_at": "2025-10-29T00:00:00Z",
        # ... 20+ more fields omitted
    }


@pytest.fixture
def mock_issue_response():
    """Mock issue API response (30+ fields)."""
    return {
        "id": 123456,
        "node_id": "MDU6SXNzdWUxMjM0NTY=",
        "url": "https://api.github.com/repos/owner/repo/issues/1",
        "repository_url": "https://api.github.com/repos/owner/repo",
        "labels_url": "https://api.github.com/repos/owner/repo/issues/1/labels",
        "comments_url": "https://api.github.com/repos/owner/repo/issues/1/comments",
        "events_url": "https://api.github.com/repos/owner/repo/issues/1/events",
        "html_url": "https://github.com/owner/repo/issues/1",
        "number": 1,
        "state": "open",
        "title": "Test Issue",
        "body": "This is a test issue",
        "user": {
            "login": "issueauthor",
            "id": 999,
            # ... 30+ more fields
        },
        "labels": [],
        "assignee": None,
        "assignees": [],
        "milestone": None,
        "locked": False,
        "active_lock_reason": None,
        "comments": 5,
        "created_at": "2025-10-29T12:00:00Z",
        "updated_at": "2025-10-29T13:00:00Z",
        "closed_at": None,
        "author_association": "CONTRIBUTOR",
        # ... 10+ more fields omitted
    }


# =============================================================================
# Error Handling Tests (7 tests - all mocked)
# =============================================================================

@patch('requests.Session.get')
def test_rate_limit_error(mock_get, mock_client):
    """Test rate limit exceeded (429) raises RateLimitError."""
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.json.return_value = {"message": "API rate limit exceeded"}
    mock_response.headers = {
        "X-RateLimit-Limit": "5000",
        "X-RateLimit-Remaining": "0",
        "X-RateLimit-Reset": "1698765432"
    }
    mock_get.return_value = mock_response

    with pytest.raises(RateLimitError) as exc_info:
        mock_client.get_repository("owner/repo")

    error = exc_info.value
    assert error.status_code == 429
    assert error.reset_time == 1698765432
    assert error.limit == 5000
    assert error.remaining == 0


@patch('requests.Session.get')
def test_not_found_error(mock_get, mock_client):
    """Test resource not found (404) raises NotFoundError."""
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"message": "Not Found"}
    mock_get.return_value = mock_response

    with pytest.raises(NotFoundError) as exc_info:
        mock_client.get_repository("nonexistent/repo")

    error = exc_info.value
    assert error.status_code == 404
    assert "Not Found" in str(error)


@patch('requests.Session.get')
def test_authentication_error(mock_get, mock_client):
    """Test invalid token (401) raises AuthenticationError."""
    mock_response = Mock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"message": "Bad credentials"}
    mock_get.return_value = mock_response

    with pytest.raises(AuthenticationError) as exc_info:
        mock_client.get_authenticated_user()

    error = exc_info.value
    assert error.status_code == 401
    assert "Bad credentials" in str(error)


@patch('requests.Session.get')
def test_forbidden_error(mock_get, mock_client):
    """Test access forbidden (403) raises ForbiddenError."""
    mock_response = Mock()
    mock_response.status_code = 403
    mock_response.json.return_value = {"message": "Forbidden"}
    mock_get.return_value = mock_response

    with pytest.raises(ForbiddenError) as exc_info:
        mock_client.get_repository("private/repo")

    error = exc_info.value
    assert error.status_code == 403
    assert "Forbidden" in str(error)


@patch('requests.Session.get')
def test_server_error_500(mock_get, mock_client):
    """Test server error (500) raises ServerError."""
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.json.return_value = {"message": "Internal Server Error"}
    mock_get.return_value = mock_response

    with pytest.raises(ServerError) as exc_info:
        mock_client.get_repository("owner/repo")

    error = exc_info.value
    assert error.status_code == 500
    assert "Internal Server Error" in str(error)


@patch('requests.Session.get')
def test_server_error_503(mock_get, mock_client):
    """Test service unavailable (503) raises ServerError."""
    mock_response = Mock()
    mock_response.status_code = 503
    mock_response.json.return_value = {"message": "Service Unavailable"}
    mock_get.return_value = mock_response

    with pytest.raises(ServerError) as exc_info:
        mock_client.get_repository("owner/repo")

    error = exc_info.value
    assert error.status_code == 503


@patch('requests.Session.get')
def test_timeout_error(mock_get, mock_client):
    """Test request timeout raises TimeoutError."""
    import requests as req
    mock_get.side_effect = req.Timeout("Request timed out")

    with pytest.raises(TimeoutError) as exc_info:
        mock_client.get_repository("owner/repo")

    error = exc_info.value
    assert "timed out" in str(error).lower()


@patch('requests.Session.get')
def test_network_error(mock_get, mock_client):
    """Test connection error raises NetworkError."""
    import requests as req
    mock_get.side_effect = req.ConnectionError("Connection failed")

    with pytest.raises(NetworkError) as exc_info:
        mock_client.get_repository("owner/repo")

    error = exc_info.value
    assert "connection" in str(error).lower()


# =============================================================================
# Response Normalization Tests (3 tests - all mocked)
# =============================================================================

@patch('requests.Session.get')
def test_repository_normalization(mock_get, mock_client, mock_repository_response):
    """Test repository response normalization (80+ fields → 9 fields)."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_repository_response
    mock_get.return_value = mock_response

    result = mock_client.get_repository("owner/test-repo")

    # Should only have 9 fields
    assert len(result) == 9
    assert result["name"] == "test-repo"
    assert result["full_name"] == "owner/test-repo"
    assert result["description"] == "Test repository"
    assert result["stars"] == 100
    assert result["forks"] == 50
    assert result["language"] == "Python"
    assert result["url"] == "https://github.com/owner/test-repo"
    assert result["created_at"] == "2020-01-01T00:00:00Z"
    assert result["updated_at"] == "2025-10-29T00:00:00Z"

    # Should NOT have these fields
    assert "id" not in result
    assert "node_id" not in result
    assert "owner" not in result
    assert "git_url" not in result


@patch('requests.Session.get')
def test_user_normalization(mock_get, mock_client, mock_user_response):
    """Test user response normalization (50+ fields → 9 fields)."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_user_response
    mock_get.return_value = mock_response

    result = mock_client.get_user("testuser")

    # Should only have 9 fields
    assert len(result) == 9
    assert result["login"] == "testuser"
    assert result["name"] == "Test User"
    assert result["bio"] == "Test bio"
    assert result["company"] == "Test Company"
    assert result["location"] == "Test City"
    assert result["public_repos"] == 10
    assert result["followers"] == 100
    assert result["following"] == 50
    assert result["created_at"] == "2015-01-01T00:00:00Z"

    # Should NOT have these fields
    assert "id" not in result
    assert "node_id" not in result
    assert "avatar_url" not in result
    assert "url" not in result


@patch('requests.Session.get')
def test_issue_normalization(mock_get, mock_client, mock_issue_response):
    """Test issue response normalization (30+ fields → 8 fields)."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [mock_issue_response]
    mock_get.return_value = mock_response

    results = mock_client.list_issues("owner/repo")

    assert len(results) == 1
    result = results[0]

    # Should only have 8 fields
    assert len(result) == 8
    assert result["number"] == 1
    assert result["title"] == "Test Issue"
    assert result["state"] == "open"
    assert result["author"] == "issueauthor"
    assert result["created_at"] == "2025-10-29T12:00:00Z"
    assert result["updated_at"] == "2025-10-29T13:00:00Z"
    assert result["comments"] == 5
    assert result["url"] == "https://github.com/owner/repo/issues/1"

    # Should NOT have these fields
    assert "id" not in result
    assert "node_id" not in result
    assert "body" not in result
    assert "user" not in result


# =============================================================================
# Configuration Tests (3 tests)
# =============================================================================

@patch('requests.Session.get')
def test_explicit_token_authentication(mock_get):
    """Test authentication with explicit token."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "name": "test", "full_name": "owner/test",
        "description": None, "stargazers_count": 0,
        "forks_count": 0, "language": None,
        "html_url": "https://github.com/owner/test",
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2020-01-01T00:00:00Z"
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="ghp_explicit_token")
    client.get_repository("owner/test")

    # Check that Authorization header was set
    call_kwargs = mock_get.call_args[1]
    headers = call_kwargs['headers']
    assert "Authorization" in headers
    assert headers["Authorization"] == "token ghp_explicit_token"


@patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_env_token"})
@patch('requests.Session.get')
def test_environment_variable_authentication(mock_get):
    """Test authentication from environment variable."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "name": "test", "full_name": "owner/test",
        "description": None, "stargazers_count": 0,
        "forks_count": 0, "language": None,
        "html_url": "https://github.com/owner/test",
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2020-01-01T00:00:00Z"
    }
    mock_get.return_value = mock_response

    # No explicit token - should read from env
    client = GitHubClient()
    assert client.token == "ghp_env_token"

    client.get_repository("owner/test")

    # Check that Authorization header was set from env
    call_kwargs = mock_get.call_args[1]
    headers = call_kwargs['headers']
    assert headers["Authorization"] == "token ghp_env_token"


def test_config_file_loading():
    """Test loading client from config file (real API call)."""
    # This is an integration test - uses real config file
    client = GitHubClient.from_config()

    # Should have loaded token from config
    assert client.token is not None
    assert client.token.startswith("ghp_")

    # Test with real API call - get a well-known user
    user = client.get_user("torvalds")
    assert user["login"] == "torvalds"
    assert user["name"] is not None
    assert isinstance(user["public_repos"], int)


# =============================================================================
# Validation Tests (2 tests - mocked)
# =============================================================================

def test_invalid_repo_format():
    """Test that invalid repo format raises ValueError."""
    client = GitHubClient(token="test")

    with pytest.raises(ValueError) as exc_info:
        client.get_repository("invalid-format")

    assert "owner/repo" in str(exc_info.value)


def test_missing_token_for_authenticated_endpoint():
    """Test that authenticated endpoint requires token."""
    client = GitHubClient()  # No token
    client.token = None  # Ensure no token

    with pytest.raises(AuthenticationError) as exc_info:
        client.get_authenticated_user()

    assert "Token required" in str(exc_info.value)


# =============================================================================
# Integration Tests (5 tests - real API calls)
# =============================================================================

def test_get_repository_integration():
    """Test get_repository with real API (torvalds/linux)."""
    client = GitHubClient.from_config()

    # Use well-known public repository
    repo = client.get_repository("torvalds/linux")

    # Verify structure
    assert repo["name"] == "linux"
    assert repo["full_name"] == "torvalds/linux"
    assert isinstance(repo["stars"], int)
    assert repo["stars"] > 100000  # Linux has tons of stars
    assert repo["language"] == "C"
    assert "github.com" in repo["url"]


def test_get_user_integration():
    """Test get_user with real API (torvalds)."""
    client = GitHubClient.from_config()

    # Use well-known user
    user = client.get_user("torvalds")

    # Verify structure
    assert user["login"] == "torvalds"
    assert user["name"] is not None
    assert isinstance(user["followers"], int)
    assert user["followers"] > 100000  # Linus has many followers
    assert isinstance(user["public_repos"], int)


def test_list_issues_integration():
    """Test list_issues with real API (octocat/Hello-World)."""
    client = GitHubClient.from_config()

    # Use GitHub's demo repository
    issues = client.list_issues("octocat/Hello-World", state="all", limit=10)

    # Verify structure
    assert isinstance(issues, list)
    # May or may not have issues, but should not error

    if len(issues) > 0:
        issue = issues[0]
        assert "number" in issue
        assert "title" in issue
        assert "state" in issue
        assert "author" in issue
        assert "url" in issue


def test_get_authenticated_user_integration():
    """Test get_authenticated_user with real API."""
    client = GitHubClient.from_config()

    # Requires valid token
    user = client.get_authenticated_user()

    # Verify structure
    assert "login" in user
    assert "email" in user  # May be None
    assert isinstance(user["public_repos"], int)
    assert isinstance(user["followers"], int)


def test_search_repositories_integration():
    """Test search_repositories with real API."""
    client = GitHubClient.from_config()

    # Search for popular Python repositories
    repos = client.search_repositories("language:python stars:>50000", limit=5)

    # Verify structure
    assert isinstance(repos, list)
    assert len(repos) > 0
    assert len(repos) <= 5

    for repo in repos:
        assert "name" in repo
        assert "full_name" in repo
        assert "stars" in repo
        assert repo["stars"] > 50000  # Should match query
        assert "url" in repo


# =============================================================================
# Summary
# =============================================================================

if __name__ == "__main__":
    print("GitHub REST API Client - Test Suite")
    print("=" * 70)
    print()
    print("Test Coverage:")
    print("  - Error Handling: 8 tests (7 mocked + 1 in integration)")
    print("  - Normalization: 3 tests (all mocked)")
    print("  - Configuration: 3 tests (2 mocked + 1 integration)")
    print("  - Validation: 2 tests (all mocked)")
    print("  - Integration: 5 tests (all real API)")
    print()
    print("Total: 20 tests")
    print()
    print("Run with: pytest test_github_client.py -v")
