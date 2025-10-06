"""
Test suite for intent classifier - Level B (Optimized Prompts)
Following TDD approach: Tests written FIRST
"""

import pytest
from unittest.mock import Mock, MagicMock
from intent_classifier import classify_intent, IntentResult


class TestIntentClassifierBasicFunctionality:
    """Test basic classification functionality"""

    def test_classify_weather_query(self):
        """Test classification of a weather query"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.95, "entities": {"time": "today"}, "reasoning": "Clear weather query"}'
            }
        })

        # Act
        result = classify_intent(
            query="What's the weather like today?",
            intents=["weather", "news", "calendar", "search", "chat"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "weather"
        assert result.confidence >= 0.9
        assert "time" in result.entities
        assert result.entities["time"] == "today"
        assert result.reasoning is not None

    def test_classify_todo_add_query(self):
        """Test classification of a todo addition query"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "todo_add", "confidence": 0.98, "entities": {"task": "buy milk"}, "reasoning": "Adding task to list"}'
            }
        })

        # Act
        result = classify_intent(
            query="Add buy milk to my todo list",
            intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "todo_add"
        assert result.confidence >= 0.9
        assert "task" in result.entities
        assert result.entities["task"] == "buy milk"

    def test_classify_ambiguous_query_lower_confidence(self):
        """Test that ambiguous queries return lower confidence scores"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "reminder", "confidence": 0.70, "entities": {"time": "tomorrow"}, "reasoning": "Ambiguous query"}'
            }
        })

        # Act
        result = classify_intent(
            query="Set something for tomorrow",
            intents=["alarm", "reminder", "calendar", "todo_add"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "reminder"
        assert 0.6 <= result.confidence <= 0.8
        assert result.entities is not None


class TestIntentClassifierValidation:
    """Test validation and constraints"""

    def test_returned_intent_must_be_in_provided_list(self):
        """Test that returned intent is validated against provided list"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "invalid_intent", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
            }
        })

        # Act & Assert
        with pytest.raises(ValueError, match="Intent .* not in provided list"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news", "search"],
                llm_client=mock_llm
            )

    def test_confidence_score_range(self):
        """Test that confidence score is within valid range"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.85, "entities": {}, "reasoning": "test"}'
            }
        })

        # Act
        result = classify_intent(
            query="Weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        # Assert
        assert 0.0 <= result.confidence <= 1.0


class TestIntentClassifierErrorHandling:
    """Test error handling and edge cases"""

    def test_empty_query_raises_error(self):
        """Test that empty query raises ValueError"""
        mock_llm = Mock()

        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_empty_intents_list_raises_error(self):
        """Test that empty intents list raises ValueError"""
        mock_llm = Mock()

        with pytest.raises(ValueError, match="Intents list cannot be empty"):
            classify_intent(
                query="What's the weather?",
                intents=[],
                llm_client=mock_llm
            )

    def test_llm_timeout_handling(self):
        """Test handling of LLM timeout"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(side_effect=TimeoutError("LLM request timed out"))

        # Act & Assert
        with pytest.raises(RuntimeError, match="LLM request timed out"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_malformed_llm_response(self):
        """Test handling of malformed JSON response"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': 'This is not valid JSON'
            }
        })

        # Act & Assert
        with pytest.raises(ValueError, match="Failed to parse LLM response"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_missing_intent_field_in_response(self):
        """Test handling of response missing required fields"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"confidence": 0.95}'
            }
        })

        # Act & Assert
        with pytest.raises(ValueError, match="Missing required field"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )

    def test_llm_service_unavailable(self):
        """Test handling when LLM service is unavailable"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(side_effect=ConnectionError("Service unavailable"))

        # Act & Assert
        with pytest.raises(RuntimeError, match="LLM service unavailable"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=mock_llm
            )


class TestIntentClassifierOutputFormat:
    """Test output format and structure"""

    def test_intent_result_has_required_fields(self):
        """Test that IntentResult has all required fields"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.92, "entities": {"time": "today"}, "reasoning": "test"}'
            }
        })

        # Act
        result = classify_intent(
            query="Weather today?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        # Assert
        assert hasattr(result, 'intent')
        assert hasattr(result, 'confidence')
        assert hasattr(result, 'entities')
        assert hasattr(result, 'reasoning')
        assert isinstance(result.intent, str)
        assert isinstance(result.confidence, float)
        assert isinstance(result.entities, dict)

    def test_entities_can_be_empty_dict(self):
        """Test that entities can be an empty dictionary"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "chat", "confidence": 0.88, "entities": {}, "reasoning": "General chat"}'
            }
        })

        # Act
        result = classify_intent(
            query="Hello",
            intents=["chat", "search"],
            llm_client=mock_llm
        )

        # Assert
        assert result.entities == {}

    def test_reasoning_is_optional(self):
        """Test that reasoning field is optional"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.90, "entities": {}}'
            }
        })

        # Act
        result = classify_intent(
            query="Weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "weather"
        # Reasoning can be None or empty string


class TestIntentClassifierDependencyInjection:
    """Test dependency injection for LLM client"""

    def test_accepts_custom_llm_client(self):
        """Test that function accepts injected LLM client"""
        # Arrange
        custom_llm = Mock()
        custom_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
            }
        })

        # Act
        result = classify_intent(
            query="Weather?",
            intents=["weather", "news"],
            llm_client=custom_llm
        )

        # Assert
        custom_llm.chat.assert_called_once()
        assert result.intent == "weather"

    def test_llm_client_receives_correct_prompt(self):
        """Test that LLM client receives properly formatted prompt"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "weather", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
            }
        })

        # Act
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news", "search"],
            llm_client=mock_llm
        )

        # Assert
        mock_llm.chat.assert_called_once()
        call_args = mock_llm.chat.call_args[1]

        # Verify the prompt contains key elements from Level B spec
        messages = call_args['messages']
        prompt_content = messages[0]['content']

        assert "intent classification" in prompt_content.lower()
        assert "weather" in prompt_content
        assert "news" in prompt_content
        assert "search" in prompt_content
        assert "What's the weather?" in prompt_content
        # Check for optimized prompt elements
        assert "EXAMPLES" in prompt_content or "Example" in prompt_content
        assert "confidence" in prompt_content.lower()


class TestIntentClassifierWithTestDataset:
    """Test with queries from test_dataset.json"""

    def test_todo_list_query(self):
        """Test: Show me my tasks for today"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "todo_list", "confidence": 0.93, "entities": {"time": "today"}, "reasoning": "User wants to view tasks"}'
            }
        })

        # Act
        result = classify_intent(
            query="Show me my tasks for today",
            intents=["todo_add", "todo_list", "todo_complete", "reminder"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "todo_list"
        assert result.confidence > 0.9

    def test_alarm_query(self):
        """Test: Set an alarm for 7am"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "alarm", "confidence": 0.96, "entities": {"time": "7am"}, "reasoning": "Setting alarm"}'
            }
        })

        # Act
        result = classify_intent(
            query="Set an alarm for 7am",
            intents=["alarm", "reminder", "calendar", "time"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "alarm"
        assert "time" in result.entities

    def test_search_query(self):
        """Test: Search for best pizza near me"""
        # Arrange
        mock_llm = Mock()
        mock_llm.chat = Mock(return_value={
            'message': {
                'content': '{"intent": "search", "confidence": 0.97, "entities": {"query": "best pizza", "location": "near me"}, "reasoning": "Web search"}'
            }
        })

        # Act
        result = classify_intent(
            query="Search for best pizza near me",
            intents=["search", "navigation", "chat"],
            llm_client=mock_llm
        )

        # Assert
        assert result.intent == "search"
        assert result.entities.get("query") == "best pizza"
