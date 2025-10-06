#!/usr/bin/env python3
"""
Example usage of the Intent Classifier - Level B (Optimized Prompts)

This file demonstrates how to use the intent classifier in various scenarios.
Note: Requires Ollama with llama3.2 model for real usage.
"""

from intent_classifier import classify_intent, IntentResult
from unittest.mock import Mock

# Example 1: Basic Weather Query
print("="*70)
print("Example 1: Weather Query")
print("="*70)

# Mock LLM for demonstration (in production, omit llm_client parameter)
mock_llm = Mock()
mock_llm.chat = Mock(return_value={
    'message': {
        'content': '''
        {
          "intent": "weather",
          "confidence": 0.95,
          "entities": {"time": "today"},
          "reasoning": "Clear weather query about current conditions"
        }
        '''
    }
})

result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"],
    llm_client=mock_llm
)

print(f"Query: What's the weather like today?")
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence:.2f}")
print(f"Entities: {result.entities}")
print(f"Reasoning: {result.reasoning}")


# Example 2: Todo Management Query
print("\n" + "="*70)
print("Example 2: Todo Management")
print("="*70)

mock_llm.chat = Mock(return_value={
    'message': {
        'content': '''
        {
          "intent": "todo_add",
          "confidence": 0.98,
          "entities": {"task": "buy milk"},
          "reasoning": "User wants to add item to todo list"
        }
        '''
    }
})

result = classify_intent(
    query="Add buy milk to my todo list",
    intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
    llm_client=mock_llm
)

print(f"Query: Add buy milk to my todo list")
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence:.2f}")
print(f"Entities: {result.entities}")
print(f"Reasoning: {result.reasoning}")


# Example 3: Ambiguous Query (Lower Confidence)
print("\n" + "="*70)
print("Example 3: Ambiguous Query")
print("="*70)

mock_llm.chat = Mock(return_value={
    'message': {
        'content': '''
        {
          "intent": "reminder",
          "confidence": 0.70,
          "entities": {"time": "tomorrow"},
          "reasoning": "Ambiguous query - most likely a reminder but unclear"
        }
        '''
    }
})

result = classify_intent(
    query="Set something for tomorrow",
    intents=["alarm", "reminder", "calendar", "todo_add"],
    llm_client=mock_llm
)

print(f"Query: Set something for tomorrow")
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence:.2f} (lower due to ambiguity)")
print(f"Entities: {result.entities}")
print(f"Reasoning: {result.reasoning}")


# Example 4: Search Query
print("\n" + "="*70)
print("Example 4: Search Query")
print("="*70)

mock_llm.chat = Mock(return_value={
    'message': {
        'content': '''
        {
          "intent": "search",
          "confidence": 0.97,
          "entities": {"query": "best pizza", "location": "near me"},
          "reasoning": "Clear web search request with location"
        }
        '''
    }
})

result = classify_intent(
    query="Search for best pizza near me",
    intents=["search", "navigation", "chat", "weather"],
    llm_client=mock_llm
)

print(f"Query: Search for best pizza near me")
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence:.2f}")
print(f"Entities: {result.entities}")
print(f"Reasoning: {result.reasoning}")


# Example 5: Error Handling - Empty Query
print("\n" + "="*70)
print("Example 5: Error Handling")
print("="*70)

try:
    result = classify_intent(
        query="",
        intents=["weather", "news"],
        llm_client=mock_llm
    )
except ValueError as e:
    print(f"Caught expected error for empty query: {e}")


# Example 6: Error Handling - Invalid Intent
print("\n" + "="*70)
print("Example 6: Validation - Intent Not in List")
print("="*70)

mock_llm.chat = Mock(return_value={
    'message': {
        'content': '''
        {
          "intent": "invalid_intent",
          "confidence": 0.95,
          "entities": {},
          "reasoning": "test"
        }
        '''
    }
})

try:
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news", "search"],
        llm_client=mock_llm
    )
except ValueError as e:
    print(f"Caught expected validation error: {e}")


# Example 7: Production Usage (without mock)
print("\n" + "="*70)
print("Example 7: Production Usage (commented out)")
print("="*70)
print("""
# In production, omit llm_client parameter to use real Ollama:

result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
    # llm_client parameter omitted - will use Ollama by default
)

# This requires:
# 1. Ollama service running
# 2. llama3.2 model pulled
# 3. ollama Python package installed
""")


print("\n" + "="*70)
print("Demo Complete!")
print("="*70)
print("\nKey Features Demonstrated:")
print("- Level B optimized prompts with examples and structure")
print("- High confidence for clear queries (0.95-0.98)")
print("- Lower confidence for ambiguous queries (0.70)")
print("- Entity extraction from queries")
print("- Reasoning explanation for each classification")
print("- Input validation and error handling")
print("- Intent validation against provided list")
print("- Dependency injection for testing")
