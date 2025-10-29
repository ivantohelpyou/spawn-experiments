"""
Test suite for GitHub REST API client.

Method 3 (Classic TDD): All tests written FIRST before any implementation.
Following RED-GREEN-REFACTOR cycle.

Test Coverage:
- 10 Endpoint tests (5 real API calls, 5 mocked)
- 7 Error handling tests (all mocked)
- 3 Configuration tests (1 real API call)

Total: 20 tests (6 real API calls, 14 mocked)
"""

import os
import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from requests.exceptions import Timeout, ConnectionError as RequestsConnectionError


# Import the module we're testing (doesn't exist yet!)
from github_client import (
    GitHubClient,
    GitHubAPIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    ForbiddenError,
    ServerError,
)


# =============================================================================
# ENDPOINT TESTS (10 tests)
# =============================================================================

class TestEndpoints:
    """Test all 5 GitHub API endpoints."""

    def test_get_repository_success(self):
        """TC1: Get repository - real API call to torvalds/linux."""
        client = GitHubClient(token=os.getenv("GITHUB_TOKEN"))
        repo = client.get_repository("torvalds/linux")

        # Verify normalized response format
        assert "name" in repo
        assert "full_name" in repo
        assert "description" in repo
        assert "stars" in repo
        assert "forks" in repo
        assert "language" in repo
        assert "url" in repo
        assert repo["name"] == "linux"
        assert repo["full_name"] == "torvalds/linux"
        assert repo["stars"] > 100000  # Linux has many stars
        assert repo["language"] == "C"

    @patch('github_client.requests.request')
    def test_get_repository_not_found(self, mock_request):
        """TC2: Get repository - not found (mocked)."""
        # Setup mock
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"message": "Not Found"}
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        # Verify raises NotFoundError
        with pytest.raises(NotFoundError) as exc_info:
            client.get_repository("nonexistent/repo")

        assert "nonexistent/repo" in str(exc_info.value)

    def test_get_user_success(self):
        """TC3: Get user - real API call to torvalds."""
        client = GitHubClient(token=os.getenv("GITHUB_TOKEN"))
        user = client.get_user("torvalds")

        # Verify normalized response
        assert "login" in user
        assert "name" in user
        assert "bio" in user
        assert "public_repos" in user
        assert "followers" in user
        assert user["login"] == "torvalds"
        assert user["name"] == "Linus Torvalds"

    @patch('github_client.requests.request')
    def test_get_user_not_found(self, mock_request):
        """TC4: Get user - not found (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"message": "Not Found"}
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        with pytest.raises(NotFoundError) as exc_info:
            client.get_user("this_username_does_not_exist_12345")

        assert "this_username_does_not_exist_12345" in str(exc_info.value)

    def test_list_issues_success(self):
        """TC5: List issues - real API call to octocat/Hello-World."""
        client = GitHubClient(token=os.getenv("GITHUB_TOKEN"))
        issues = client.list_issues("octocat/Hello-World", state="all")

        # Verify we get a list
        assert isinstance(issues, list)

        # If there are issues, verify format
        if issues:
            issue = issues[0]
            assert "number" in issue
            assert "title" in issue
            assert "state" in issue
            assert "user" in issue

    @patch('github_client.requests.request')
    def test_list_issues_with_state_filter(self, mock_request):
        """TC6: List issues - with state filter (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "number": 1,
                "title": "Closed issue",
                "state": "closed",
                "body": "Test body",
                "user": {"login": "testuser"},
                "created_at": "2020-01-01T00:00:00Z",
                "updated_at": "2020-01-02T00:00:00Z",
            }
        ]
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")
        issues = client.list_issues("owner/repo", state="closed")

        # Verify correct API call with state parameter
        mock_request.assert_called_once()
        call_args = mock_request.call_args
        # Check params passed to request
        assert call_args[1].get("params", {}).get("state") == "closed"

        # Verify response
        assert len(issues) == 1
        assert issues[0]["state"] == "closed"

    def test_get_authenticated_user(self):
        """TC7: Get authenticated user - real API call with token."""
        # Load token from config file
        config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"
        with open(config_path) as f:
            config = json.load(f)

        token = config["github"]["token"]
        client = GitHubClient(token=token)
        user = client.get_authenticated_user()

        # Verify we get current user info
        assert "login" in user
        assert "name" in user
        assert isinstance(user["login"], str)
        assert len(user["login"]) > 0

    def test_search_repositories(self):
        """TC8: Search repositories - real API call."""
        client = GitHubClient(token=os.getenv("GITHUB_TOKEN"))
        repos = client.search_repositories("language:python stars:>10000", limit=5)

        # Verify we get results
        assert isinstance(repos, list)
        assert len(repos) <= 5

        # Verify format
        if repos:
            repo = repos[0]
            assert "name" in repo
            assert "full_name" in repo
            assert "stars" in repo
            assert repo["stars"] > 10000  # Should match query

    @patch('github_client.requests.request')
    def test_repository_response_normalization(self, mock_request):
        """TC9: Response normalization - repository (mocked)."""
        # Mock full GitHub API response with 80+ fields
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "name": "test-repo",
            "full_name": "owner/test-repo",
            "description": "Test repository",
            "stargazers_count": 42,
            "forks_count": 10,
            "language": "Python",
            "html_url": "https://github.com/owner/test-repo",
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2025-10-29T00:00:00Z",
            # Lots of other fields we don't need...
            "id": 123456,
            "node_id": "MDEwOlJlcG9zaXRvcnkxMjM0NTY=",
            "private": False,
            "owner": {"login": "owner", "id": 789},
            "size": 1000,
            "watchers_count": 50,
            "default_branch": "main",
            # ... 70+ more fields
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")
        repo = client.get_repository("owner/test-repo")

        # Verify ONLY normalized fields are returned
        assert repo == {
            "name": "test-repo",
            "full_name": "owner/test-repo",
            "description": "Test repository",
            "stars": 42,
            "forks": 10,
            "language": "Python",
            "url": "https://github.com/owner/test-repo",
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2025-10-29T00:00:00Z",
        }

    @patch('github_client.requests.request')
    def test_user_response_normalization(self, mock_request):
        """TC10: Response normalization - user (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "login": "testuser",
            "name": "Test User",
            "bio": "I'm a test user",
            "public_repos": 25,
            "followers": 100,
            "following": 50,
            "created_at": "2010-01-01T00:00:00Z",
            # Many other fields...
            "id": 12345,
            "node_id": "MDQ6VXNlcjEyMzQ1",
            "avatar_url": "https://avatars.githubusercontent.com/u/12345",
            "url": "https://api.github.com/users/testuser",
            "type": "User",
            "site_admin": False,
            # ... 40+ more fields
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")
        user = client.get_user("testuser")

        # Verify normalized format
        assert "login" in user
        assert "name" in user
        assert "bio" in user
        assert "public_repos" in user
        assert "followers" in user
        assert user["login"] == "testuser"
        assert user["name"] == "Test User"


# =============================================================================
# ERROR HANDLING TESTS (7 tests)
# =============================================================================

class TestErrorHandling:
    """Test all error scenarios."""

    @patch('github_client.requests.request')
    def test_rate_limit_error(self, mock_request):
        """TC11: Rate limit exceeded (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {
            "X-RateLimit-Limit": "5000",
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": "1698765432",
        }
        mock_response.json.return_value = {
            "message": "API rate limit exceeded"
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        with pytest.raises(RateLimitError) as exc_info:
            client.get_repository("owner/repo")

        # Verify error message contains reset time
        error_msg = str(exc_info.value)
        assert "rate limit" in error_msg.lower()
        assert "1698765432" in error_msg

    @patch('github_client.requests.request')
    def test_authentication_error(self, mock_request):
        """TC12: Unauthorized - invalid token (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {
            "message": "Bad credentials"
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="invalid_token")

        with pytest.raises(AuthenticationError) as exc_info:
            client.get_repository("owner/repo")

        assert "authentication" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_forbidden_error(self, mock_request):
        """TC13: Forbidden - no permission (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "message": "Forbidden"
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        with pytest.raises(ForbiddenError) as exc_info:
            client.get_user("privateuser")

        assert "forbidden" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_timeout_error(self, mock_request):
        """TC14: Timeout (mocked)."""
        mock_request.side_effect = Timeout("Request timed out")

        client = GitHubClient(token="test_token", timeout=5)

        with pytest.raises(GitHubAPIError) as exc_info:
            client.get_repository("owner/repo")

        assert "timed out" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_network_error(self, mock_request):
        """TC15: Network error (mocked)."""
        mock_request.side_effect = RequestsConnectionError("Connection failed")

        client = GitHubClient(token="test_token")

        with pytest.raises(GitHubAPIError) as exc_info:
            client.get_repository("owner/repo")

        assert "connection" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_server_error_500(self, mock_request):
        """TC16: Server error 500 (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.json.return_value = {
            "message": "Internal Server Error"
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        with pytest.raises(ServerError) as exc_info:
            client.get_repository("owner/repo")

        assert "server error" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_server_error_503(self, mock_request):
        """TC17: Server error 503 (mocked)."""
        mock_response = Mock()
        mock_response.status_code = 503
        mock_response.json.return_value = {
            "message": "Service Unavailable"
        }
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")

        with pytest.raises(ServerError) as exc_info:
            client.get_user("testuser")

        assert "server" in str(exc_info.value).lower()


# =============================================================================
# CONFIGURATION TESTS (3 tests)
# =============================================================================

class TestConfiguration:
    """Test authentication and configuration options."""

    @patch('github_client.requests.request')
    def test_explicit_token(self, mock_request):
        """TC18: Authentication with explicit token."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"login": "testuser"}
        mock_request.return_value = mock_response

        client = GitHubClient(token="ghp_explicit_token")
        client.get_authenticated_user()

        # Verify authorization header was set
        call_args = mock_request.call_args
        headers = call_args[1].get("headers", {})
        assert "Authorization" in headers
        assert headers["Authorization"] == "token ghp_explicit_token"

    @patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_env_token"})
    @patch('github_client.requests.request')
    def test_token_from_environment(self, mock_request):
        """TC19: Authentication from environment variable."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"login": "testuser"}
        mock_request.return_value = mock_response

        # Create client without explicit token
        client = GitHubClient()
        client.get_authenticated_user()

        # Verify token was read from environment
        call_args = mock_request.call_args
        headers = call_args[1].get("headers", {})
        assert headers["Authorization"] == "token ghp_env_token"

    def test_load_from_config_file(self):
        """TC20: Load from config file - real API call."""
        config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"

        # Create client from config
        client = GitHubClient.from_config(config_path)

        # Make real API call to verify it works
        user = client.get_authenticated_user()

        # Verify we got user info
        assert "login" in user
        assert isinstance(user["login"], str)


# =============================================================================
# ADDITIONAL EDGE CASE TESTS
# =============================================================================

class TestEdgeCases:
    """Test edge cases and validation."""

    def test_invalid_repo_format(self):
        """Test invalid repository format (missing owner)."""
        client = GitHubClient(token="test_token")

        with pytest.raises(ValueError) as exc_info:
            client.get_repository("invalid-format")

        assert "format" in str(exc_info.value).lower()

    @patch('github_client.requests.request')
    def test_empty_response(self, mock_request):
        """Test handling empty response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_request.return_value = mock_response

        client = GitHubClient(token="test_token")
        issues = client.list_issues("owner/repo")

        assert issues == []

    def test_timeout_configuration(self):
        """Test timeout can be configured."""
        client = GitHubClient(token="test_token", timeout=10)
        assert client.timeout == 10

    def test_base_url_configuration(self):
        """Test base URL can be configured (for GitHub Enterprise)."""
        custom_url = "https://github.enterprise.com/api/v3"
        client = GitHubClient(token="test_token", base_url=custom_url)
        assert client.base_url == custom_url
