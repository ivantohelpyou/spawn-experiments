#!/usr/bin/env python3
"""
Demo script for GitHub API Client

Shows basic usage of the GitHubClient wrapper.
"""

from github_client import GitHubClient, NotFoundError, RateLimitError


def main():
    print("=" * 60)
    print("GitHub API Client Demo - Method 1")
    print("=" * 60)
    print()

    # Create client from config file
    print("1. Initializing client from config file...")
    client = GitHubClient.from_config()
    print("   Client created successfully!")
    print()

    # Get a repository
    print("2. Fetching repository: torvalds/linux")
    try:
        repo = client.get_repository("torvalds/linux")
        print(f"   Name: {repo['name']}")
        print(f"   Full Name: {repo['full_name']}")
        print(f"   Description: {repo['description'][:80]}...")
        print(f"   Stars: {repo['stars']:,}")
        print(f"   Forks: {repo['forks']:,}")
        print(f"   Language: {repo['language']}")
        print()
    except NotFoundError:
        print("   Repository not found!")
        print()

    # Get a user
    print("3. Fetching user: torvalds")
    try:
        user = client.get_user("torvalds")
        print(f"   Login: {user['login']}")
        print(f"   Name: {user['name']}")
        print(f"   Bio: {user['bio']}")
        print(f"   Followers: {user['followers']:,}")
        print(f"   Public Repos: {user['public_repos']}")
        print()
    except NotFoundError:
        print("   User not found!")
        print()

    # List issues
    print("4. Fetching issues from: octocat/Hello-World")
    try:
        issues = client.list_issues("octocat/Hello-World", state="all", limit=3)
        print(f"   Found {len(issues)} issues:")
        for issue in issues:
            print(f"   - #{issue['number']}: {issue['title']} ({issue['state']})")
        print()
    except NotFoundError:
        print("   Repository not found!")
        print()

    # Get authenticated user
    print("5. Fetching authenticated user...")
    try:
        auth_user = client.get_authenticated_user()
        print(f"   You are logged in as: {auth_user['login']}")
        if auth_user.get('name'):
            print(f"   Name: {auth_user['name']}")
        print()
    except Exception as e:
        print(f"   Error: {e}")
        print()

    # Search repositories
    print("6. Searching for popular Python repos...")
    try:
        repos = client.search_repositories("language:python stars:>50000", limit=3)
        print(f"   Found {len(repos)} repositories:")
        for repo in repos:
            print(f"   - {repo['full_name']}: {repo['stars']:,} stars")
        print()
    except RateLimitError as e:
        print(f"   Rate limit exceeded: {e}")
        print()

    # Error handling demo
    print("7. Testing error handling (404)...")
    try:
        client.get_repository("this-definitely/does-not-exist-12345")
    except NotFoundError as e:
        print(f"   Caught NotFoundError: {e}")
        print()

    print("=" * 60)
    print("Demo completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
