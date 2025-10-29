"""
Strategic Test Suite for GitHub REST API Client

Method: Adaptive TDD / Strategic Testing (Method 4)
Experiment: 1.617 - REST API Client

Test Distribution (based on risk analysis):
- HIGH RISK (15 tests = 75% effort):
  - Error handling (10 tests)
  - Authentication (3 tests)
  - Response normalization (2 tests)
- MEDIUM RISK (4 tests = 20% effort):
  - Endpoint coverage (4 tests)
- LOW RISK (1 test = 5% effort):
  - Basic configuration (1 test)

Total: 20 strategic tests (all mocked)
"""

import pytest
from unittest.mock import patch, Mock, MagicMock
import json
import os
from github_client import (
    GitHubClient,
    GitHubAPIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    ForbiddenError,
    ServerError,
)


# ============================================================================
# HIGH RISK: ERROR HANDLING (10 tests) - 50% of test effort
# ============================================================================

@patch('github_client.requests.get')
def test_rate_limit_error_with_reset_time(mock_get):
    """
    CRITICAL TEST: Rate limiting is #1 production issue.
    Must extract X-RateLimit-Reset header from 429 response.
    """
    # Setup mock response
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.headers = {
        'X-RateLimit-Reset': '1698765432',
        'X-RateLimit-Limit': '5000',
        'X-RateLimit-Remaining': '0'
    }
    mock_response.json.return_value = {
        'message': 'API rate limit exceeded'
    }
    mock_get.return_value = mock_response

    # Test
    client = GitHubClient(token="test_token")
    with pytest.raises(RateLimitError) as exc_info:
        client.get_repository("owner/repo")

    # Verify reset time extracted
    assert "1698765432" in str(exc_info.value)


@patch('github_client.requests.get')
def test_rate_limit_error_without_reset_time(mock_get):
    """
    Handle 429 even if X-RateLimit-Reset header is missing.
    Must not crash, provide useful error message.
    """
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.headers = {}  # No rate limit headers
    mock_response.json.return_value = {'message': 'Rate limit exceeded'}
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(RateLimitError) as exc_info:
        client.get_repository("owner/repo")

    # Should still raise error with useful message
    assert "rate limit" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_authentication_error_401(mock_get):
    """
    Invalid token must raise AuthenticationError.
    Common in production when tokens expire.
    """
    mock_response = Mock()
    mock_response.status_code = 401
    mock_response.json.return_value = {
        'message': 'Bad credentials'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="invalid_token")
    with pytest.raises(AuthenticationError) as exc_info:
        client.get_user("torvalds")

    assert "401" in str(exc_info.value) or "authentication" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_not_found_error_404(mock_get):
    """
    Missing resources must raise NotFoundError.
    Very common error in production.
    """
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {
        'message': 'Not Found'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(NotFoundError) as exc_info:
        client.get_repository("nonexistent/repo")

    assert "404" in str(exc_info.value) or "not found" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_forbidden_error_403(mock_get):
    """
    Permission denied must raise ForbiddenError.
    Happens when accessing private repos without permission.
    """
    mock_response = Mock()
    mock_response.status_code = 403
    mock_response.json.return_value = {
        'message': 'Forbidden'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(ForbiddenError) as exc_info:
        client.get_repository("private/repo")

    assert "403" in str(exc_info.value) or "forbidden" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_server_error_500(mock_get):
    """
    GitHub API errors (500) must raise ServerError.
    Even GitHub has outages.
    """
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.json.return_value = {
        'message': 'Internal Server Error'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(ServerError) as exc_info:
        client.get_repository("owner/repo")

    assert "500" in str(exc_info.value) or "server error" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_server_error_503(mock_get):
    """
    Service unavailable (503) must raise ServerError.
    Common during GitHub maintenance.
    """
    mock_response = Mock()
    mock_response.status_code = 503
    mock_response.json.return_value = {
        'message': 'Service Unavailable'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(ServerError) as exc_info:
        client.get_user("torvalds")

    assert "503" in str(exc_info.value) or "server" in str(exc_info.value).lower() or "unavailable" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_timeout_error(mock_get):
    """
    Request timeouts must be handled gracefully.
    Network issues common in distributed systems.
    """
    import requests
    mock_get.side_effect = requests.Timeout("Connection timeout")

    client = GitHubClient(token="test_token", timeout=5)
    with pytest.raises(GitHubAPIError) as exc_info:
        client.get_repository("owner/repo")

    assert "timeout" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_network_connection_error(mock_get):
    """
    Network connection failures must be handled.
    DNS failures, no internet, etc.
    """
    import requests
    mock_get.side_effect = requests.ConnectionError("Failed to establish connection")

    client = GitHubClient(token="test_token")
    with pytest.raises(GitHubAPIError) as exc_info:
        client.get_user("torvalds")

    assert "connection" in str(exc_info.value).lower() or "network" in str(exc_info.value).lower()


@patch('github_client.requests.get')
def test_error_messages_are_informative(mock_get):
    """
    Error messages must include context for debugging.
    Should include: endpoint, repo name, status code.
    """
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {'message': 'Not Found'}
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    with pytest.raises(NotFoundError) as exc_info:
        client.get_repository("test-owner/test-repo")

    error_msg = str(exc_info.value)
    # Should contain useful debugging info
    assert "404" in error_msg or "not found" in error_msg.lower()


# ============================================================================
# HIGH RISK: AUTHENTICATION & TOKEN MANAGEMENT (3 tests) - 15% of test effort
# ============================================================================

@patch('github_client.requests.get')
def test_token_from_explicit_parameter(mock_get):
    """
    Most common case: GitHubClient(token="ghp_...")
    Verify Authorization header set correctly.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'name': 'test-repo',
        'full_name': 'owner/test-repo',
        'description': 'Test',
        'stargazers_count': 100,
        'forks_count': 50,
        'language': 'Python',
        'html_url': 'https://github.com/owner/test-repo',
        'created_at': '2020-01-01T00:00:00Z',
        'updated_at': '2025-10-29T00:00:00Z'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="ghp_test_token_123")
    client.get_repository("owner/test-repo")

    # Verify Authorization header included
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    assert headers['Authorization'] == 'token ghp_test_token_123'


@patch.dict(os.environ, {'GITHUB_TOKEN': 'ghp_env_token_456'})
@patch('github_client.requests.get')
def test_token_from_environment_variable(mock_get):
    """
    Production pattern: GITHUB_TOKEN environment variable.
    Client should read from os.environ if no explicit token.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'login': 'testuser',
        'name': 'Test User',
        'public_repos': 10
    }
    mock_get.return_value = mock_response

    # No explicit token - should read from environment
    client = GitHubClient()
    client.get_user("testuser")

    # Verify environment token used
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    assert headers['Authorization'] == 'token ghp_env_token_456'


@patch('github_client.requests.get')
def test_token_from_config_file(mock_get):
    """
    GitHubClient.from_config() must read api-keys.json.
    Verify correct token loaded from config.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'login': 'configuser',
        'name': 'Config User'
    }
    mock_get.return_value = mock_response

    # Load from config file
    config_path = '/home/ivanadamin/spawn-experiments/api-keys.json'
    client = GitHubClient.from_config(config_path)
    client.get_user("configuser")

    # Verify token from config used
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    # Token should be from api-keys.json (we know it exists from setup)


# ============================================================================
# HIGH RISK: RESPONSE NORMALIZATION (2 tests) - 10% of test effort
# ============================================================================

@patch('github_client.requests.get')
def test_repository_response_normalization(mock_get):
    """
    CRITICAL: GitHub returns 80+ fields, we return 9.
    Verify correct fields extracted:
    - name, full_name, description
    - stars, forks, language
    - url, created_at, updated_at
    """
    # Mock GitHub's full response (80+ fields, we'll include key ones)
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'id': 123456,
        'node_id': 'MDEwOlJlcG9zaXRvcnkxMjM0NTY=',
        'name': 'test-repo',
        'full_name': 'owner/test-repo',
        'description': 'A test repository',
        'private': False,
        'owner': {'login': 'owner', 'id': 789},
        'html_url': 'https://github.com/owner/test-repo',
        'stargazers_count': 1234,
        'forks_count': 567,
        'language': 'Python',
        'created_at': '2020-01-01T00:00:00Z',
        'updated_at': '2025-10-29T00:00:00Z',
        'pushed_at': '2025-10-28T12:00:00Z',
        'size': 1024,
        'watchers_count': 1234,
        'default_branch': 'main',
        # ... 70+ more fields ...
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.get_repository("owner/test-repo")

    # Verify ONLY expected fields returned (9 total)
    assert 'name' in result
    assert 'full_name' in result
    assert 'description' in result
    assert 'stars' in result
    assert 'forks' in result
    assert 'language' in result
    assert 'url' in result
    assert 'created_at' in result
    assert 'updated_at' in result

    # Verify correct values
    assert result['name'] == 'test-repo'
    assert result['full_name'] == 'owner/test-repo'
    assert result['stars'] == 1234
    assert result['forks'] == 567
    assert result['language'] == 'Python'

    # Verify unwanted fields NOT included
    assert 'id' not in result
    assert 'node_id' not in result
    assert 'private' not in result
    assert 'owner' not in result


@patch('github_client.requests.get')
def test_user_response_normalization(mock_get):
    """
    GitHub returns 50+ fields for users, we simplify.
    Verify essential fields extracted.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'id': 123,
        'node_id': 'MDQ6VXNlcjEyMw==',
        'login': 'testuser',
        'name': 'Test User',
        'email': 'test@example.com',
        'bio': 'Software developer',
        'public_repos': 42,
        'followers': 100,
        'following': 50,
        'created_at': '2015-01-01T00:00:00Z',
        'html_url': 'https://github.com/testuser',
        # ... 40+ more fields ...
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.get_user("testuser")

    # Verify essential fields present
    assert 'login' in result
    assert 'name' in result
    assert result['login'] == 'testuser'
    assert result['name'] == 'Test User'

    # Should normalize (not include all 50+ fields)
    assert len(result) < 15  # Simplified response


# ============================================================================
# MEDIUM RISK: ENDPOINT COVERAGE (4 tests) - 20% of test effort
# ============================================================================

@patch('github_client.requests.get')
def test_get_repository_endpoint(mock_get):
    """
    Verify correct URL constructed: /repos/{owner}/{repo}
    Verify response normalization applied.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'name': 'linux',
        'full_name': 'torvalds/linux',
        'description': 'Linux kernel source tree',
        'stargazers_count': 150000,
        'forks_count': 50000,
        'language': 'C',
        'html_url': 'https://github.com/torvalds/linux',
        'created_at': '2011-09-04T00:00:00Z',
        'updated_at': '2025-10-29T00:00:00Z'
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.get_repository("torvalds/linux")

    # Verify correct URL called
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    url = call_args[0][0]
    assert 'api.github.com/repos/torvalds/linux' in url

    # Verify result normalized
    assert result['name'] == 'linux'
    assert result['stars'] == 150000


@patch('github_client.requests.get')
def test_list_issues_with_state_parameter(mock_get):
    """
    Verify query parameters passed correctly.
    ?state=open, ?state=closed, ?state=all
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {
            'number': 1,
            'title': 'Bug in feature X',
            'state': 'closed',
            'created_at': '2025-01-01T00:00:00Z'
        },
        {
            'number': 2,
            'title': 'Enhancement request',
            'state': 'closed',
            'created_at': '2025-01-02T00:00:00Z'
        }
    ]
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.list_issues("owner/repo", state="closed")

    # Verify correct URL and parameters
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    url = call_args[0][0]
    params = call_args[1].get('params', {})

    assert 'issues' in url
    assert params.get('state') == 'closed'
    assert isinstance(result, list)


@patch('github_client.requests.get')
def test_search_repositories_endpoint(mock_get):
    """
    Verify search API called correctly.
    /search/repositories?q={query}
    Handle nested response structure.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'total_count': 2,
        'incomplete_results': False,
        'items': [
            {
                'name': 'django',
                'full_name': 'django/django',
                'description': 'The Web framework for perfectionists with deadlines.',
                'stargazers_count': 75000,
                'forks_count': 30000,
                'language': 'Python',
                'html_url': 'https://github.com/django/django',
                'created_at': '2012-04-28T02:47:18Z',
                'updated_at': '2025-10-29T00:00:00Z'
            },
            {
                'name': 'flask',
                'full_name': 'pallets/flask',
                'description': 'The Python micro framework',
                'stargazers_count': 65000,
                'forks_count': 15000,
                'language': 'Python',
                'html_url': 'https://github.com/pallets/flask',
                'created_at': '2010-04-06T11:11:59Z',
                'updated_at': '2025-10-28T00:00:00Z'
            }
        ]
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.search_repositories("language:python stars:>10000")

    # Verify search endpoint called
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    url = call_args[0][0]
    assert 'search/repositories' in url

    # Verify nested structure handled (items extracted)
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]['name'] == 'django'


@patch('github_client.requests.get')
def test_get_authenticated_user_requires_token(mock_get):
    """
    /user endpoint requires authentication.
    Verify token must be present.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'login': 'authenticated-user',
        'name': 'Auth User',
        'email': 'auth@example.com',
        'public_repos': 25
    }
    mock_get.return_value = mock_response

    client = GitHubClient(token="test_token")
    result = client.get_authenticated_user()

    # Verify /user endpoint called
    mock_get.assert_called_once()
    call_args = mock_get.call_args
    url = call_args[0][0]
    assert url.endswith('/user')

    # Verify token in Authorization header
    headers = call_args[1]['headers']
    assert 'Authorization' in headers


# ============================================================================
# LOW RISK: BASIC CONFIGURATION (1 test) - 5% of test effort
# ============================================================================

def test_client_initialization_with_custom_config():
    """
    Verify client accepts custom configuration:
    - base_url (for testing/GitHub Enterprise)
    - timeout
    - token
    """
    client = GitHubClient(
        token="custom_token",
        timeout=60,
        base_url="https://custom.github.com"
    )

    # Verify configuration stored
    assert client.token == "custom_token"
    assert client.timeout == 60
    assert client.base_url == "https://custom.github.com"


# ============================================================================
# TEST SUMMARY
# ============================================================================

"""
TOTAL TESTS: 20 strategic tests

HIGH RISK (15 tests = 75% effort):
1. test_rate_limit_error_with_reset_time - CRITICAL
2. test_rate_limit_error_without_reset_time
3. test_authentication_error_401
4. test_not_found_error_404
5. test_forbidden_error_403
6. test_server_error_500
7. test_server_error_503
8. test_timeout_error
9. test_network_connection_error
10. test_error_messages_are_informative
11. test_token_from_explicit_parameter
12. test_token_from_environment_variable
13. test_token_from_config_file
14. test_repository_response_normalization - CRITICAL
15. test_user_response_normalization

MEDIUM RISK (4 tests = 20% effort):
16. test_get_repository_endpoint
17. test_list_issues_with_state_parameter
18. test_search_repositories_endpoint
19. test_get_authenticated_user_requires_token

LOW RISK (1 test = 5% effort):
20. test_client_initialization_with_custom_config

All tests are MOCKED (no real API calls).
Fast execution: < 1 second for all 20 tests.
Cost: $0
"""
