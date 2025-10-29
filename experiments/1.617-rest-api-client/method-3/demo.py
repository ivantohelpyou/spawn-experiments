#!/usr/bin/env python3
"""
Demo script for GitHub REST API client.

Method 3 (Classic TDD) - Demonstrates functionality.
"""

from github_client import GitHubClient, NotFoundError


def demo_basic_operations():
    """Demonstrate basic GitHub API operations."""
    print("=" * 70)
    print("GitHub REST API Client Demo - Method 3 (Classic TDD)")
    print("=" * 70)
    print()

    # Load client from config file
    print("1. Loading client from config file...")
    client = GitHubClient.from_config()
    print("   ✓ Client loaded successfully")
    print()

    # Get repository
    print("2. Getting repository information (torvalds/linux)...")
    repo = client.get_repository("torvalds/linux")
    print(f"   Repository: {repo['full_name']}")
    print(f"   Description: {repo['description'][:60]}...")
    print(f"   Stars: {repo['stars']:,}")
    print(f"   Language: {repo['language']}")
    print()

    # Get user
    print("3. Getting user information (torvalds)...")
    user = client.get_user("torvalds")
    print(f"   Username: {user['login']}")
    print(f"   Name: {user['name']}")
    print(f"   Followers: {user['followers']:,}")
    print(f"   Public Repos: {user['public_repos']}")
    print()

    # Get authenticated user
    print("4. Getting authenticated user...")
    auth_user = client.get_authenticated_user()
    print(f"   Logged in as: {auth_user['login']}")
    print(f"   Name: {auth_user.get('name', 'N/A')}")
    print()

    # Search repositories
    print("5. Searching repositories (language:python stars:>50000)...")
    repos = client.search_repositories("language:python stars:>50000", limit=5)
    print(f"   Found {len(repos)} popular Python repositories:")
    for i, repo in enumerate(repos, 1):
        print(f"   {i}. {repo['full_name']} - {repo['stars']:,} stars")
    print()

    # List issues
    print("6. Listing issues (octocat/Hello-World)...")
    issues = client.list_issues("octocat/Hello-World", state="all", limit=3)
    print(f"   Found {len(issues)} issues:")
    for issue in issues:
        print(f"   #{issue['number']}: {issue['title']} [{issue['state']}]")
    print()

    # Error handling demo
    print("7. Demonstrating error handling...")
    try:
        client.get_repository("this/does-not-exist-12345")
    except NotFoundError as e:
        print(f"   ✓ Caught NotFoundError: {e}")
    print()

    print("=" * 70)
    print("Demo completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    demo_basic_operations()
