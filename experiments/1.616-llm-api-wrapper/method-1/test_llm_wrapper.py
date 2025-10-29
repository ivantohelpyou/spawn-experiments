"""
Tests for LLM API Wrapper - Method 1

Strategy: Mostly mocked tests to avoid API costs.
Only 1-2 real integration tests.
"""

import pytest
import json
from unittest.mock import patch, Mock, MagicMock
from llm_wrapper import (
    LLMWrapper,
    AuthenticationError,
    APIError,
    DEFAULT_MAX_TOKENS,
    DEFAULT_TEMPERATURE,
    DEFAULT_TIMEOUT
)


# ==================== PROVIDER TESTS (Mocked) ====================

@patch('llm_wrapper.requests.post')
def test_claude_basic_call(mock_post):
    """TC1: Claude basic call - mocked"""
    # Mock successful Claude API response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": "msg_123",
        "content": [{"type": "text", "text": "4"}],
        "usage": {"input_tokens": 10, "output_tokens": 3},
        "model": "claude-sonnet-4-20250514",
        "stop_reason": "end_turn"
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")
    result = wrapper.generate("What is 2+2?")

    assert result["text"] == "4"
    assert result["provider"] == "claude"
    assert result["model"] == "claude-sonnet-4-20250514"
    assert result["tokens"]["input"] == 10
    assert result["tokens"]["output"] == 3


@patch('llm_wrapper.requests.post')
def test_ollama_basic_call(mock_post):
    """TC2: Ollama basic call - mocked"""
    # Mock successful Ollama API response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "model": "llama3.2",
        "response": "4",
        "total_duration": 123456,
        "load_duration": 1000,
        "prompt_eval_count": 5,
        "eval_count": 3
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("ollama", "llama3.2")
    result = wrapper.generate("What is 2+2?")

    assert result["text"] == "4"
    assert result["provider"] == "ollama"
    assert result["model"] == "llama3.2"
    assert result["tokens"] is None  # Ollama doesn't provide tokens


@patch('llm_wrapper.requests.post')
def test_provider_switching(mock_post):
    """TC3: Provider switching - both work independently"""
    # Mock Claude response
    mock_response_claude = Mock()
    mock_response_claude.status_code = 200
    mock_response_claude.json.return_value = {
        "id": "msg_1",
        "content": [{"type": "text", "text": "Claude response"}],
        "usage": {"input_tokens": 5, "output_tokens": 2}
    }

    # Mock Ollama response
    mock_response_ollama = Mock()
    mock_response_ollama.status_code = 200
    mock_response_ollama.json.return_value = {
        "response": "Ollama response"
    }

    # Create both wrappers
    claude_wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")
    ollama_wrapper = LLMWrapper("ollama", "llama3.2")

    # Test Claude
    mock_post.return_value = mock_response_claude
    claude_result = claude_wrapper.generate("test")
    assert claude_result["text"] == "Claude response"
    assert claude_result["provider"] == "claude"

    # Test Ollama
    mock_post.return_value = mock_response_ollama
    ollama_result = ollama_wrapper.generate("test")
    assert ollama_result["text"] == "Ollama response"
    assert ollama_result["provider"] == "ollama"


@patch('llm_wrapper.requests.post')
def test_model_parameter(mock_post):
    """TC4: Model parameter passed correctly"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "test"}],
        "usage": {"input_tokens": 1, "output_tokens": 1}
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("claude", "claude-opus-4-20250514", api_key="test")
    result = wrapper.generate("test")

    assert result["model"] == "claude-opus-4-20250514"


@patch('llm_wrapper.requests.post')
def test_response_normalization_claude(mock_post):
    """TC5: Response normalization - Claude"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": "msg_abc",
        "content": [
            {"type": "text", "text": "Hello "},
            {"type": "text", "text": "World"}
        ],
        "usage": {"input_tokens": 20, "output_tokens": 10},
        "model": "claude-sonnet-4-20250514",
        "stop_reason": "end_turn"
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")
    result = wrapper.generate("test")

    # Check normalized format
    assert "text" in result
    assert "provider" in result
    assert "model" in result
    assert "tokens" in result
    assert "metadata" in result

    # Check values
    assert result["text"] == "Hello World"  # Concatenated
    assert result["provider"] == "claude"
    assert result["tokens"]["input"] == 20
    assert result["tokens"]["output"] == 10
    assert result["metadata"]["id"] == "msg_abc"


@patch('llm_wrapper.requests.post')
def test_response_normalization_ollama(mock_post):
    """TC6: Response normalization - Ollama"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "model": "llama3.2",
        "response": "Test response",
        "total_duration": 5000000,
        "prompt_eval_count": 10,
        "eval_count": 5
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("ollama", "llama3.2")
    result = wrapper.generate("test")

    # Check normalized format
    assert "text" in result
    assert "provider" in result
    assert "model" in result
    assert "tokens" in result
    assert "metadata" in result

    # Check values
    assert result["text"] == "Test response"
    assert result["provider"] == "ollama"
    assert result["tokens"] is None  # Ollama doesn't provide tokens
    assert result["metadata"]["total_duration"] == 5000000


# ==================== ERROR HANDLING TESTS (Mocked) ====================

def test_invalid_provider():
    """TC7: Invalid provider raises ValueError"""
    with pytest.raises(ValueError, match="Invalid provider"):
        LLMWrapper("invalid_provider", "model")


@patch('llm_wrapper.requests.post')
def test_timeout(mock_post):
    """TC8: Timeout raises TimeoutError"""
    import requests
    mock_post.side_effect = requests.exceptions.Timeout()

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")

    with pytest.raises(TimeoutError, match="timed out"):
        wrapper.generate("test")


@patch('llm_wrapper.requests.post')
def test_authentication_error(mock_post):
    """TC9: Authentication error (401) raises AuthenticationError"""
    mock_response = Mock()
    mock_response.status_code = 401
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="invalid-key")

    with pytest.raises(AuthenticationError, match="Invalid API key"):
        wrapper.generate("test")


@patch('llm_wrapper.requests.post')
def test_network_error(mock_post):
    """TC10: Network error raises ConnectionError"""
    import requests
    mock_post.side_effect = requests.exceptions.ConnectionError("Network failure")

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")

    with pytest.raises(ConnectionError, match="Failed to connect"):
        wrapper.generate("test")


@patch('llm_wrapper.requests.post')
def test_api_error_500(mock_post):
    """TC11: API error (500) raises APIError"""
    mock_response = Mock()
    mock_response.status_code = 500
    mock_post.return_value = mock_response

    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")

    with pytest.raises(APIError, match="API error: 500"):
        wrapper.generate("test")


def test_missing_api_key_claude():
    """TC12: Missing API key for Claude raises ValueError"""
    with patch('llm_wrapper.Path.exists', return_value=False):
        with pytest.raises(ValueError, match="requires an API key"):
            LLMWrapper("claude", "claude-sonnet-4-20250514")


# ==================== CONFIG FILE TESTS ====================

@patch('llm_wrapper.Path.exists')
@patch('builtins.open')
def test_config_file_loading(mock_open, mock_exists):
    """Test loading API key from config file"""
    mock_exists.return_value = True
    mock_config = {
        "anthropic": {
            "api_key": "sk-test-from-config"
        }
    }

    mock_file = MagicMock()
    mock_file.__enter__.return_value.read.return_value = json.dumps(mock_config)
    mock_open.return_value = mock_file

    # Create wrapper without explicit key
    with patch('llm_wrapper.json.load', return_value=mock_config):
        wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
        assert wrapper.api_key == "sk-test-from-config"


# ==================== INTEGRATION TESTS (Real API Calls) ====================
# These are marked with pytest.mark.integration and can be run selectively

@pytest.mark.integration
def test_claude_integration_real():
    """TC13: Claude end-to-end integration test (REAL API CALL)"""
    # This will use the real API key from config file
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
    result = wrapper.generate("2+2?", max_tokens=10)

    # Basic validation
    assert "text" in result
    assert result["provider"] == "claude"
    assert result["tokens"]["input"] > 0
    assert result["tokens"]["output"] > 0
    print(f"Claude response: {result['text']}")
    print(f"Tokens: {result['tokens']}")


@pytest.mark.integration
def test_ollama_integration_real():
    """TC14: Ollama end-to-end integration test (REAL API CALL)"""
    # This requires Ollama to be running locally
    try:
        wrapper = LLMWrapper("ollama", "llama3.2")
        result = wrapper.generate("2+2?", max_tokens=10)

        # Basic validation
        assert "text" in result
        assert result["provider"] == "ollama"
        print(f"Ollama response: {result['text']}")
    except ConnectionError:
        pytest.skip("Ollama not running locally")
