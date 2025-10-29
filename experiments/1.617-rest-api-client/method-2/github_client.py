"""
GitHub REST API Client - Method 2 (Specification-Driven)

A clean, Pythonic wrapper for the GitHub REST API.

Features:
- 5 core endpoints (repository, user, issues, authenticated user, search)
- Custom exception hierarchy (7+ exception types)
- Response normalization (reduce 80+ fields to 8-10)
- Multiple authentication methods (explicit, env, config)
- Clean abstraction (BaseEndpoint pattern)

Example:
    client = GitHubClient(token="ghp_...")
    repo = client.get_repository("torvalds/linux")
    print(f"{repo['name']}: {repo['stars']} stars")
"""

import os
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

import requests


# =============================================================================
# Constants
# =============================================================================

DEFAULT_TIMEOUT = 30
DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_API_VERSION = "2022-11-28"
DEFAULT_CONFIG_PATH = "/home/ivanadamin/spawn-experiments/api-keys.json"


# =============================================================================
# Exception Hierarchy
# =============================================================================

class GitHubAPIError(Exception):
    """
    Base exception for all GitHub API errors.

    All custom exceptions inherit from this class,
    allowing users to catch all API errors with:
        except GitHubAPIError:

    Attributes:
        message (str): Human-readable error message
        status_code (int, optional): HTTP status code
        response (dict, optional): Raw API response
    """

    def __init__(self, message: str, status_code: int = None,
                 response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)


class RateLimitError(GitHubAPIError):
    """
    Raised when GitHub API rate limit is exceeded (HTTP 429).

    GitHub API has rate limits:
    - Unauthenticated: 60 requests/hour
    - Authenticated: 5000 requests/hour

    Attributes:
        reset_time (int): Unix timestamp when rate limit resets
        limit (int): Maximum requests per hour
        remaining (int): Requests remaining (will be 0)

    Example:
        try:
            repo = client.get_repository("owner/repo")
        except RateLimitError as e:
            print(f"Rate limited. Reset at: {e.reset_time}")
            print(f"Limit: {e.limit}, Remaining: {e.remaining}")
    """

    def __init__(self, message: str, reset_time: int = None,
                 limit: int = None, remaining: int = None):
        super().__init__(message, status_code=429)
        self.reset_time = reset_time
        self.limit = limit
        self.remaining = remaining


class NotFoundError(GitHubAPIError):
    """
    Raised when requested resource doesn't exist (HTTP 404).

    Common scenarios:
    - Repository doesn't exist
    - User doesn't exist
    - Private repository without access
    - Typo in repository/username

    Example:
        try:
            repo = client.get_repository("nonexistent/repo")
        except NotFoundError:
            print("Repository not found")
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=404)


class AuthenticationError(GitHubAPIError):
    """
    Raised when authentication fails (HTTP 401).

    Common scenarios:
    - Invalid token
    - Expired token
    - Token lacks required scopes
    - No token provided for authenticated endpoint

    Example:
        try:
            user = client.get_authenticated_user()
        except AuthenticationError:
            print("Invalid or missing GitHub token")
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=401)


class ForbiddenError(GitHubAPIError):
    """
    Raised when access is forbidden (HTTP 403).

    Common scenarios:
    - Private repository without permission
    - Resource requires higher permission level
    - Organization settings block access

    Example:
        try:
            repo = client.get_repository("private/repo")
        except ForbiddenError:
            print("No permission to access this repository")
    """

    def __init__(self, message: str):
        super().__init__(message, status_code=403)


class ServerError(GitHubAPIError):
    """
    Raised when GitHub API has internal error (HTTP 500+).

    Status codes:
    - 500: Internal Server Error
    - 502: Bad Gateway
    - 503: Service Unavailable
    - 504: Gateway Timeout

    These are GitHub's fault, not the client's.
    Usually transient - retry may succeed.

    Example:
        try:
            repo = client.get_repository("owner/repo")
        except ServerError as e:
            print(f"GitHub API error: {e.status_code}")
    """

    def __init__(self, message: str, status_code: int):
        super().__init__(message, status_code=status_code)


class TimeoutError(GitHubAPIError):
    """
    Raised when request exceeds timeout limit.

    Default timeout: 30 seconds

    Common scenarios:
    - GitHub API is slow
    - Network connectivity issues
    - Large response payload

    Example:
        try:
            client = GitHubClient(timeout=5)  # 5 second timeout
            repo = client.get_repository("large/repo")
        except TimeoutError:
            print("Request timed out")
    """

    def __init__(self, message: str):
        super().__init__(message)


class NetworkError(GitHubAPIError):
    """
    Raised when network connection fails.

    Common scenarios:
    - No internet connection
    - DNS resolution failure
    - Connection refused
    - SSL/TLS errors

    Example:
        try:
            repo = client.get_repository("owner/repo")
        except NetworkError:
            print("Network connection failed")
    """

    def __init__(self, message: str):
        super().__init__(message)


# =============================================================================
# Base Endpoint (Abstract)
# =============================================================================

class BaseEndpoint(ABC):
    """
    Abstract base class for all GitHub API endpoints.

    Provides common functionality:
    - HTTP request execution
    - Error handling
    - Header management
    - Response validation

    Subclasses must implement:
    - get_url(): Return endpoint URL
    - normalize_response(): Extract relevant fields
    """

    def __init__(self, client: 'GitHubClient'):
        """
        Initialize endpoint with client reference.

        Args:
            client: GitHubClient instance (for auth, base_url, timeout)
        """
        self.client = client
        self.base_url = client.base_url
        self.timeout = client.timeout
        self.session = client.session

    @abstractmethod
    def get_url(self) -> str:
        """
        Build endpoint-specific URL.

        Returns:
            Complete URL for this endpoint

        Example:
            return f"{self.base_url}/repos/{self.owner}/{self.repo}"
        """
        pass

    @abstractmethod
    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant fields from API response.

        GitHub returns 50-80+ fields per resource.
        We only need 8-10 fields for most use cases.

        Args:
            data: Raw API response dictionary

        Returns:
            Normalized dictionary with relevant fields only

        Example:
            return {
                "name": data["name"],
                "stars": data["stargazers_count"],
                "description": data["description"]
            }
        """
        pass

    def get_headers(self) -> Dict[str, str]:
        """
        Build request headers.

        Returns:
            Dictionary of HTTP headers

        Headers include:
        - Authorization: token if provided
        - Accept: GitHub API media type
        - X-GitHub-Api-Version: API version
        """
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": DEFAULT_API_VERSION
        }

        if self.client.token:
            headers["Authorization"] = f"token {self.client.token}"

        return headers

    def execute(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Execute HTTP request and handle response.

        Args:
            params: Optional query parameters

        Returns:
            Normalized response data

        Raises:
            RateLimitError: Rate limit exceeded
            NotFoundError: Resource not found
            AuthenticationError: Auth failed
            ForbiddenError: No permission
            ServerError: Server error
            TimeoutError: Request timeout
            NetworkError: Connection failed
        """
        url = self.get_url()
        headers = self.get_headers()

        try:
            response = self.session.get(
                url,
                headers=headers,
                params=params,
                timeout=self.timeout
            )

            # Handle error responses
            self._handle_error_response(response)

            # Success - normalize and return
            data = response.json()
            return self.normalize_response(data)

        except requests.Timeout:
            raise TimeoutError(f"Request to {url} timed out after {self.timeout}s")

        except requests.ConnectionError as e:
            raise NetworkError(f"Network connection failed: {str(e)}")

    def _handle_error_response(self, response: requests.Response):
        """
        Check response status and raise appropriate exception.

        Args:
            response: requests.Response object

        Raises:
            Various GitHubAPIError subclasses based on status code
        """
        if response.status_code < 400:
            return  # Success

        # Extract error message from response
        try:
            error_data = response.json()
            message = error_data.get("message", "Unknown error")
        except:
            message = response.text or "Unknown error"

        # Map status codes to exceptions
        if response.status_code == 401:
            raise AuthenticationError(f"Authentication failed: {message}")

        elif response.status_code == 403:
            raise ForbiddenError(f"Access forbidden: {message}")

        elif response.status_code == 404:
            raise NotFoundError(f"Resource not found: {message}")

        elif response.status_code == 429:
            # Extract rate limit info from headers
            reset_time = response.headers.get("X-RateLimit-Reset")
            limit = response.headers.get("X-RateLimit-Limit")
            remaining = response.headers.get("X-RateLimit-Remaining")

            raise RateLimitError(
                f"Rate limit exceeded: {message}",
                reset_time=int(reset_time) if reset_time else None,
                limit=int(limit) if limit else None,
                remaining=int(remaining) if remaining else None
            )

        elif response.status_code >= 500:
            raise ServerError(
                f"GitHub API server error: {message}",
                status_code=response.status_code
            )

        else:
            # Unexpected status code
            raise GitHubAPIError(
                f"HTTP {response.status_code}: {message}",
                status_code=response.status_code
            )


# =============================================================================
# Concrete Endpoints
# =============================================================================

class RepositoryEndpoint(BaseEndpoint):
    """
    Endpoint for fetching repository details.

    URL: GET /repos/{owner}/{repo}
    Docs: https://docs.github.com/en/rest/repos/repos#get-a-repository
    """

    def __init__(self, client: 'GitHubClient', repo: str):
        """
        Initialize repository endpoint.

        Args:
            client: GitHubClient instance
            repo: Repository in format "owner/repo"

        Raises:
            ValueError: If repo format is invalid
        """
        super().__init__(client)

        # Validate repo format
        if "/" not in repo:
            raise ValueError(f"Invalid repo format: {repo}. Expected 'owner/repo'")

        parts = repo.split("/")
        if len(parts) != 2:
            raise ValueError(f"Invalid repo format: {repo}. Expected 'owner/repo'")

        self.owner, self.name = parts

    def get_url(self) -> str:
        """Build repository URL."""
        return f"{self.base_url}/repos/{self.owner}/{self.name}"

    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant repository fields.

        GitHub returns 80+ fields. We extract 9 key fields.

        Args:
            data: Raw API response (80+ fields)

        Returns:
            Normalized response (9 fields)
        """
        return {
            "name": data["name"],
            "full_name": data["full_name"],
            "description": data.get("description"),
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "language": data.get("language"),
            "url": data["html_url"],
            "created_at": data["created_at"],
            "updated_at": data["updated_at"]
        }


class UserEndpoint(BaseEndpoint):
    """
    Endpoint for fetching user profiles.

    URL: GET /users/{username}
    Docs: https://docs.github.com/en/rest/users/users#get-a-user
    """

    def __init__(self, client: 'GitHubClient', username: str):
        """
        Initialize user endpoint.

        Args:
            client: GitHubClient instance
            username: GitHub username
        """
        super().__init__(client)
        self.username = username

    def get_url(self) -> str:
        """Build user URL."""
        return f"{self.base_url}/users/{self.username}"

    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant user fields.

        GitHub returns 50+ fields. We extract 9 key fields.

        Args:
            data: Raw API response (50+ fields)

        Returns:
            Normalized response (9 fields)
        """
        return {
            "login": data["login"],
            "name": data.get("name"),
            "bio": data.get("bio"),
            "company": data.get("company"),
            "location": data.get("location"),
            "public_repos": data["public_repos"],
            "followers": data["followers"],
            "following": data["following"],
            "created_at": data["created_at"]
        }


class IssuesEndpoint(BaseEndpoint):
    """
    Endpoint for listing repository issues.

    URL: GET /repos/{owner}/{repo}/issues
    Docs: https://docs.github.com/en/rest/issues/issues#list-repository-issues
    """

    def __init__(self, client: 'GitHubClient', repo: str,
                 state: str = "open", limit: int = 30):
        """
        Initialize issues endpoint.

        Args:
            client: GitHubClient instance
            repo: Repository in format "owner/repo"
            state: Issue state ("open", "closed", "all")
            limit: Maximum issues to return
        """
        super().__init__(client)

        # Validate repo format
        if "/" not in repo:
            raise ValueError(f"Invalid repo format: {repo}. Expected 'owner/repo'")

        self.owner, self.name = repo.split("/", 1)
        self.state = state
        self.limit = min(limit, 100)  # GitHub max is 100

    def get_url(self) -> str:
        """Build issues URL."""
        return f"{self.base_url}/repos/{self.owner}/{self.name}/issues"

    def execute(self) -> List[Dict[str, Any]]:
        """
        Execute request with query parameters.

        Overrides base execute() to pass state and limit params.
        """
        params = {
            "state": self.state,
            "per_page": self.limit
        }

        # Call parent methods manually
        url = self.get_url()
        headers = self.get_headers()

        try:
            response = self.session.get(
                url,
                headers=headers,
                params=params,
                timeout=self.timeout
            )

            self._handle_error_response(response)

            data = response.json()

            # data is already a list, normalize each item
            return [self.normalize_response(item) for item in data]

        except requests.Timeout:
            raise TimeoutError(f"Request to {url} timed out after {self.timeout}s")

        except requests.ConnectionError as e:
            raise NetworkError(f"Network connection failed: {str(e)}")

    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant issue fields.

        GitHub returns 30+ fields per issue. We extract 8 key fields.

        Args:
            data: Raw issue data (30+ fields)

        Returns:
            Normalized issue (8 fields)
        """
        return {
            "number": data["number"],
            "title": data["title"],
            "state": data["state"],
            "author": data["user"]["login"],
            "created_at": data["created_at"],
            "updated_at": data["updated_at"],
            "comments": data["comments"],
            "url": data["html_url"]
        }


class AuthenticatedUserEndpoint(BaseEndpoint):
    """
    Endpoint for getting authenticated user.

    URL: GET /user
    Docs: https://docs.github.com/en/rest/users/users#get-the-authenticated-user

    Requires authentication token.
    """

    def __init__(self, client: 'GitHubClient'):
        """
        Initialize authenticated user endpoint.

        Args:
            client: GitHubClient instance (must have token)
        """
        super().__init__(client)

    def get_url(self) -> str:
        """Build authenticated user URL."""
        return f"{self.base_url}/user"

    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant authenticated user fields.

        Similar to UserEndpoint but may include private fields like email.

        Args:
            data: Raw API response (50+ fields)

        Returns:
            Normalized response (9 fields)
        """
        return {
            "login": data["login"],
            "name": data.get("name"),
            "email": data.get("email"),
            "bio": data.get("bio"),
            "company": data.get("company"),
            "location": data.get("location"),
            "public_repos": data["public_repos"],
            "followers": data["followers"],
            "following": data["following"]
        }


class SearchEndpoint(BaseEndpoint):
    """
    Endpoint for searching repositories.

    URL: GET /search/repositories
    Docs: https://docs.github.com/en/rest/search#search-repositories
    """

    def __init__(self, client: 'GitHubClient', query: str, limit: int = 30):
        """
        Initialize search endpoint.

        Args:
            client: GitHubClient instance
            query: Search query
            limit: Maximum results to return
        """
        super().__init__(client)
        self.query = query
        self.limit = min(limit, 100)  # GitHub max is 100

    def get_url(self) -> str:
        """Build search URL."""
        return f"{self.base_url}/search/repositories"

    def execute(self) -> List[Dict[str, Any]]:
        """
        Execute search request with query parameters.

        Overrides base execute() to pass query params.
        """
        params = {
            "q": self.query,
            "per_page": self.limit
        }

        url = self.get_url()
        headers = self.get_headers()

        try:
            response = self.session.get(
                url,
                headers=headers,
                params=params,
                timeout=self.timeout
            )

            self._handle_error_response(response)

            data = response.json()

            # Search returns {"items": [...], "total_count": N}
            items = data.get("items", [])
            return [self.normalize_response(item) for item in items]

        except requests.Timeout:
            raise TimeoutError(f"Request to {url} timed out after {self.timeout}s")

        except requests.ConnectionError as e:
            raise NetworkError(f"Network connection failed: {str(e)}")

    def normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant repository fields from search results.

        Same normalization as RepositoryEndpoint.

        Args:
            data: Raw repository data from search results

        Returns:
            Normalized repository (9 fields)
        """
        return {
            "name": data["name"],
            "full_name": data["full_name"],
            "description": data.get("description"),
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "language": data.get("language"),
            "url": data["html_url"],
            "created_at": data["created_at"],
            "updated_at": data["updated_at"]
        }


# =============================================================================
# Main Client
# =============================================================================

class GitHubClient:
    """
    Python wrapper for GitHub REST API.

    Provides clean, Pythonic interface for common GitHub operations:
    - Get repository details
    - Get user profiles
    - List repository issues
    - Get authenticated user
    - Search repositories

    Authentication:
    - Explicit token: GitHubClient(token="ghp_...")
    - Environment variable: GitHubClient() reads GITHUB_TOKEN
    - Config file: GitHubClient.from_config()

    Example:
        client = GitHubClient(token="ghp_...")
        repo = client.get_repository("torvalds/linux")
        print(f"{repo['name']}: {repo['stars']} stars")
    """

    def __init__(self,
                 token: Optional[str] = None,
                 timeout: int = DEFAULT_TIMEOUT,
                 base_url: str = DEFAULT_BASE_URL):
        """
        Initialize GitHub API client.

        Args:
            token: GitHub personal access token (optional)
                   If not provided, reads from GITHUB_TOKEN env var
            timeout: Request timeout in seconds (default: 30)
            base_url: API base URL (default: https://api.github.com)
                     Can override for GitHub Enterprise

        Example:
            # Explicit token
            client = GitHubClient(token="ghp_...")

            # From environment
            client = GitHubClient()

            # Custom timeout
            client = GitHubClient(token="ghp_...", timeout=60)
        """
        self.token = token or os.environ.get("GITHUB_TOKEN")
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    @classmethod
    def from_config(cls,
                    config_path: Optional[str] = None) -> "GitHubClient":
        """
        Create client from config file.

        Args:
            config_path: Path to api-keys.json
                        Default: /home/ivanadamin/spawn-experiments/api-keys.json

        Returns:
            GitHubClient instance with token from config

        Config file format:
            {
                "github": {
                    "token": "ghp_...",
                    "base_url": "https://api.github.com"
                }
            }

        Example:
            client = GitHubClient.from_config()
            repo = client.get_repository("owner/repo")
        """
        if config_path is None:
            config_path = DEFAULT_CONFIG_PATH

        with open(config_path, 'r') as f:
            config = json.load(f)

        github_config = config.get("github", {})
        token = github_config.get("token")
        base_url = github_config.get("base_url", DEFAULT_BASE_URL)

        return cls(token=token, base_url=base_url)

    def get_repository(self, repo: str) -> Dict[str, Any]:
        """
        Get repository details.

        Args:
            repo: Repository in format "owner/repo"
                 Example: "torvalds/linux"

        Returns:
            Dictionary with repository details:
                {
                    "name": "linux",
                    "full_name": "torvalds/linux",
                    "description": "Linux kernel source tree",
                    "stars": 150000,
                    "forks": 50000,
                    "language": "C",
                    "url": "https://github.com/torvalds/linux",
                    "created_at": "2011-09-04T22:48:12Z",
                    "updated_at": "2025-10-29T12:00:00Z"
                }

        Raises:
            NotFoundError: Repository doesn't exist
            RateLimitError: Rate limit exceeded
            AuthenticationError: Invalid token (for private repos)

        Example:
            repo = client.get_repository("torvalds/linux")
            print(f"{repo['name']}: {repo['stars']} stars")
        """
        endpoint = RepositoryEndpoint(self, repo)
        return endpoint.execute()

    def get_user(self, username: str) -> Dict[str, Any]:
        """
        Get user profile.

        Args:
            username: GitHub username
                     Example: "torvalds"

        Returns:
            Dictionary with user details:
                {
                    "login": "torvalds",
                    "name": "Linus Torvalds",
                    "bio": "Creator of Linux",
                    "company": "Linux Foundation",
                    "location": "Portland, OR",
                    "public_repos": 10,
                    "followers": 150000,
                    "following": 0,
                    "created_at": "2011-09-03T15:26:22Z"
                }

        Raises:
            NotFoundError: User doesn't exist
            RateLimitError: Rate limit exceeded

        Example:
            user = client.get_user("torvalds")
            print(f"{user['name']}: {user['followers']} followers")
        """
        endpoint = UserEndpoint(self, username)
        return endpoint.execute()

    def list_issues(self,
                    repo: str,
                    state: str = "open",
                    limit: int = 30) -> List[Dict[str, Any]]:
        """
        List issues for a repository.

        Args:
            repo: Repository in format "owner/repo"
            state: Issue state - "open", "closed", or "all"
                  Default: "open"
            limit: Maximum issues to return (1-100)
                  Default: 30

        Returns:
            List of issue dictionaries:
                [
                    {
                        "number": 1234,
                        "title": "Bug in feature X",
                        "state": "open",
                        "author": "username",
                        "created_at": "2025-10-29T12:00:00Z",
                        "updated_at": "2025-10-29T13:00:00Z",
                        "comments": 5,
                        "url": "https://github.com/owner/repo/issues/1234"
                    },
                    ...
                ]

        Raises:
            NotFoundError: Repository doesn't exist
            RateLimitError: Rate limit exceeded

        Example:
            issues = client.list_issues("owner/repo", state="open")
            for issue in issues:
                print(f"#{issue['number']}: {issue['title']}")
        """
        endpoint = IssuesEndpoint(self, repo, state, limit)
        return endpoint.execute()

    def get_authenticated_user(self) -> Dict[str, Any]:
        """
        Get currently authenticated user.

        Requires valid token.

        Returns:
            Dictionary with authenticated user details:
                {
                    "login": "your-username",
                    "name": "Your Name",
                    "email": "you@example.com",
                    "bio": "Your bio",
                    "company": "Your company",
                    "location": "Your location",
                    "public_repos": 50,
                    "followers": 100,
                    "following": 50
                }

        Raises:
            AuthenticationError: No valid token
            RateLimitError: Rate limit exceeded

        Example:
            client = GitHubClient(token="ghp_...")
            user = client.get_authenticated_user()
            print(f"Logged in as: {user['login']}")
        """
        if not self.token:
            raise AuthenticationError("Token required for authenticated user endpoint")

        endpoint = AuthenticatedUserEndpoint(self)
        return endpoint.execute()

    def search_repositories(self,
                           query: str,
                           limit: int = 30) -> List[Dict[str, Any]]:
        """
        Search repositories.

        Args:
            query: Search query
                  Examples:
                  - "language:python stars:>1000"
                  - "deep learning in:name,description"
                  - "user:torvalds"
            limit: Maximum results to return (1-100)
                  Default: 30

        Returns:
            List of repository dictionaries (same format as get_repository)

        Raises:
            RateLimitError: Rate limit exceeded
            ServerError: Search service error

        Example:
            repos = client.search_repositories("language:python stars:>10000")
            for repo in repos:
                print(f"{repo['full_name']}: {repo['stars']} stars")
        """
        endpoint = SearchEndpoint(self, query, limit)
        return endpoint.execute()
