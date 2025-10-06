"""
Manual test runner to verify implementation without pytest
"""

import sys
import json
from intent_classifier import (
    classify_intent,
    IntentResult,
    _create_optimized_prompt,
    _parse_llm_response,
    _validate_intent,
    _normalize_confidence
)


class MockLLMClient:
    """Mock LLM client that returns predefined responses."""

    def __init__(self, response=None, raise_error=None):
        self.response = response
        self.raise_error = raise_error
        self.call_count = 0
        self.last_prompt = None

    def __call__(self, prompt: str) -> str:
        self.call_count += 1
        self.last_prompt = prompt

        if self.raise_error:
            raise self.raise_error

        return self.response


def test_basic_classification():
    """Test basic classification functionality."""
    print("Test 1: Basic classification with weather query...")

    response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query"
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        llm_client=mock_client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.95
    assert "time" in result.entities
    assert result.reasoning != ""
    print("  PASSED")


def test_empty_query():
    """Test that empty query raises error."""
    print("Test 2: Empty query validation...")

    mock_client = MockLLMClient(response="{}")

    try:
        classify_intent(query="", intents=["weather"], llm_client=mock_client)
        print("  FAILED - Should have raised ValueError")
        sys.exit(1)
    except ValueError as e:
        if "Query cannot be empty" in str(e):
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_empty_intents():
    """Test that empty intents list raises error."""
    print("Test 3: Empty intents list validation...")

    mock_client = MockLLMClient(response="{}")

    try:
        classify_intent(query="test", intents=[], llm_client=mock_client)
        print("  FAILED - Should have raised ValueError")
        sys.exit(1)
    except ValueError as e:
        if "Intents list cannot be empty" in str(e):
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_invalid_intent():
    """Test handling of invalid intent."""
    print("Test 4: Invalid intent returned by LLM...")

    response = json.dumps({
        "intent": "invalid_intent",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=response)

    try:
        classify_intent(
            query="test",
            intents=["weather", "news"],
            llm_client=mock_client
        )
        print("  FAILED - Should have raised ValueError")
        sys.exit(1)
    except ValueError as e:
        if "Invalid intent returned" in str(e):
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_malformed_json():
    """Test handling of malformed JSON."""
    print("Test 5: Malformed JSON response...")

    mock_client = MockLLMClient(response="This is not JSON")

    try:
        classify_intent(
            query="test",
            intents=["weather"],
            llm_client=mock_client
        )
        print("  FAILED - Should have raised ValueError")
        sys.exit(1)
    except ValueError as e:
        if "Invalid LLM response format" in str(e):
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_llm_timeout():
    """Test handling of LLM timeout."""
    print("Test 6: LLM timeout error...")

    mock_client = MockLLMClient(raise_error=TimeoutError("Request timeout"))

    try:
        classify_intent(
            query="test",
            intents=["weather"],
            llm_client=mock_client
        )
        print("  FAILED - Should have raised RuntimeError")
        sys.exit(1)
    except RuntimeError as e:
        if "timeout" in str(e).lower():
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_llm_connection_error():
    """Test handling of LLM connection error."""
    print("Test 7: LLM connection error...")

    mock_client = MockLLMClient(raise_error=ConnectionError("Cannot connect"))

    try:
        classify_intent(
            query="test",
            intents=["weather"],
            llm_client=mock_client
        )
        print("  FAILED - Should have raised RuntimeError")
        sys.exit(1)
    except RuntimeError as e:
        if "unavailable" in str(e).lower():
            print("  PASSED")
        else:
            print(f"  FAILED - Wrong error message: {e}")
            sys.exit(1)


def test_prompt_structure():
    """Test that prompt has optimized structure."""
    print("Test 8: Optimized prompt structure...")

    prompt = _create_optimized_prompt(
        query="What's the weather?",
        intents=["weather", "news"]
    )

    required_sections = [
        "AVAILABLE INTENTS:",
        "CLASSIFICATION RULES:",
        "EXAMPLES:",
        "META-STRUCTURE:",
        "USER QUERY:",
        "OUTPUT FORMAT"
    ]

    for section in required_sections:
        if section not in prompt:
            print(f"  FAILED - Missing section: {section}")
            sys.exit(1)

    # Check for multiple examples
    if "Example 1" not in prompt or "Example 2" not in prompt or "Example 3" not in prompt:
        print("  FAILED - Not enough examples in prompt")
        sys.exit(1)

    print("  PASSED")


def test_helper_functions():
    """Test helper functions."""
    print("Test 9: Helper functions...")

    # Test _parse_llm_response
    response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "test"
    })
    parsed = _parse_llm_response(response)
    assert parsed["intent"] == "weather"

    # Test _validate_intent
    validated = _validate_intent("weather", ["weather", "news"])
    assert validated == "weather"

    # Test _normalize_confidence
    assert _normalize_confidence(0.95) == 0.95
    assert _normalize_confidence(1.5) == 1.0
    assert _normalize_confidence(-0.5) == 0.0

    print("  PASSED")


def test_confidence_normalization():
    """Test confidence score normalization."""
    print("Test 10: Confidence normalization...")

    response = json.dumps({
        "intent": "weather",
        "confidence": 1.5,  # Out of range
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="test",
        intents=["weather"],
        llm_client=mock_client
    )

    if result.confidence != 1.0:
        print(f"  FAILED - Expected 1.0, got {result.confidence}")
        sys.exit(1)

    print("  PASSED")


def test_entity_extraction():
    """Test entity extraction."""
    print("Test 11: Entity extraction...")

    response = json.dumps({
        "intent": "todo_add",
        "confidence": 0.92,
        "entities": {"task": "buy milk", "priority": "high"},
        "reasoning": "Adding task"
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="Add buy milk to my list",
        intents=["todo_add", "todo_list"],
        llm_client=mock_client
    )

    assert isinstance(result.entities, dict)
    assert "task" in result.entities
    assert result.entities["task"] == "buy milk"
    assert "priority" in result.entities

    print("  PASSED")


def test_json_with_extra_text():
    """Test parsing JSON with extra text."""
    print("Test 12: JSON with extra text...")

    response = """Here is my response:
    {
        "intent": "weather",
        "confidence": 0.90,
        "entities": {"time": "today"},
        "reasoning": "Weather query"
    }
    That's my answer."""

    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="test",
        intents=["weather"],
        llm_client=mock_client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.90

    print("  PASSED")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Running Intent Classifier Tests (Level B)")
    print("=" * 60)
    print()

    tests = [
        test_basic_classification,
        test_empty_query,
        test_empty_intents,
        test_invalid_intent,
        test_malformed_json,
        test_llm_timeout,
        test_llm_connection_error,
        test_prompt_structure,
        test_helper_functions,
        test_confidence_normalization,
        test_entity_extraction,
        test_json_with_extra_text
    ]

    for test in tests:
        test()

    print()
    print("=" * 60)
    print(f"ALL {len(tests)} TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
