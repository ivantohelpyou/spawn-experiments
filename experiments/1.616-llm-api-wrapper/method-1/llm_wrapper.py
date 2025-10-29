"""
LLM API Wrapper - Method 1 (Immediate Implementation)

Simple, straightforward implementation with if/else branching.
Focus on getting it working quickly.
"""

import json
import os
import requests
from typing import Optional, Dict, Any
from pathlib import Path


# Default configuration
DEFAULT_MAX_TOKENS = 1000
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TIMEOUT = 30


# Custom exceptions
class AuthenticationError(Exception):
    """Authentication failed (invalid API key)"""
    pass


class APIError(Exception):
    """API returned an error"""
    pass


class LLMWrapper:
    """
    Unified interface for multiple LLM providers.

    Supports:
    - Claude (Anthropic)
    - Ollama (local)
    """

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT
    ):
        """
        Initialize wrapper for specific provider.

        Args:
            provider: "claude" or "ollama"
            model: Model name (e.g., "claude-sonnet-4-20250514", "llama3.2")
            api_key: API key (optional, loads from config if not provided)
            timeout: Request timeout in seconds

        Raises:
            ValueError: Invalid provider or missing API key
        """
        self.provider = provider.lower()
        self.model = model
        self.timeout = timeout

        # Validate provider
        if self.provider not in ["claude", "ollama"]:
            raise ValueError(f"Invalid provider: {provider}. Supported: claude, ollama")

        # Handle API key
        if api_key:
            self.api_key = api_key
        else:
            # Try to load from config file
            self.api_key = self._load_api_key_from_config()

        # Validate API key for Claude
        if self.provider == "claude" and not self.api_key:
            raise ValueError("Claude provider requires an API key")

    def _load_api_key_from_config(self) -> Optional[str]:
        """Load API key from config file."""
        # Look for api-keys.json in the project root
        config_path = Path("/home/ivanadamin/spawn-experiments/api-keys.json")

        if not config_path.exists():
            return None

        try:
            with open(config_path, "r") as f:
                config = json.load(f)

            if self.provider == "claude":
                return config.get("anthropic", {}).get("api_key")
            elif self.provider == "ollama":
                return None  # Ollama doesn't need a key

        except (json.JSONDecodeError, KeyError, IOError):
            return None

        return None

    def generate(
        self,
        prompt: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE
    ) -> Dict[str, Any]:
        """
        Generate response from LLM.

        Args:
            prompt: User prompt (string)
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
            ValueError: Invalid provider
            TimeoutError: Request timed out
            AuthenticationError: Invalid API key
            ConnectionError: Network error
            APIError: Provider API error
        """
        if self.provider == "claude":
            return self._generate_claude(prompt, max_tokens, temperature)
        elif self.provider == "ollama":
            return self._generate_ollama(prompt, max_tokens, temperature)
        else:
            raise ValueError(f"Invalid provider: {self.provider}")

    def _generate_claude(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float
    ) -> Dict[str, Any]:
        """Generate response from Claude API."""
        url = "https://api.anthropic.com/v1/messages"

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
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
                url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )

            # Check for authentication errors
            if response.status_code == 401:
                raise AuthenticationError("Invalid API key for Claude")

            # Check for API errors
            if response.status_code >= 500:
                raise APIError(f"Claude API error: {response.status_code}")

            if response.status_code >= 400:
                raise APIError(f"Claude API error: {response.status_code} - {response.text}")

            # Parse response
            data = response.json()

            # Normalize response
            return self._normalize_claude_response(data)

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout} seconds")
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Failed to connect to Claude API: {e}")
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request failed: {e}")

    def _generate_ollama(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float
    ) -> Dict[str, Any]:
        """Generate response from Ollama API."""
        url = "http://localhost:11434/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }

        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )

            # Check for API errors
            if response.status_code >= 500:
                raise APIError(f"Ollama API error: {response.status_code}")

            if response.status_code >= 400:
                raise APIError(f"Ollama API error: {response.status_code} - {response.text}")

            # Parse response
            data = response.json()

            # Normalize response
            return self._normalize_ollama_response(data)

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout} seconds")
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Failed to connect to Ollama API: {e}")
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request failed: {e}")

    def _normalize_claude_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Claude API response to standard format."""
        # Extract text from content array
        text = ""
        if "content" in raw_response:
            for content_block in raw_response["content"]:
                if content_block.get("type") == "text":
                    text += content_block.get("text", "")

        # Extract token usage
        tokens = None
        if "usage" in raw_response:
            tokens = {
                "input": raw_response["usage"].get("input_tokens"),
                "output": raw_response["usage"].get("output_tokens")
            }

        return {
            "text": text,
            "provider": self.provider,
            "model": self.model,
            "tokens": tokens,
            "metadata": {
                "id": raw_response.get("id"),
                "stop_reason": raw_response.get("stop_reason"),
                "raw_response": raw_response
            }
        }

    def _normalize_ollama_response(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Ollama API response to standard format."""
        text = raw_response.get("response", "")

        return {
            "text": text,
            "provider": self.provider,
            "model": self.model,
            "tokens": None,  # Ollama doesn't provide token counts
            "metadata": {
                "total_duration": raw_response.get("total_duration"),
                "load_duration": raw_response.get("load_duration"),
                "prompt_eval_count": raw_response.get("prompt_eval_count"),
                "eval_count": raw_response.get("eval_count"),
                "raw_response": raw_response
            }
        }
