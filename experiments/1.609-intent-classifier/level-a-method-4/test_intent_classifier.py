"""Tests for Intent Classifier - Strategic coverage for Method 4 (Adaptive TDD).

Testing Strategy:
- HIGH PRIORITY: Error cases, validation, LLM response parsing
- MEDIUM PRIORITY: Basic happy path scenarios
- LOW PRIORITY: Edge cases, exhaustive query variations (skipped for speed)
"""

import pytest
from unittest.mock import Mock, MagicMock
from intent_classifier import (
    classify_intent,
    IntentResult,
    IntentClassificationError,
    _extract_intent,
    _calculate_confidence
)


# === HIGH PRIORITY: Error Handling Tests ===

def test_empty_query_raises_error():
    """Test that empty query raises appropriate error."""
    mock_llm = Mock()

    with pytest.raises(IntentClassificationError, match="Query cannot be empty"):
        classify_intent("", ["weather", "news"], llm_client=mock_llm)

    with pytest.raises(IntentClassificationError, match="Query cannot be empty"):
        classify_intent("   ", ["weather", "news"], llm_client=mock_llm)


def test_empty_intents_raises_error():
    """Test that empty intents list raises error."""
    mock_llm = Mock()

    with pytest.raises(IntentClassificationError, match="Intents list cannot be empty"):
        classify_intent("What's the weather?", [], llm_client=mock_llm)


def test_llm_service_unavailable():
    """Test handling of LLM service unavailable."""
    mock_llm = Mock()
    mock_llm.generate.side_effect = ConnectionError("Connection refused")

    with pytest.raises(IntentClassificationError, match="LLM service unavailable"):
        classify_intent("What's the weather?", ["weather", "news"], llm_client=mock_llm)


def test_malformed_llm_response():
    """Test handling of malformed LLM response."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {}  # Missing 'response' key

    with pytest.raises(IntentClassificationError, match="Invalid LLM response format"):
        classify_intent("What's the weather?", ["weather", "news"], llm_client=mock_llm)


def test_llm_returns_invalid_intent():
    """Test validation when LLM returns intent not in list."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'invalid_intent'
    }

    with pytest.raises(IntentClassificationError, match="LLM returned invalid intent"):
        classify_intent(
            "What's the weather?",
            ["weather", "news", "calendar"],
            llm_client=mock_llm
        )


# === HIGH PRIORITY: LLM Response Parsing Tests ===

def test_extract_intent_exact_match():
    """Test exact intent extraction."""
    intents = ["weather", "news", "calendar"]

    assert _extract_intent("weather", intents) == "weather"
    assert _extract_intent("Weather", intents) == "weather"
    assert _extract_intent("WEATHER", intents) == "weather"


def test_extract_intent_with_extra_text():
    """Test intent extraction when LLM adds extra text."""
    intents = ["weather", "news", "calendar"]

    # Common patterns LLMs might return
    assert _extract_intent("The intent is: weather", intents) == "weather"
    assert _extract_intent("Intent: weather", intents) == "weather"
    assert _extract_intent("weather forecast", intents) == "weather"
    assert _extract_intent("Based on the query, weather is the intent", intents) == "weather"


def test_extract_intent_multiword():
    """Test extraction of multi-word intents."""
    intents = ["todo_add", "todo_list", "todo_complete"]

    assert _extract_intent("todo_add", intents) == "todo_add"
    assert _extract_intent("The intent is: todo_add", intents) == "todo_add"


# === MEDIUM PRIORITY: Basic Happy Path Tests ===

def test_classify_intent_basic_weather():
    """Test basic weather query classification."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'weather'
    }

    result = classify_intent(
        "What's the weather today?",
        ["weather", "news", "calendar"],
        llm_client=mock_llm
    )

    assert isinstance(result, IntentResult)
    assert result.intent == "weather"
    assert 0.0 <= result.confidence <= 1.0
    assert result.entities is not None


def test_classify_intent_todo_add():
    """Test todo add classification."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'todo_add'
    }

    result = classify_intent(
        "Add buy milk to my todo list",
        ["todo_add", "todo_list", "todo_complete", "reminder"],
        llm_client=mock_llm
    )

    assert result.intent == "todo_add"
    assert result.confidence > 0.7


def test_classify_intent_with_case_variation():
    """Test that classification handles case variations in LLM response."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'Weather'  # Capitalized
    }

    result = classify_intent(
        "Will it rain?",
        ["weather", "news"],
        llm_client=mock_llm
    )

    assert result.intent == "weather"


# === MEDIUM PRIORITY: Validation Tests ===

def test_classified_intent_must_be_in_provided_list():
    """Test that result always contains an intent from the provided list."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'search'
    }

    intents = ["weather", "news", "calendar"]

    # Should raise error since 'search' is not in the list
    with pytest.raises(IntentClassificationError, match="LLM returned invalid intent"):
        classify_intent("Find pizza places", intents, llm_client=mock_llm)


def test_confidence_score_range():
    """Test that confidence score is always in valid range."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'weather'
    }

    result = classify_intent(
        "What's the weather?",
        ["weather", "news"],
        llm_client=mock_llm
    )

    assert 0.0 <= result.confidence <= 1.0


# === LOW PRIORITY: Confidence Calculation Tests ===

def test_calculate_confidence_exact_match():
    """Test confidence for exact match."""
    confidence = _calculate_confidence("weather", "weather")
    assert confidence >= 0.9


def test_calculate_confidence_fuzzy_match():
    """Test confidence for fuzzy match."""
    confidence = _calculate_confidence("The intent is weather", "weather")
    assert 0.7 <= confidence < 0.9


def test_calculate_confidence_with_extra_text():
    """Test confidence when intent has surrounding text."""
    confidence = _calculate_confidence("weather forecast", "weather")
    assert confidence >= 0.85


# === INTEGRATION-LIKE TEST (with full mock) ===

def test_full_classification_flow():
    """Test complete classification flow with realistic LLM response."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': 'calendar'
    }

    query = "Do I have any meetings today?"
    intents = ["weather", "calendar", "todo_list", "search"]

    result = classify_intent(query, intents, llm_client=mock_llm)

    # Verify LLM was called correctly
    assert mock_llm.generate.called
    call_args = mock_llm.generate.call_args

    # Check model and prompt structure
    assert call_args.kwargs['model'] == 'llama3.2'
    assert 'calendar' in call_args.kwargs['prompt']
    assert query in call_args.kwargs['prompt']

    # Verify result
    assert result.intent == "calendar"
    assert result.confidence > 0.0


def test_llm_timeout_handling():
    """Test handling of LLM timeout."""
    mock_llm = Mock()
    mock_llm.generate.side_effect = TimeoutError("Request timeout")

    with pytest.raises(IntentClassificationError, match="LLM service unavailable"):
        classify_intent("What's the weather?", ["weather", "news"], llm_client=mock_llm)


# === Parameterized Test for Multiple Scenarios ===

@pytest.mark.parametrize("llm_response,expected_intent", [
    ("weather", "weather"),
    ("Weather", "weather"),
    ("todo_add", "todo_add"),
    ("Intent: calendar", "calendar"),
    ("The classification is: search", "search"),
])
def test_various_llm_response_formats(llm_response, expected_intent):
    """Test various LLM response formats are parsed correctly."""
    mock_llm = Mock()
    mock_llm.generate.return_value = {
        'response': llm_response
    }

    intents = ["weather", "calendar", "todo_add", "search", "news"]

    result = classify_intent("Test query", intents, llm_client=mock_llm)
    assert result.intent == expected_intent
