"""
GitHub REST API Client - Method 1 (Immediate Implementation)

A simple, fast wrapper for GitHub REST API with basic error handling.
Build quickly, prioritize getting it working.
"""

import os
import json
import requests
from typing import Optional, List, Dict, Any


# Custom Exceptions
class GitHubAPIError(Exception):
    """Base exception for GitHub API errors"""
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


class GitHubClient:
    """
    Python wrapper for GitHub REST API.

    Provides clean, Pythonic interface for common GitHub operations.
    """

    DEFAULT_TIMEOUT = 30
    DEFAULT_BASE_URL = "https://api.github.com"
    DEFAULT_API_VERSION = "2022-11-28"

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
        """
        self.token = token or os.environ.get('GITHUB_TOKEN')
        self.timeout = timeout
        self.base_url = base_url.rstrip('/')

    def _get_headers(self) -> Dict[str, str]:
        """Build headers for API requests"""
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": self.DEFAULT_API_VERSION
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response and raise appropriate errors"""
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise NotFoundError(f"Resource not found: {response.url}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid or missing authentication token")
        elif response.status_code == 403:
            # Check if it's rate limit or permission issue
            if 'X-RateLimit-Remaining' in response.headers:
                if int(response.headers.get('X-RateLimit-Remaining', 1)) == 0:
                    reset_time = response.headers.get('X-RateLimit-Reset', 'unknown')
                    raise RateLimitError(f"Rate limit exceeded. Resets at: {reset_time}")
            raise ForbiddenError("Access forbidden - insufficient permissions")
        elif response.status_code == 429:
            reset_time = response.headers.get('X-RateLimit-Reset', 'unknown')
            raise RateLimitError(f"Rate limit exceeded. Resets at: {reset_time}")
        elif response.status_code >= 500:
            raise ServerError(f"GitHub server error: {response.status_code}")
        else:
            raise GitHubAPIError(f"Unexpected status code: {response.status_code}")

    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        """Make HTTP GET request to GitHub API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=self.timeout
            )
            return self._handle_response(response)
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout} seconds")
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Network connection failed: {str(e)}")

    def _normalize_repo(self, data: Dict) -> Dict:
        """Normalize repository response to simplified format"""
        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "language": data.get("language"),
            "url": data.get("html_url"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at")
        }

    def _normalize_user(self, data: Dict) -> Dict:
        """Normalize user response to simplified format"""
        return {
            "login": data.get("login"),
            "name": data.get("name"),
            "bio": data.get("bio"),
            "followers": data.get("followers", 0),
            "following": data.get("following", 0),
            "public_repos": data.get("public_repos", 0),
            "url": data.get("html_url"),
            "created_at": data.get("created_at")
        }

    def _normalize_issue(self, data: Dict) -> Dict:
        """Normalize issue response to simplified format"""
        return {
            "number": data.get("number"),
            "title": data.get("title"),
            "state": data.get("state"),
            "user": data.get("user", {}).get("login"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "comments": data.get("comments", 0),
            "url": data.get("html_url")
        }

    def get_repository(self, repo: str) -> Dict:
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
        data = self._make_request(f"/repos/{repo}")
        return self._normalize_repo(data)

    def get_user(self, username: str) -> Dict:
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
        data = self._make_request(f"/users/{username}")
        return self._normalize_user(data)

    def list_issues(self,
                    repo: str,
                    state: str = "open",
                    limit: int = 30) -> List[Dict]:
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
        params = {
            "state": state,
            "per_page": min(limit, 100)  # GitHub max is 100 per page
        }
        data = self._make_request(f"/repos/{repo}/issues", params=params)
        return [self._normalize_issue(issue) for issue in data[:limit]]

    def get_authenticated_user(self) -> Dict:
        """
        Get currently authenticated user.

        Returns:
            Dictionary with user details

        Raises:
            AuthenticationError: No valid token
            RateLimitError: Rate limit exceeded
        """
        if not self.token:
            raise AuthenticationError("Authentication required - no token provided")
        data = self._make_request("/user")
        return self._normalize_user(data)

    def search_repositories(self,
                           query: str,
                           limit: int = 30) -> List[Dict]:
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
        params = {
            "q": query,
            "per_page": min(limit, 100)
        }
        data = self._make_request("/search/repositories", params=params)
        items = data.get("items", [])
        return [self._normalize_repo(repo) for repo in items[:limit]]

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "GitHubClient":
        """
        Create client from config file.

        Args:
            config_path: Path to api-keys.json (optional)

        Returns:
            Configured GitHubClient instance
        """
        if config_path is None:
            # Default to api-keys.json in spawn-experiments root
            config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"

        with open(config_path, 'r') as f:
            config = json.load(f)

        github_config = config.get("github", {})
        token = github_config.get("token")
        base_url = github_config.get("base_url", cls.DEFAULT_BASE_URL)

        return cls(token=token, base_url=base_url)
