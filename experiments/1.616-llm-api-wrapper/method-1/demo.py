"""
Demo script for LLM API Wrapper - Method 1

Shows basic usage of the wrapper with both Claude and Ollama.
"""

from llm_wrapper import LLMWrapper


def demo_claude():
    """Demonstrate Claude API usage"""
    print("=" * 60)
    print("CLAUDE DEMO")
    print("=" * 60)

    # Create wrapper (API key loaded from config file)
    wrapper = LLMWrapper(
        provider="claude",
        model="claude-sonnet-4-20250514"
    )

    # Simple prompt
    print("\nPrompt: What is 2+2?")
    result = wrapper.generate(
        prompt="What is 2+2?",
        max_tokens=50,
        temperature=0.7
    )

    print(f"Response: {result['text']}")
    print(f"Provider: {result['provider']}")
    print(f"Model: {result['model']}")
    print(f"Tokens: Input={result['tokens']['input']}, Output={result['tokens']['output']}")
    print()


def demo_ollama():
    """Demonstrate Ollama API usage"""
    print("=" * 60)
    print("OLLAMA DEMO")
    print("=" * 60)

    try:
        # Create wrapper (no API key needed)
        wrapper = LLMWrapper(
            provider="ollama",
            model="llama3.2"
        )

        # Simple prompt
        print("\nPrompt: What is 2+2?")
        result = wrapper.generate(
            prompt="What is 2+2?",
            max_tokens=50,
            temperature=0.7
        )

        print(f"Response: {result['text']}")
        print(f"Provider: {result['provider']}")
        print(f"Model: {result['model']}")
        print(f"Tokens: {result['tokens']}")
        print()

    except ConnectionError as e:
        print(f"Ollama not available: {e}")
        print("Make sure Ollama is running locally (http://localhost:11434)")
        print()


def demo_error_handling():
    """Demonstrate error handling"""
    print("=" * 60)
    print("ERROR HANDLING DEMO")
    print("=" * 60)

    # Invalid provider
    print("\n1. Testing invalid provider...")
    try:
        wrapper = LLMWrapper("invalid", "model")
    except ValueError as e:
        print(f"   Caught ValueError: {e}")

    # Missing API key
    print("\n2. Testing missing API key (would fail without config)...")
    print("   (Skipped - we have config file)")

    print()


def demo_provider_switching():
    """Demonstrate easy provider switching"""
    print("=" * 60)
    print("PROVIDER SWITCHING DEMO")
    print("=" * 60)

    prompt = "Say hello!"

    # Same interface, different providers
    print(f"\nPrompt: {prompt}")
    print("\nClaude:")
    claude = LLMWrapper("claude", "claude-sonnet-4-20250514")
    claude_result = claude.generate(prompt, max_tokens=20)
    print(f"  {claude_result['text']}")

    print("\nOllama:")
    try:
        ollama = LLMWrapper("ollama", "llama3.2")
        ollama_result = ollama.generate(prompt, max_tokens=20)
        print(f"  {ollama_result['text']}")
    except ConnectionError:
        print("  (Not available)")

    print()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("LLM API WRAPPER - DEMO (Method 1)")
    print("=" * 60 + "\n")

    # Run demos
    demo_claude()
    demo_ollama()
    demo_error_handling()
    demo_provider_switching()

    print("=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
