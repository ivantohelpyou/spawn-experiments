"""
Test suite for LLM API Wrapper

Tests are organized into 4 classes:
1. TestProviderBasics - Basic provider functionality (mocked)
2. TestResponseNormalization - Response normalization (unit tests)
3. TestErrorHandling - Error scenarios (mocked)
4. TestIntegration - Real API calls (marked with @pytest.mark.integration)

Run all tests: pytest test_llm_wrapper.py -v
Run mocked only: pytest test_llm_wrapper.py -v -m "not integration"
Run integration only: pytest test_llm_wrapper.py -v -m integration
"""

import pytest
from unittest.mock import patch, Mock
import os
import sys

# Add parent dir to path
sys.path.insert(0, os.path.dirname(__file__))

from llm_wrapper import (
    LLMWrapper,
    ClaudeProvider,
    OllamaProvider,
    LLMWrapperError,
    AuthenticationError,
    TimeoutError,
    NetworkError,
    APIError,
    InvalidProviderError
)


# =============================================================================
# Test Provider Basics (Mocked)
# =============================================================================

class TestProviderBasics:
    """Test basic provider functionality with mocked API calls."""

    @patch('llm_wrapper.requests.request')
    def test_claude_basic_call(self, mock_request):
        """TC1: Claude basic call with mocked response."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "msg_test123",
            "content": [{"type": "text", "text": "4"}],
            "model": "claude-sonnet-4-20250514",
            "usage": {"input_tokens": 10, "output_tokens": 1},
            "role": "assistant",
            "stop_reason": "end_turn"
        }
        mock_request.return_value = mock_response

        # Test
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")
        response = wrapper.generate("What is 2+2?")

        # Assertions
        assert response["text"] == "4"
        assert response["provider"] == "claude"
        assert response["model"] == "claude-sonnet-4-20250514"
        assert response["tokens"]["input"] == 10
        assert response["tokens"]["output"] == 1
        assert "metadata" in response
        assert response["metadata"]["id"] == "msg_test123"

    @patch('llm_wrapper.requests.request')
    def test_ollama_basic_call(self, mock_request):
        """TC2: Ollama basic call with mocked response."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "model": "llama3.2",
            "response": "4",
            "done": True,
            "total_duration": 234567890,
            "eval_count": 1
        }
        mock_request.return_value = mock_response

        # Test
        wrapper = LLMWrapper("ollama", "llama3.2")
        response = wrapper.generate("What is 2+2?")

        # Assertions
        assert response["text"] == "4"
        assert response["provider"] == "ollama"
        assert response["model"] == "llama3.2"
        assert response["tokens"] is None  # Ollama doesn't provide tokens
        assert "metadata" in response
        assert response["metadata"]["done"] is True

    @patch('llm_wrapper.requests.request')
    def test_provider_switching(self, mock_request):
        """TC3: Test switching between providers."""
        # Mock Claude response
        claude_response = Mock()
        claude_response.status_code = 200
        claude_response.json.return_value = {
            "id": "msg_claude",
            "content": [{"type": "text", "text": "Claude response"}],
            "model": "claude-sonnet-4-20250514",
            "usage": {"input_tokens": 5, "output_tokens": 2}
        }

        # Mock Ollama response
        ollama_response = Mock()
        ollama_response.status_code = 200
        ollama_response.json.return_value = {
            "model": "llama3.2",
            "response": "Ollama response",
            "done": True
        }

        # Test both providers
        mock_request.return_value = claude_response
        wrapper1 = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")
        response1 = wrapper1.generate("Test")

        mock_request.return_value = ollama_response
        wrapper2 = LLMWrapper("ollama", "llama3.2")
        response2 = wrapper2.generate("Test")

        # Assertions
        assert response1["provider"] == "claude"
        assert response1["text"] == "Claude response"
        assert response2["provider"] == "ollama"
        assert response2["text"] == "Ollama response"

    @patch('llm_wrapper.requests.request')
    def test_model_parameter(self, mock_request):
        """TC4: Test different models for same provider."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "msg_test",
            "content": [{"type": "text", "text": "Response"}],
            "model": "claude-opus-4-20250514",
            "usage": {"input_tokens": 5, "output_tokens": 1}
        }
        mock_request.return_value = mock_response

        # Test with custom model
        wrapper = LLMWrapper("claude", "claude-opus-4-20250514", api_key="test-key")
        response = wrapper.generate("Test")

        # Assertion
        assert response["model"] == "claude-opus-4-20250514"


# =============================================================================
# Test Response Normalization (Unit Tests)
# =============================================================================

class TestResponseNormalization:
    """Test response normalization without API calls."""

    def test_claude_normalization(self):
        """TC5: Test Claude response normalization."""
        # Create provider
        provider = ClaudeProvider(model="claude-sonnet-4-20250514", api_key="test-key")

        # Raw Claude response
        raw_response = {
            "id": "msg_abc123",
            "type": "message",
            "role": "assistant",
            "content": [
                {"type": "text", "text": "The answer is 42."}
            ],
            "model": "claude-sonnet-4-20250514",
            "stop_reason": "end_turn",
            "usage": {
                "input_tokens": 15,
                "output_tokens": 8
            }
        }

        # Normalize
        normalized = provider.normalize_response(raw_response)

        # Assertions
        assert normalized["text"] == "The answer is 42."
        assert normalized["provider"] == "claude"
        assert normalized["model"] == "claude-sonnet-4-20250514"
        assert normalized["tokens"]["input"] == 15
        assert normalized["tokens"]["output"] == 8
        assert normalized["metadata"]["id"] == "msg_abc123"
        assert normalized["metadata"]["stop_reason"] == "end_turn"
        assert "raw_response" in normalized["metadata"]

    def test_ollama_normalization(self):
        """TC6: Test Ollama response normalization."""
        # Create provider
        provider = OllamaProvider(model="llama3.2")

        # Raw Ollama response
        raw_response = {
            "model": "llama3.2",
            "created_at": "2025-10-28T12:00:00Z",
            "response": "The answer is 42.",
            "done": True,
            "total_duration": 987654321,
            "load_duration": 123456,
            "eval_count": 8,
            "eval_duration": 234567
        }

        # Normalize
        normalized = provider.normalize_response(raw_response)

        # Assertions
        assert normalized["text"] == "The answer is 42."
        assert normalized["provider"] == "ollama"
        assert normalized["model"] == "llama3.2"
        assert normalized["tokens"] is None  # Ollama doesn't provide tokens
        assert normalized["metadata"]["total_duration"] == 987654321
        assert normalized["metadata"]["eval_count"] == 8
        assert normalized["metadata"]["done"] is True
        assert "raw_response" in normalized["metadata"]


# =============================================================================
# Test Error Handling (Mocked)
# =============================================================================

class TestErrorHandling:
    """Test error scenarios with mocked failures."""

    def test_invalid_provider(self):
        """TC7: Test invalid provider name."""
        with pytest.raises(InvalidProviderError) as exc_info:
            LLMWrapper("invalid_provider", "some-model")

        assert "not supported" in str(exc_info.value).lower()

    @patch('llm_wrapper.requests.request')
    def test_timeout_error(self, mock_request):
        """TC8: Test timeout error."""
        import requests

        # Mock timeout
        mock_request.side_effect = requests.exceptions.Timeout("Timeout")

        # Test
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")

        with pytest.raises(TimeoutError) as exc_info:
            wrapper.generate("Test")

        assert "timed out" in str(exc_info.value).lower()

    @patch('llm_wrapper.requests.request')
    def test_authentication_error(self, mock_request):
        """TC9: Test authentication error with invalid API key."""
        # Mock 401 response
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.text = "Invalid API key"
        mock_request.return_value = mock_response

        # Test
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="invalid-key")

        with pytest.raises(AuthenticationError) as exc_info:
            wrapper.generate("Test")

        assert "invalid" in str(exc_info.value).lower()

    @patch('llm_wrapper.requests.request')
    def test_network_error(self, mock_request):
        """TC10: Test network connection error."""
        import requests

        # Mock connection error
        mock_request.side_effect = requests.exceptions.ConnectionError("Connection failed")

        # Test with Claude
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")

        with pytest.raises(NetworkError) as exc_info:
            wrapper.generate("Test")

        assert "connection" in str(exc_info.value).lower()

    @patch('llm_wrapper.requests.request')
    def test_api_error_500(self, mock_request):
        """TC11: Test API error with 500 status code."""
        # Mock 500 response
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal server error"
        mock_request.return_value = mock_response

        # Test
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")

        with pytest.raises(APIError) as exc_info:
            wrapper.generate("Test")

        assert "500" in str(exc_info.value)

    @patch('llm_wrapper.LLMWrapper._load_config')
    def test_missing_api_key(self, mock_load_config):
        """TC12: Test missing API key for Claude."""
        # Mock config loading to return empty config
        mock_load_config.return_value = {"anthropic": {}}

        # Test - should raise ValueError when no API key available
        with pytest.raises(ValueError) as exc_info:
            LLMWrapper("claude", "claude-sonnet-4-20250514")

        assert "api key" in str(exc_info.value).lower()


# =============================================================================
# Integration Tests (Real API Calls)
# =============================================================================

class TestIntegration:
    """Integration tests with real API calls.

    These tests actually call the real APIs and cost money (for Claude).
    Run with: pytest test_llm_wrapper.py -v -m integration
    Skip with: pytest test_llm_wrapper.py -v -m "not integration"
    """

    @pytest.mark.integration
    def test_claude_end_to_end(self):
        """TC13: Claude real API call (COSTS MONEY ~$0.003)."""
        # Load real API key from config
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")

        # Make real API call with tiny prompt
        response = wrapper.generate(
            prompt="Say 'test'",
            max_tokens=10,
            temperature=0.0
        )

        # Assertions
        assert response["text"]  # Should have some text
        assert len(response["text"]) > 0
        assert response["provider"] == "claude"
        assert response["model"] == "claude-sonnet-4-20250514"
        assert response["tokens"] is not None
        assert response["tokens"]["input"] > 0
        assert response["tokens"]["output"] > 0

        print(f"\n✓ Claude API call successful")
        print(f"  Text: {response['text']}")
        print(f"  Tokens: {response['tokens']}")

    @pytest.mark.integration
    def test_ollama_end_to_end(self):
        """TC14: Ollama real API call (FREE - local)."""
        try:
            # Create wrapper for Ollama
            wrapper = LLMWrapper("ollama", "llama3.2")

            # Make real API call with tiny prompt
            response = wrapper.generate(
                prompt="Say 'test'",
                max_tokens=10,
                temperature=0.0
            )

            # Assertions
            assert response["text"]
            assert len(response["text"]) > 0
            assert response["provider"] == "ollama"
            assert response["model"] == "llama3.2"
            assert response["tokens"] is None  # Ollama doesn't provide tokens

            print(f"\n✓ Ollama API call successful")
            print(f"  Text: {response['text']}")

        except NetworkError:
            pytest.skip("Ollama not running locally")

    @pytest.mark.integration
    def test_config_loading(self):
        """TC15: Config file loading with real API call (COSTS MONEY ~$0.003)."""
        # Don't pass api_key - should load from config
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")

        # Make real API call
        response = wrapper.generate(
            prompt="Say 'ok'",
            max_tokens=10,
            temperature=0.0
        )

        # Assertions
        assert response["text"]
        assert response["provider"] == "claude"

        print(f"\n✓ Config loading successful")
        print(f"  Text: {response['text']}")


# =============================================================================
# Test Summary
# =============================================================================

def test_summary():
    """Display test summary."""
    print("\n" + "="*70)
    print("LLM API Wrapper - Test Suite Summary")
    print("="*70)
    print("\nTest Categories:")
    print("  • Provider Basics (TC1-TC4): 4 tests - MOCKED")
    print("  • Response Normalization (TC5-TC6): 2 tests - UNIT TESTS")
    print("  • Error Handling (TC7-TC12): 6 tests - MOCKED")
    print("  • Integration (TC13-TC15): 3 tests - REAL API CALLS")
    print("\nTotal: 15 tests")
    print("\nCost Control:")
    print("  • Mocked tests: 12 tests, $0")
    print("  • Integration tests: 3 tests, ~$0.01")
    print("\nRun Commands:")
    print("  • All tests: pytest test_llm_wrapper.py -v")
    print("  • Mocked only: pytest test_llm_wrapper.py -v -m 'not integration'")
    print("  • Integration only: pytest test_llm_wrapper.py -v -m integration")
    print("="*70)


if __name__ == "__main__":
    # Display summary when run directly
    test_summary()
    print("\nRun 'pytest test_llm_wrapper.py -v' to execute tests")
