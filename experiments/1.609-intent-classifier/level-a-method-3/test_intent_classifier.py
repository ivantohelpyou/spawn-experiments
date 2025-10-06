"""
Test suite for intent classifier using TDD approach.
Tests written FIRST before implementation.
"""

import pytest
from unittest.mock import Mock, MagicMock
from intent_classifier import classify_intent, IntentResult


class TestIntentResult:
    """Test the IntentResult data class."""

    def test_intent_result_creation(self):
        """Test basic IntentResult object creation."""
        result = IntentResult(
            intent="weather",
            confidence=0.95,
            entities={"time": "today"},
            reasoning="Query mentions weather"
        )
        assert result.intent == "weather"
        assert result.confidence == 0.95
        assert result.entities == {"time": "today"}
        assert result.reasoning == "Query mentions weather"

    def test_intent_result_optional_fields(self):
        """Test IntentResult with optional fields as None."""
        result = IntentResult(
            intent="weather",
            confidence=0.95
        )
        assert result.intent == "weather"
        assert result.confidence == 0.95
        assert result.entities is None or result.entities == {}
        assert result.reasoning is None or result.reasoning == ""


class TestClassifyIntentBasic:
    """Test basic intent classification functionality."""

    def test_weather_intent_classification(self):
        """Test classification of weather query."""
        # Mock LLM client
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "weather"}

        result = classify_intent(
            query="What's the weather like today?",
            intents=["weather", "news", "calendar", "search", "chat"],
            llm_client=mock_llm
        )

        assert result.intent == "weather"
        assert 0.0 <= result.confidence <= 1.0
        assert mock_llm.generate.called

    def test_todo_add_intent_classification(self):
        """Test classification of todo add query."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "todo_add"}

        result = classify_intent(
            query="Add buy milk to my todo list",
            intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
            llm_client=mock_llm
        )

        assert result.intent == "todo_add"
        assert 0.0 <= result.confidence <= 1.0

    def test_search_intent_classification(self):
        """Test classification of search query."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "search"}

        result = classify_intent(
            query="Tell me about the Eiffel Tower",
            intents=["search", "weather", "news", "chat"],
            llm_client=mock_llm
        )

        assert result.intent == "search"
        assert 0.0 <= result.confidence <= 1.0


class TestIntentValidation:
    """Test that returned intent is validated against provided list."""

    def test_llm_returns_invalid_intent(self):
        """Test handling when LLM returns intent not in list."""
        mock_llm = Mock()
        # LLM returns something not in the intent list
        mock_llm.generate.return_value = {"response": "invalid_intent"}

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news", "search"],
            llm_client=mock_llm
        )

        # Should fallback to first intent or return error-like state
        assert result.intent in ["weather", "news", "search"]
        # Confidence should be low or 0 for invalid responses
        assert result.confidence < 0.5

    def test_llm_returns_partial_match(self):
        """Test handling when LLM returns partial intent name."""
        mock_llm = Mock()
        # LLM might add extra text
        mock_llm.generate.return_value = {"response": "The intent is: weather"}

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news", "search"],
            llm_client=mock_llm
        )

        # Should extract the valid intent
        assert result.intent == "weather"


class TestErrorHandling:
    """Test error cases and edge conditions."""

    def test_empty_query_raises_error(self):
        """Test that empty query raises ValueError."""
        mock_llm = Mock()

        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_empty_intents_list_raises_error(self):
        """Test that empty intents list raises ValueError."""
        mock_llm = Mock()

        with pytest.raises(ValueError, match="Intents list cannot be empty"):
            classify_intent(
                query="What's the weather?",
                intents=[],
                llm_client=mock_llm
            )

    def test_llm_service_unavailable(self):
        """Test handling when LLM service is unavailable."""
        mock_llm = Mock()
        mock_llm.generate.side_effect = ConnectionError("Service unavailable")

        with pytest.raises(RuntimeError, match="LLM service unavailable"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_llm_timeout(self):
        """Test handling when LLM times out."""
        mock_llm = Mock()
        mock_llm.generate.side_effect = TimeoutError("Request timed out")

        with pytest.raises(RuntimeError, match="LLM request timed out"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_malformed_llm_response(self):
        """Test handling of malformed LLM response."""
        mock_llm = Mock()
        # LLM returns unexpected structure
        mock_llm.generate.return_value = {"error": "something went wrong"}

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        # Should still return a valid result (fallback behavior)
        assert result.intent in ["weather", "news"]
        assert result.confidence == 0.0


class TestLLMIntegration:
    """Test LLM prompt construction and parsing."""

    def test_llm_called_with_correct_prompt(self):
        """Test that LLM is called with properly formatted prompt."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "weather"}

        classify_intent(
            query="What's the weather?",
            intents=["weather", "news", "search"],
            llm_client=mock_llm
        )

        # Verify LLM was called
        assert mock_llm.generate.called
        call_args = mock_llm.generate.call_args

        # Check that prompt contains query and intents
        prompt = call_args[1]["prompt"] if "prompt" in call_args[1] else call_args[0][0]
        assert "What's the weather?" in prompt
        assert "weather" in prompt
        assert "news" in prompt
        assert "search" in prompt

    def test_confidence_score_in_range(self):
        """Test that confidence score is always between 0 and 1."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "weather"}

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert 0.0 <= result.confidence <= 1.0
        assert isinstance(result.confidence, float)


class TestDefaultLLMClient:
    """Test default LLM client creation."""

    def test_default_llm_client_when_none_provided(self):
        """Test that default Ollama client is used when none provided."""
        # This test would fail initially since we need actual Ollama running
        # For now, we'll skip it in unit tests but keep it for integration tests
        pytest.skip("Requires actual Ollama instance - integration test only")

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"]
        )

        assert result.intent in ["weather", "news"]


class TestVariousQueryTypes:
    """Test classification with various query types."""

    def test_question_query(self):
        """Test question-style query."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "time"}

        result = classify_intent(
            query="What time is it?",
            intents=["time", "calendar", "alarm"],
            llm_client=mock_llm
        )

        assert result.intent == "time"

    def test_command_query(self):
        """Test command-style query."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "alarm"}

        result = classify_intent(
            query="Set an alarm for 7am",
            intents=["alarm", "reminder", "calendar"],
            llm_client=mock_llm
        )

        assert result.intent == "alarm"

    def test_ambiguous_query(self):
        """Test ambiguous query classification."""
        mock_llm = Mock()
        mock_llm.generate.return_value = {"response": "reminder"}

        result = classify_intent(
            query="Set something for tomorrow",
            intents=["alarm", "reminder", "calendar", "todo_add"],
            llm_client=mock_llm
        )

        assert result.intent in ["alarm", "reminder", "calendar", "todo_add"]
        # Ambiguous queries might have lower confidence
        assert result.confidence <= 1.0
