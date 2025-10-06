"""
Example usage of the Intent Classifier (Level A - Baseline)

This script demonstrates the basic usage with mocked LLM for testing.
For real usage with Ollama, remove the llm_client parameter.
"""

from intent_classifier import classify_intent


class MockLLMClient:
    """Mock client for demonstration without Ollama."""

    def generate(self, prompt: str) -> dict:
        # Simple mock that extracts likely intent from query
        query_lower = prompt.lower()
        if "weather" in query_lower:
            return {"response": "weather"}
        elif "todo" in query_lower or "add" in query_lower:
            return {"response": "todo_add"}
        elif "alarm" in query_lower:
            return {"response": "alarm"}
        elif "search" in query_lower or "find" in query_lower:
            return {"response": "search"}
        else:
            return {"response": "chat"}


def main():
    print("Intent Classifier - Level A (Baseline) - Example Usage\n")
    print("=" * 60)

    # Use mock client for demonstration
    mock_client = MockLLMClient()

    # Example 1: Weather query
    print("\nExample 1: Weather Query")
    print("-" * 60)
    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        llm_client=mock_client
    )
    print(f"Query: What's the weather like today?")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Entities: {result.entities}")

    # Example 2: Task management
    print("\nExample 2: Task Management Query")
    print("-" * 60)
    result = classify_intent(
        query="Add buy milk to my todo list",
        intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
        llm_client=mock_client
    )
    print(f"Query: Add buy milk to my todo list")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Entities: {result.entities}")

    # Example 3: Alarm
    print("\nExample 3: Alarm Query")
    print("-" * 60)
    result = classify_intent(
        query="Set an alarm for 7am",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=mock_client
    )
    print(f"Query: Set an alarm for 7am")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Entities: {result.entities}")

    # Example 4: Error handling - Empty query
    print("\nExample 4: Error Handling - Empty Query")
    print("-" * 60)
    try:
        result = classify_intent(
            query="",
            intents=["weather", "news"],
            llm_client=mock_client
        )
    except ValueError as e:
        print(f"Error (expected): {e}")

    # Example 5: Error handling - Empty intents
    print("\nExample 5: Error Handling - Empty Intents")
    print("-" * 60)
    try:
        result = classify_intent(
            query="What's the weather?",
            intents=[],
            llm_client=mock_client
        )
    except ValueError as e:
        print(f"Error (expected): {e}")

    print("\n" + "=" * 60)
    print("Examples completed successfully!")
    print("\nTo use with real Ollama:")
    print("  result = classify_intent(query, intents)")
    print("  # Don't pass llm_client parameter")


if __name__ == "__main__":
    main()
