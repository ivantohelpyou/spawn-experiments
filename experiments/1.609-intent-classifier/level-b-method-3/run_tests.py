#!/usr/bin/env python3
"""
Simple test runner for intent_classifier tests (without pytest dependency)
"""

import sys
import traceback
from unittest.mock import Mock
from intent_classifier import classify_intent, IntentResult


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []

    def run_test(self, test_name, test_func):
        """Run a single test function"""
        try:
            print(f"  {test_name}...", end=" ")
            test_func()
            print("PASS")
            self.passed += 1
        except AssertionError as e:
            print("FAIL")
            self.failed += 1
            self.errors.append((test_name, str(e)))
        except Exception as e:
            print("ERROR")
            self.failed += 1
            self.errors.append((test_name, f"{type(e).__name__}: {str(e)}"))

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print(f"Tests run: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")

        if self.errors:
            print("\nFailures:")
            for test_name, error in self.errors:
                print(f"\n  {test_name}:")
                print(f"    {error}")

        return self.failed == 0


def test_classify_weather_query():
    """Test classification of a weather query"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "weather", "confidence": 0.95, "entities": {"time": "today"}, "reasoning": "Clear weather query"}'
        }
    })

    result = classify_intent(
        query="What's the weather like today?",
        intents=["weather", "news", "calendar", "search", "chat"],
        llm_client=mock_llm
    )

    assert result.intent == "weather", f"Expected 'weather', got '{result.intent}'"
    assert result.confidence >= 0.9, f"Expected confidence >= 0.9, got {result.confidence}"
    assert "time" in result.entities, "Expected 'time' in entities"
    assert result.entities["time"] == "today", f"Expected time='today', got '{result.entities['time']}'"
    assert result.reasoning is not None, "Expected reasoning to be present"


def test_classify_todo_add_query():
    """Test classification of a todo addition query"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "todo_add", "confidence": 0.98, "entities": {"task": "buy milk"}, "reasoning": "Adding task to list"}'
        }
    })

    result = classify_intent(
        query="Add buy milk to my todo list",
        intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"],
        llm_client=mock_llm
    )

    assert result.intent == "todo_add"
    assert result.confidence >= 0.9
    assert "task" in result.entities
    assert result.entities["task"] == "buy milk"


def test_classify_ambiguous_query_lower_confidence():
    """Test that ambiguous queries return lower confidence scores"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "reminder", "confidence": 0.70, "entities": {"time": "tomorrow"}, "reasoning": "Ambiguous query"}'
        }
    })

    result = classify_intent(
        query="Set something for tomorrow",
        intents=["alarm", "reminder", "calendar", "todo_add"],
        llm_client=mock_llm
    )

    assert result.intent == "reminder"
    assert 0.6 <= result.confidence <= 0.8, f"Expected confidence between 0.6-0.8, got {result.confidence}"
    assert result.entities is not None


def test_returned_intent_must_be_in_provided_list():
    """Test that returned intent is validated against provided list"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "invalid_intent", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
        }
    })

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news", "search"],
            llm_client=mock_llm
        )
        assert False, "Expected ValueError to be raised"
    except ValueError as e:
        assert "not in provided list" in str(e)


def test_confidence_score_range():
    """Test that confidence score is within valid range"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "weather", "confidence": 0.85, "entities": {}, "reasoning": "test"}'
        }
    })

    result = classify_intent(
        query="Weather?",
        intents=["weather", "news"],
        llm_client=mock_llm
    )

    assert 0.0 <= result.confidence <= 1.0


def test_empty_query_raises_error():
    """Test that empty query raises ValueError"""
    mock_llm = Mock()

    try:
        classify_intent(
            query="",
            intents=["weather", "news"],
            llm_client=mock_llm
        )
        assert False, "Expected ValueError to be raised"
    except ValueError as e:
        assert "cannot be empty" in str(e).lower()


def test_empty_intents_list_raises_error():
    """Test that empty intents list raises ValueError"""
    mock_llm = Mock()

    try:
        classify_intent(
            query="What's the weather?",
            intents=[],
            llm_client=mock_llm
        )
        assert False, "Expected ValueError to be raised"
    except ValueError as e:
        assert "cannot be empty" in str(e).lower()


def test_llm_timeout_handling():
    """Test handling of LLM timeout"""
    mock_llm = Mock()
    mock_llm.chat = Mock(side_effect=TimeoutError("LLM request timed out"))

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )
        assert False, "Expected RuntimeError to be raised"
    except RuntimeError as e:
        assert "timed out" in str(e).lower()


def test_malformed_llm_response():
    """Test handling of malformed JSON response"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': 'This is not valid JSON'
        }
    })

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )
        assert False, "Expected ValueError to be raised"
    except ValueError as e:
        assert "parse" in str(e).lower() or "json" in str(e).lower()


def test_missing_intent_field_in_response():
    """Test handling of response missing required fields"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"confidence": 0.95}'
        }
    })

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )
        assert False, "Expected ValueError to be raised"
    except ValueError as e:
        assert "required field" in str(e).lower()


def test_llm_service_unavailable():
    """Test handling when LLM service is unavailable"""
    mock_llm = Mock()
    mock_llm.chat = Mock(side_effect=ConnectionError("Service unavailable"))

    try:
        classify_intent(
            query="What's the weather?",
            intents=["weather", "news"],
            llm_client=mock_llm
        )
        assert False, "Expected RuntimeError to be raised"
    except RuntimeError as e:
        assert "unavailable" in str(e).lower()


def test_intent_result_has_required_fields():
    """Test that IntentResult has all required fields"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "weather", "confidence": 0.92, "entities": {"time": "today"}, "reasoning": "test"}'
        }
    })

    result = classify_intent(
        query="Weather today?",
        intents=["weather", "news"],
        llm_client=mock_llm
    )

    assert hasattr(result, 'intent')
    assert hasattr(result, 'confidence')
    assert hasattr(result, 'entities')
    assert hasattr(result, 'reasoning')
    assert isinstance(result.intent, str)
    assert isinstance(result.confidence, float)
    assert isinstance(result.entities, dict)


def test_entities_can_be_empty_dict():
    """Test that entities can be an empty dictionary"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "chat", "confidence": 0.88, "entities": {}, "reasoning": "General chat"}'
        }
    })

    result = classify_intent(
        query="Hello",
        intents=["chat", "search"],
        llm_client=mock_llm
    )

    assert result.entities == {}


def test_accepts_custom_llm_client():
    """Test that function accepts injected LLM client"""
    custom_llm = Mock()
    custom_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "weather", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
        }
    })

    result = classify_intent(
        query="Weather?",
        intents=["weather", "news"],
        llm_client=custom_llm
    )

    custom_llm.chat.assert_called_once()
    assert result.intent == "weather"


def test_llm_client_receives_correct_prompt():
    """Test that LLM client receives properly formatted prompt"""
    mock_llm = Mock()
    mock_llm.chat = Mock(return_value={
        'message': {
            'content': '{"intent": "weather", "confidence": 0.95, "entities": {}, "reasoning": "test"}'
        }
    })

    classify_intent(
        query="What's the weather?",
        intents=["weather", "news", "search"],
        llm_client=mock_llm
    )

    mock_llm.chat.assert_called_once()
    call_kwargs = mock_llm.chat.call_args[1]

    messages = call_kwargs['messages']
    prompt_content = messages[0]['content']

    assert "intent classification" in prompt_content.lower()
    assert "weather" in prompt_content
    assert "news" in prompt_content
    assert "search" in prompt_content
    assert "What's the weather?" in prompt_content
    # Check for optimized prompt elements
    assert "EXAMPLES" in prompt_content or "Example" in prompt_content
    assert "confidence" in prompt_content.lower()


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("Running Intent Classifier Tests (TDD - Level B)")
    print("="*70 + "\n")

    runner = TestRunner()

    # Basic functionality tests
    print("Basic Functionality Tests:")
    runner.run_test("test_classify_weather_query", test_classify_weather_query)
    runner.run_test("test_classify_todo_add_query", test_classify_todo_add_query)
    runner.run_test("test_classify_ambiguous_query_lower_confidence", test_classify_ambiguous_query_lower_confidence)

    # Validation tests
    print("\nValidation Tests:")
    runner.run_test("test_returned_intent_must_be_in_provided_list", test_returned_intent_must_be_in_provided_list)
    runner.run_test("test_confidence_score_range", test_confidence_score_range)

    # Error handling tests
    print("\nError Handling Tests:")
    runner.run_test("test_empty_query_raises_error", test_empty_query_raises_error)
    runner.run_test("test_empty_intents_list_raises_error", test_empty_intents_list_raises_error)
    runner.run_test("test_llm_timeout_handling", test_llm_timeout_handling)
    runner.run_test("test_malformed_llm_response", test_malformed_llm_response)
    runner.run_test("test_missing_intent_field_in_response", test_missing_intent_field_in_response)
    runner.run_test("test_llm_service_unavailable", test_llm_service_unavailable)

    # Output format tests
    print("\nOutput Format Tests:")
    runner.run_test("test_intent_result_has_required_fields", test_intent_result_has_required_fields)
    runner.run_test("test_entities_can_be_empty_dict", test_entities_can_be_empty_dict)

    # Dependency injection tests
    print("\nDependency Injection Tests:")
    runner.run_test("test_accepts_custom_llm_client", test_accepts_custom_llm_client)
    runner.run_test("test_llm_client_receives_correct_prompt", test_llm_client_receives_correct_prompt)

    # Print summary
    success = runner.print_summary()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
