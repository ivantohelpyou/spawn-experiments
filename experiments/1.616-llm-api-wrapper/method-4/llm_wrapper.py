"""
LLM API Wrapper - Method 4: Adaptive TDD / Strategic Testing
Risk-Driven Architecture

Features:
- Unified interface for Claude + Ollama
- Robust error handling (HIGH RISK priority)
- Response normalization (HIGH RISK priority)
- Config file loading (HIGH RISK priority)
- Clean provider abstraction (MEDIUM RISK priority)
"""

import json
import requests
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from pathlib import Path


# =============================================================================
# Custom Exceptions (HIGH RISK: Error Handling)
# =============================================================================

class TimeoutError(Exception):
    """Raised when API request times out"""
    pass


class AuthenticationError(Exception):
    """Raised when API authentication fails"""
    pass


class ConnectionError(Exception):
    """Raised when network connection fails"""
    pass


class APIError(Exception):
    """Raised when API returns an error"""
    pass


# =============================================================================
# Configuration Loading (HIGH RISK)
# =============================================================================

def load_api_keys(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load API keys from config file

    Args:
        config_path: Path to config file (optional)

    Returns:
        Config dictionary

    Raises:
        FileNotFoundError: Config file not found
        ValueError: Invalid config format
    """
    if config_path is None:
        # Default path
        config_path = "/home/ivanadamin/spawn-experiments/api-keys.json"

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Config file not found at {config_path}. "
            f"Please provide API key explicitly or ensure config file exists."
        )
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file: {e}")


# =============================================================================
# Provider Abstraction (MEDIUM RISK)
# =============================================================================

class BaseProvider(ABC):
    """
    Base class for LLM providers
    Ensures clean abstraction and consistent interface
    """

    def __init__(self, model: str, api_key: Optional[str] = None, timeout: int = 30):
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 1000,
                temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate response from LLM

        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Normalized response dictionary
        """
        pass

    @abstractmethod
    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize provider-specific response to unified format

        Args:
            raw_response: Raw API response

        Returns:
            Normalized response with:
            - text: Generated text
            - provider: Provider name
            - model: Model name
            - tokens: Token usage (or None)
            - metadata: Provider-specific data
        """
        pass


# =============================================================================
# Claude Provider (HIGH RISK: Error Handling + Normalization)
# =============================================================================

class ClaudeProvider(BaseProvider):
    """
    Anthropic Claude provider
    Handles Claude-specific API calls and response normalization
    """

    def __init__(self, model: str, api_key: Optional[str] = None, timeout: int = 30):
        super().__init__(model, api_key, timeout)

        # Load API key from config if not provided
        if self.api_key is None:
            try:
                config = load_api_keys()
                self.api_key = config["anthropic"]["api_key"]
            except (FileNotFoundError, KeyError) as e:
                raise ValueError(
                    f"API key required for Claude. Please provide api_key parameter "
                    f"or ensure it's in config file at /home/ivanadamin/spawn-experiments/api-keys.json"
                )

        self.base_url = "https://api.anthropic.com/v1/messages"
        self.api_version = "2023-06-01"

    def generate(self, prompt: str, max_tokens: int = 1000,
                temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate response from Claude API

        Implements robust error handling (HIGH RISK priority)
        """
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.api_version,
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

        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                data=json.dumps(payload),
                timeout=self.timeout
            )

            # Error handling (HIGH RISK)
            if response.status_code == 401:
                raise AuthenticationError(
                    f"Authentication failed. Invalid API key. "
                    f"Please check your API key in config file."
                )
            elif response.status_code == 500:
                error_msg = response.json().get("error", {}).get("message", "Unknown error")
                raise APIError(f"API server error (500): {error_msg}")
            elif response.status_code != 200:
                error_msg = response.json().get("error", {}).get("message", "Unknown error")
                raise APIError(f"API error ({response.status_code}): {error_msg}")

            raw_response = response.json()
            return self.normalize_response(raw_response)

        except requests.Timeout as e:
            raise TimeoutError(
                f"Request timed out after {self.timeout} seconds. "
                f"Try increasing timeout or check network connection."
            )
        except requests.exceptions.ConnectionError as e:
            if "Connection refused" in str(e):
                raise ConnectionError(
                    f"Connection refused. API server may be unavailable."
                )
            else:
                raise ConnectionError(
                    f"Network connection failed: {str(e)}"
                )

    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize Claude response format (HIGH RISK priority)

        Claude response format:
        {
            "content": [{"type": "text", "text": "..."}],
            "model": "...",
            "usage": {"input_tokens": X, "output_tokens": Y}
        }
        """
        # Extract text from nested content structure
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

        return {
            "text": text,
            "provider": "claude",
            "model": self.model,
            "tokens": tokens,
            "metadata": raw_response
        }


# =============================================================================
# Ollama Provider (HIGH RISK: Error Handling + Normalization)
# =============================================================================

class OllamaProvider(BaseProvider):
    """
    Ollama provider (local LLM)
    Handles Ollama-specific API calls and response normalization
    """

    def __init__(self, model: str, api_key: Optional[str] = None, timeout: int = 30):
        super().__init__(model, api_key, timeout)
        self.base_url = "http://localhost:11434/api/generate"

    def generate(self, prompt: str, max_tokens: int = 1000,
                temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate response from Ollama API

        Implements robust error handling (HIGH RISK priority)
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        try:
            response = requests.post(
                self.base_url,
                json=payload,
                timeout=self.timeout
            )

            # Error handling (HIGH RISK)
            if response.status_code == 500:
                raise APIError(f"Ollama API error (500): Server error")
            elif response.status_code != 200:
                raise APIError(f"Ollama API error ({response.status_code})")

            raw_response = response.json()
            return self.normalize_response(raw_response)

        except requests.Timeout as e:
            raise TimeoutError(
                f"Request timed out after {self.timeout} seconds. "
                f"Ollama may be processing a large request."
            )
        except requests.exceptions.ConnectionError as e:
            if "Connection refused" in str(e):
                raise ConnectionError(
                    f"Connection refused. Is Ollama running? "
                    f"Start it with: ollama serve"
                )
            else:
                raise ConnectionError(
                    f"Network connection failed: {str(e)}"
                )

    def normalize_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize Ollama response format (HIGH RISK priority)

        Ollama response format:
        {
            "response": "...",
            "model": "...",
            "done": true
        }
        """
        text = raw_response.get("response", "")

        # Ollama doesn't provide token counts
        tokens = None

        return {
            "text": text,
            "provider": "ollama",
            "model": self.model,
            "tokens": tokens,
            "metadata": raw_response
        }


# =============================================================================
# Main Wrapper Class (Unified Interface)
# =============================================================================

class LLMWrapper:
    """
    Unified LLM API wrapper for multiple providers

    Supports:
    - Claude (Anthropic)
    - Ollama (local)

    Features:
    - Unified interface regardless of provider
    - Robust error handling
    - Response normalization
    - Config file loading
    """

    SUPPORTED_PROVIDERS = ["claude", "ollama"]

    def __init__(self, provider: str, model: str,
                 api_key: Optional[str] = None, timeout: int = 30):
        """
        Initialize LLM wrapper

        Args:
            provider: Provider name ("claude" or "ollama")
            model: Model name
            api_key: API key (optional, loads from config if not provided)
            timeout: Request timeout in seconds

        Raises:
            ValueError: Invalid provider name
        """
        # Validate provider (HIGH RISK: Invalid provider)
        if provider not in self.SUPPORTED_PROVIDERS:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Supported providers: {', '.join(self.SUPPORTED_PROVIDERS)}"
            )

        self.provider_name = provider
        self.model = model

        # Initialize provider (MEDIUM RISK: Provider abstraction)
        if provider == "claude":
            self.provider = ClaudeProvider(model, api_key, timeout)
        elif provider == "ollama":
            self.provider = OllamaProvider(model, api_key, timeout)

    def generate(self, prompt: str, max_tokens: int = 1000,
                temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate response from LLM

        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)

        Returns:
            Normalized response dict with:
            - text: Generated text
            - provider: Provider name
            - model: Model used
            - tokens: Token usage (if available)
            - metadata: Provider-specific data

        Raises:
            TimeoutError: Request timed out
            AuthenticationError: Invalid API key
            ConnectionError: Network error
            APIError: Provider API error
        """
        return self.provider.generate(prompt, max_tokens, temperature)


# =============================================================================
# Architecture Summary
# =============================================================================
# Risk-Driven Design:
#
# 1. Custom Exception Hierarchy (HIGH RISK: Error Handling)
#    - TimeoutError, AuthenticationError, ConnectionError, APIError
#    - Clear, actionable error messages
#    - Preserves error context
#
# 2. Configuration Loader (HIGH RISK: Config Loading)
#    - load_api_keys() function
#    - Fallback to explicit parameters
#    - Security-conscious (no keys in error messages)
#
# 3. Provider Abstraction (MEDIUM RISK: Clean Architecture)
#    - BaseProvider abstract class
#    - ClaudeProvider and OllamaProvider implementations
#    - Consistent interface across providers
#
# 4. Response Normalization (HIGH RISK: Data Integrity)
#    - normalize_response() in each provider
#    - Handles different response formats
#    - Preserves all data (text, tokens, metadata)
#
# 5. Robust Error Handling (HIGH RISK: Priority #1)
#    - Timeout handling with clear messages
#    - Authentication errors with actionable advice
#    - Network errors with helpful context
#    - API errors with status codes
#
# Lines of Code: ~400 LOC
# Test Coverage: 15 strategic tests
# Cost: $0.00 (all tests mocked)
# =============================================================================
