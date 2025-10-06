"""
Integration test for intent classifier with real LLM (Ollama).
This demonstrates the classifier working with actual llama3.2 model.
"""

from intent_classifier import classify_intent
import json


def load_test_dataset():
    """Load test queries from dataset."""
    with open("../test_dataset.json", "r") as f:
        data = json.load(f)
    return data["test_queries"], data["intent_taxonomies"]


def run_integration_tests():
    """Run integration tests with actual Ollama instance."""
    print("Integration Test - Intent Classifier (Level A - Baseline Prompts)")
    print("=" * 70)

    try:
        from ollama import Client
        client = Client()

        # Test with a few examples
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
                "query": "Set an alarm for 7am",
                "intents": ["alarm", "reminder", "calendar", "time"],
                "expected": "alarm"
            },
            {
                "query": "Search for best pizza near me",
                "intents": ["search", "weather", "news", "chat"],
                "expected": "search"
            }
        ]

        results = []
        for i, test in enumerate(test_cases, 1):
            print(f"\nTest {i}: {test['query']}")
            print(f"Expected: {test['expected']}")
            print(f"Intent options: {test['intents']}")

            try:
                result = classify_intent(
                    query=test["query"],
                    intents=test["intents"],
                    llm_client=client
                )

                print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")

                success = result.intent == test["expected"]
                results.append({
                    "test": i,
                    "success": success,
                    "expected": test["expected"],
                    "got": result.intent,
                    "confidence": result.confidence
                })

                status = "✓ PASS" if success else "✗ FAIL"
                print(f"Status: {status}")

            except Exception as e:
                print(f"Error: {e}")
                results.append({
                    "test": i,
                    "success": False,
                    "error": str(e)
                })

        # Summary
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        passed = sum(1 for r in results if r.get("success", False))
        total = len(results)
        print(f"Tests passed: {passed}/{total}")

        for r in results:
            if not r.get("success", False):
                print(f"  Test {r['test']}: Expected '{r.get('expected', 'N/A')}', got '{r.get('got', 'ERROR')}'")

    except ImportError:
        print("ERROR: Ollama library not installed")
        print("Install with: pip install ollama")
    except Exception as e:
        print(f"ERROR: {e}")
        print("Make sure Ollama is running: ollama serve")


if __name__ == "__main__":
    run_integration_tests()
