"""
Tests for Intent Classifier - Level B (Optimized Prompts)
Method 1: Immediate Implementation
"""

import pytest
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


class TestIntentClassifier:
    """Test suite for classify_intent function."""

    def test_basic_weather_intent(self):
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
        assert "weather" in client.last_prompt.lower()
        assert "What's the weather like today?" in client.last_prompt

    def test_todo_add_intent(self):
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

    def test_ambiguous_query_lower_confidence(self):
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
        assert result.confidence < 0.85  # Lower confidence for ambiguous

    def test_alarm_intent(self):
        """Test alarm setting classification."""
        mock_response = json.dumps({
            "intent": "alarm",
            "confidence": 0.97,
            "entities": {"time": "7am"},
            "reasoning": "Clear alarm request"
        })
        client = MockLLMClient(mock_response)

        result = classify_intent(
            query="Set an alarm for 7am",
            intents=["alarm", "reminder", "calendar", "todo_add"],
            llm_client=client
        )

        assert result.intent == "alarm"
        assert result.confidence > 0.9

    def test_search_intent(self):
        """Test search query classification."""
        mock_response = json.dumps({
            "intent": "search",
            "confidence": 0.92,
            "entities": {"query": "best pizza", "location": "near me"},
            "reasoning": "Location-based search"
        })
        client = MockLLMClient(mock_response)

        result = classify_intent(
            query="Search for best pizza near me",
            intents=["search", "navigation", "maps", "chat"],
            llm_client=client
        )

        assert result.intent == "search"
        assert result.entities.get("query") == "best pizza"

    def test_empty_query_raises_error(self):
        """Test empty query raises ValueError."""
        client = MockLLMClient("")

        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_whitespace_only_query_raises_error(self):
        """Test whitespace-only query raises ValueError."""
        client = MockLLMClient("")

        with pytest.raises(ValueError, match="Query cannot be empty"):
            classify_intent(
                query="   ",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_empty_intents_list_raises_error(self):
        """Test empty intents list raises ValueError."""
        client = MockLLMClient("")

        with pytest.raises(ValueError, match="Intents list cannot be empty"):
            classify_intent(
                query="What's the weather?",
                intents=[],
                llm_client=client
            )

    def test_llm_client_error_raises_runtime_error(self):
        """Test LLM client error is caught and re-raised."""
        class FailingClient:
            def generate(self, prompt):
                raise Exception("Connection failed")

        client = FailingClient()

        with pytest.raises(RuntimeError, match="LLM client error"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_malformed_json_response_raises_error(self):
        """Test malformed JSON response raises error."""
        client = MockLLMClient("This is not JSON")

        with pytest.raises(RuntimeError, match="No JSON found in response"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_missing_intent_field_raises_error(self):
        """Test missing intent field raises error."""
        mock_response = json.dumps({
            "confidence": 0.95,
            "entities": {}
        })
        client = MockLLMClient(mock_response)

        with pytest.raises(RuntimeError, match="Missing 'intent' field"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_missing_confidence_field_raises_error(self):
        """Test missing confidence field raises error."""
        mock_response = json.dumps({
            "intent": "weather",
            "entities": {}
        })
        client = MockLLMClient(mock_response)

        with pytest.raises(RuntimeError, match="Missing 'confidence' field"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_intent_not_in_list_raises_error(self):
        """Test LLM returning invalid intent raises error."""
        mock_response = json.dumps({
            "intent": "invalid_intent",
            "confidence": 0.95,
            "entities": {},
            "reasoning": "Test"
        })
        client = MockLLMClient(mock_response)

        with pytest.raises(RuntimeError, match="not in provided list"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_case_insensitive_intent_matching(self):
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
            intents=["weather", "news"],  # lowercase
            llm_client=client
        )

        assert result.intent == "weather"  # Should normalize to lowercase

    def test_confidence_out_of_range_raises_error(self):
        """Test confidence outside [0.0, 1.0] raises error."""
        mock_response = json.dumps({
            "intent": "weather",
            "confidence": 1.5,  # Invalid
            "entities": {},
            "reasoning": "Test"
        })
        client = MockLLMClient(mock_response)

        with pytest.raises(RuntimeError, match="Confidence.*out of range"):
            classify_intent(
                query="What's the weather?",
                intents=["weather", "news"],
                llm_client=client
            )

    def test_optional_entities_field(self):
        """Test entities field is optional."""
        mock_response = json.dumps({
            "intent": "weather",
            "confidence": 0.95,
            "reasoning": "Test"
            # No entities field
        })
        client = MockLLMClient(mock_response)

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=client
        )

        assert result.entities == {}

    def test_optional_reasoning_field(self):
        """Test reasoning field is optional."""
        mock_response = json.dumps({
            "intent": "weather",
            "confidence": 0.95,
            "entities": {}
            # No reasoning field
        })
        client = MockLLMClient(mock_response)

        result = classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=client
        )

        assert result.reasoning == ""

    def test_json_extraction_from_extra_text(self):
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

    def test_prompt_contains_examples(self):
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
        assert "Example 3" in prompt

    def test_prompt_contains_meta_structure(self):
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

    def test_prompt_contains_classification_rules(self):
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

    def test_prompt_contains_quality_criteria(self):
        """Test that optimized prompt contains quality criteria."""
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
        assert "QUALITY CRITERIA" in prompt

    def test_multiple_intents(self):
        """Test classification with many intent options."""
        mock_response = json.dumps({
            "intent": "todo_add",
            "confidence": 0.96,
            "entities": {"task": "buy milk"},
            "reasoning": "Clear add task request"
        })
        client = MockLLMClient(mock_response)

        result = classify_intent(
            query="Add buy milk to my list",
            intents=[
                "weather", "news", "calendar", "search", "chat",
                "todo_add", "todo_list", "todo_complete", "reminder",
                "alarm", "time"
            ],
            llm_client=client
        )

        assert result.intent == "todo_add"

    def test_intent_result_dataclass(self):
        """Test IntentResult dataclass."""
        result = IntentResult(
            intent="weather",
            confidence=0.95,
            entities={"time": "today"},
            reasoning="Test reasoning"
        )

        assert result.intent == "weather"
        assert result.confidence == 0.95
        assert result.entities == {"time": "today"}
        assert result.reasoning == "Test reasoning"

    def test_intent_result_default_entities(self):
        """Test IntentResult has default empty entities dict."""
        result = IntentResult(
            intent="weather",
            confidence=0.95
        )

        assert result.entities == {}
        assert result.reasoning == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
