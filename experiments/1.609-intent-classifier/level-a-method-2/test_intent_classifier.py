"""
Tests for Intent Classifier - Level A (Baseline)

Comprehensive test suite with mocked LLM for unit testing.
"""

import pytest
from unittest.mock import Mock, MagicMock
from intent_classifier import classify_intent, IntentResult, DefaultOllamaClient


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, response_text: str = "weather", raise_error: type = None):
        """
        Initialize mock client.

        Args:
            response_text: Text to return as LLM response
            raise_error: Exception type to raise (if any)
        """
        self.response_text = response_text
        self.raise_error = raise_error
        self.last_prompt = None

    def generate(self, prompt: str) -> dict:
        """Generate mock response."""
        self.last_prompt = prompt
        if self.raise_error:
            raise self.raise_error("Mocked error")
        return {"response": self.response_text}


# ==============================================================================
# Happy Path Tests
# ==============================================================================

def test_basic_classification():
    """Test basic intent classification with valid inputs."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar"],
        llm_client=mock_client
    )

    assert isinstance(result, IntentResult)
    assert result.intent == "weather"
    assert 0.0 <= result.confidence <= 1.0
    assert isinstance(result.entities, dict)
    assert isinstance(result.reasoning, str)


def test_intent_result_structure():
    """Test that IntentResult has correct structure."""
    mock_client = MockLLMClient(response_text="todo_add")
    result = classify_intent(
        query="Add buy milk to my list",
        intents=["todo_add", "todo_list", "todo_complete"],
        llm_client=mock_client
    )

    assert hasattr(result, "intent")
    assert hasattr(result, "confidence")
    assert hasattr(result, "entities")
    assert hasattr(result, "reasoning")


def test_confidence_in_valid_range():
    """Test that confidence score is always between 0.0 and 1.0."""
    mock_client = MockLLMClient(response_text="search")
    result = classify_intent(
        query="Find pizza near me",
        intents=["search", "navigate", "call"],
        llm_client=mock_client
    )

    assert result.confidence >= 0.0
    assert result.confidence <= 1.0


def test_multiple_intents():
    """Test classification with multiple intent options."""
    mock_client = MockLLMClient(response_text="calendar")
    result = classify_intent(
        query="Do I have meetings today?",
        intents=["weather", "calendar", "todo_list", "alarm", "time"],
        llm_client=mock_client
    )

    assert result.intent in ["weather", "calendar", "todo_list", "alarm", "time"]


# ==============================================================================
# Input Validation Tests
# ==============================================================================

def test_empty_query_raises_error():
    """Test that empty query raises ValueError."""
    with pytest.raises(ValueError, match="Query cannot be empty"):
        classify_intent(
            query="",
            intents=["weather", "news"],
            llm_client=MockLLMClient()
        )


def test_whitespace_only_query_raises_error():
    """Test that whitespace-only query raises ValueError."""
    with pytest.raises(ValueError, match="Query cannot be empty"):
        classify_intent(
            query="   \t\n  ",
            intents=["weather", "news"],
            llm_client=MockLLMClient()
        )


def test_empty_intents_list_raises_error():
    """Test that empty intents list raises ValueError."""
    with pytest.raises(ValueError, match="Intents list cannot be empty"):
        classify_intent(
            query="What's the weather?",
            intents=[],
            llm_client=MockLLMClient()
        )


def test_invalid_intent_in_list_raises_error():
    """Test that empty string in intents raises ValueError."""
    with pytest.raises(ValueError, match="All intents must be non-empty strings"):
        classify_intent(
            query="What's the weather?",
            intents=["weather", "", "news"],
            llm_client=MockLLMClient()
        )


def test_none_query_raises_error():
    """Test that None query raises ValueError."""
    with pytest.raises(ValueError):
        classify_intent(
            query=None,
            intents=["weather", "news"],
            llm_client=MockLLMClient()
        )


# ==============================================================================
# Error Handling Tests
# ==============================================================================

def test_connection_error_propagates():
    """Test that ConnectionError is properly raised."""
    mock_client = MockLLMClient(raise_error=ConnectionError)
    with pytest.raises(ConnectionError):
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_client
        )


def test_timeout_error_propagates():
    """Test that TimeoutError is properly raised."""
    mock_client = MockLLMClient(raise_error=TimeoutError)
    with pytest.raises(TimeoutError):
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_client
        )


def test_empty_llm_response_raises_error():
    """Test that empty LLM response raises ValueError."""
    mock_client = MockLLMClient(response_text="")
    with pytest.raises(ValueError, match="LLM returned empty response"):
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_client
        )


def test_missing_response_key():
    """Test handling when LLM response is missing 'response' key."""

    class BadMockClient:
        def generate(self, prompt: str) -> dict:
            return {}  # Missing 'response' key

    with pytest.raises(ValueError, match="LLM returned empty response"):
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=BadMockClient()
        )


# ==============================================================================
# Response Parsing Tests
# ==============================================================================

def test_intent_not_in_list_returns_fallback():
    """Test that intent not in list returns fallback with low confidence."""
    mock_client = MockLLMClient(response_text="unknown_intent")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news", "calendar"],
        llm_client=mock_client
    )

    # Should return first intent as fallback
    assert result.intent in ["weather", "news", "calendar"]
    assert result.confidence < 0.5  # Low confidence for fallback


def test_whitespace_in_response():
    """Test handling of whitespace in LLM response."""
    mock_client = MockLLMClient(response_text="  weather  \n")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.intent == "weather"


def test_case_insensitive_matching():
    """Test that intent matching is case-insensitive."""
    mock_client = MockLLMClient(response_text="WEATHER")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.intent == "weather"  # Should match lowercase in list


def test_case_insensitive_matching_uppercase_intent():
    """Test case-insensitive matching when intent list has uppercase."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["WEATHER", "NEWS"],
        llm_client=mock_client
    )

    assert result.intent == "WEATHER"  # Should preserve original case from list


def test_partial_match_in_response():
    """Test handling when LLM returns text containing the intent."""
    mock_client = MockLLMClient(response_text="The intent is weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news", "calendar"],
        llm_client=mock_client
    )

    # Should find weather through partial matching
    assert result.intent in ["weather", "news", "calendar"]


# ==============================================================================
# Edge Case Tests
# ==============================================================================

def test_single_intent_in_list():
    """Test classification when only one intent is provided."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather"],
        llm_client=mock_client
    )

    assert result.intent == "weather"


def test_very_long_query():
    """Test handling of very long queries."""
    long_query = "What is the weather " * 100  # Very long query
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query=long_query,
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.intent == "weather"


def test_special_characters_in_query():
    """Test handling of special characters in query."""
    mock_client = MockLLMClient(response_text="search")
    result = classify_intent(
        query="Search for 'best pizza' @home #food!",
        intents=["search", "navigate"],
        llm_client=mock_client
    )

    assert result.intent == "search"


def test_unicode_in_query():
    """Test handling of unicode characters in query."""
    mock_client = MockLLMClient(response_text="search")
    result = classify_intent(
        query="Find restaurants in São Paulo 🍕",
        intents=["search", "navigate"],
        llm_client=mock_client
    )

    assert result.intent == "search"


def test_intents_with_underscores():
    """Test handling of intents with underscores."""
    mock_client = MockLLMClient(response_text="todo_add")
    result = classify_intent(
        query="Add task to list",
        intents=["todo_add", "todo_list", "todo_complete"],
        llm_client=mock_client
    )

    assert result.intent == "todo_add"


def test_similar_intent_names():
    """Test disambiguation between similar intent names."""
    mock_client = MockLLMClient(response_text="todo_add")
    result = classify_intent(
        query="Add task",
        intents=["todo_add", "todo_add_quick", "todo_add_scheduled"],
        llm_client=mock_client
    )

    # Should match exact intent
    assert result.intent == "todo_add"


def test_prompt_construction():
    """Test that prompt is constructed correctly."""
    mock_client = MockLLMClient(response_text="weather")
    classify_intent(
        query="What's the weather?",
        intents=["weather", "news", "calendar"],
        llm_client=mock_client
    )

    # Check that prompt contains key elements
    assert "weather" in mock_client.last_prompt
    assert "news" in mock_client.last_prompt
    assert "calendar" in mock_client.last_prompt
    assert "What's the weather?" in mock_client.last_prompt


# ==============================================================================
# Default Client Tests
# ==============================================================================

def test_default_client_initialization():
    """Test that DefaultOllamaClient can be initialized."""
    client = DefaultOllamaClient()
    assert client.model == "llama3.2"


def test_default_client_custom_model():
    """Test DefaultOllamaClient with custom model."""
    client = DefaultOllamaClient(model="llama2")
    assert client.model == "llama2"


# ==============================================================================
# Integration-Style Tests (still mocked but closer to real usage)
# ==============================================================================

def test_weather_domain_queries():
    """Test various weather-related queries."""
    test_cases = [
        ("What's the weather like today?", "weather"),
        ("Will it rain tomorrow?", "weather"),
        ("How hot will it be this weekend?", "weather"),
    ]

    for query, expected_intent in test_cases:
        mock_client = MockLLMClient(response_text=expected_intent)
        result = classify_intent(
            query=query,
            intents=["weather", "news", "calendar", "search"],
            llm_client=mock_client
        )
        assert result.intent == expected_intent


def test_task_management_queries():
    """Test task management queries."""
    test_cases = [
        ("Add buy milk to my todo list", "todo_add"),
        ("Show me my tasks for today", "todo_list"),
        ("Mark exercise as done", "todo_complete"),
    ]

    for query, expected_intent in test_cases:
        mock_client = MockLLMClient(response_text=expected_intent)
        result = classify_intent(
            query=query,
            intents=["todo_add", "todo_list", "todo_complete", "calendar"],
            llm_client=mock_client
        )
        assert result.intent == expected_intent


def test_ambiguous_query_handling():
    """Test handling of ambiguous queries."""
    mock_client = MockLLMClient(response_text="reminder")
    result = classify_intent(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=mock_client
    )

    # Should return one of the valid intents
    assert result.intent in ["alarm", "reminder", "calendar", "todo_add"]
    # Might have lower confidence for ambiguous query
    assert result.confidence >= 0.0


# ==============================================================================
# Baseline Features Tests
# ==============================================================================

def test_entities_default_empty():
    """Test that entities are empty dict in baseline implementation."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.entities == {}


def test_reasoning_default_empty():
    """Test that reasoning is empty string in baseline implementation."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.reasoning == ""


def test_baseline_confidence_value():
    """Test that baseline confidence is set to reasonable default."""
    mock_client = MockLLMClient(response_text="weather")
    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    # Baseline should use fixed confidence value
    assert result.confidence > 0.5  # Should be reasonably high for valid match
