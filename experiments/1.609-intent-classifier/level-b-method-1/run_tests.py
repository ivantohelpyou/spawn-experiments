#!/usr/bin/env python3
"""
Simple test runner that doesn't require pytest.
"""

import sys
import json
from intent_classifier import classify_intent, IntentResult


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, response: str):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        return self.response


def test_basic_weather_intent():
    """Test basic weather query classification."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        llm_client=client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.95
    assert result.entities == {"time": "today"}
    print("✓ test_basic_weather_intent")


def test_todo_add_intent():
    """Test todo add classification."""
    mock_response = json.dumps({
        "intent": "todo_add",
        "confidence": 0.98,
        "entities": {"task": "buy milk"},
        "reasoning": "Explicit add action"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Add buy milk to my todo list",
        intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
        llm_client=client
    )

    assert result.intent == "todo_add"
    assert result.confidence == 0.98
    assert result.entities == {"task": "buy milk"}
    print("✓ test_todo_add_intent")


def test_ambiguous_query_lower_confidence():
    """Test ambiguous query returns lower confidence."""
    mock_response = json.dumps({
        "intent": "reminder",
        "confidence": 0.70,
        "entities": {"time": "tomorrow"},
        "reasoning": "Ambiguous request"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=client
    )

    assert result.intent == "reminder"
    assert result.confidence == 0.70
    assert result.confidence < 0.85
    print("✓ test_ambiguous_query_lower_confidence")


def test_empty_query_raises_error():
    """Test empty query raises ValueError."""
    client = MockLLMClient("")

    try:
        classify_intent(
            query="",
            intents=["weather", "news"],
            llm_client=client
        )
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Query cannot be empty" in str(e)
        print("✓ test_empty_query_raises_error")


def test_empty_intents_list_raises_error():
    """Test empty intents list raises ValueError."""
    client = MockLLMClient("")

    try:
        classify_intent(
            query="What's the weather?",
            intents=[],
            llm_client=client
        )
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Intents list cannot be empty" in str(e)
        print("✓ test_empty_intents_list_raises_error")


def test_llm_client_error_raises_runtime_error():
    """Test LLM client error is caught and re-raised."""
    class FailingClient:
        def generate(self, prompt):
            raise Exception("Connection failed")

    client = FailingClient()

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=client
        )
        assert False, "Should have raised RuntimeError"
    except RuntimeError as e:
        assert "LLM client error" in str(e)
        print("✓ test_llm_client_error_raises_runtime_error")


def test_malformed_json_response_raises_error():
    """Test malformed JSON response raises error."""
    client = MockLLMClient("This is not JSON")

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=client
        )
        assert False, "Should have raised RuntimeError"
    except RuntimeError as e:
        assert "No JSON found in response" in str(e)
        print("✓ test_malformed_json_response_raises_error")


def test_intent_not_in_list_raises_error():
    """Test LLM returning invalid intent raises error."""
    mock_response = json.dumps({
        "intent": "invalid_intent",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "Test"
    })
    client = MockLLMClient(mock_response)

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=client
        )
        assert False, "Should have raised RuntimeError"
    except RuntimeError as e:
        assert "not in provided list" in str(e)
        print("✓ test_intent_not_in_list_raises_error")


def test_case_insensitive_intent_matching():
    """Test intent matching is case-insensitive."""
    mock_response = json.dumps({
        "intent": "Weather",  # Different case
        "confidence": 0.95,
        "entities": {},
        "reasoning": "Test"
    })
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=client
    )

    assert result.intent == "weather"
    print("✓ test_case_insensitive_intent_matching")


def test_json_extraction_from_extra_text():
    """Test JSON extraction when LLM includes extra text."""
    mock_response = """
    Here is the classification:
    {
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Weather query"
    }
    Hope this helps!
    """
    client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.95
    print("✓ test_json_extraction_from_extra_text")


def test_prompt_contains_examples():
    """Test that optimized prompt contains examples."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "Test"
    })
    client = MockLLMClient(mock_response)

    classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=client
    )

    prompt = client.last_prompt
    assert "EXAMPLES" in prompt
    assert "Example 1" in prompt
    assert "Example 2" in prompt
    print("✓ test_prompt_contains_examples")


def test_prompt_contains_meta_structure():
    """Test that optimized prompt contains meta-structure."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "Test"
    })
    client = MockLLMClient(mock_response)

    classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=client
    )

    prompt = client.last_prompt
    assert "META-STRUCTURE" in prompt
    print("✓ test_prompt_contains_meta_structure")


def test_prompt_contains_classification_rules():
    """Test that optimized prompt contains classification rules."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "Test"
    })
    client = MockLLMClient(mock_response)

    classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=client
    )

    prompt = client.last_prompt
    assert "CLASSIFICATION RULES" in prompt
    assert "ambiguous" in prompt.lower()
    print("✓ test_prompt_contains_classification_rules")


def run_all_tests():
    """Run all tests."""
    tests = [
        test_basic_weather_intent,
        test_todo_add_intent,
        test_ambiguous_query_lower_confidence,
        test_empty_query_raises_error,
        test_empty_intents_list_raises_error,
        test_llm_client_error_raises_runtime_error,
        test_malformed_json_response_raises_error,
        test_intent_not_in_list_raises_error,
        test_case_insensitive_intent_matching,
        test_json_extraction_from_extra_text,
        test_prompt_contains_examples,
        test_prompt_contains_meta_structure,
        test_prompt_contains_classification_rules,
    ]

    print("\nRunning tests...")
    print("=" * 60)

    failed = 0
    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: Unexpected error: {e}")
            failed += 1

    print("=" * 60)
    print(f"\nResults: {len(tests) - failed}/{len(tests)} tests passed")

    if failed > 0:
        print(f"FAILED: {failed} test(s) failed")
        sys.exit(1)
    else:
        print("SUCCESS: All tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    run_all_tests()
