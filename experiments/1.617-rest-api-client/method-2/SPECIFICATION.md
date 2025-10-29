# GitHub REST API Client - Complete Architectural Specification

**Project**: GitHub REST API Client Wrapper
**Method**: Method 2 - Specification-Driven Development
**Date**: 2025-10-29
**Version**: 1.0

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture Design](#architecture-design)
3. [Exception Hierarchy](#exception-hierarchy)
4. [Core Components](#core-components)
5. [Endpoint Specifications](#endpoint-specifications)
6. [Response Normalization](#response-normalization)
7. [Authentication System](#authentication-system)
8. [Error Handling Strategy](#error-handling-strategy)
9. [Configuration Management](#configuration-management)
10. [Testing Strategy](#testing-strategy)
11. [API Reference](#api-reference)

---

## 1. Overview

### 1.1 Purpose

Build a clean, Pythonic wrapper for the GitHub REST API that provides:
- Simple interface for common GitHub operations
- Comprehensive error handling with custom exceptions
- Response normalization (reduce 80+ fields to 8-10 relevant fields)
- Multiple authentication methods
- Clean abstraction layer for endpoint handling

### 1.2 Design Philosophy

**Specification-Driven Development Principles**:
1. **Design First**: Complete architectural design before implementation
2. **Abstraction**: Use base classes to eliminate code duplication
3. **Error-First**: Design comprehensive exception hierarchy upfront
4. **Testability**: Design for easy mocking and testing
5. **Separation of Concerns**: Clear boundaries between components

### 1.3 Key Requirements

1. Support 5 endpoints (repository, user, issues, authenticated user, search)
2. Custom exception hierarchy (7+ exception types)
3. Response normalization (extract only relevant fields)
4. Multiple authentication methods (explicit, env, config file)
5. Comprehensive error handling (network, timeout, rate limit, auth, server)
6. Clean API design (single class interface)
7. Full test coverage (20+ tests, mostly mocked)

---

## 2. Architecture Design

### 2.1 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       GitHubClient                          │
│  - Main user-facing interface                              │
│  - Delegates to endpoint classes                           │
│  - Manages authentication                                   │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                   BaseEndpoint (ABC)                        │
│  - Abstract base for all endpoints                         │
│  - Common request handling                                  │
│  - Error handling                                           │
│  - Response normalization                                   │
└─────────────────────────────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┬───────────────┐
          ▼               ▼               ▼               ▼
    ┌─────────┐   ┌─────────────┐  ┌──────────┐  ┌──────────────┐
    │Repository│   │UserEndpoint │  │IssuesEnd │  │SearchEndpoint│
    │Endpoint  │   │             │  │point     │  │              │
    └─────────┘   └─────────────┘  └──────────┘  └──────────────┘
          │               │               │               │
          └───────────────┼───────────────┴───────────────┘
                          ▼
              ┌─────────────────────┐
              │  ErrorHandler       │
              │  - Maps HTTP codes  │
              │  - Raises exceptions│
              └─────────────────────┘
                          │
                          ▼
              ┌─────────────────────┐
              │ Exception Hierarchy │
              │  - GitHubAPIError   │
              │  - RateLimitError   │
              │  - NotFoundError    │
              │  - etc.             │
              └─────────────────────┘
```

### 2.2 Component Responsibilities

**GitHubClient**:
- User-facing API
- Authentication management
- Configuration loading
- Endpoint delegation

**BaseEndpoint** (Abstract Base Class):
- HTTP request execution
- Error response handling
- Response normalization (abstract method)
- Common headers management

**Concrete Endpoints** (5 classes):
- RepositoryEndpoint
- UserEndpoint
- IssuesEndpoint
- AuthenticatedUserEndpoint
- SearchEndpoint

Each implements:
- URL construction
- Response normalization
- Endpoint-specific parameters

**ErrorHandler**:
- HTTP status code mapping
- Exception raising
- Error message extraction

### 2.3 Data Flow

```
User Request
    │
    ▼
GitHubClient.get_repository("owner/repo")
    │
    ▼
Create RepositoryEndpoint(client, repo)
    │
    ▼
BaseEndpoint.execute()
    │
    ├─── Build URL
    ├─── Add headers (auth, accept, version)
    ├─── Make HTTP request
    │
    ▼
Check Response Status
    │
    ├─── 200-299: Success → normalize_response()
    ├─── 401: AuthenticationError
    ├─── 403: ForbiddenError
    ├─── 404: NotFoundError
    ├─── 429: RateLimitError
    ├─── 500+: ServerError
    ├─── Timeout: TimeoutError
    └─── Connection: NetworkError
    │
    ▼
Return Normalized Response
```

---

## 3. Exception Hierarchy

### 3.1 Complete Exception Tree

```python
Exception
    │
    └── GitHubAPIError (Base)
            │
            ├── RateLimitError (429)
            │   - Attributes: reset_time, limit, remaining
            │
            ├── NotFoundError (404)
            │   - Resource doesn't exist
            │
            ├── AuthenticationError (401)
            │   - Invalid or missing token
            │
            ├── ForbiddenError (403)
            │   - No permission to access resource
            │
            ├── ServerError (500, 502, 503, 504)
            │   - GitHub API server error
            │
            ├── TimeoutError (requests.Timeout)
            │   - Request exceeded timeout
            │
            └── NetworkError (requests.ConnectionError)
                - Network connectivity issue
```

### 3.2 Exception Specifications

#### 3.2.1 GitHubAPIError (Base)

```python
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
```

#### 3.2.2 RateLimitError

```python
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
```

#### 3.2.3 NotFoundError

```python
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
```

#### 3.2.4 AuthenticationError

```python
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
```

#### 3.2.5 ForbiddenError

```python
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
```

#### 3.2.6 ServerError

```python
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
```

#### 3.2.7 TimeoutError

```python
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
```

#### 3.2.8 NetworkError

```python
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
```

---

## 4. Core Components

### 4.1 BaseEndpoint (Abstract Base Class)

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import requests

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
            "X-GitHub-Api-Version": "2022-11-28"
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
```

### 4.2 GitHubClient (Main Interface)

```python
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
                 timeout: int = 30,
                 base_url: str = "https://api.github.com"):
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
            config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"

        with open(config_path, 'r') as f:
            config = json.load(f)

        github_config = config.get("github", {})
        token = github_config.get("token")
        base_url = github_config.get("base_url", "https://api.github.com")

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
```

---

## 5. Endpoint Specifications

### 5.1 RepositoryEndpoint

```python
class RepositoryEndpoint(BaseEndpoint):
    """
    Endpoint for fetching repository details.

    URL: GET /repos/{owner}/{repo}
    Docs: https://docs.github.com/en/rest/repos/repos#get-a-repository
    """

    def __init__(self, client: GitHubClient, repo: str):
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
```

### 5.2 UserEndpoint

```python
class UserEndpoint(BaseEndpoint):
    """
    Endpoint for fetching user profiles.

    URL: GET /users/{username}
    Docs: https://docs.github.com/en/rest/users/users#get-a-user
    """

    def __init__(self, client: GitHubClient, username: str):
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
```

### 5.3 IssuesEndpoint

```python
class IssuesEndpoint(BaseEndpoint):
    """
    Endpoint for listing repository issues.

    URL: GET /repos/{owner}/{repo}/issues
    Docs: https://docs.github.com/en/rest/issues/issues#list-repository-issues
    """

    def __init__(self, client: GitHubClient, repo: str,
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

        # Call parent execute with params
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
```

### 5.4 AuthenticatedUserEndpoint

```python
class AuthenticatedUserEndpoint(BaseEndpoint):
    """
    Endpoint for getting authenticated user.

    URL: GET /user
    Docs: https://docs.github.com/en/rest/users/users#get-the-authenticated-user

    Requires authentication token.
    """

    def __init__(self, client: GitHubClient):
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
```

### 5.5 SearchEndpoint

```python
class SearchEndpoint(BaseEndpoint):
    """
    Endpoint for searching repositories.

    URL: GET /search/repositories
    Docs: https://docs.github.com/en/rest/search#search-repositories
    """

    def __init__(self, client: GitHubClient, query: str, limit: int = 30):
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
```

---

## 6. Response Normalization

### 6.1 Normalization Strategy

**Problem**: GitHub API returns verbose responses
- Repository: 80+ fields
- User: 50+ fields
- Issue: 30+ fields

**Solution**: Extract only relevant fields

**Benefits**:
1. Simpler client code
2. Consistent interface
3. Reduced memory usage
4. Easier testing

### 6.2 Normalization Rules

**Repository Normalization** (80+ → 9 fields):
```python
Input (GitHub API):
{
    "id": 2325298,
    "node_id": "MDEwOlJlcG9zaXRvcnkyMzI1Mjk4",
    "name": "linux",
    "full_name": "torvalds/linux",
    "owner": {...},  # 20+ fields
    "private": false,
    "html_url": "https://github.com/torvalds/linux",
    "description": "Linux kernel source tree",
    "fork": false,
    "created_at": "2011-09-04T22:48:12Z",
    "updated_at": "2025-10-29T12:00:00Z",
    "pushed_at": "2025-10-29T11:45:00Z",
    "git_url": "git://github.com/torvalds/linux.git",
    "ssh_url": "git@github.com:torvalds/linux.git",
    "clone_url": "https://github.com/torvalds/linux.git",
    "svn_url": "https://github.com/torvalds/linux",
    "homepage": "https://www.kernel.org",
    "size": 3500000,
    "stargazers_count": 150000,
    "watchers_count": 150000,
    "language": "C",
    "has_issues": true,
    "has_projects": true,
    "has_downloads": true,
    "has_wiki": false,
    "has_pages": false,
    "forks_count": 50000,
    "mirror_url": null,
    "archived": false,
    "disabled": false,
    "open_issues_count": 500,
    "license": {...},
    "topics": [...],
    "forks": 50000,
    "open_issues": 500,
    "watchers": 150000,
    "default_branch": "master",
    "permissions": {...},
    # ... 50+ more fields
}

Output (Normalized):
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
```

**User Normalization** (50+ → 9 fields):
```python
Input (GitHub API):
{
    "login": "torvalds",
    "id": 1024025,
    "node_id": "MDQ6VXNlcjEwMjQwMjU=",
    "avatar_url": "https://avatars.githubusercontent.com/u/1024025",
    "gravatar_id": "",
    "url": "https://api.github.com/users/torvalds",
    "html_url": "https://github.com/torvalds",
    "followers_url": "https://api.github.com/users/torvalds/followers",
    "following_url": "https://api.github.com/users/torvalds/following{/other_user}",
    "gists_url": "https://api.github.com/users/torvalds/gists{/gist_id}",
    "starred_url": "https://api.github.com/users/torvalds/starred{/owner}{/repo}",
    "subscriptions_url": "https://api.github.com/users/torvalds/subscriptions",
    "organizations_url": "https://api.github.com/users/torvalds/orgs",
    "repos_url": "https://api.github.com/users/torvalds/repos",
    "events_url": "https://api.github.com/users/torvalds/events{/privacy}",
    "received_events_url": "https://api.github.com/users/torvalds/received_events",
    "type": "User",
    "site_admin": false,
    "name": "Linus Torvalds",
    "company": "Linux Foundation",
    "blog": "",
    "location": "Portland, OR",
    "email": null,
    "hireable": null,
    "bio": null,
    "twitter_username": null,
    "public_repos": 10,
    "public_gists": 0,
    "followers": 150000,
    "following": 0,
    "created_at": "2011-09-03T15:26:22Z",
    "updated_at": "2025-10-29T00:00:00Z",
    # ... 20+ more fields
}

Output (Normalized):
{
    "login": "torvalds",
    "name": "Linus Torvalds",
    "bio": null,
    "company": "Linux Foundation",
    "location": "Portland, OR",
    "public_repos": 10,
    "followers": 150000,
    "following": 0,
    "created_at": "2011-09-03T15:26:22Z"
}
```

**Issue Normalization** (30+ → 8 fields):
```python
Input (GitHub API):
{
    "id": 123456,
    "node_id": "MDU6SXNzdWUxMjM0NTY=",
    "url": "https://api.github.com/repos/owner/repo/issues/1",
    "repository_url": "https://api.github.com/repos/owner/repo",
    "labels_url": "...",
    "comments_url": "...",
    "events_url": "...",
    "html_url": "https://github.com/owner/repo/issues/1",
    "number": 1,
    "state": "open",
    "title": "Bug in feature X",
    "body": "Description of the bug...",
    "user": {
        "login": "username",
        # ... 30+ fields
    },
    "labels": [...],
    "assignee": {...},
    "assignees": [...],
    "milestone": {...},
    "locked": false,
    "active_lock_reason": null,
    "comments": 5,
    "created_at": "2025-10-29T12:00:00Z",
    "updated_at": "2025-10-29T13:00:00Z",
    "closed_at": null,
    "author_association": "CONTRIBUTOR",
    # ... 10+ more fields
}

Output (Normalized):
{
    "number": 1,
    "title": "Bug in feature X",
    "state": "open",
    "author": "username",
    "created_at": "2025-10-29T12:00:00Z",
    "updated_at": "2025-10-29T13:00:00Z",
    "comments": 5,
    "url": "https://github.com/owner/repo/issues/1"
}
```

---

## 7. Authentication System

### 7.1 Authentication Methods

**Method 1: Explicit Token**
```python
client = GitHubClient(token="ghp_...")
```

**Method 2: Environment Variable**
```python
# Set in shell:
# export GITHUB_TOKEN="ghp_..."

client = GitHubClient()  # Reads from env
```

**Method 3: Config File**
```python
client = GitHubClient.from_config()
# Reads from /home/ivanadamin/spawn-experiments/api-keys.json
```

### 7.2 Token Validation

**No validation on initialization** - we don't want to make an API call just to validate the token.

**Validation happens on first request**:
- If token is invalid, GitHub returns 401
- We raise AuthenticationError

### 7.3 Rate Limits

**Unauthenticated**: 60 requests/hour
**Authenticated**: 5000 requests/hour

Always prefer authenticated requests for production use.

### 7.4 Token Scopes

Required scopes for our endpoints:
- `public_repo`: Read public repositories
- `read:user`: Read user profiles

These are minimal scopes. Users may have broader scopes.

---

## 8. Error Handling Strategy

### 8.1 Error Handling Flow

```
Request Execution
    │
    ▼
Try:
    session.get(url, headers, params, timeout)
    │
    ├─── requests.Timeout → raise TimeoutError
    ├─── requests.ConnectionError → raise NetworkError
    └─── Success → Check status code
                    │
                    ├─── 200-299: Success
                    ├─── 401: AuthenticationError
                    ├─── 403: ForbiddenError
                    ├─── 404: NotFoundError
                    ├─── 429: RateLimitError
                    └─── 500+: ServerError
```

### 8.2 Error Response Parsing

GitHub error responses have this format:
```json
{
    "message": "Not Found",
    "documentation_url": "https://docs.github.com/rest/..."
}
```

We extract the "message" field for error messages.

### 8.3 Rate Limit Handling

GitHub returns rate limit info in headers:
```
X-RateLimit-Limit: 5000
X-RateLimit-Remaining: 4999
X-RateLimit-Reset: 1698765432
```

When rate limit is exceeded (429):
1. Extract headers
2. Create RateLimitError with reset time
3. Raise exception

User can then:
```python
try:
    repo = client.get_repository("owner/repo")
except RateLimitError as e:
    wait_time = e.reset_time - time.time()
    print(f"Rate limited. Wait {wait_time} seconds")
    time.sleep(wait_time)
    # Retry
```

### 8.4 Retry Strategy

**Not implemented by default** - users decide retry logic.

Recommended retry strategy:
```python
import time
from github_client import GitHubClient, RateLimitError, ServerError

def get_repo_with_retry(client, repo, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.get_repository(repo)
        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = e.reset_time - time.time()
                time.sleep(wait_time)
            else:
                raise
        except ServerError as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
```

---

## 9. Configuration Management

### 9.1 Default Configuration

```python
DEFAULT_TIMEOUT = 30  # seconds
DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_API_VERSION = "2022-11-28"
```

### 9.2 Config File Format

Location: `/home/ivanadamin/spawn-experiments/api-keys.json`

Format:
```json
{
    "github": {
        "token": "ghp_...",
        "base_url": "https://api.github.com"
    }
}
```

### 9.3 Environment Variables

```bash
export GITHUB_TOKEN="ghp_..."
```

Priority:
1. Explicit token (constructor argument)
2. Environment variable
3. Config file (via from_config())

---

## 10. Testing Strategy

### 10.1 Test Categories

**Unit Tests** (14 tests - all mocked):
- Error handling (7 tests)
- Response normalization (2 tests)
- Configuration (3 tests)
- Endpoint validation (2 tests)

**Integration Tests** (6 tests - real API):
- Get repository (1 test)
- Get user (1 test)
- List issues (1 test)
- Get authenticated user (1 test)
- Search repositories (1 test)
- Config loading (1 test)

### 10.2 Mocking Strategy

Use `unittest.mock.patch` or `pytest-mock`:

```python
from unittest.mock import Mock, patch
import pytest

@patch('requests.Session.get')
def test_repository_not_found(mock_get):
    # Mock 404 response
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"message": "Not Found"}
    mock_get.return_value = mock_response

    client = GitHubClient(token="test")

    with pytest.raises(NotFoundError):
        client.get_repository("nonexistent/repo")
```

### 10.3 Test Coverage

**Endpoints** (5 tests):
- ✓ get_repository - success
- ✓ get_user - success
- ✓ list_issues - success
- ✓ get_authenticated_user - success
- ✓ search_repositories - success

**Error Handling** (7 tests):
- ✓ Rate limit (429)
- ✓ Not found (404)
- ✓ Authentication (401)
- ✓ Forbidden (403)
- ✓ Server error (500)
- ✓ Timeout
- ✓ Network error

**Normalization** (3 tests):
- ✓ Repository normalization
- ✓ User normalization
- ✓ Issue normalization

**Configuration** (3 tests):
- ✓ Explicit token
- ✓ Environment variable
- ✓ Config file

**Validation** (2 tests):
- ✓ Invalid repo format
- ✓ Missing token for authenticated endpoint

**Total**: 20 tests

### 10.4 Test Data

**Real API Calls** (well-known public resources):
- Repository: `torvalds/linux`
- User: `torvalds`
- Issues: `octocat/Hello-World`
- Search: `language:python stars:>10000`

**Mocked Responses**:
```python
MOCK_REPOSITORY = {
    "name": "test-repo",
    "full_name": "owner/test-repo",
    "description": "Test repository",
    "stargazers_count": 100,
    "forks_count": 50,
    "language": "Python",
    "html_url": "https://github.com/owner/test-repo",
    "created_at": "2020-01-01T00:00:00Z",
    "updated_at": "2025-10-29T00:00:00Z",
    # ... 70+ more fields (ignored)
}

MOCK_USER = {
    "login": "testuser",
    "name": "Test User",
    "bio": "Test bio",
    "company": "Test Co",
    "location": "Test City",
    "public_repos": 10,
    "followers": 100,
    "following": 50,
    "created_at": "2015-01-01T00:00:00Z",
    # ... 40+ more fields (ignored)
}
```

---

## 11. API Reference

### 11.1 GitHub API Endpoints

**Base URL**: `https://api.github.com`

**Required Headers**:
```
Accept: application/vnd.github+json
X-GitHub-Api-Version: 2022-11-28
Authorization: token ghp_... (optional)
```

**Endpoints Used**:

1. **Get Repository**
   - URL: `GET /repos/{owner}/{repo}`
   - Docs: https://docs.github.com/en/rest/repos/repos#get-a-repository

2. **Get User**
   - URL: `GET /users/{username}`
   - Docs: https://docs.github.com/en/rest/users/users#get-a-user

3. **List Issues**
   - URL: `GET /repos/{owner}/{repo}/issues`
   - Params: `state` (open/closed/all), `per_page` (1-100)
   - Docs: https://docs.github.com/en/rest/issues/issues#list-repository-issues

4. **Get Authenticated User**
   - URL: `GET /user`
   - Requires: Authentication token
   - Docs: https://docs.github.com/en/rest/users/users#get-the-authenticated-user

5. **Search Repositories**
   - URL: `GET /search/repositories`
   - Params: `q` (query), `per_page` (1-100)
   - Docs: https://docs.github.com/en/rest/search#search-repositories

### 11.2 Rate Limit Headers

Every response includes:
```
X-RateLimit-Limit: 5000
X-RateLimit-Remaining: 4999
X-RateLimit-Reset: 1698765432
X-RateLimit-Used: 1
```

### 11.3 Common Status Codes

- `200 OK`: Success
- `401 Unauthorized`: Invalid or missing token
- `403 Forbidden`: No permission (or rate limited - secondary meaning)
- `404 Not Found`: Resource doesn't exist
- `422 Unprocessable Entity`: Validation failed
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: GitHub API error
- `502 Bad Gateway`: GitHub API error
- `503 Service Unavailable`: GitHub API error

---

## 12. Implementation Checklist

### 12.1 Phase 1: Core Structure

- [ ] Define exception hierarchy (8 exception classes)
- [ ] Implement BaseEndpoint abstract class
- [ ] Implement GitHubClient class
- [ ] Implement 5 endpoint classes

### 12.2 Phase 2: Error Handling

- [ ] Implement _handle_error_response() method
- [ ] Map all status codes to exceptions
- [ ] Extract rate limit headers
- [ ] Handle timeout and network errors

### 12.3 Phase 3: Response Normalization

- [ ] Implement repository normalization (80+ → 9 fields)
- [ ] Implement user normalization (50+ → 9 fields)
- [ ] Implement issue normalization (30+ → 8 fields)

### 12.4 Phase 4: Authentication

- [ ] Implement explicit token auth
- [ ] Implement environment variable auth
- [ ] Implement config file loading
- [ ] Add authorization header

### 12.5 Phase 5: Testing

- [ ] Write 7 error handling tests (mocked)
- [ ] Write 3 normalization tests (mocked)
- [ ] Write 3 configuration tests (mocked)
- [ ] Write 2 validation tests (mocked)
- [ ] Write 5 integration tests (real API)

### 12.6 Phase 6: Documentation

- [ ] Write README.md
- [ ] Write demo.py
- [ ] Add docstrings to all classes/methods
- [ ] Add usage examples

---

## 13. Expected Implementation Size

**SPECIFICATION.md**: ~800-1000 lines (this file)

**github_client.py**: ~500-600 lines
- Exceptions: ~100 lines
- BaseEndpoint: ~100 lines
- GitHubClient: ~100 lines
- 5 Endpoints: ~200 lines (40 each)
- Imports/constants: ~20 lines

**test_github_client.py**: ~350-450 lines
- Error tests: ~150 lines (7 tests × ~20 lines)
- Normalization tests: ~60 lines (3 tests × ~20 lines)
- Configuration tests: ~60 lines (3 tests × ~20 lines)
- Integration tests: ~100 lines (5 tests × ~20 lines)
- Setup/fixtures: ~50 lines

**demo.py**: ~100-150 lines
- Example usage for each endpoint
- Error handling examples

**README.md**: ~200-250 lines
- Installation
- Quick start
- API reference
- Examples
- Error handling guide

**Total**: ~2000-2500 lines

---

## 14. Success Criteria

**Minimum Viable Product**:
- ✓ 5 endpoints implemented and working
- ✓ Custom exception hierarchy (7+ exceptions)
- ✓ Response normalization (reduce fields)
- ✓ 3 authentication methods
- ✓ 14+ unit tests passing (mocked)
- ✓ 4+ integration tests passing (real API)

**High-Quality Implementation**:
- ✓ All 20 tests passing
- ✓ Clean abstraction (BaseEndpoint)
- ✓ Comprehensive error handling
- ✓ Complete documentation
- ✓ Working demo

**Code Quality**:
- ✓ DRY (Don't Repeat Yourself) - BaseEndpoint eliminates duplication
- ✓ SOLID principles - Single responsibility, abstraction
- ✓ Pythonic - Type hints, docstrings, PEP 8
- ✓ Testable - Easy to mock, clear interfaces

---

## 15. Differences from Method 1 (Immediate)

**Method 1 Approach** (likely):
- Write endpoints directly in GitHubClient
- Handle errors inline
- Minimal abstraction
- Tests written after implementation

**Method 2 Approach** (this spec):
- Complete specification first
- BaseEndpoint abstraction
- Comprehensive error hierarchy designed upfront
- Clear separation of concerns
- Tests specified before implementation

**Key Advantages of Method 2**:
1. **No code duplication** - BaseEndpoint handles common logic
2. **Consistent error handling** - All endpoints use same strategy
3. **Clear architecture** - Specification serves as blueprint
4. **Easier testing** - Well-defined interfaces
5. **Better maintainability** - Clear structure for adding endpoints

**Expected Outcome**:
- Method 2 should produce cleaner, more maintainable code
- Slightly longer development time (spec takes 25-30 min)
- But implementation is faster because decisions are made
- Higher code quality scores

---

## 16. Implementation Notes

### 16.1 Import Structure

```python
# Standard library
import os
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

# Third-party
import requests
```

### 16.2 Constants

```python
DEFAULT_TIMEOUT = 30
DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_API_VERSION = "2022-11-28"
DEFAULT_CONFIG_PATH = "/home/ivanadamin/spawn-experiments/api-keys.json"
```

### 16.3 Module Structure

```
github_client.py
├── Constants
├── Exception Hierarchy (8 classes)
├── BaseEndpoint (abstract)
├── Concrete Endpoints (5 classes)
│   ├── RepositoryEndpoint
│   ├── UserEndpoint
│   ├── IssuesEndpoint
│   ├── AuthenticatedUserEndpoint
│   └── SearchEndpoint
└── GitHubClient (main interface)
```

### 16.4 Dependency Installation

```bash
pip install requests pytest pytest-mock
```

### 16.5 Testing Command

```bash
pytest test_github_client.py -v
```

---

**END OF SPECIFICATION**

This specification provides a complete architectural blueprint for implementing the GitHub REST API client. The implementation phase should follow this specification closely, using it as a reference for all design decisions.

Total specification length: ~1000 lines
Estimated implementation time: 30-35 minutes
Estimated testing time: 20-25 minutes
Total Method 2 time: 50-60 minutes
