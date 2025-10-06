"""
Comprehensive tests for Intent Classifier (Level B - Optimized Prompts)
"""

import pytest
import json
from unittest.mock import Mock
from intent_classifier import (
    classify_intent,
    IntentResult,
    _create_optimized_prompt,
    _parse_llm_response,
    _validate_intent,
    _normalize_confidence
)


# Mock LLM Client for testing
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


# Test fixtures

@pytest.fixture
def sample_intents():
    """Sample intent list for testing."""
    return ["weather", "calendar", "todo_add", "search", "chat"]


@pytest.fixture
def mock_weather_response():
    """Mock response for weather query."""
    return json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query"
    })


@pytest.fixture
def mock_todo_response():
    """Mock response for todo query."""
    return json.dumps({
        "intent": "todo_add",
        "confidence": 0.92,
        "entities": {"task": "buy milk"},
        "reasoning": "Adding task to list"
    })


@pytest.fixture
def mock_ambiguous_response():
    """Mock response for ambiguous query."""
    return json.dumps({
        "intent": "chat",
        "confidence": 0.60,
        "entities": {},
        "reasoning": "Query is unclear"
    })


# Test 1: Basic Functionality Tests

def test_successful_classification_weather(sample_intents, mock_weather_response):
    """Test successful classification of weather query."""
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query="What's the weather like today?",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert isinstance(result, IntentResult)
    assert result.intent == "weather"
    assert 0.0 <= result.confidence <= 1.0
    assert result.confidence == 0.95
    assert "time" in result.entities
    assert result.reasoning != ""
    assert mock_client.call_count == 1


def test_successful_classification_todo(sample_intents, mock_todo_response):
    """Test successful classification of todo query."""
    mock_client = MockLLMClient(response=mock_todo_response)

    result = classify_intent(
        query="Add buy milk to my list",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.intent == "todo_add"
    assert result.confidence == 0.92
    assert "task" in result.entities
    assert result.entities["task"] == "buy milk"


def test_confidence_in_valid_range(sample_intents, mock_weather_response):
    """Test that confidence scores are in valid range."""
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query="Will it rain?",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert 0.0 <= result.confidence <= 1.0


def test_entity_extraction_works(sample_intents, mock_todo_response):
    """Test that entity extraction returns a dictionary."""
    mock_client = MockLLMClient(response=mock_todo_response)

    result = classify_intent(
        query="Add buy milk to my list",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert isinstance(result.entities, dict)
    assert len(result.entities) > 0


def test_reasoning_provided(sample_intents, mock_weather_response):
    """Test that reasoning is provided."""
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query="What's the weather?",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.reasoning != ""
    assert isinstance(result.reasoning, str)


# Test 2: Input Validation Tests

def test_empty_query_raises_error(sample_intents):
    """Test that empty query raises ValueError."""
    mock_client = MockLLMClient(response="{}")

    with pytest.raises(ValueError, match="Query cannot be empty"):
        classify_intent(query="", intents=sample_intents, llm_client=mock_client)


def test_whitespace_query_raises_error(sample_intents):
    """Test that whitespace-only query raises ValueError."""
    mock_client = MockLLMClient(response="{}")

    with pytest.raises(ValueError, match="Query cannot be empty"):
        classify_intent(query="   ", intents=sample_intents, llm_client=mock_client)


def test_empty_intents_list_raises_error():
    """Test that empty intents list raises ValueError."""
    mock_client = MockLLMClient(response="{}")

    with pytest.raises(ValueError, match="Intents list cannot be empty"):
        classify_intent(query="test", intents=[], llm_client=mock_client)


def test_none_intents_raises_error():
    """Test that None intents raises ValueError."""
    mock_client = MockLLMClient(response="{}")

    with pytest.raises(ValueError, match="Intents list cannot be empty"):
        classify_intent(query="test", intents=None, llm_client=mock_client)


# Test 3: LLM Response Tests

def test_malformed_json_response(sample_intents):
    """Test handling of malformed JSON response."""
    mock_client = MockLLMClient(response="This is not JSON")

    with pytest.raises(ValueError, match="Invalid LLM response format"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_invalid_intent_not_in_list(sample_intents):
    """Test handling when LLM returns intent not in list."""
    invalid_response = json.dumps({
        "intent": "invalid_intent",
        "confidence": 0.95,
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=invalid_response)

    with pytest.raises(ValueError, match="Invalid intent returned"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_missing_intent_field(sample_intents):
    """Test handling when response missing intent field."""
    invalid_response = json.dumps({
        "confidence": 0.95,
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=invalid_response)

    with pytest.raises(ValueError, match="missing 'intent' field"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_missing_confidence_field(sample_intents):
    """Test handling when response missing confidence field."""
    invalid_response = json.dumps({
        "intent": "weather",
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=invalid_response)

    with pytest.raises(ValueError, match="missing 'confidence' field"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_response_with_extra_text(sample_intents):
    """Test parsing JSON when there's extra text around it."""
    response_with_text = """Here is my response:
    {
        "intent": "weather",
        "confidence": 0.90,
        "entities": {"time": "today"},
        "reasoning": "Weather query"
    }
    That's my answer."""

    mock_client = MockLLMClient(response=response_with_text)

    result = classify_intent(query="test", intents=sample_intents, llm_client=mock_client)

    assert result.intent == "weather"
    assert result.confidence == 0.90


# Test 4: Error Handling Tests

def test_llm_timeout_error(sample_intents):
    """Test handling of LLM timeout."""
    mock_client = MockLLMClient(raise_error=TimeoutError("Request timeout"))

    with pytest.raises(RuntimeError, match="LLM service timeout"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_llm_connection_error(sample_intents):
    """Test handling of LLM connection error."""
    mock_client = MockLLMClient(raise_error=ConnectionError("Cannot connect"))

    with pytest.raises(RuntimeError, match="LLM service unavailable"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


def test_llm_generic_error(sample_intents):
    """Test handling of generic LLM error."""
    mock_client = MockLLMClient(raise_error=Exception("Unknown error"))

    with pytest.raises(RuntimeError, match="LLM service error"):
        classify_intent(query="test", intents=sample_intents, llm_client=mock_client)


# Test 5: Edge Case Tests

def test_single_intent_list():
    """Test with only one intent in list."""
    response = json.dumps({
        "intent": "chat",
        "confidence": 1.0,
        "entities": {},
        "reasoning": "Only option"
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="hello",
        intents=["chat"],
        llm_client=mock_client
    )

    assert result.intent == "chat"


def test_very_long_query(sample_intents, mock_weather_response):
    """Test with very long query."""
    long_query = "What is the weather " * 100
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query=long_query,
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.intent in sample_intents


def test_ambiguous_query_lower_confidence(sample_intents, mock_ambiguous_response):
    """Test that ambiguous queries have lower confidence."""
    mock_client = MockLLMClient(response=mock_ambiguous_response)

    result = classify_intent(
        query="do something",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.confidence < 0.8


def test_special_characters_in_query(sample_intents, mock_weather_response):
    """Test query with special characters."""
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query="What's the weather? @#$%",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.intent in sample_intents


def test_unicode_in_query(sample_intents, mock_weather_response):
    """Test query with unicode characters."""
    mock_client = MockLLMClient(response=mock_weather_response)

    result = classify_intent(
        query="What's the weather in Bogota?",
        intents=sample_intents,
        llm_client=mock_client
    )

    assert result.intent in sample_intents


# Test 6: Helper Function Tests

def test_create_optimized_prompt_structure():
    """Test that optimized prompt has correct structure."""
    prompt = _create_optimized_prompt(
        query="What's the weather?",
        intents=["weather", "news"]
    )

    # Check for key sections
    assert "AVAILABLE INTENTS:" in prompt
    assert "CLASSIFICATION RULES:" in prompt
    assert "EXAMPLES:" in prompt
    assert "META-STRUCTURE:" in prompt
    assert "USER QUERY:" in prompt
    assert "OUTPUT FORMAT" in prompt


def test_create_optimized_prompt_has_examples():
    """Test that prompt includes multiple examples."""
    prompt = _create_optimized_prompt(
        query="test",
        intents=["weather", "news"]
    )

    # Should have at least 3 examples
    assert "Example 1" in prompt
    assert "Example 2" in prompt
    assert "Example 3" in prompt


def test_parse_llm_response_valid():
    """Test parsing valid JSON response."""
    response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query"
    })

    parsed = _parse_llm_response(response)

    assert parsed["intent"] == "weather"
    assert parsed["confidence"] == 0.95
    assert "time" in parsed["entities"]


def test_validate_intent_valid():
    """Test validating an intent that is in the list."""
    result = _validate_intent("weather", ["weather", "news", "calendar"])
    assert result == "weather"


def test_validate_intent_invalid():
    """Test validating an intent that is not in the list."""
    with pytest.raises(ValueError, match="Invalid intent returned"):
        _validate_intent("invalid", ["weather", "news"])


def test_normalize_confidence_valid():
    """Test normalizing valid confidence score."""
    assert _normalize_confidence(0.95) == 0.95
    assert _normalize_confidence(0.0) == 0.0
    assert _normalize_confidence(1.0) == 1.0


def test_normalize_confidence_out_of_range():
    """Test normalizing confidence scores outside valid range."""
    assert _normalize_confidence(1.5) == 1.0
    assert _normalize_confidence(-0.5) == 0.0
    assert _normalize_confidence(100) == 1.0


def test_normalize_confidence_invalid_type():
    """Test normalizing non-numeric confidence."""
    assert _normalize_confidence("invalid") == 0.0
    assert _normalize_confidence(None) == 0.0


# Test 7: Integration Tests with Mock

def test_weather_domain_queries(sample_intents):
    """Test various weather domain queries."""
    queries = [
        "What's the weather like today?",
        "Will it rain tomorrow?",
        "How hot will it be?",
        "Is there a storm coming?"
    ]

    for query in queries:
        response = json.dumps({
            "intent": "weather",
            "confidence": 0.90,
            "entities": {},
            "reasoning": "Weather query"
        })
        mock_client = MockLLMClient(response=response)

        result = classify_intent(
            query=query,
            intents=sample_intents,
            llm_client=mock_client
        )

        assert result.intent == "weather"


def test_task_management_queries():
    """Test various task management queries."""
    task_intents = ["todo_add", "todo_list", "todo_complete", "reminder"]

    test_cases = [
        ("Add buy milk to my list", "todo_add"),
        ("Show me my tasks", "todo_list"),
        ("Mark exercise as done", "todo_complete"),
        ("Remind me to call", "reminder")
    ]

    for query, expected_intent in test_cases:
        response = json.dumps({
            "intent": expected_intent,
            "confidence": 0.88,
            "entities": {},
            "reasoning": "Task management"
        })
        mock_client = MockLLMClient(response=response)

        result = classify_intent(
            query=query,
            intents=task_intents,
            llm_client=mock_client
        )

        assert result.intent == expected_intent


def test_calendar_time_queries():
    """Test various calendar and time queries."""
    time_intents = ["calendar", "alarm", "time"]

    test_cases = [
        ("What time is it?", "time"),
        ("Do I have meetings today?", "calendar"),
        ("Set an alarm for 7am", "alarm")
    ]

    for query, expected_intent in test_cases:
        response = json.dumps({
            "intent": expected_intent,
            "confidence": 0.93,
            "entities": {},
            "reasoning": "Time/calendar query"
        })
        mock_client = MockLLMClient(response=response)

        result = classify_intent(
            query=query,
            intents=time_intents,
            llm_client=mock_client
        )

        assert result.intent == expected_intent


def test_search_queries(sample_intents):
    """Test search queries."""
    queries = [
        "Search for best pizza",
        "Tell me about the Eiffel Tower",
        "Who won the game?",
        "How do I make pasta?"
    ]

    for query in queries:
        response = json.dumps({
            "intent": "search",
            "confidence": 0.85,
            "entities": {},
            "reasoning": "Search query"
        })
        mock_client = MockLLMClient(response=response)

        result = classify_intent(
            query=query,
            intents=sample_intents,
            llm_client=mock_client
        )

        assert result.intent == "search"


def test_prompt_includes_query_and_intents():
    """Test that generated prompt includes the actual query and intents."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.9,
        "entities": {},
        "reasoning": "test"
    })
    mock_client = MockLLMClient(response=mock_response)

    test_query = "What's the weather?"
    test_intents = ["weather", "news", "calendar"]

    classify_intent(
        query=test_query,
        intents=test_intents,
        llm_client=mock_client
    )

    # Check that prompt contains the query and intents
    assert test_query in mock_client.last_prompt
    for intent in test_intents:
        assert intent in mock_client.last_prompt


def test_empty_entities_dict_default():
    """Test that entities default to empty dict if not provided."""
    response = json.dumps({
        "intent": "chat",
        "confidence": 0.8,
        "reasoning": "test"
        # No entities field
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="hello",
        intents=["chat"],
        llm_client=mock_client
    )

    assert isinstance(result.entities, dict)
    assert len(result.entities) == 0


def test_empty_reasoning_default():
    """Test that reasoning defaults to empty string if not provided."""
    response = json.dumps({
        "intent": "chat",
        "confidence": 0.8,
        "entities": {}
        # No reasoning field
    })
    mock_client = MockLLMClient(response=response)

    result = classify_intent(
        query="hello",
        intents=["chat"],
        llm_client=mock_client
    )

    assert isinstance(result.reasoning, str)
    assert result.reasoning == ""
