"""
Demo script showing intent classifier usage with mocked LLM.
"""

from intent_classifier import classify_intent, IntentResult
from unittest.mock import Mock


def demo_basic_usage():
    """Demonstrate basic intent classification."""
    print("=" * 70)
    print("Intent Classifier Demo - Method 3 (TDD)")
    print("=" * 70)

    # Create mock LLM for demonstration
    mock_llm = Mock()

    # Example 1: Weather query
    print("\n1. Weather Query")
    print("-" * 70)
    query = "What's the weather like today?"
    intents = ["weather", "news", "calendar", "search", "chat"]
    mock_llm.generate.return_value = {"response": "weather"}

    result = classify_intent(query, intents, llm_client=mock_llm)
    print(f"Query: {query}")
    print(f"Intents: {intents}")
    print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")

    # Example 2: Todo add query
    print("\n2. Todo Add Query")
    print("-" * 70)
    query = "Add buy milk to my todo list"
    intents = ["todo_add", "todo_list", "todo_complete", "calendar", "reminder"]
    mock_llm.generate.return_value = {"response": "todo_add"}

    result = classify_intent(query, intents, llm_client=mock_llm)
    print(f"Query: {query}")
    print(f"Intents: {intents}")
    print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")

    # Example 3: Search query
    print("\n3. Search Query")
    print("-" * 70)
    query = "Tell me about the Eiffel Tower"
    intents = ["search", "weather", "news", "chat"]
    mock_llm.generate.return_value = {"response": "search"}

    result = classify_intent(query, intents, llm_client=mock_llm)
    print(f"Query: {query}")
    print(f"Intents: {intents}")
    print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")

    # Example 4: Alarm setting
    print("\n4. Alarm Setting")
    print("-" * 70)
    query = "Set an alarm for 7am"
    intents = ["alarm", "reminder", "calendar", "time"]
    mock_llm.generate.return_value = {"response": "alarm"}

    result = classify_intent(query, intents, llm_client=mock_llm)
    print(f"Query: {query}")
    print(f"Intents: {intents}")
    print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")

    # Example 5: Ambiguous query
    print("\n5. Ambiguous Query (lower confidence)")
    print("-" * 70)
    query = "Set something for tomorrow"
    intents = ["alarm", "reminder", "calendar", "todo_add"]
    mock_llm.generate.return_value = {"response": "reminder"}

    result = classify_intent(query, intents, llm_client=mock_llm)
    print(f"Query: {query}")
    print(f"Intents: {intents}")
    print(f"Result: {result.intent} (confidence: {result.confidence:.2f})")


def demo_error_handling():
    """Demonstrate error handling."""
    print("\n" + "=" * 70)
    print("Error Handling Demo")
    print("=" * 70)

    mock_llm = Mock()

    # Error 1: Empty query
    print("\n1. Empty Query")
    print("-" * 70)
    try:
        classify_intent("", ["weather", "news"], llm_client=mock_llm)
        print("FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")

    # Error 2: Empty intents
    print("\n2. Empty Intents List")
    print("-" * 70)
    try:
        classify_intent("test query", [], llm_client=mock_llm)
        print("FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")

    # Error 3: LLM service unavailable
    print("\n3. LLM Service Unavailable")
    print("-" * 70)
    mock_llm.generate.side_effect = ConnectionError("Service down")
    try:
        classify_intent("test", ["weather"], llm_client=mock_llm)
        print("FAIL: Should have raised RuntimeError")
    except RuntimeError as e:
        print(f"✓ Correctly raised RuntimeError: {e}")

    # Error 4: LLM timeout
    print("\n4. LLM Request Timeout")
    print("-" * 70)
    mock_llm2 = Mock()
    mock_llm2.generate.side_effect = TimeoutError("Timed out")
    try:
        classify_intent("test", ["weather"], llm_client=mock_llm2)
        print("FAIL: Should have raised RuntimeError")
    except RuntimeError as e:
        print(f"✓ Correctly raised RuntimeError: {e}")

    # Error 5: Invalid intent in response
    print("\n5. Invalid Intent in LLM Response")
    print("-" * 70)
    mock_llm3 = Mock()
    mock_llm3.generate.return_value = {"response": "invalid_intent"}
    result = classify_intent("test", ["weather", "news"], llm_client=mock_llm3)
    print(f"LLM returned: 'invalid_intent'")
    print(f"✓ Fallback to valid intent: {result.intent}")
    print(f"✓ Low confidence: {result.confidence:.2f}")

    # Error 6: Malformed response
    print("\n6. Malformed LLM Response")
    print("-" * 70)
    mock_llm4 = Mock()
    mock_llm4.generate.return_value = {"error": "something went wrong"}
    result = classify_intent("test", ["weather"], llm_client=mock_llm4)
    print(f"LLM returned malformed response")
    print(f"✓ Fallback to valid intent: {result.intent}")
    print(f"✓ Zero confidence: {result.confidence:.2f}")


def demo_prompt_inspection():
    """Show the baseline prompt being sent to LLM."""
    print("\n" + "=" * 70)
    print("Prompt Inspection - Level A (Baseline)")
    print("=" * 70)

    mock_llm = Mock()
    mock_llm.generate.return_value = {"response": "weather"}

    query = "What's the weather like today?"
    intents = ["weather", "news", "calendar", "search", "chat"]

    classify_intent(query, intents, llm_client=mock_llm)

    # Extract the prompt that was sent
    call_args = mock_llm.generate.call_args
    prompt = call_args[1]['prompt']

    print("\nPrompt sent to LLM:")
    print("-" * 70)
    print(prompt)
    print("-" * 70)
    print("\nPrompt characteristics:")
    print("- Simple and direct")
    print("- Lists all possible intents")
    print("- Includes the user query")
    print("- Requests only the intent name")
    print("- No complex instructions or examples")


if __name__ == "__main__":
    demo_basic_usage()
    demo_error_handling()
    demo_prompt_inspection()

    print("\n" + "=" * 70)
    print("Demo Complete!")
    print("=" * 70)
    print("\nTo test with real Ollama LLM, run:")
    print("  python3 integration_test.py")
