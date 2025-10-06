"""
Example usage of intent classifier.

Note: Requires Ollama to be running with llama3.2 model installed.
For testing purposes, uses mock LLM client.
"""

from intent_classifier import classify_intent
from unittest.mock import Mock


def demo_with_mock():
    """Demonstrate intent classifier with mocked LLM."""
    print("Intent Classifier Demo - Level A (Baseline Prompts)")
    print("=" * 60)
    print()

    # Create mock LLM for demonstration
    mock_llm = Mock()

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
            "intents": ["alarm", "reminder", "calendar", "todo_add"],
            "expected": "alarm"
        },
        {
            "query": "Search for best pizza near me",
            "intents": ["search", "weather", "calendar", "chat"],
            "expected": "search"
        }
    ]

    for i, test in enumerate(test_cases, 1):
        # Mock LLM response
        mock_llm.chat.return_value = {
            'message': {'content': test['expected']}
        }

        print(f"Example {i}:")
        print(f"  Query: '{test['query']}'")
        print(f"  Available intents: {test['intents']}")

        result = classify_intent(
            query=test['query'],
            intents=test['intents'],
            llm_client=mock_llm
        )

        print(f"  → Intent: {result.intent}")
        print(f"  → Confidence: {result.confidence:.2f}")
        print()


def demo_error_handling():
    """Demonstrate error handling."""
    print("\nError Handling Demo")
    print("=" * 60)
    print()

    mock_llm = Mock()

    # Test 1: Empty query
    print("Test 1: Empty query")
    try:
        classify_intent("", ["weather", "news"], llm_client=mock_llm)
    except ValueError as e:
        print(f"  ✓ Caught ValueError: {e}")
    print()

    # Test 2: Empty intents list
    print("Test 2: Empty intents list")
    try:
        classify_intent("What's the weather?", [], llm_client=mock_llm)
    except ValueError as e:
        print(f"  ✓ Caught ValueError: {e}")
    print()

    # Test 3: LLM service error
    print("Test 3: LLM service unavailable")
    mock_llm.chat.side_effect = Exception("Connection timeout")
    try:
        classify_intent("What's the weather?", ["weather", "news"], llm_client=mock_llm)
    except RuntimeError as e:
        print(f"  ✓ Caught RuntimeError: {e}")
    print()

    # Test 4: Invalid intent response
    print("Test 4: Invalid intent from LLM")
    mock_llm.chat.side_effect = None
    mock_llm.chat.return_value = {'message': {'content': 'invalid_intent'}}
    try:
        classify_intent("What's the weather?", ["weather", "news"], llm_client=mock_llm)
    except RuntimeError as e:
        print(f"  ✓ Caught RuntimeError: {e}")
    print()


if __name__ == "__main__":
    demo_with_mock()
    demo_error_handling()

    print("\nTo use with real Ollama:")
    print("1. Install Ollama: https://ollama.ai")
    print("2. Pull model: ollama pull llama3.2")
    print("3. Run without llm_client parameter:")
    print("   result = classify_intent(query='...', intents=[...])")
