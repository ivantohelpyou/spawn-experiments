"""
Strategic Test Suite for LLM API Wrapper
Method 4: Adaptive TDD / Strategic Testing
Risk-Driven Test Coverage (15 strategic tests, all mocked)
"""

import pytest
import requests
import json
from unittest.mock import patch, mock_open, MagicMock
from llm_wrapper import (
    LLMWrapper,
    TimeoutError,
    AuthenticationError,
    ConnectionError,
    APIError
)


# =============================================================================
# HIGH RISK: Error Handling Tests (7 tests - 47%)
# =============================================================================

@patch('requests.post')
def test_timeout_handling(mock_post):
    """
    HIGH RISK: Test timeout handling
    Scenario: API call exceeds timeout threshold
    Expected: Raises TimeoutError with clear message
    """
    mock_post.side_effect = requests.Timeout("Connection timed out")

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

    with pytest.raises(TimeoutError) as exc_info:
        wrapper.generate(prompt="Test prompt")

    assert "timeout" in str(exc_info.value).lower()


@patch('requests.post')
def test_authentication_error_claude(mock_post):
    """
    HIGH RISK: Test authentication error handling
    Scenario: Invalid API key for Claude
    Expected: Raises AuthenticationError with actionable message
    """
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"error": {"message": "Invalid API key"}}
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                        api_key="invalid_key")

    with pytest.raises(AuthenticationError) as exc_info:
        wrapper.generate(prompt="Test prompt")

    assert "authentication" in str(exc_info.value).lower() or "api key" in str(exc_info.value).lower()


@patch('requests.post')
def test_network_error(mock_post):
    """
    HIGH RISK: Test network error handling
    Scenario: Connection to API server fails
    Expected: Raises ConnectionError with clear cause
    """
    mock_post.side_effect = requests.exceptions.ConnectionError("Network unreachable")

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

    with pytest.raises(ConnectionError) as exc_info:
        wrapper.generate(prompt="Test prompt")

    assert "connection" in str(exc_info.value).lower() or "network" in str(exc_info.value).lower()


@patch('requests.post')
def test_api_error_500(mock_post):
    """
    HIGH RISK: Test API server error handling
    Scenario: Provider API returns 500 Internal Server Error
    Expected: Raises APIError with status code and message
    """
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.json.return_value = {"error": {"message": "Internal server error"}}
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

    with pytest.raises(APIError) as exc_info:
        wrapper.generate(prompt="Test prompt")

    assert "500" in str(exc_info.value) or "server error" in str(exc_info.value).lower()


def test_invalid_provider():
    """
    HIGH RISK: Test invalid provider name
    Scenario: User specifies unsupported provider name
    Expected: Raises ValueError immediately in __init__
    """
    with pytest.raises(ValueError) as exc_info:
        LLMWrapper(provider="invalid_provider", model="some_model")

    assert "provider" in str(exc_info.value).lower()
    assert "invalid_provider" in str(exc_info.value).lower() or "unsupported" in str(exc_info.value).lower()


@patch('builtins.open', side_effect=FileNotFoundError)
def test_missing_api_key_claude(mock_file):
    """
    HIGH RISK: Test missing API key handling
    Scenario: No API key provided and not in config
    Expected: Raises ValueError with clear message
    """
    with pytest.raises(ValueError) as exc_info:
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
        # Should fail when trying to load config

    assert "api key" in str(exc_info.value).lower() or "config" in str(exc_info.value).lower()


@patch('requests.post')
def test_connection_refused_ollama(mock_post):
    """
    HIGH RISK: Test Ollama connection refused
    Scenario: Ollama server not running (connection refused)
    Expected: Raises ConnectionError with helpful message
    """
    mock_post.side_effect = requests.exceptions.ConnectionError("Connection refused")

    wrapper = LLMWrapper(provider="ollama", model="llama3.2")

    with pytest.raises(ConnectionError) as exc_info:
        wrapper.generate(prompt="Test prompt")

    error_msg = str(exc_info.value).lower()
    assert "connection" in error_msg or "refused" in error_msg


# =============================================================================
# HIGH RISK: Response Normalization Tests (3 tests - 20%)
# =============================================================================

@patch('requests.post')
def test_claude_response_normalization(mock_post):
    """
    HIGH RISK: Test Claude response normalization
    Scenario: Normalize Claude's nested response format
    Expected: Normalized dict with text, provider, model, tokens
    """
    # Realistic Claude response format
    mock_response = MagicMock()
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

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                        api_key="test_key")
    result = wrapper.generate(prompt="What is 2+2?")

    # Verify normalized format
    assert "text" in result
    assert result["text"] == "The answer is 4."
    assert result["provider"] == "claude"
    assert result["model"] == "claude-sonnet-4-20250514"
    assert "tokens" in result
    assert result["tokens"]["input"] == 10
    assert result["tokens"]["output"] == 5


@patch('requests.post')
def test_ollama_response_normalization(mock_post):
    """
    HIGH RISK: Test Ollama response normalization
    Scenario: Normalize Ollama's flat response format
    Expected: Normalized dict with text, provider, model, tokens=None
    """
    # Realistic Ollama response format
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "model": "llama3.2",
        "created_at": "2023-08-04T19:22:45.499127Z",
        "response": "The answer is 4.",
        "done": True,
        "total_duration": 5589157167
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="ollama", model="llama3.2")
    result = wrapper.generate(prompt="What is 2+2?")

    # Verify normalized format
    assert "text" in result
    assert result["text"] == "The answer is 4."
    assert result["provider"] == "ollama"
    assert result["model"] == "llama3.2"
    assert "tokens" in result
    assert result["tokens"] is None  # Ollama doesn't provide token counts


@patch('requests.post')
def test_token_counting_accuracy(mock_post):
    """
    HIGH RISK: Test token counting accuracy
    Scenario: Token counts correctly extracted for Claude, None for Ollama
    Expected: Claude returns {input: X, output: Y}, Ollama returns None
    """
    # Test Claude
    mock_response_claude = MagicMock()
    mock_response_claude.status_code = 200
    mock_response_claude.json.return_value = {
        "content": [{"type": "text", "text": "Response"}],
        "usage": {"input_tokens": 15, "output_tokens": 8}
    }
    mock_post.return_value = mock_response_claude

    wrapper_claude = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                                api_key="test_key")
    result_claude = wrapper_claude.generate(prompt="Test")

    assert result_claude["tokens"] is not None
    assert result_claude["tokens"]["input"] == 15
    assert result_claude["tokens"]["output"] == 8

    # Test Ollama
    mock_response_ollama = MagicMock()
    mock_response_ollama.status_code = 200
    mock_response_ollama.json.return_value = {
        "response": "Response",
        "done": True
    }
    mock_post.return_value = mock_response_ollama

    wrapper_ollama = LLMWrapper(provider="ollama", model="llama3.2")
    result_ollama = wrapper_ollama.generate(prompt="Test")

    assert result_ollama["tokens"] is None


# =============================================================================
# HIGH RISK: Configuration Loading Test (1 test - 7%)
# =============================================================================

@patch('requests.post')
@patch('builtins.open', mock_open(read_data='{"anthropic": {"api_key": "test_api_key_123"}}'))
def test_config_file_loading(mock_post):
    """
    HIGH RISK: Test config file loading
    Scenario: Load API keys from config file
    Expected: API key loaded correctly, used in requests
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "Response"}],
        "usage": {"input_tokens": 5, "output_tokens": 3}
    }
    mock_post.return_value = mock_response

    # Create wrapper without explicit API key
    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
    result = wrapper.generate(prompt="Test")

    # Verify API key was loaded and used
    assert mock_post.called
    call_kwargs = mock_post.call_args[1]
    assert "headers" in call_kwargs
    assert "x-api-key" in call_kwargs["headers"]
    assert call_kwargs["headers"]["x-api-key"] == "test_api_key_123"


# =============================================================================
# MEDIUM RISK: Provider Abstraction Tests (2 tests - 13%)
# =============================================================================

@patch('requests.post')
def test_provider_switching(mock_post):
    """
    MEDIUM RISK: Test provider switching
    Scenario: Create wrappers for different providers, verify independence
    Expected: Both work correctly, no state leakage
    """
    # Mock responses for both providers
    mock_response = MagicMock()
    mock_response.status_code = 200

    # Claude response
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "Claude response"}],
        "usage": {"input_tokens": 5, "output_tokens": 3}
    }
    mock_post.return_value = mock_response

    wrapper_claude = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                                api_key="test_key")
    result_claude = wrapper_claude.generate(prompt="Test")

    assert result_claude["provider"] == "claude"
    assert result_claude["text"] == "Claude response"

    # Ollama response
    mock_response.json.return_value = {
        "response": "Ollama response",
        "done": True
    }
    mock_post.return_value = mock_response

    wrapper_ollama = LLMWrapper(provider="ollama", model="llama3.2")
    result_ollama = wrapper_ollama.generate(prompt="Test")

    assert result_ollama["provider"] == "ollama"
    assert result_ollama["text"] == "Ollama response"

    # Verify no state leakage
    assert result_claude["provider"] != result_ollama["provider"]


@patch('requests.post')
def test_model_parameter_passed_correctly(mock_post):
    """
    MEDIUM RISK: Test model parameter passing
    Scenario: Different models for same provider
    Expected: Correct model name sent to API
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "Response"}],
        "model": "claude-opus-4-20250514",
        "usage": {"input_tokens": 5, "output_tokens": 3}
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="claude", model="claude-opus-4-20250514",
                        api_key="test_key")
    result = wrapper.generate(prompt="Test")

    # Verify model parameter sent to API
    assert mock_post.called
    call_kwargs = mock_post.call_args[1]
    request_data = json.loads(call_kwargs["data"])
    assert request_data["model"] == "claude-opus-4-20250514"


# =============================================================================
# MEDIUM RISK: Parameter Handling Test (1 test - 7%)
# =============================================================================

@patch('requests.post')
def test_parameter_passing(mock_post):
    """
    MEDIUM RISK: Test parameter passing
    Scenario: Verify max_tokens and temperature passed to API
    Expected: Parameters appear in API request
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "Response"}],
        "usage": {"input_tokens": 5, "output_tokens": 3}
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                        api_key="test_key")
    result = wrapper.generate(prompt="Test", max_tokens=500, temperature=0.9)

    # Verify parameters sent to API
    assert mock_post.called
    call_kwargs = mock_post.call_args[1]
    request_data = json.loads(call_kwargs["data"])
    assert request_data["max_tokens"] == 500
    assert request_data["temperature"] == 0.9


# =============================================================================
# LOW RISK: Basic Functionality Test (1 test - 7%)
# =============================================================================

@patch('requests.post')
def test_claude_basic_generate(mock_post):
    """
    LOW RISK: Test basic Claude generation
    Scenario: Simple Claude API call
    Expected: Response returned and normalized
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "content": [{"type": "text", "text": "Hello, world!"}],
        "model": "claude-sonnet-4-20250514",
        "usage": {"input_tokens": 8, "output_tokens": 4}
    }
    mock_post.return_value = mock_response

    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                        api_key="test_key")
    result = wrapper.generate(prompt="Say hello")

    assert result is not None
    assert result["text"] == "Hello, world!"
    assert result["provider"] == "claude"
    assert result["model"] == "claude-sonnet-4-20250514"


# =============================================================================
# Test Suite Summary
# =============================================================================
# Total: 15 strategic tests
# - HIGH RISK (Error Handling): 7 tests (47%)
# - HIGH RISK (Response Normalization): 3 tests (20%)
# - HIGH RISK (Config Loading): 1 test (7%)
# - MEDIUM RISK (Provider Abstraction): 2 tests (13%)
# - MEDIUM RISK (Parameter Handling): 1 test (7%)
# - LOW RISK (Basic Functionality): 1 test (7%)
#
# All tests use mocking - NO real API calls
# Expected cost: $0.00
# Expected pass rate: 100%
# =============================================================================
