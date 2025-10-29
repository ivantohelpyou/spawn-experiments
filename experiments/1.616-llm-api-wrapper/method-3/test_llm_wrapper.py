"""
Test Suite for LLM API Wrapper - Method 3 (Classic TDD)
Written BEFORE implementation (RED phase)

This test suite drives the design through TDD:
- All tests written first
- Tests should fail initially (no implementation yet)
- Implementation will be written to make these pass
"""

import pytest
import json
import requests
from unittest.mock import patch, Mock, MagicMock, mock_open
import os


# ============================================================================
# PROVIDER TESTS (6 tests)
# ============================================================================

class TestProviderInitialization:
    """Test provider initialization and configuration"""

    def test_claude_initialization(self):
        """TC1: Claude provider initializes correctly"""
        from llm_wrapper import LLMWrapper

        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514",
            api_key="test-key-123"
        )

        assert wrapper.provider == "claude"
        assert wrapper.model == "claude-sonnet-4-20250514"
        assert wrapper.api_key == "test-key-123"
        assert wrapper.timeout == 30  # default

    def test_ollama_initialization(self):
        """TC2: Ollama provider initializes correctly"""
        from llm_wrapper import LLMWrapper

        wrapper = LLMWrapper(
            provider="ollama",
            model="llama3.2"
        )

        assert wrapper.provider == "ollama"
        assert wrapper.model == "llama3.2"
        assert wrapper.api_key is None  # Ollama doesn't need key
        assert wrapper.timeout == 30  # default

    def test_invalid_provider_raises_error(self):
        """TC7: Invalid provider name raises ValueError"""
        from llm_wrapper import LLMWrapper

        with pytest.raises(ValueError, match="Invalid provider"):
            LLMWrapper(provider="invalid_provider", model="some-model")

    def test_provider_switching(self):
        """TC3: Can create multiple wrappers for different providers"""
        from llm_wrapper import LLMWrapper

        claude_wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key1")
        ollama_wrapper = LLMWrapper(provider="ollama", model="llama3.2")

        assert claude_wrapper.provider == "claude"
        assert ollama_wrapper.provider == "ollama"
        assert claude_wrapper.provider != ollama_wrapper.provider

    def test_model_parameter(self):
        """TC4: Different models can be specified"""
        from llm_wrapper import LLMWrapper

        wrapper1 = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")
        wrapper2 = LLMWrapper(provider="claude", model="claude-opus-4-20250514", api_key="key")

        assert wrapper1.model == "claude-sonnet-4-20250514"
        assert wrapper2.model == "claude-opus-4-20250514"

    @patch('builtins.open', new_callable=mock_open, read_data='{"anthropic": {"api_key": "loaded-key-123"}}')
    @patch('os.path.exists', return_value=True)
    def test_api_key_loading_from_config(self, mock_exists, mock_file):
        """TC12: API key loads from config file when not provided"""
        from llm_wrapper import LLMWrapper

        # Mock the config file loading
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

        # Should load key from config
        assert wrapper.api_key == "loaded-key-123"


# ============================================================================
# ERROR HANDLING TESTS (6 tests)
# ============================================================================

class TestErrorHandling:
    """Test error handling for various failure scenarios"""

    @patch('requests.post')
    def test_timeout_error(self, mock_post):
        """TC8: Timeout raises TimeoutError"""
        from llm_wrapper import LLMWrapper

        mock_post.side_effect = requests.Timeout()

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")

        with pytest.raises(TimeoutError, match="Request timed out"):
            wrapper.generate("What is 2+2?")

    @patch('requests.post')
    def test_authentication_error(self, mock_post):
        """TC9: 401 status raises AuthenticationError"""
        from llm_wrapper import LLMWrapper, AuthenticationError

        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"error": {"message": "Invalid API key"}}
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="invalid-key")

        with pytest.raises(AuthenticationError, match="Invalid API key"):
            wrapper.generate("What is 2+2?")

    @patch('requests.post')
    def test_network_error(self, mock_post):
        """TC10: Connection error raises ConnectionError"""
        from llm_wrapper import LLMWrapper

        mock_post.side_effect = requests.ConnectionError("Network unreachable")

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")

        with pytest.raises(ConnectionError, match="Network error"):
            wrapper.generate("What is 2+2?")

    @patch('requests.post')
    def test_api_error_500(self, mock_post):
        """TC11: 500 status raises APIError"""
        from llm_wrapper import LLMWrapper, APIError

        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.json.return_value = {"error": {"message": "Internal server error"}}
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")

        with pytest.raises(APIError, match="API error"):
            wrapper.generate("What is 2+2?")

    @patch('requests.post')
    def test_api_error_503(self, mock_post):
        """API 503 service unavailable raises APIError"""
        from llm_wrapper import LLMWrapper, APIError

        mock_response = Mock()
        mock_response.status_code = 503
        mock_response.json.return_value = {"error": {"message": "Service unavailable"}}
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")

        with pytest.raises(APIError, match="API error"):
            wrapper.generate("What is 2+2?")

    @patch('os.path.exists', return_value=False)
    def test_missing_api_key_for_claude(self, mock_exists):
        """TC12: Missing API key for Claude raises ValueError"""
        from llm_wrapper import LLMWrapper

        with pytest.raises(ValueError, match="API key required"):
            LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")


# ============================================================================
# RESPONSE NORMALIZATION TESTS (3 tests)
# ============================================================================

class TestResponseNormalization:
    """Test response normalization from different providers"""

    @patch('requests.post')
    def test_claude_response_normalization(self, mock_post):
        """TC5: Claude response normalizes correctly"""
        from llm_wrapper import LLMWrapper

        # Mock Claude API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "msg_123",
            "type": "message",
            "role": "assistant",
            "content": [{"type": "text", "text": "The answer is 4."}],
            "model": "claude-sonnet-4-20250514",
            "usage": {"input_tokens": 10, "output_tokens": 5}
        }
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")
        result = wrapper.generate("What is 2+2?", max_tokens=100)

        # Verify normalized format
        assert result["text"] == "The answer is 4."
        assert result["provider"] == "claude"
        assert result["model"] == "claude-sonnet-4-20250514"
        assert result["tokens"]["input"] == 10
        assert result["tokens"]["output"] == 5
        assert "metadata" in result

    @patch('requests.post')
    def test_ollama_response_normalization(self, mock_post):
        """TC6: Ollama response normalizes correctly"""
        from llm_wrapper import LLMWrapper

        # Mock Ollama API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "model": "llama3.2",
            "created_at": "2024-01-01T00:00:00Z",
            "response": "The answer is 4.",
            "done": True,
            "total_duration": 123456,
            "load_duration": 1000,
            "prompt_eval_count": 10,
            "eval_count": 5
        }
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="ollama", model="llama3.2")
        result = wrapper.generate("What is 2+2?", max_tokens=100)

        # Verify normalized format
        assert result["text"] == "The answer is 4."
        assert result["provider"] == "ollama"
        assert result["model"] == "llama3.2"
        assert result["tokens"]["input"] == 10
        assert result["tokens"]["output"] == 5
        assert "metadata" in result

    @patch('requests.post')
    def test_temperature_and_max_tokens_parameters(self, mock_post):
        """Test that temperature and max_tokens are passed correctly"""
        from llm_wrapper import LLMWrapper

        # Mock Claude API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "content": [{"type": "text", "text": "Response"}],
            "usage": {"input_tokens": 5, "output_tokens": 3}
        }
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")
        result = wrapper.generate("Test", max_tokens=500, temperature=0.5)

        # Verify the request was made with correct parameters
        call_args = mock_post.call_args
        request_data = json.loads(call_args[1]['data'])

        assert request_data["max_tokens"] == 500
        assert request_data["temperature"] == 0.5


# ============================================================================
# INTEGRATION TESTS (3 tests) - REAL API CALLS
# ============================================================================

class TestIntegration:
    """Integration tests with real API calls (minimal for cost control)"""

    @pytest.mark.integration
    def test_claude_end_to_end_real_api(self):
        """TC13: Real Claude API call (REAL API - costs ~$0.003)"""
        from llm_wrapper import LLMWrapper

        # Load real API key from config
        with open("/home/ivanadamin/spawn-experiments/api-keys.json") as f:
            config = json.load(f)

        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514",
            api_key=config["anthropic"]["api_key"]
        )

        result = wrapper.generate("Say 'test'", max_tokens=10)

        # Verify normalized response
        assert "text" in result
        assert isinstance(result["text"], str)
        assert len(result["text"]) > 0
        assert result["provider"] == "claude"
        assert result["model"] == "claude-sonnet-4-20250514"
        assert "tokens" in result
        assert result["tokens"]["input"] > 0
        assert result["tokens"]["output"] > 0

    @pytest.mark.integration
    def test_ollama_end_to_end_real_api(self):
        """TC14: Real Ollama API call (REAL API - free)"""
        from llm_wrapper import LLMWrapper

        wrapper = LLMWrapper(
            provider="ollama",
            model="llama3.2"
        )

        result = wrapper.generate("Say 'test'", max_tokens=10)

        # Verify normalized response
        assert "text" in result
        assert isinstance(result["text"], str)
        assert len(result["text"]) > 0
        assert result["provider"] == "ollama"
        assert result["model"] == "llama3.2"
        assert "tokens" in result

    @pytest.mark.integration
    def test_config_file_loading_real_api(self):
        """TC15: Config file loading with real API call (REAL API - costs ~$0.003)"""
        from llm_wrapper import LLMWrapper

        # Don't pass API key - should load from config
        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514"
        )

        result = wrapper.generate("Say 'test'", max_tokens=10)

        # Verify it worked
        assert "text" in result
        assert isinstance(result["text"], str)
        assert len(result["text"]) > 0
        assert result["provider"] == "claude"


# ============================================================================
# ADDITIONAL EDGE CASE TESTS
# ============================================================================

class TestEdgeCases:
    """Additional edge case tests"""

    @patch('requests.post')
    def test_empty_prompt_handling(self, mock_post):
        """Test handling of empty prompt"""
        from llm_wrapper import LLMWrapper

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "content": [{"type": "text", "text": ""}],
            "usage": {"input_tokens": 0, "output_tokens": 0}
        }
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")

        # Should still work with empty prompt
        result = wrapper.generate("", max_tokens=100)
        assert "text" in result

    def test_custom_timeout(self):
        """Test custom timeout parameter"""
        from llm_wrapper import LLMWrapper

        wrapper = LLMWrapper(
            provider="claude",
            model="claude-sonnet-4-20250514",
            api_key="key",
            timeout=60
        )

        assert wrapper.timeout == 60

    @patch('requests.post')
    def test_default_parameters(self, mock_post):
        """Test default parameters are applied correctly"""
        from llm_wrapper import LLMWrapper

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "content": [{"type": "text", "text": "Response"}],
            "usage": {"input_tokens": 5, "output_tokens": 3}
        }
        mock_post.return_value = mock_response

        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514", api_key="key")
        result = wrapper.generate("Test")  # No max_tokens or temperature

        # Verify defaults were used
        call_args = mock_post.call_args
        request_data = json.loads(call_args[1]['data'])

        assert request_data["max_tokens"] == 1000  # DEFAULT_MAX_TOKENS
        assert request_data["temperature"] == 0.7  # DEFAULT_TEMPERATURE
