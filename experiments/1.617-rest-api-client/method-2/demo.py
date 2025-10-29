#!/usr/bin/env python3
"""
GitHub REST API Client - Demo Script

Demonstrates all features of the GitHub API client:
1. Repository details
2. User profiles
3. Issue listings
4. Authenticated user
5. Repository search
6. Error handling
7. Multiple authentication methods

Usage:
    python demo.py
"""

import time
from github_client import (
    GitHubClient,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    GitHubAPIError
)


def print_section(title):
    """Print a section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def demo_repository():
    """Demo: Get repository details."""
    print_section("1. Get Repository Details")

    client = GitHubClient.from_config()

    # Get well-known repository
    print("Fetching repository: torvalds/linux")
    repo = client.get_repository("torvalds/linux")

    print(f"\nRepository: {repo['full_name']}")
    print(f"Description: {repo['description']}")
    print(f"Language: {repo['language']}")
    print(f"Stars: {repo['stars']:,}")
    print(f"Forks: {repo['forks']:,}")
    print(f"URL: {repo['url']}")
    print(f"Created: {repo['created_at']}")
    print(f"Updated: {repo['updated_at']}")


def demo_user():
    """Demo: Get user profile."""
    print_section("2. Get User Profile")

    client = GitHubClient.from_config()

    # Get well-known user
    print("Fetching user: torvalds")
    user = client.get_user("torvalds")

    print(f"\nUser: {user['login']}")
    print(f"Name: {user['name']}")
    print(f"Bio: {user['bio']}")
    print(f"Company: {user['company']}")
    print(f"Location: {user['location']}")
    print(f"Public Repos: {user['public_repos']}")
    print(f"Followers: {user['followers']:,}")
    print(f"Following: {user['following']}")
    print(f"Account Created: {user['created_at']}")


def demo_issues():
    """Demo: List repository issues."""
    print_section("3. List Repository Issues")

    client = GitHubClient.from_config()

    # Get issues from GitHub's demo repository
    print("Fetching issues from: octocat/Hello-World")
    issues = client.list_issues("octocat/Hello-World", state="all", limit=5)

    print(f"\nFound {len(issues)} issues:\n")

    for issue in issues:
        print(f"  #{issue['number']}: {issue['title']}")
        print(f"    State: {issue['state']}")
        print(f"    Author: {issue['author']}")
        print(f"    Comments: {issue['comments']}")
        print(f"    URL: {issue['url']}")
        print()


def demo_authenticated_user():
    """Demo: Get authenticated user."""
    print_section("4. Get Authenticated User")

    client = GitHubClient.from_config()

    print("Fetching authenticated user...")
    user = client.get_authenticated_user()

    print(f"\nAuthenticated as: {user['login']}")
    print(f"Name: {user['name']}")
    print(f"Email: {user['email']}")
    print(f"Bio: {user['bio']}")
    print(f"Company: {user['company']}")
    print(f"Location: {user['location']}")
    print(f"Public Repos: {user['public_repos']}")
    print(f"Followers: {user['followers']}")
    print(f"Following: {user['following']}")


def demo_search():
    """Demo: Search repositories."""
    print_section("5. Search Repositories")

    client = GitHubClient.from_config()

    # Search for popular Python repositories
    query = "language:python stars:>50000"
    print(f"Searching: {query}")
    repos = client.search_repositories(query, limit=5)

    print(f"\nFound {len(repos)} repositories:\n")

    for repo in repos:
        print(f"  {repo['full_name']}")
        print(f"    Stars: {repo['stars']:,}")
        print(f"    Forks: {repo['forks']:,}")
        print(f"    Language: {repo['language']}")
        print(f"    Description: {repo['description'][:80]}...")
        print(f"    URL: {repo['url']}")
        print()


def demo_error_handling():
    """Demo: Error handling."""
    print_section("6. Error Handling")

    client = GitHubClient.from_config()

    # Test 1: Not Found Error
    print("Test 1: Repository Not Found")
    try:
        client.get_repository("this-definitely-does-not-exist/nope-12345")
    except NotFoundError as e:
        print(f"  Caught NotFoundError: {e}")
        print(f"  Status code: {e.status_code}")

    print()

    # Test 2: Invalid Repo Format
    print("Test 2: Invalid Repository Format")
    try:
        client.get_repository("invalid-format-no-slash")
    except ValueError as e:
        print(f"  Caught ValueError: {e}")

    print()

    # Test 3: Authentication Error (no token)
    print("Test 3: Missing Token")
    try:
        no_token_client = GitHubClient()
        no_token_client.token = None
        no_token_client.get_authenticated_user()
    except AuthenticationError as e:
        print(f"  Caught AuthenticationError: {e}")
        print(f"  Status code: {e.status_code}")

    print()

    # Test 4: General Error Handling
    print("Test 4: User Not Found")
    try:
        client.get_user("this-username-definitely-does-not-exist-12345")
    except NotFoundError as e:
        print(f"  Caught NotFoundError: {e}")


def demo_authentication_methods():
    """Demo: Multiple authentication methods."""
    print_section("7. Authentication Methods")

    # Method 1: Explicit token
    print("Method 1: Explicit Token")
    client1 = GitHubClient(token="ghp_example_token_12345")
    print(f"  Token set: {client1.token[:10]}...")

    print()

    # Method 2: From config file
    print("Method 2: From Config File")
    client2 = GitHubClient.from_config()
    print(f"  Token loaded: {client2.token[:10]}...")

    print()

    # Method 3: Environment variable (demo only)
    print("Method 3: Environment Variable")
    print("  Set GITHUB_TOKEN environment variable")
    print("  Then: client = GitHubClient()")
    print("  Token will be read from environment")


def demo_response_normalization():
    """Demo: Response normalization."""
    print_section("8. Response Normalization")

    client = GitHubClient.from_config()

    print("GitHub API returns 80+ fields per repository.")
    print("Our client normalizes to 9 key fields.\n")

    repo = client.get_repository("octocat/Hello-World")

    print(f"Normalized repository (9 fields):")
    print(f"  Keys: {', '.join(repo.keys())}")
    print(f"\nThis reduces response size and simplifies client code.")


def demo_rate_limiting():
    """Demo: Rate limit information."""
    print_section("9. Rate Limiting")

    print("GitHub API Rate Limits:")
    print("  - Unauthenticated: 60 requests/hour")
    print("  - Authenticated: 5,000 requests/hour")
    print()
    print("This client handles rate limiting automatically:")
    print()
    print("  try:")
    print("      repo = client.get_repository('owner/repo')")
    print("  except RateLimitError as e:")
    print("      print(f'Rate limited until: {e.reset_time}')")
    print("      print(f'Limit: {e.limit}')")
    print("      print(f'Remaining: {e.remaining}')")
    print()
    print("Pro tip: Use authenticated requests for higher limits!")


def main():
    """Run all demos."""
    print("\n" + "#" * 70)
    print("#  GitHub REST API Client - Interactive Demo")
    print("#  Method 2: Specification-Driven Development")
    print("#" * 70)

    try:
        # Core features
        demo_repository()
        time.sleep(0.5)  # Be nice to the API

        demo_user()
        time.sleep(0.5)

        demo_issues()
        time.sleep(0.5)

        demo_authenticated_user()
        time.sleep(0.5)

        demo_search()
        time.sleep(0.5)

        # Advanced features
        demo_error_handling()
        demo_authentication_methods()
        demo_response_normalization()
        demo_rate_limiting()

        # Summary
        print_section("Demo Complete!")
        print("All features demonstrated successfully.")
        print()
        print("Key Features:")
        print("  ✓ 5 core endpoints (repository, user, issues, auth user, search)")
        print("  ✓ Custom exception hierarchy (7+ exception types)")
        print("  ✓ Response normalization (80+ fields → 9 fields)")
        print("  ✓ Multiple authentication methods")
        print("  ✓ Comprehensive error handling")
        print("  ✓ Clean, Pythonic API")
        print()
        print("For more information, see README.md")

    except RateLimitError as e:
        print(f"\n\nRate limit exceeded!")
        print(f"Reset time: {e.reset_time}")
        print(f"Please wait and try again.")

    except GitHubAPIError as e:
        print(f"\n\nAPI Error: {e}")
        print(f"Status code: {e.status_code}")

    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        raise


if __name__ == "__main__":
    main()
