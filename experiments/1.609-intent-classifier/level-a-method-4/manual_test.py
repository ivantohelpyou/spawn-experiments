"""Manual test script for intent classifier with actual Ollama.

This script tests the classifier with real LLM calls.
Run only if Ollama is installed and llama3.2 model is available.
"""

from intent_classifier import classify_intent, IntentClassificationError


def test_manual():
    """Run manual tests with actual LLM."""
    print("Manual Intent Classifier Test")
    print("=" * 50)

    test_cases = [
        {
            "query": "What's the weather like today?",
            "intents": ["weather", "news", "calendar", "search", "chat"],
            "expected": "weather"
        },
        {
            "query": "Add buy milk to my todo list",
            "intents": ["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
            "expected": "todo_add"
        },
        {
            "query": "Do I have any meetings today?",
            "intents": ["weather", "calendar", "todo_list", "search"],
            "expected": "calendar"
        },
        {
            "query": "Set an alarm for 7am",
            "intents": ["alarm", "reminder", "calendar", "todo_add"],
            "expected": "alarm"
        }
    ]

    print("\nNote: This requires Ollama with llama3.2 model installed.\n")

    passed = 0
    failed = 0

    for i, test in enumerate(test_cases, 1):
        print(f"Test {i}: {test['query']}")
        print(f"  Intents: {test['intents']}")

        try:
            result = classify_intent(test["query"], test["intents"])
            print(f"  Result: {result.intent}")
            print(f"  Confidence: {result.confidence:.2f}")
            print(f"  Expected: {test['expected']}")

            if result.intent == test['expected']:
                print("  Status: PASS")
                passed += 1
            else:
                print("  Status: FAIL (intent mismatch)")
                failed += 1

        except IntentClassificationError as e:
            print(f"  Error: {e}")
            print("  Status: FAIL (error)")
            failed += 1
        except Exception as e:
            print(f"  Unexpected error: {e}")
            print("  Status: FAIL (unexpected error)")
            failed += 1

        print()

    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)


if __name__ == "__main__":
    try:
        test_manual()
    except ImportError as e:
        print(f"Error: {e}")
        print("\nThis script requires Ollama to be installed.")
        print("Install with: pip install ollama")
        print("Make sure Ollama service is running with llama3.2 model.")
