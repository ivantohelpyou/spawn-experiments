"""
Demo script for Intent Classifier (Level B - Optimized Prompts).
Shows examples with mocked LLM responses.
"""
import json
from intent_classifier import classify_intent, LLMClient


class DemoMockLLM(LLMClient):
    """Mock LLM that returns realistic responses for demo purposes."""

    def __init__(self, query, expected_intent, confidence, entities, reasoning):
        self.query = query
        self.expected_intent = expected_intent
        self.confidence = confidence
        self.entities = entities
        self.reasoning = reasoning

    def generate(self, prompt: str) -> str:
        return json.dumps({
            "intent": self.expected_intent,
            "confidence": self.confidence,
            "entities": self.entities,
            "reasoning": self.reasoning
        })


def print_separator():
    print("\n" + "=" * 80 + "\n")


def demo_example(query, intents, description, expected_intent, confidence, entities, reasoning):
    """Run and display a single demo example."""
    print(f"Demo: {description}")
    print(f"Query: '{query}'")
    print(f"Available Intents: {intents}")
    print()

    mock_llm = DemoMockLLM(query, expected_intent, confidence, entities, reasoning)
    result = classify_intent(query, intents, llm_client=mock_llm)

    print("Result:")
    print(f"  Intent:     {result.intent}")
    print(f"  Confidence: {result.confidence:.2f}")
    print(f"  Entities:   {result.entities}")
    print(f"  Reasoning:  {result.reasoning}")


def main():
    """Run all demo examples."""
    print("=" * 80)
    print("Intent Classifier Demo - Level B (Optimized Prompts)")
    print("Method 4: Adaptive TDD Implementation")
    print("=" * 80)

    # Example 1: Weather query
    print_separator()
    demo_example(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        description="Clear Weather Query (High Confidence)",
        expected_intent="weather",
        confidence=0.95,
        entities={"time": "today"},
        reasoning="Clear weather query with time reference"
    )

    # Example 2: Todo add
    print_separator()
    demo_example(
        query="Add buy milk to my todo list",
        intents=["todo_add", "todo_list", "todo_complete", "reminder"],
        description="Task Management - Add Item",
        expected_intent="todo_add",
        confidence=0.98,
        entities={"task": "buy milk"},
        reasoning="Explicit request to add item to todo list"
    )

    # Example 3: Ambiguous query
    print_separator()
    demo_example(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        description="Ambiguous Query (Lower Confidence)",
        expected_intent="reminder",
        confidence=0.72,
        entities={"time": "tomorrow"},
        reasoning="Ambiguous action - reminder is most general option"
    )

    # Example 4: Calendar query
    print_separator()
    demo_example(
        query="Do I have any meetings today?",
        intents=["calendar", "time", "alarm", "search", "chat"],
        description="Calendar Event Query",
        expected_intent="calendar",
        confidence=0.94,
        entities={"time": "today", "event_type": "meetings"},
        reasoning="Query about scheduled calendar events"
    )

    # Example 5: Search query
    print_separator()
    demo_example(
        query="Search for best pizza near me",
        intents=["search", "weather", "news", "calendar"],
        description="Search Query with Location",
        expected_intent="search",
        confidence=0.97,
        entities={"query": "best pizza", "location": "near me"},
        reasoning="Explicit search request with query and location"
    )

    print_separator()
    print("Demo completed successfully!")
    print("\nNote: This demo uses mocked LLM responses for demonstration.")
    print("To use with real Ollama LLM, omit the llm_client parameter:")
    print("  result = classify_intent(query, intents)")
    print("=" * 80)


if __name__ == "__main__":
    main()
