"""
Tests for Intent Classifier - Level A
Method 1: Immediate Implementation
"""

import pytest
from unittest.mock import Mock, MagicMock
from intent_classifier import classify_intent, IntentResult


class TestIntentClassifier:
    """Test suite for intent classifier."""

    def test_basic_classification(self):
        """Test basic intent classification with mocked LLM."""
        # Create mock LLM client
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'weather'}
        }

        result = classify_intent(
            query="What's the weather like today?",
            intents=["weather", "news", "calendar", "search", "chat"],
            llm_client=mock_llm
        )

        assert isinstance(result, IntentResult)
        assert result.intent == "weather"
        assert 0.0 <= result.confidence <= 1.0
        assert mock_llm.chat.called

    def test_todo_add_classification(self):
        """Test todo_add intent classification."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'todo_add'}
        }

        result = classify_intent(
            query="Add buy milk to my todo list",
            intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
            llm_client=mock_llm
        )

        assert result.intent == "todo_add"
        assert result.confidence > 0.0

    def test_empty_query_raises_error(self):
        """Test that empty query raises ValueError."""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="",
                intents=["weather", "news"],
                llm_client=Mock()
            )

    def test_whitespace_only_query_raises_error(self):
        """Test that whitespace-only query raises ValueError."""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="   ",
                intents=["weather", "news"],
                llm_client=Mock()
            )

    def test_empty_intents_raises_error(self):
        """Test that empty intents list raises ValueError."""
        with pytest.raises(ValueError, match="Intents list cannot be empty"):
            classify_intent(
                query="What's the weather?",
                intents=[],
                llm_client=Mock()
            )

    def test_llm_service_unavailable(self):
        """Test handling of LLM service errors."""
        mock_llm = Mock()
        mock_llm.chat.side_effect = Exception("Connection timeout")

        with pytest.raises(RuntimeError, match="LLM service unavailable"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_llm_returns_invalid_intent(self):
        """Test handling when LLM returns intent not in list."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'invalid_intent'}
        }

        with pytest.raises(RuntimeError, match="not in provided list"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_case_insensitive_matching(self):
        """Test that intent matching is case-insensitive."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'WEATHER'}
        }

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert result.intent == "weather"

    def test_intent_with_punctuation_cleaned(self):
        """Test that LLM response with punctuation is cleaned."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': '"weather."'}
        }

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert result.intent == "weather"

    def test_partial_match_fallback(self):
        """Test that partial matches work as fallback."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'The intent is weather'}
        }

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert result.intent == "weather"

    def test_confidence_score_in_range(self):
        """Test that confidence score is within valid range."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'weather'}
        }

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert 0.0 <= result.confidence <= 1.0

    def test_multiple_intents(self):
        """Test classification with many intent options."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'alarm'}
        }

        intents = ["alarm", "reminder", "calendar", "todo_add", "weather", "search", "chat"]
        result = classify_intent(
            query="Set an alarm for 7am",
            intents=intents,
            llm_client=mock_llm
        )

        assert result.intent == "alarm"
        assert result.intent in intents

    def test_result_structure(self):
        """Test that IntentResult has correct structure."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'weather'}
        }

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        assert hasattr(result, 'intent')
        assert hasattr(result, 'confidence')
        assert hasattr(result, 'entities')
        assert hasattr(result, 'reasoning')
        assert isinstance(result.intent, str)
        assert isinstance(result.confidence, float)

    def test_llm_prompt_contains_query(self):
        """Test that LLM is called with query in prompt."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'weather'}
        }

        query = "What's the weather like today?"
        classify_intent(
            query=query,
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        # Verify chat was called
        assert mock_llm.chat.called
        call_args = mock_llm.chat.call_args

        # Check that model is llama3.2
        assert call_args[1]['model'] == 'llama3.2'

        # Check that prompt contains the query
        messages = call_args[1]['messages']
        assert len(messages) > 0
        prompt_content = messages[0]['content']
        assert query in prompt_content

    def test_llm_prompt_contains_intents(self):
        """Test that LLM is called with intents in prompt."""
        mock_llm = Mock()
        mock_llm.chat.return_value = {
            'message': {'content': 'weather'}
        }

        intents = ["weather", "news", "calendar"]
        classify_intent(
            query="What's the weather?",
            intents=intents,
            llm_client=mock_llm
        )

        call_args = mock_llm.chat.call_args
        messages = call_args[1]['messages']
        prompt_content = messages[0]['content']

        # Check that all intents are mentioned in prompt
        for intent in intents:
            assert intent in prompt_content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
