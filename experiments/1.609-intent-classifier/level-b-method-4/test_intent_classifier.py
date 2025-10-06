"""
Strategic tests for Intent Classifier using Method 4 (Adaptive TDD).

Test Strategy:
- Focus on high-risk areas: validation, error handling, LLM parsing
- Mock LLM responses to test parsing logic
- Test critical paths and edge cases
- Skip exhaustive testing of every possible input combination
"""
import json
import re
from intent_classifier import (
    classify_intent,
    IntentResult,
    IntentClassificationError,
    LLMClient,
    _parse_llm_response,
    _build_optimized_prompt
)


# Simple pytest.raises replacement for non-pytest environments
class RaisesContext:
    def __init__(self, expected_exception, match=None):
        self.expected_exception = expected_exception
        self.match = match
        self.exception = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            raise AssertionError(f"Expected {self.expected_exception.__name__} but no exception was raised")
        if not issubclass(exc_type, self.expected_exception):
            return False  # Re-raise the exception
        if self.match and not re.search(self.match, str(exc_val)):
            raise AssertionError(f"Exception message '{exc_val}' does not match pattern '{self.match}'")
        self.exception = exc_val
        return True  # Suppress the exception


# Mock pytest module
class pytest:
    @staticmethod
    def raises(expected_exception, match=None):
        return RaisesContext(expected_exception, match)


class MockLLMClient(LLMClient):
    """Mock LLM client for testing."""

    def __init__(self, response: str):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        return self.response


# Test 1: Critical Path - Valid classification
def test_classify_intent_valid():
    """Test successful intent classification with valid LLM response."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.95,
        "entities": {"time": "today"},
        "reasoning": "Clear weather query"
    })
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar"],
        llm_client=mock_client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.95
    assert result.entities == {"time": "today"}
    assert result.reasoning == "Clear weather query"
    # Verify prompt contains optimized elements
    assert "CLASSIFICATION RULES" in mock_client.last_prompt
    assert "EXAMPLES" in mock_client.last_prompt
    assert "META-STRUCTURE" in mock_client.last_prompt


# Test 2: High-Risk - Empty query validation
def test_classify_intent_empty_query():
    """Test error handling for empty query."""
    with pytest.raises(IntentClassificationError, match="Query cannot be empty"):
        classify_intent("", ["weather", "news"])

    with pytest.raises(IntentClassificationError, match="Query cannot be empty"):
        classify_intent("   ", ["weather", "news"])


# Test 3: High-Risk - Empty intents validation
def test_classify_intent_empty_intents():
    """Test error handling for empty intents list."""
    with pytest.raises(IntentClassificationError, match="Intents list cannot be empty"):
        classify_intent("What's the weather?", [])

    with pytest.raises(IntentClassificationError, match="no valid intents"):
        classify_intent("What's the weather?", ["", "  "])


# Test 4: High-Risk - Intent validation (LLM returns invalid intent)
def test_classify_intent_invalid_intent_from_llm():
    """Test error when LLM returns intent not in provided list."""
    mock_response = json.dumps({
        "intent": "invalid_intent",
        "confidence": 0.9,
        "entities": {},
        "reasoning": "Test"
    })
    mock_client = MockLLMClient(mock_response)

    with pytest.raises(IntentClassificationError, match="not in provided list"):
        classify_intent(
            query="Test query",
            intents=["weather", "news"],
            llm_client=mock_client
        )


# Test 5: High-Risk - Malformed JSON response
def test_classify_intent_malformed_json():
    """Test error handling for malformed LLM response."""
    mock_client = MockLLMClient("This is not valid JSON {")

    with pytest.raises(IntentClassificationError, match="Malformed LLM response"):
        classify_intent(
            query="Test query",
            intents=["weather", "news"],
            llm_client=mock_client
        )


# Test 6: High-Risk - Missing required fields
def test_classify_intent_missing_fields():
    """Test error handling when LLM response missing required fields."""
    # Missing intent field
    mock_response = json.dumps({
        "confidence": 0.9,
        "entities": {}
    })
    mock_client = MockLLMClient(mock_response)

    with pytest.raises(IntentClassificationError, match="Missing 'intent' field"):
        classify_intent(
            query="Test query",
            intents=["weather"],
            llm_client=mock_client
        )

    # Missing confidence field
    mock_response = json.dumps({
        "intent": "weather",
        "entities": {}
    })
    mock_client = MockLLMClient(mock_response)

    with pytest.raises(IntentClassificationError, match="Missing 'confidence' field"):
        classify_intent(
            query="Test query",
            intents=["weather"],
            llm_client=mock_client
        )


# Test 7: High-Risk - Invalid confidence values
def test_classify_intent_invalid_confidence():
    """Test validation of confidence score range."""
    # Confidence > 1.0
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 1.5,
        "entities": {}
    })
    mock_client = MockLLMClient(mock_response)

    with pytest.raises(IntentClassificationError, match="not in range"):
        classify_intent(
            query="Test query",
            intents=["weather"],
            llm_client=mock_client
        )

    # Negative confidence
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": -0.5,
        "entities": {}
    })
    mock_client = MockLLMClient(mock_response)

    with pytest.raises(IntentClassificationError, match="not in range"):
        classify_intent(
            query="Test query",
            intents=["weather"],
            llm_client=mock_client
        )


# Test 8: Edge Case - LLM wraps JSON in markdown
def test_classify_intent_markdown_wrapped_json():
    """Test parsing when LLM wraps response in markdown code blocks."""
    mock_response = """```json
{
  "intent": "weather",
  "confidence": 0.92,
  "entities": {"time": "today"},
  "reasoning": "Weather query"
}
```"""
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="What's the weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.92


# Test 9: Edge Case - Optional fields missing
def test_classify_intent_optional_fields_missing():
    """Test handling when optional fields are missing."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.9
    })
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Weather?",
        intents=["weather", "news"],
        llm_client=mock_client
    )

    assert result.intent == "weather"
    assert result.confidence == 0.9
    assert result.entities == {}
    assert result.reasoning == ""


# Test 10: Edge Case - Non-dict entities
def test_classify_intent_invalid_entities_type():
    """Test handling when entities is not a dict."""
    mock_response = json.dumps({
        "intent": "weather",
        "confidence": 0.9,
        "entities": "not a dict"
    })
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Weather?",
        intents=["weather"],
        llm_client=mock_client
    )

    # Should default to empty dict
    assert result.entities == {}


# Test 11: LLM Service Error - Timeout simulation
def test_llm_timeout_error():
    """Test error handling for LLM timeout."""

    class TimeoutLLMClient(LLMClient):
        def generate(self, prompt: str) -> str:
            raise IntentClassificationError("LLM service timeout")

    with pytest.raises(IntentClassificationError, match="timeout"):
        classify_intent(
            query="Test",
            intents=["weather"],
            llm_client=TimeoutLLMClient()
        )


# Test 12: LLM Service Error - Unavailable simulation
def test_llm_unavailable_error():
    """Test error handling for LLM service unavailable."""

    class UnavailableLLMClient(LLMClient):
        def generate(self, prompt: str) -> str:
            raise IntentClassificationError("LLM service unavailable")

    with pytest.raises(IntentClassificationError, match="unavailable"):
        classify_intent(
            query="Test",
            intents=["weather"],
            llm_client=UnavailableLLMClient()
        )


# Test 13: Prompt Optimization - Verify Level B features
def test_prompt_contains_optimization_features():
    """Test that generated prompt contains Level B optimization features."""
    prompt = _build_optimized_prompt(
        "What's the weather?",
        ["weather", "news", "search"]
    )

    # Check for structural elements
    assert "AVAILABLE INTENTS" in prompt
    assert "CLASSIFICATION RULES" in prompt
    assert "EXAMPLES" in prompt
    assert "META-STRUCTURE" in prompt
    assert "OUTPUT FORMAT" in prompt

    # Check for multiple examples
    assert "Example 1" in prompt
    assert "Example 2" in prompt
    assert "Example 3" in prompt
    assert "Example 4" in prompt  # Ambiguous example

    # Check for quality criteria
    assert "confidence score between 0.0 and 1.0" in prompt
    assert "Be realistic with confidence scores" in prompt
    assert "ambiguous queries" in prompt.lower()

    # Check query and intents are included
    assert "What's the weather?" in prompt
    assert "weather, news, search" in prompt


# Test 14: Parse LLM Response - Direct unit test
def test_parse_llm_response_valid():
    """Test _parse_llm_response with valid input."""
    response = json.dumps({
        "intent": "weather",
        "confidence": 0.88,
        "entities": {"time": "tomorrow"},
        "reasoning": "Test"
    })

    result = _parse_llm_response(response, ["weather", "news"])

    assert result.intent == "weather"
    assert result.confidence == 0.88
    assert result.entities == {"time": "tomorrow"}
    assert result.reasoning == "Test"


# Test 15: Integration-style test with realistic example
def test_classify_intent_realistic_todo_add():
    """Test realistic todo_add classification."""
    mock_response = json.dumps({
        "intent": "todo_add",
        "confidence": 0.98,
        "entities": {"task": "buy milk"},
        "reasoning": "Explicit request to add item to list"
    })
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Add buy milk to my list",
        intents=["todo_add", "todo_list", "todo_complete", "reminder"],
        llm_client=mock_client
    )

    assert result.intent == "todo_add"
    assert result.confidence >= 0.9
    assert "task" in result.entities


# Test 16: Integration-style test with ambiguous query
def test_classify_intent_ambiguous_query():
    """Test classification of ambiguous query with lower confidence."""
    mock_response = json.dumps({
        "intent": "reminder",
        "confidence": 0.70,
        "entities": {"time": "tomorrow"},
        "reasoning": "Ambiguous action - reminder most general"
    })
    mock_client = MockLLMClient(mock_response)

    result = classify_intent(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=mock_client
    )

    assert result.intent == "reminder"
    assert result.confidence < 0.8  # Lower confidence for ambiguous
    assert "time" in result.entities
