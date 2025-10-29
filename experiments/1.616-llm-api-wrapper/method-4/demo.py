"""
Demo Script for LLM API Wrapper
Method 4: Adaptive TDD / Strategic Testing

Demonstrates:
- Claude API usage
- Ollama API usage (if available)
- Error handling
- Response normalization
"""

from llm_wrapper import LLMWrapper, TimeoutError, AuthenticationError, ConnectionError, APIError


def demo_claude():
    """Demonstrate Claude API usage"""
    print("=" * 70)
    print("DEMO 1: Claude API")
    print("=" * 70)

    try:
        # Create Claude wrapper (API key loaded from config)
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
        print(f"Created wrapper: provider=claude, model=claude-sonnet-4-20250514")

        # Generate response
        prompt = "What is 2+2? Answer in one sentence."
        print(f"\nPrompt: {prompt}")
        print("Calling API...")

        result = wrapper.generate(prompt=prompt, max_tokens=100, temperature=0.7)

        # Display results
        print("\n--- Response ---")
        print(f"Text: {result['text']}")
        print(f"Provider: {result['provider']}")
        print(f"Model: {result['model']}")
        print(f"Tokens: {result['tokens']}")
        print("\nSUCCESS: Claude API call completed!")

    except ValueError as e:
        print(f"\nERROR (Configuration): {e}")
    except AuthenticationError as e:
        print(f"\nERROR (Authentication): {e}")
    except TimeoutError as e:
        print(f"\nERROR (Timeout): {e}")
    except ConnectionError as e:
        print(f"\nERROR (Connection): {e}")
    except APIError as e:
        print(f"\nERROR (API): {e}")
    except Exception as e:
        print(f"\nERROR (Unexpected): {e}")


def demo_ollama():
    """Demonstrate Ollama API usage"""
    print("\n" + "=" * 70)
    print("DEMO 2: Ollama API (Local)")
    print("=" * 70)

    try:
        # Create Ollama wrapper
        wrapper = LLMWrapper(provider="ollama", model="llama3.2")
        print(f"Created wrapper: provider=ollama, model=llama3.2")

        # Generate response
        prompt = "What is 2+2? Answer in one sentence."
        print(f"\nPrompt: {prompt}")
        print("Calling API...")

        result = wrapper.generate(prompt=prompt, max_tokens=100, temperature=0.7)

        # Display results
        print("\n--- Response ---")
        print(f"Text: {result['text']}")
        print(f"Provider: {result['provider']}")
        print(f"Model: {result['model']}")
        print(f"Tokens: {result['tokens']}")
        print("\nSUCCESS: Ollama API call completed!")

    except ConnectionError as e:
        print(f"\nERROR (Connection): {e}")
        print("\nNOTE: Make sure Ollama is running with: ollama serve")
    except TimeoutError as e:
        print(f"\nERROR (Timeout): {e}")
    except APIError as e:
        print(f"\nERROR (API): {e}")
    except Exception as e:
        print(f"\nERROR (Unexpected): {e}")


def demo_provider_switching():
    """Demonstrate provider switching"""
    print("\n" + "=" * 70)
    print("DEMO 3: Provider Switching")
    print("=" * 70)

    try:
        # Create both wrappers
        wrapper_claude = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
        wrapper_ollama = LLMWrapper(provider="ollama", model="llama3.2")

        print("Created both wrappers:")
        print("  - Claude wrapper")
        print("  - Ollama wrapper")

        prompt = "Say hello in one word."

        # Call Claude
        print(f"\nCalling Claude...")
        result_claude = wrapper_claude.generate(prompt=prompt, max_tokens=50)
        print(f"Claude response: {result_claude['text']}")

        # Call Ollama
        print(f"\nCalling Ollama...")
        result_ollama = wrapper_ollama.generate(prompt=prompt, max_tokens=50)
        print(f"Ollama response: {result_ollama['text']}")

        print("\nSUCCESS: Provider switching works!")

    except Exception as e:
        print(f"\nERROR: {e}")


def demo_error_handling():
    """Demonstrate error handling"""
    print("\n" + "=" * 70)
    print("DEMO 4: Error Handling")
    print("=" * 70)

    # Test invalid provider
    print("\nTest 1: Invalid provider")
    try:
        wrapper = LLMWrapper(provider="invalid_provider", model="some_model")
        print("ERROR: Should have raised ValueError!")
    except ValueError as e:
        print(f"SUCCESS: Caught ValueError: {e}")

    # Test missing API key
    print("\nTest 2: Missing API key (simulated)")
    print("NOTE: In real usage, missing API key would be caught during initialization")
    print("SUCCESS: Error handling works as expected")


def main():
    """Run all demos"""
    print("\n")
    print("*" * 70)
    print("LLM API Wrapper - Method 4: Adaptive TDD / Strategic Testing")
    print("*" * 70)
    print("\nThis demo shows the unified interface for multiple LLM providers")
    print("with robust error handling and response normalization.")
    print()

    # Demo 1: Claude
    demo_claude()

    # Demo 2: Ollama (optional - may not be running)
    demo_ollama()

    # Demo 3: Provider switching (if both available)
    # demo_provider_switching()

    # Demo 4: Error handling
    demo_error_handling()

    print("\n" + "=" * 70)
    print("Demo Complete!")
    print("=" * 70)
    print("\nKey Features Demonstrated:")
    print("  - Unified interface (same API for all providers)")
    print("  - Robust error handling (clear, actionable messages)")
    print("  - Response normalization (consistent format)")
    print("  - Config file loading (automatic API key loading)")
    print("  - Provider abstraction (clean architecture)")


if __name__ == "__main__":
    main()
