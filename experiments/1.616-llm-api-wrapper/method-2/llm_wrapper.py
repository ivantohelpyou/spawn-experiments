"""
LLM API Wrapper - Unified interface for multiple LLM providers

This module provides a clean abstraction layer for different LLM providers,
handling authentication, API calls, error handling, and response normalization.

Supported Providers:
- Anthropic Claude (API-based)
- Ollama (Local)

Usage:
    from llm_wrapper import LLMWrapper

    # With explicit API key
    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                        api_key="sk-...")

    # Load API key from config
    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

    # Generate text
    response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
    print(response["text"])
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import requests
import json
import os


# =============================================================================
# Custom Exception Hierarchy
# =============================================================================

class LLMWrapperError(Exception):
    """
    Base exception for all LLM wrapper errors.

    All custom exceptions inherit from this for easy catching.
    """
    pass


class AuthenticationError(LLMWrapperError):
    """
    Raised when API authentication fails.

    Scenarios:
    - Invalid API key
    - Missing API key
    - Expired API key

    HTTP Status: 401
    """
    pass


class TimeoutError(LLMWrapperError):
    """
    Raised when API request times out.

    Scenarios:
    - Request exceeds timeout limit
    - Provider API slow to respond

    HTTP Status: 408, 504
    """
    pass


class NetworkError(LLMWrapperError):
    """
    Raised when network connection fails.

    Scenarios:
    - Cannot connect to API endpoint
    - DNS resolution failure
    - Network unreachable

    Common for Ollama when not running locally.
    """
    pass


class APIError(LLMWrapperError):
    """
    Raised when provider API returns an error.

    Scenarios:
    - Server error (500, 503)
    - Invalid request format (400)
    - Model not found (404)
    - Rate limit exceeded (429)

    HTTP Status: 400, 404, 429, 500, 503
    """
    pass


class InvalidProviderError(LLMWrapperError):
    """
    Raised when unsupported provider specified.

    Scenarios:
    - Provider name not in SUPPORTED_PROVIDERS
    - Typo in provider name
    """
    pass


# =============================================================================
# Abstract Base Provider
# =============================================================================

class BaseProvider(ABC):
    """
    Abstract base class for LLM providers.

    All providers must implement:
    - generate(): Main API call method
    - normalize_response(): Convert provider-specific response to unified format
    - _handle_api_call(): Execute HTTP request with error handling

    This design pattern allows easy addition of new providers while maintaining
    a consistent interface.
    """

    def __init__(self,
                 model: str,
                 api_key: Optional[str] = None,
                 timeout: int = 30,
                 base_url: Optional[str] = None):
        """
        Initialize provider.

        Args:
            model: Model name to use
            api_key: API key (None for providers that don't need it)
            timeout: Request timeout in seconds
            base_url: API base URL (optional override)
        """
        self.model = model
        self.api_key = api_key
        self.timeout = timeout
        self.base_url = base_url

    @abstractmethod
    def generate(self,
                 prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7,
                 **kwargs) -> Dict[str, Any]:
        """
        Generate text from LLM.

        Args:
            prompt: Input text prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Provider-specific parameters

        Returns:
            Normalized response dictionary with:
            - text: Generated text
            - provider: Provider name
            - model: Model used
            - tokens: Token usage (if available)
            - metadata: Provider-specific data

        Raises:
            AuthenticationError: Invalid API key
            TimeoutError: Request timed out
            NetworkError: Connection failed
            APIError: Provider API error
        """
        pass

    @abstractmethod
    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert provider-specific response to normalized format.

        Args:
            raw_response: Raw API response from provider

        Returns:
            Normalized dictionary with keys:
            - text: str (generated text)
            - provider: str (provider name)
            - model: str (model used)
            - tokens: Optional[Dict] (input/output tokens)
            - metadata: Dict (provider-specific extras)
        """
        pass

    @abstractmethod
    def _handle_api_call(self,
                        method: str,
                        url: str,
                        headers: Dict[str, str],
                        data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute HTTP API call with comprehensive error handling.

        Args:
            method: HTTP method (POST, GET)
            url: Full API endpoint URL
            headers: HTTP headers
            data: Request payload

        Returns:
            Parsed JSON response

        Raises:
            AuthenticationError: 401 status code
            TimeoutError: Request timeout
            NetworkError: Connection error
            APIError: Other API errors (500, 503, etc.)
        """
        pass


# =============================================================================
# Claude Provider Implementation
# =============================================================================

class ClaudeProvider(BaseProvider):
    """
    Anthropic Claude API provider implementation.

    Handles authentication, request formatting, and response normalization
    for Claude API.

    API Details:
    - Endpoint: https://api.anthropic.com/v1/messages
    - Authentication: x-api-key header
    - API Version: 2023-06-01
    """

    PROVIDER_NAME = "claude"
    DEFAULT_BASE_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self,
                 model: str,
                 api_key: str,
                 timeout: int = 30,
                 base_url: Optional[str] = None):
        """
        Initialize Claude provider.

        Args:
            model: Claude model name (e.g., "claude-sonnet-4-20250514")
            api_key: Anthropic API key
            timeout: Request timeout in seconds
            base_url: Override default API URL

        Raises:
            ValueError: If api_key is None or empty
        """
        if not api_key:
            raise ValueError("Claude requires an API key")

        super().__init__(
            model=model,
            api_key=api_key,
            timeout=timeout,
            base_url=base_url or self.DEFAULT_BASE_URL
        )

    def generate(self,
                 prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7,
                 **kwargs) -> Dict[str, Any]:
        """
        Generate text using Claude API.

        Args:
            prompt: Input text prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Additional Claude-specific parameters

        Returns:
            Normalized response dictionary

        Raises:
            AuthenticationError: Invalid API key
            TimeoutError: Request timed out
            NetworkError: Connection failed
            APIError: Claude API error
        """
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json"
        }

        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        # Add any extra kwargs
        payload.update(kwargs)

        raw_response = self._handle_api_call(
            method="POST",
            url=self.base_url,
            headers=headers,
            data=payload
        )

        return self.normalize_response(raw_response)

    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert Claude response to normalized format.

        Claude response structure:
        {
          "content": [{"type": "text", "text": "..."}],
          "usage": {"input_tokens": N, "output_tokens": M},
          "model": "...",
          "id": "..."
        }

        Normalized format:
        {
          "text": "...",
          "provider": "claude",
          "model": "...",
          "tokens": {"input": N, "output": M},
          "metadata": {"id": "...", ...}
        }

        Args:
            raw_response: Raw Claude API response

        Returns:
            Normalized response dictionary
        """
        # Extract text from content array
        text = ""
        if "content" in raw_response and len(raw_response["content"]) > 0:
            text = raw_response["content"][0].get("text", "")

        # Extract token usage
        tokens = None
        if "usage" in raw_response:
            tokens = {
                "input": raw_response["usage"].get("input_tokens", 0),
                "output": raw_response["usage"].get("output_tokens", 0)
            }

        # Build normalized response
        return {
            "text": text,
            "provider": self.PROVIDER_NAME,
            "model": raw_response.get("model", self.model),
            "tokens": tokens,
            "metadata": {
                "id": raw_response.get("id"),
                "role": raw_response.get("role"),
                "stop_reason": raw_response.get("stop_reason"),
                "raw_response": raw_response
            }
        }

    def _handle_api_call(self,
                        method: str,
                        url: str,
                        headers: Dict[str, str],
                        data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Claude API call with error handling.

        Error mapping:
        - 401: AuthenticationError (invalid API key)
        - 408/504: TimeoutError
        - Connection errors: NetworkError
        - 500/503: APIError
        - Other errors: APIError

        Args:
            method: HTTP method
            url: API endpoint URL
            headers: HTTP headers
            data: Request payload

        Returns:
            Parsed JSON response

        Raises:
            AuthenticationError: Invalid API key
            TimeoutError: Request timeout
            NetworkError: Connection failed
            APIError: Other API errors
        """
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=data,
                timeout=self.timeout
            )

            # Handle HTTP errors
            if response.status_code == 401:
                raise AuthenticationError(
                    f"Invalid API key for Claude: {response.text}"
                )
            elif response.status_code in [408, 504]:
                raise TimeoutError(
                    f"Request timed out: {response.text}"
                )
            elif response.status_code >= 500:
                raise APIError(
                    f"Claude API error ({response.status_code}): {response.text}"
                )
            elif response.status_code != 200:
                raise APIError(
                    f"Claude API error ({response.status_code}): {response.text}"
                )

            return response.json()

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Connection error: {str(e)}")
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request error: {str(e)}")


# =============================================================================
# Ollama Provider Implementation
# =============================================================================

class OllamaProvider(BaseProvider):
    """
    Ollama local API provider implementation.

    Handles request formatting and response normalization for Ollama API.

    API Details:
    - Endpoint: http://localhost:11434/api/generate
    - Authentication: None required
    - Runs locally
    """

    PROVIDER_NAME = "ollama"
    DEFAULT_BASE_URL = "http://localhost:11434/api/generate"

    def __init__(self,
                 model: str,
                 timeout: int = 30,
                 base_url: Optional[str] = None):
        """
        Initialize Ollama provider.

        Args:
            model: Ollama model name (e.g., "llama3.2")
            timeout: Request timeout in seconds
            base_url: Override default API URL
        """
        super().__init__(
            model=model,
            api_key=None,  # Ollama doesn't need API key
            timeout=timeout,
            base_url=base_url or self.DEFAULT_BASE_URL
        )

    def generate(self,
                 prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7,
                 **kwargs) -> Dict[str, Any]:
        """
        Generate text using Ollama API.

        Args:
            prompt: Input text prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Additional Ollama-specific parameters

        Returns:
            Normalized response dictionary

        Raises:
            TimeoutError: Request timed out
            NetworkError: Cannot connect to Ollama
            APIError: Ollama API error
        """
        headers = {
            "content-type": "application/json"
        }

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,  # We want complete response, not streaming
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        # Add any extra kwargs to options
        if kwargs:
            payload["options"].update(kwargs)

        raw_response = self._handle_api_call(
            method="POST",
            url=self.base_url,
            headers=headers,
            data=payload
        )

        return self.normalize_response(raw_response)

    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert Ollama response to normalized format.

        Ollama response structure:
        {
          "response": "...",
          "model": "...",
          "total_duration": 123456,
          "eval_count": 25
        }

        Normalized format:
        {
          "text": "...",
          "provider": "ollama",
          "model": "...",
          "tokens": None (Ollama doesn't provide token counts),
          "metadata": {"duration": ..., ...}
        }

        Args:
            raw_response: Raw Ollama API response

        Returns:
            Normalized response dictionary
        """
        text = raw_response.get("response", "")

        # Ollama doesn't provide input/output token counts
        # So tokens will be None

        return {
            "text": text,
            "provider": self.PROVIDER_NAME,
            "model": raw_response.get("model", self.model),
            "tokens": None,  # Ollama doesn't provide this
            "metadata": {
                "total_duration": raw_response.get("total_duration"),
                "eval_count": raw_response.get("eval_count"),
                "done": raw_response.get("done"),
                "raw_response": raw_response
            }
        }

    def _handle_api_call(self,
                        method: str,
                        url: str,
                        headers: Dict[str, str],
                        data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Ollama API call with error handling.

        Error mapping:
        - Connection errors: NetworkError (Ollama not running)
        - Timeout: TimeoutError
        - 404: APIError (model not found)
        - 500 errors: APIError

        Args:
            method: HTTP method
            url: API endpoint URL
            headers: HTTP headers
            data: Request payload

        Returns:
            Parsed JSON response

        Raises:
            TimeoutError: Request timeout
            NetworkError: Cannot connect to Ollama
            APIError: Ollama API error
        """
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=data,
                timeout=self.timeout
            )

            # Handle HTTP errors
            if response.status_code == 404:
                raise APIError(
                    f"Ollama model not found: {self.model}. "
                    f"Run 'ollama pull {self.model}' first."
                )
            elif response.status_code >= 500:
                raise APIError(
                    f"Ollama API error ({response.status_code}): {response.text}"
                )
            elif response.status_code != 200:
                raise APIError(
                    f"Ollama API error ({response.status_code}): {response.text}"
                )

            return response.json()

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(
                f"Cannot connect to Ollama. Is it running? Error: {str(e)}"
            )
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request error: {str(e)}")


# =============================================================================
# Main LLMWrapper Class
# =============================================================================

class LLMWrapper:
    """
    Unified interface for multiple LLM providers.

    This class provides a consistent API regardless of the underlying provider,
    handling provider creation, configuration loading, and request delegation.

    Usage:
        # With explicit API key
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                            api_key="sk-...")

        # Load API key from config file
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

        # Generate text
        response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
        print(response["text"])

        # Switch providers easily
        wrapper = LLMWrapper(provider="ollama", model="llama3.2")
        response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
    """

    # Supported providers
    SUPPORTED_PROVIDERS = ["claude", "ollama"]

    def __init__(self,
                 provider: str,
                 model: str,
                 api_key: Optional[str] = None,
                 timeout: int = 30,
                 config_path: Optional[str] = None):
        """
        Initialize LLM wrapper.

        Args:
            provider: Provider name ("claude" or "ollama")
            model: Model name (e.g., "claude-sonnet-4-20250514", "llama3.2")
            api_key: API key (optional, will load from config if not provided)
            timeout: Request timeout in seconds
            config_path: Path to api-keys.json (optional, uses default if not provided)

        Raises:
            InvalidProviderError: If provider not supported
            ValueError: If required API key not provided and not in config
        """
        # Validate provider
        if provider not in self.SUPPORTED_PROVIDERS:
            raise InvalidProviderError(
                f"Provider '{provider}' not supported. "
                f"Supported providers: {', '.join(self.SUPPORTED_PROVIDERS)}"
            )

        self.provider_name = provider
        self.model = model
        self.timeout = timeout
        self.config_path = config_path

        # Create provider instance
        self.provider = self._create_provider(provider, model, api_key, timeout)

    def _create_provider(self,
                        provider: str,
                        model: str,
                        api_key: Optional[str],
                        timeout: int) -> BaseProvider:
        """
        Factory method to create appropriate provider instance.

        Args:
            provider: Provider name
            model: Model name
            api_key: API key (optional)
            timeout: Timeout in seconds

        Returns:
            Provider instance (ClaudeProvider or OllamaProvider)

        Raises:
            ValueError: If required API key not available
        """
        if provider == "claude":
            # Load API key from config if not provided
            if not api_key:
                config = self._load_config()
                api_key = config.get("anthropic", {}).get("api_key")

            if not api_key:
                raise ValueError(
                    "Claude requires an API key. Provide via api_key parameter "
                    "or in api-keys.json config file."
                )

            return ClaudeProvider(
                model=model,
                api_key=api_key,
                timeout=timeout
            )

        elif provider == "ollama":
            return OllamaProvider(
                model=model,
                timeout=timeout
            )

        else:
            # Should never reach here due to validation in __init__
            raise InvalidProviderError(f"Unknown provider: {provider}")

    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from api-keys.json.

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file not found
            ValueError: If config file invalid JSON
        """
        # Default config path
        if self.config_path:
            config_path = self.config_path
        else:
            # Look for api-keys.json in project root
            # Navigate from experiments/1.616-llm-api-wrapper/method-2/
            # to spawn-experiments/api-keys.json
            current_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(
                current_dir, "..", "..", "..", "api-keys.json"
            )
            config_path = os.path.abspath(config_path)

        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Config file not found: {config_path}. "
                f"Create api-keys.json or provide api_key parameter."
            )
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {str(e)}")

    def generate(self,
                 prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7,
                 **kwargs) -> Dict[str, Any]:
        """
        Generate text from LLM.

        Args:
            prompt: Input text prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Provider-specific parameters

        Returns:
            Normalized response dictionary with:
            - text: Generated text (str)
            - provider: Provider name (str)
            - model: Model used (str)
            - tokens: Token usage if available (Dict or None)
            - metadata: Provider-specific data (Dict)

        Raises:
            AuthenticationError: Invalid API key
            TimeoutError: Request timed out
            NetworkError: Connection failed
            APIError: Provider API error
        """
        return self.provider.generate(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs
        )


# =============================================================================
# Module exports
# =============================================================================

__all__ = [
    'LLMWrapper',
    'BaseProvider',
    'ClaudeProvider',
    'OllamaProvider',
    'LLMWrapperError',
    'AuthenticationError',
    'TimeoutError',
    'NetworkError',
    'APIError',
    'InvalidProviderError',
]
