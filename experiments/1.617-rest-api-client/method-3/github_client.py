"""
GitHub REST API Client

Method 3 (Classic TDD) implementation.
Written to pass the tests in test_github_client.py.

This client provides a clean, Pythonic interface for GitHub REST API operations.
"""

import os
import json
from typing import Optional, List, Dict, Any
import requests
from requests.exceptions import Timeout, ConnectionError as RequestsConnectionError


# =============================================================================
# CUSTOM EXCEPTIONS
# =============================================================================

class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""
    pass


class RateLimitError(GitHubAPIError):
    """Raised when API rate limit is exceeded (429)."""
    pass


class NotFoundError(GitHubAPIError):
    """Raised when a resource is not found (404)."""
    pass


class AuthenticationError(GitHubAPIError):
    """Raised when authentication fails (401)."""
    pass


class ForbiddenError(GitHubAPIError):
    """Raised when access is forbidden (403)."""
    pass


class ServerError(GitHubAPIError):
    """Raised when GitHub API returns a server error (500+)."""
    pass


# =============================================================================
# GITHUB CLIENT
# =============================================================================

class GitHubClient:
    """
    Python wrapper for GitHub REST API.

    Provides clean, Pythonic interface for common GitHub operations.
    """

    DEFAULT_TIMEOUT = 30
    DEFAULT_BASE_URL = "https://api.github.com"
    DEFAULT_API_VERSION = "2022-11-28"

    def __init__(
        self,
        token: Optional[str] = None,
        timeout: int = 30,
        base_url: str = "https://api.github.com"
    ):
        """
        Initialize GitHub API client.

        Args:
            token: GitHub personal access token (optional, reads from GITHUB_TOKEN env var if not provided)
            timeout: Request timeout in seconds
            base_url: API base URL (for testing/GitHub Enterprise)
        """
        # Try to get token from environment if not provided
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")

    def _get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for API requests.

        Returns:
            Dictionary of headers
        """
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": self.DEFAULT_API_VERSION,
        }

        if self.token:
            headers["Authorization"] = f"token {self.token}"

        return headers

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> requests.Response:
        """
        Make HTTP request to GitHub API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., "/repos/owner/repo")
            params: Query parameters

        Returns:
            Response object

        Raises:
            GitHubAPIError: For network errors or timeouts
        """
        url = f"{self.base_url}{endpoint}"

        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self._get_headers(),
                params=params,
                timeout=self.timeout
            )
            return response

        except Timeout:
            raise GitHubAPIError("Request timed out")

        except RequestsConnectionError:
            raise GitHubAPIError("Connection failed")

    def _handle_error_response(self, response: requests.Response, context: str = ""):
        """
        Handle error responses from GitHub API.

        Args:
            response: Response object
            context: Additional context for error messages

        Raises:
            RateLimitError: For 429 status
            NotFoundError: For 404 status
            AuthenticationError: For 401 status
            ForbiddenError: For 403 status
            ServerError: For 500+ status
        """
        status_code = response.status_code

        if status_code == 429:
            reset_time = response.headers.get("X-RateLimit-Reset", "unknown")
            raise RateLimitError(
                f"API rate limit exceeded. Resets at: {reset_time}"
            )

        elif status_code == 404:
            raise NotFoundError(f"Resource not found: {context}")

        elif status_code == 401:
            raise AuthenticationError("Authentication failed. Invalid or missing token.")

        elif status_code == 403:
            raise ForbiddenError("Access forbidden. Insufficient permissions.")

        elif status_code >= 500:
            raise ServerError(f"GitHub server error: {status_code}")

    def _normalize_repository(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize repository data to simplified format.

        Args:
            data: Full GitHub API repository response

        Returns:
            Normalized repository dictionary
        """
        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "stars": data.get("stargazers_count"),
            "forks": data.get("forks_count"),
            "language": data.get("language"),
            "url": data.get("html_url"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
        }

    def _normalize_user(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize user data to simplified format.

        Args:
            data: Full GitHub API user response

        Returns:
            Normalized user dictionary
        """
        return {
            "login": data.get("login"),
            "name": data.get("name"),
            "bio": data.get("bio"),
            "public_repos": data.get("public_repos"),
            "followers": data.get("followers"),
            "following": data.get("following"),
            "created_at": data.get("created_at"),
        }

    def _normalize_issue(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize issue data to simplified format.

        Args:
            data: Full GitHub API issue response

        Returns:
            Normalized issue dictionary
        """
        return {
            "number": data.get("number"),
            "title": data.get("title"),
            "state": data.get("state"),
            "body": data.get("body"),
            "user": data.get("user", {}).get("login"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
        }

    def get_repository(self, repo: str) -> Dict[str, Any]:
        """
        Get repository details.

        Args:
            repo: Repository in format "owner/repo"

        Returns:
            Dictionary with repository details

        Raises:
            ValueError: If repo format is invalid
            NotFoundError: Repository doesn't exist
            RateLimitError: Rate limit exceeded
            AuthenticationError: Invalid token
        """
        # Validate repo format
        if "/" not in repo:
            raise ValueError("Repository must be in format 'owner/repo'")

        endpoint = f"/repos/{repo}"
        response = self._make_request("GET", endpoint)

        if response.status_code != 200:
            self._handle_error_response(response, repo)

        return self._normalize_repository(response.json())

    def get_user(self, username: str) -> Dict[str, Any]:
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
        endpoint = f"/users/{username}"
        response = self._make_request("GET", endpoint)

        if response.status_code != 200:
            self._handle_error_response(response, username)

        return self._normalize_user(response.json())

    def list_issues(
        self,
        repo: str,
        state: str = "open",
        limit: int = 30
    ) -> List[Dict[str, Any]]:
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
        endpoint = f"/repos/{repo}/issues"
        params = {
            "state": state,
            "per_page": limit,
        }

        response = self._make_request("GET", endpoint, params=params)

        if response.status_code != 200:
            self._handle_error_response(response, repo)

        issues_data = response.json()
        return [self._normalize_issue(issue) for issue in issues_data]

    def get_authenticated_user(self) -> Dict[str, Any]:
        """
        Get currently authenticated user.

        Returns:
            Dictionary with user details

        Raises:
            AuthenticationError: No valid token
            RateLimitError: Rate limit exceeded
        """
        endpoint = "/user"
        response = self._make_request("GET", endpoint)

        if response.status_code != 200:
            self._handle_error_response(response, "authenticated user")

        return self._normalize_user(response.json())

    def search_repositories(
        self,
        query: str,
        limit: int = 30
    ) -> List[Dict[str, Any]]:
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
        endpoint = "/search/repositories"
        params = {
            "q": query,
            "per_page": limit,
        }

        response = self._make_request("GET", endpoint, params=params)

        if response.status_code != 200:
            self._handle_error_response(response, f"search: {query}")

        search_results = response.json()
        repositories = search_results.get("items", [])

        return [self._normalize_repository(repo) for repo in repositories]

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "GitHubClient":
        """
        Create client from config file.

        Args:
            config_path: Path to api-keys.json (optional)

        Returns:
            Configured GitHubClient instance

        Raises:
            FileNotFoundError: Config file not found
            KeyError: GitHub config not in file
        """
        if config_path is None:
            config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"

        with open(config_path, "r") as f:
            config = json.load(f)

        github_config = config["github"]
        token = github_config["token"]
        base_url = github_config.get("base_url", cls.DEFAULT_BASE_URL)

        return cls(token=token, base_url=base_url)
