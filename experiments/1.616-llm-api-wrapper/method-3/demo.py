#!/usr/bin/env python
"""
Demo script for LLM API Wrapper - Method 3 (Classic TDD)

Demonstrates the unified interface across different providers.
"""

from llm_wrapper import LLMWrapper
import json


def main():
    print("=" * 70)
    print("LLM API Wrapper Demo - Method 3 (Classic TDD)")
    print("=" * 70)
    print()

    # Demo 1: Claude with explicit API key
    print("1. Claude API (with explicit key from config file)")
    print("-" * 70)

    # Load config
    with open("/home/ivanadamin/spawn-experiments/api-keys.json") as f:
        config = json.load(f)

    wrapper_claude = LLMWrapper(
        provider="claude",
        model="claude-sonnet-4-20250514",
        api_key=config["anthropic"]["api_key"]
    )

    result = wrapper_claude.generate(
        prompt="What is 2+2? Answer in 5 words or less.",
        max_tokens=20,
        temperature=0.7
    )

    print(f"Prompt: 'What is 2+2? Answer in 5 words or less.'")
    print(f"Response: {result['text']}")
    print(f"Provider: {result['provider']}")
    print(f"Model: {result['model']}")
    print(f"Tokens: {result['tokens']}")
    print()

    # Demo 2: Claude with automatic config loading
    print("2. Claude API (auto-load from config)")
    print("-" * 70)

    wrapper_claude_auto = LLMWrapper(
        provider="claude",
        model="claude-sonnet-4-20250514"
        # No API key - loads from config automatically
    )

    result2 = wrapper_claude_auto.generate(
        prompt="Say 'hello' in Spanish",
        max_tokens=10
    )

    print(f"Prompt: 'Say 'hello' in Spanish'")
    print(f"Response: {result2['text']}")
    print(f"Tokens used: {result2['tokens']['input']} input, {result2['tokens']['output']} output")
    print()

    # Demo 3: Ollama (if available)
    print("3. Ollama API (local)")
    print("-" * 70)

    try:
        wrapper_ollama = LLMWrapper(
            provider="ollama",
            model="llama3.2"
        )

        result3 = wrapper_ollama.generate(
            prompt="What is 2+2? Answer in 5 words or less.",
            max_tokens=20,
            temperature=0.7
        )

        print(f"Prompt: 'What is 2+2? Answer in 5 words or less.'")
        print(f"Response: {result3['text']}")
        print(f"Provider: {result3['provider']}")
        print(f"Model: {result3['model']}")
        print(f"Tokens: {result3['tokens']}")
    except Exception as e:
        print(f"Ollama not available: {e}")
        print("(Make sure Ollama is running with: ollama serve)")
    print()

    # Demo 4: Error handling
    print("4. Error Handling Demo")
    print("-" * 70)

    try:
        bad_wrapper = LLMWrapper(
            provider="invalid_provider",
            model="some-model"
        )
    except ValueError as e:
        print(f"Invalid provider error caught: {e}")
    print()

    print("=" * 70)
    print("Demo complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
