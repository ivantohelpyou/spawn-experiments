"""
Tests for GitHub REST API Client - Method 1

Most tests are mocked, with 3-4 real API calls for integration testing.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
import requests
from github_client import (
    GitHubClient,
    GitHubAPIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    ForbiddenError,
    ServerError
)


# Test fixtures
@pytest.fixture
def client():
    """Create a test client with dummy token"""
    return GitHubClient(token="test_token_123")


@pytest.fixture
def mock_response():
    """Create a mock response object"""
    mock = Mock()
    mock.status_code = 200
    mock.headers = {}
    return mock


# Integration Tests (Real API Calls)
def test_get_repository_real():
    """TC1: Get repository (real API call)"""
    client = GitHubClient.from_config()
    repo = client.get_repository("torvalds/linux")

    assert repo["name"] == "linux"
    assert repo["full_name"] == "torvalds/linux"
    assert "stars" in repo
    assert repo["stars"] > 100000  # Linux kernel is very popular
    assert repo["language"] == "C"


def test_get_user_real():
    """TC3: Get user (real API call)"""
    client = GitHubClient.from_config()
    user = client.get_user("torvalds")

    assert user["login"] == "torvalds"
    assert user["name"] == "Linus Torvalds"
    assert "followers" in user
    assert user["followers"] > 100000


def test_list_issues_real():
    """TC5: List issues (real API call)"""
    client = GitHubClient.from_config()
    issues = client.list_issues("octocat/Hello-World", state="all", limit=5)

    assert isinstance(issues, list)
    # This is GitHub's demo repo, may or may not have issues
    # Just verify the structure works
    if len(issues) > 0:
        assert "number" in issues[0]
        assert "title" in issues[0]


def test_get_authenticated_user_real():
    """TC7: Get authenticated user (real API call with token)"""
    client = GitHubClient.from_config()
    user = client.get_authenticated_user()

    assert "login" in user
    assert "name" in user
    # Should return the authenticated user's info


def test_search_repositories_real():
    """TC8: Search repositories (real API call)"""
    client = GitHubClient.from_config()
    repos = client.search_repositories("language:python stars:>50000", limit=3)

    assert isinstance(repos, list)
    assert len(repos) > 0
    # Should return popular Python repositories
    for repo in repos:
        assert repo["stars"] > 50000
        assert "name" in repo
        assert "full_name" in repo


# Mocked Endpoint Tests
@patch('requests.get')
def test_get_repository_not_found(mock_get, client):
    """TC2: Get repository - not found (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.url = "https://api.github.com/repos/nonexistent/repo"
    mock_get.return_value = mock_response

    with pytest.raises(NotFoundError):
        client.get_repository("nonexistent/repo")


@patch('requests.get')
def test_get_user_not_found(mock_get, client):
    """TC4: Get user - not found (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.url = "https://api.github.com/users/this_username_does_not_exist_12345"
    mock_get.return_value = mock_response

    with pytest.raises(NotFoundError):
        client.get_user("this_username_does_not_exist_12345")


@patch('requests.get')
def test_list_issues_with_state_filter(mock_get, client):
    """TC6: List issues - with state filter (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {
            "number": 1,
            "title": "Test Issue",
            "state": "closed",
            "user": {"login": "testuser"},
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2020-01-02T00:00:00Z",
            "comments": 5,
            "html_url": "https://github.com/owner/repo/issues/1"
        }
    ]
    mock_get.return_value = mock_response

    issues = client.list_issues("owner/repo", state="closed")

    # Verify the correct params were passed
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    assert call_args[1]['params']['state'] == 'closed'
    assert len(issues) == 1
    assert issues[0]["state"] == "closed"


@patch('requests.get')
def test_response_normalization_repository(mock_get, client):
    """TC9: Response normalization - repository (mocked)"""
    # Simulate GitHub's full response with 80+ fields
    full_response = {
        "name": "test-repo",
        "full_name": "owner/test-repo",
        "description": "Test repository",
        "stargazers_count": 1234,
        "forks_count": 567,
        "language": "Python",
        "html_url": "https://github.com/owner/test-repo",
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2025-10-29T00:00:00Z",
        # Many other fields that should be filtered out
        "id": 123456,
        "node_id": "MDEwOlJlcG9zaXRvcnkxMjM0NTY=",
        "private": False,
        "owner": {"login": "owner"},
        "has_issues": True,
        "has_projects": True,
        # ... and 70+ more fields
    }

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = full_response
    mock_get.return_value = mock_response

    repo = client.get_repository("owner/test-repo")

    # Verify only 9 fields are returned
    assert len(repo) == 9
    assert repo["name"] == "test-repo"
    assert repo["stars"] == 1234
    assert repo["forks"] == 567
    assert repo["language"] == "Python"
    assert "id" not in repo  # Should be filtered out
    assert "node_id" not in repo  # Should be filtered out


@patch('requests.get')
def test_response_normalization_user(mock_get, client):
    """TC10: Response normalization - user (mocked)"""
    full_response = {
        "login": "testuser",
        "name": "Test User",
        "bio": "Test bio",
        "followers": 100,
        "following": 50,
        "public_repos": 25,
        "html_url": "https://github.com/testuser",
        "created_at": "2015-01-01T00:00:00Z",
        # Many other fields
        "id": 123456,
        "node_id": "MDQ6VXNlcjEyMzQ1Ng==",
        "avatar_url": "https://avatars.githubusercontent.com/u/123456",
        # ... and 40+ more fields
    }

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = full_response
    mock_get.return_value = mock_response

    user = client.get_user("testuser")

    # Verify normalized format
    assert user["login"] == "testuser"
    assert user["name"] == "Test User"
    assert user["followers"] == 100
    assert "id" not in user  # Should be filtered out


# Error Handling Tests (All Mocked)
@patch('requests.get')
def test_rate_limit_exceeded(mock_get, client):
    """TC11: Rate limit exceeded (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.headers = {
        'X-RateLimit-Reset': '1698765432'
    }
    mock_get.return_value = mock_response

    with pytest.raises(RateLimitError) as exc_info:
        client.get_repository("owner/repo")

    assert "1698765432" in str(exc_info.value)


@patch('requests.get')
def test_unauthorized_invalid_token(mock_get, client):
    """TC12: Unauthorized - invalid token (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 401
    mock_get.return_value = mock_response

    with pytest.raises(AuthenticationError):
        client.get_repository("owner/repo")


@patch('requests.get')
def test_forbidden_no_permission(mock_get, client):
    """TC13: Forbidden - no permission (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 403
    mock_response.headers = {}  # Not a rate limit issue
    mock_get.return_value = mock_response

    with pytest.raises(ForbiddenError):
        client.get_repository("owner/private-repo")


@patch('requests.get')
def test_timeout(mock_get, client):
    """TC14: Timeout (mocked)"""
    mock_get.side_effect = requests.exceptions.Timeout("Connection timeout")

    with pytest.raises(TimeoutError):
        client.get_repository("owner/repo")


@patch('requests.get')
def test_network_error(mock_get, client):
    """TC15: Network error (mocked)"""
    mock_get.side_effect = requests.exceptions.ConnectionError("Network unreachable")

    with pytest.raises(ConnectionError):
        client.get_repository("owner/repo")


@patch('requests.get')
def test_server_error_500(mock_get, client):
    """TC16: Server error 500 (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 500
    mock_get.return_value = mock_response

    with pytest.raises(ServerError) as exc_info:
        client.get_repository("owner/repo")

    assert "500" in str(exc_info.value)


@patch('requests.get')
def test_server_error_503(mock_get, client):
    """TC17: Server error 503 (mocked)"""
    mock_response = Mock()
    mock_response.status_code = 503
    mock_get.return_value = mock_response

    with pytest.raises(ServerError) as exc_info:
        client.get_repository("owner/repo")

    assert "503" in str(exc_info.value)


# Configuration Tests
def test_authentication_with_explicit_token():
    """TC18: Authentication with explicit token"""
    client = GitHubClient(token="ghp_test_token")
    headers = client._get_headers()

    assert "Authorization" in headers
    assert headers["Authorization"] == "token ghp_test_token"


def test_authentication_from_environment():
    """TC19: Authentication from environment"""
    # Mock environment variable
    with patch.dict(os.environ, {'GITHUB_TOKEN': 'ghp_env_token'}):
        client = GitHubClient()
        assert client.token == "ghp_env_token"


def test_load_from_config_file():
    """TC20: Load from config file"""
    client = GitHubClient.from_config()

    # Should have loaded token from api-keys.json
    assert client.token is not None
    assert client.token.startswith("ghp_")


# Additional edge case tests
def test_no_authentication_allowed():
    """Test that client works without authentication for public endpoints"""
    client = GitHubClient()  # No token
    headers = client._get_headers()

    assert "Authorization" not in headers
    assert "Accept" in headers


def test_get_authenticated_user_without_token():
    """Test that get_authenticated_user raises error without token"""
    client = GitHubClient()  # No token

    with pytest.raises(AuthenticationError):
        client.get_authenticated_user()


@patch('requests.get')
def test_search_repositories(mock_get, client):
    """Test search repositories endpoint"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "items": [
            {
                "name": "awesome-python",
                "full_name": "vinta/awesome-python",
                "description": "A curated list of Python frameworks",
                "stargazers_count": 50000,
                "forks_count": 10000,
                "language": "Python",
                "html_url": "https://github.com/vinta/awesome-python",
                "created_at": "2014-01-01T00:00:00Z",
                "updated_at": "2025-10-29T00:00:00Z"
            }
        ]
    }
    mock_get.return_value = mock_response

    repos = client.search_repositories("language:python stars:>10000")

    assert len(repos) == 1
    assert repos[0]["name"] == "awesome-python"
    assert repos[0]["stars"] == 50000
