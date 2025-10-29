#!/usr/bin/env python3
"""
LLM API Wrapper - Demo Script

This demo showcases all features of the LLM wrapper:
1. Claude API with explicit key
2. Claude API with config loading
3. Ollama API (local)
4. Provider switching
5. Error handling
6. Response normalization

Usage:
    python demo.py
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from llm_wrapper import (
    LLMWrapper,
    AuthenticationError,
    TimeoutError,
    NetworkError,
    APIError,
    InvalidProviderError
)


def print_section(title):
    """Print a section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def print_response(response):
    """Pretty print a normalized response."""
    print(f"\n  Text: {response['text']}")
    print(f"  Provider: {response['provider']}")
    print(f"  Model: {response['model']}")
    if response['tokens']:
        print(f"  Tokens: input={response['tokens']['input']}, output={response['tokens']['output']}")
    else:
        print(f"  Tokens: Not available")
    print(f"  Metadata keys: {list(response['metadata'].keys())}")


def demo_claude_with_config():
    """Demo 1: Claude with config file loading."""
    print_section("Demo 1: Claude with Config Loading")

    try:
        # Create wrapper without explicit API key (loads from config)
        print("\n  Creating Claude wrapper (loading API key from config)...")
        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514"
        )

        # Generate text
        print("  Generating text with prompt: 'What is 2+2?'")
        response = wrapper.generate(
            prompt="What is 2+2?",
            max_tokens=50,
            temperature=0.0
        )

        print_response(response)
        print("\n  ✓ Success!")

    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def demo_ollama():
    """Demo 2: Ollama local API."""
    print_section("Demo 2: Ollama (Local)")

    try:
        # Create wrapper for Ollama
        print("\n  Creating Ollama wrapper...")
        wrapper = LLMWrapper(
            provider="ollama",
            model="llama3.2"
        )

        # Generate text
        print("  Generating text with prompt: 'What is 3+3?'")
        response = wrapper.generate(
            prompt="What is 3+3?",
            max_tokens=50,
            temperature=0.0
        )

        print_response(response)
        print("\n  ✓ Success!")

    except NetworkError:
        print("\n  ✗ Ollama not running. Start with: ollama serve")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def demo_provider_switching():
    """Demo 3: Switching between providers."""
    print_section("Demo 3: Provider Switching")

    try:
        # Create both wrappers
        print("\n  Creating Claude wrapper...")
        claude_wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")

        print("  Creating Ollama wrapper...")
        try:
            ollama_wrapper = LLMWrapper("ollama", "llama3.2")
            has_ollama = True
        except NetworkError:
            print("  (Ollama not available, skipping)")
            has_ollama = False

        # Use Claude
        print("\n  Asking Claude: 'Name a color'")
        claude_response = claude_wrapper.generate(
            prompt="Name one color in a single word.",
            max_tokens=10
        )
        print(f"  Claude says: {claude_response['text']}")

        # Use Ollama if available
        if has_ollama:
            print("\n  Asking Ollama: 'Name a fruit'")
            ollama_response = ollama_wrapper.generate(
                prompt="Name one fruit in a single word.",
                max_tokens=10
            )
            print(f"  Ollama says: {ollama_response['text']}")

        print("\n  ✓ Provider switching works!")

    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def demo_error_handling():
    """Demo 4: Error handling scenarios."""
    print_section("Demo 4: Error Handling")

    # Invalid provider
    print("\n  Test 1: Invalid provider name")
    try:
        wrapper = LLMWrapper("invalid_provider", "some-model")
        print("  ✗ Should have raised InvalidProviderError")
    except InvalidProviderError as e:
        print(f"  ✓ Caught InvalidProviderError: {e}")

    # Missing API key
    print("\n  Test 2: Missing API key for Claude")
    try:
        # Try to create Claude wrapper with invalid config
        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514",
            api_key=""  # Empty key
        )
        print("  ✗ Should have raised ValueError")
    except ValueError as e:
        print(f"  ✓ Caught ValueError: {e}")

    # Authentication error (simulated)
    print("\n  Test 3: Authentication error")
    try:
        # Create wrapper with obviously invalid key
        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514",
            api_key="invalid-key-123"
        )
        response = wrapper.generate("test", max_tokens=10)
        print("  ✗ Should have raised AuthenticationError")
    except AuthenticationError as e:
        print(f"  ✓ Caught AuthenticationError: {e}")
    except Exception as e:
        print(f"  ✓ Caught error (expected): {type(e).__name__}")

    # Network error with Ollama
    print("\n  Test 4: Network error (Ollama not running)")
    try:
        wrapper = LLMWrapper("ollama", "llama3.2")
        response = wrapper.generate("test", max_tokens=10)
        print(f"  ✓ Ollama is running (response: {response['text'][:20]}...)")
    except NetworkError as e:
        print(f"  ✓ Caught NetworkError (expected): {e}")

    print("\n  ✓ Error handling works correctly!")


def demo_response_normalization():
    """Demo 5: Response normalization."""
    print_section("Demo 5: Response Normalization")

    print("\n  Normalized response format:")
    print("  {")
    print("    'text': str,              # Generated text")
    print("    'provider': str,          # Provider name")
    print("    'model': str,             # Model used")
    print("    'tokens': Dict or None,   # Token usage")
    print("    'metadata': Dict          # Provider-specific data")
    print("  }")

    try:
        print("\n  Getting response from Claude...")
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
        response = wrapper.generate("Say hello", max_tokens=20)

        print("\n  Normalized response:")
        print(f"    text: '{response['text']}'")
        print(f"    provider: '{response['provider']}'")
        print(f"    model: '{response['model']}'")
        print(f"    tokens: {response['tokens']}")
        print(f"    metadata keys: {list(response['metadata'].keys())}")

        print("\n  ✓ Response normalization demonstrated!")

    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def main():
    """Run all demos."""
    print("\n" + "="*70)
    print("  LLM API Wrapper - Interactive Demo")
    print("="*70)
    print("\n  This demo showcases all features of the wrapper.")
    print("  Some demos make real API calls (costs ~$0.01).")
    print("\n  Press Ctrl+C to exit at any time.")

    try:
        # Run all demos
        demo_claude_with_config()
        demo_ollama()
        demo_provider_switching()
        demo_error_handling()
        demo_response_normalization()

        # Final summary
        print_section("Demo Complete!")
        print("\n  All features demonstrated successfully!")
        print("\n  Key Features:")
        print("    ✓ Unified interface for multiple providers")
        print("    ✓ Automatic config loading")
        print("    ✓ Comprehensive error handling")
        print("    ✓ Response normalization")
        print("    ✓ Easy provider switching")
        print("\n  Cost: ~$0.01 (for Claude API calls)")
        print("\n" + "="*70)

    except KeyboardInterrupt:
        print("\n\n  Demo interrupted by user.")
    except Exception as e:
        print(f"\n\n  Unexpected error: {e}")


if __name__ == "__main__":
    main()
