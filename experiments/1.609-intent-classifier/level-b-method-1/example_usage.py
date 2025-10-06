#!/usr/bin/env python3
"""
Example usage of the Intent Classifier with mocked LLM.

This demonstrates how to use the classifier without needing a running Ollama instance.
"""

import json
from intent_classifier import classify_intent


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, response: str):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        return self.response


def example_weather_query():
    """Example: Weather query classification."""
    print("\n" + "="*60)
    print("Example 1: Weather Query")
    print("="*60)

    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query with time reference"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        llm_client=client
    )

    print(f"Query: What's the weather like today?")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence}")
    print(f"Entities: {result.entities}")
    print(f"Reasoning: {result.reasoning}")


def example_todo_add():
    """Example: Todo add classification."""
    print("\n" + "="*60)
    print("Example 2: Todo Add")
    print("="*60)

    mock_response = json.dumps({
        "intent": "todo_add",
        "confidence": 0.98,
        "entities": {"task": "buy milk"},
        "reasoning": "Explicit add action with specific task"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Add buy milk to my todo list",
        intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
        llm_client=client
    )

    print(f"Query: Add buy milk to my todo list")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence}")
    print(f"Entities: {result.entities}")
    print(f"Reasoning: {result.reasoning}")


def example_ambiguous_query():
    """Example: Ambiguous query with lower confidence."""
    print("\n" + "="*60)
    print("Example 3: Ambiguous Query")
    print("="*60)

    mock_response = json.dumps({
        "intent": "reminder",
        "confidence": 0.70,
        "entities": {"time": "tomorrow"},
        "reasoning": "Ambiguous request - reminder is most general option"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=client
    )

    print(f"Query: Set something for tomorrow")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence} (lower for ambiguous query)")
    print(f"Entities: {result.entities}")
    print(f"Reasoning: {result.reasoning}")


def example_search_query():
    """Example: Search query classification."""
    print("\n" + "="*60)
    print("Example 4: Search Query")
    print("="*60)

    mock_response = json.dumps({
        "intent": "search",
        "confidence": 0.92,
        "entities": {"query": "best pizza", "location": "near me"},
        "reasoning": "Location-based search query"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Search for best pizza near me",
        intents=["search", "navigation", "maps", "chat"],
        llm_client=client
    )

    print(f"Query: Search for best pizza near me")
    print(f"Intent: {result.intent}")
    print(f"Confidence: {result.confidence}")
    print(f"Entities: {result.entities}")
    print(f"Reasoning: {result.reasoning}")


def example_error_handling():
    """Example: Error handling."""
    print("\n" + "="*60)
    print("Example 5: Error Handling")
    print("="*60)

    client = MockLLMClient("")

    print("Attempting to classify empty query...")
    try:
        result = classify_intent(
            query="",
            intents=["weather", "news"],
            llm_client=client
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")

    print("\nAttempting to classify with empty intents list...")
    try:
        result = classify_intent(
            query="What's the weather?",
            intents=[],
            llm_client=client
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("Intent Classifier - Example Usage")
    print("Level B: Optimized Prompts, Method 1: Immediate Implementation")
    print("="*60)

    example_weather_query()
    example_todo_add()
    example_ambiguous_query()
    example_search_query()
    example_error_handling()

    print("\n" + "="*60)
    print("All examples completed successfully!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
