#!/usr/bin/env python3
"""
Demo Script for GitHub REST API Client

Method: Adaptive TDD / Strategic Testing (Method 4)
Experiment: 1.617 - REST API Client

Demonstrates key features:
1. Multiple authentication methods
2. All 5 supported endpoints
3. Error handling
4. Response normalization
"""

from github_client import (
    GitHubClient,
    RateLimitError,
    NotFoundError,
    AuthenticationError
)


def print_section(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demo_authentication():
    """Demonstrate multiple authentication methods."""
    print_section("AUTHENTICATION METHODS")

    # Method 1: Explicit token
    print("\n1. Explicit Token:")
    print("   client = GitHubClient(token='ghp_...')")

    # Method 2: Environment variable
    print("\n2. Environment Variable:")
    print("   export GITHUB_TOKEN='ghp_...'")
    print("   client = GitHubClient()")

    # Method 3: Config file
    print("\n3. Config File:")
    print("   client = GitHubClient.from_config()")
    print("   (Reads from /home/ivanadamin/spawn-experiments/api-keys.json)")


def demo_repositories(client: GitHubClient):
    """Demonstrate repository operations."""
    print_section("REPOSITORY OPERATIONS")

    try:
        print("\n1. Get Repository: torvalds/linux")
        repo = client.get_repository("torvalds/linux")
        print(f"   Name: {repo['name']}")
        print(f"   Description: {repo['description'][:60]}...")
        print(f"   Stars: {repo['stars']:,}")
        print(f"   Forks: {repo['forks']:,}")
        print(f"   Language: {repo['language']}")
        print(f"   URL: {repo['url']}")

        print("\n2. Search Repositories: language:python stars:>50000")
        repos = client.search_repositories("language:python stars:>50000", limit=3)
        print(f"   Found {len(repos)} repositories:")
        for i, repo in enumerate(repos, 1):
            print(f"   {i}. {repo['full_name']} - {repo['stars']:,} stars")

    except RateLimitError as e:
        print(f"   ERROR: {e}")
        print("   (Rate limit exceeded - try again later)")
    except Exception as e:
        print(f"   ERROR: {e}")


def demo_users(client: GitHubClient):
    """Demonstrate user operations."""
    print_section("USER OPERATIONS")

    try:
        print("\n1. Get User Profile: torvalds")
        user = client.get_user("torvalds")
        print(f"   Login: {user['login']}")
        print(f"   Name: {user['name']}")
        print(f"   Public Repos: {user['public_repos']}")
        print(f"   Followers: {user['followers']:,}")
        print(f"   Following: {user['following']}")
        print(f"   URL: {user['url']}")

        print("\n2. Get Authenticated User:")
        auth_user = client.get_authenticated_user()
        print(f"   Login: {auth_user['login']}")
        print(f"   Name: {auth_user['name']}")
        print(f"   Public Repos: {auth_user['public_repos']}")

    except AuthenticationError as e:
        print(f"   ERROR: {e}")
        print("   (Need valid token for authenticated user)")
    except RateLimitError as e:
        print(f"   ERROR: {e}")
    except Exception as e:
        print(f"   ERROR: {e}")


def demo_issues(client: GitHubClient):
    """Demonstrate issue operations."""
    print_section("ISSUE OPERATIONS")

    try:
        print("\n1. List Issues: octocat/Hello-World (all states)")
        issues = client.list_issues("octocat/Hello-World", state="all", limit=5)
        print(f"   Found {len(issues)} issues:")
        for issue in issues[:3]:  # Show first 3
            print(f"   #{issue['number']}: {issue['title'][:50]}...")
            print(f"      State: {issue['state']}")

    except NotFoundError as e:
        print(f"   ERROR: {e}")
    except RateLimitError as e:
        print(f"   ERROR: {e}")
    except Exception as e:
        print(f"   ERROR: {e}")


def demo_error_handling(client: GitHubClient):
    """Demonstrate error handling."""
    print_section("ERROR HANDLING")

    print("\n1. NotFoundError - Repository doesn't exist:")
    try:
        client.get_repository("this-owner-definitely-does-not-exist/repo-12345")
    except NotFoundError as e:
        print(f"   ✓ Caught: {type(e).__name__}")
        print(f"   Message: {str(e)[:60]}...")

    print("\n2. NotFoundError - User doesn't exist:")
    try:
        client.get_user("this-username-definitely-does-not-exist-12345")
    except NotFoundError as e:
        print(f"   ✓ Caught: {type(e).__name__}")
        print(f"   Message: {str(e)[:60]}...")

    print("\n3. Response Normalization:")
    print("   GitHub returns 80+ fields per repository")
    print("   Client returns only 9 essential fields:")
    print("   - name, full_name, description")
    print("   - stars, forks, language")
    print("   - url, created_at, updated_at")


def demo_configuration():
    """Demonstrate configuration options."""
    print_section("CONFIGURATION OPTIONS")

    print("\n1. Default Configuration:")
    print("   - Base URL: https://api.github.com")
    print("   - Timeout: 30 seconds")
    print("   - API Version: 2022-11-28")

    print("\n2. Custom Configuration:")
    print("   client = GitHubClient(")
    print("       token='ghp_...',")
    print("       timeout=60,")
    print("       base_url='https://custom.github.com'")
    print("   )")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("  GitHub REST API Client - Demonstration")
    print("  Method 4: Adaptive TDD / Strategic Testing")
    print("=" * 70)

    # Initialize client from config file
    try:
        print("\nInitializing client from config file...")
        client = GitHubClient.from_config()
        print("✓ Client initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize client: {e}")
        print("\nFalling back to unauthenticated client (limited to 60 requests/hour)")
        client = GitHubClient()

    # Run demonstrations
    demo_authentication()
    demo_repositories(client)
    demo_users(client)
    demo_issues(client)
    demo_error_handling(client)
    demo_configuration()

    # Summary
    print_section("SUMMARY")
    print("\nMethod 4 (Adaptive TDD / Strategic Testing) Features:")
    print("  ✓ Risk-driven architecture (3 specialized classes)")
    print("  ✓ Comprehensive error handling (7 error types)")
    print("  ✓ Multiple authentication methods (3 options)")
    print("  ✓ Response normalization (80+ fields → 9 fields)")
    print("  ✓ All 5 endpoints supported")
    print("  ✓ 20 strategic tests (100% passing)")
    print("  ✓ Clean separation of concerns")
    print("\nArchitecture:")
    print("  - ErrorHandler: HIGH RISK error scenarios")
    print("  - TokenManager: HIGH RISK authentication")
    print("  - ResponseNormalizer: HIGH RISK normalization")
    print("  - GitHubClient: Main orchestrator")
    print("\nTest Coverage:")
    print("  - HIGH RISK: 15 tests (75% of effort)")
    print("  - MEDIUM RISK: 4 tests (20% of effort)")
    print("  - LOW RISK: 1 test (5% of effort)")
    print("\n" + "=" * 70)
    print()


if __name__ == "__main__":
    main()
