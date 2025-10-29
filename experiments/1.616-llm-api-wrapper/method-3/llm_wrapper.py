"""
LLM API Wrapper - Method 3 (Classic TDD Implementation)
Written AFTER tests to make them pass (GREEN phase)

Provides unified interface for multiple LLM providers:
- Claude (Anthropic)
- Ollama (local)
"""

import json
import os
import requests
from typing import Optional, Dict, Any


# Constants
DEFAULT_MAX_TOKENS = 1000
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TIMEOUT = 30

CONFIG_PATH = "/home/ivanadamin/spawn-experiments/api-keys.json"


# Custom Exceptions
class AuthenticationError(Exception):
    """Raised when API authentication fails"""
    pass


class APIError(Exception):
    """Raised when API returns an error status"""
    pass


# Main Wrapper Class
class LLMWrapper:
    """
    Unified interface for multiple LLM providers.

    Supports:
    - Claude (Anthropic API)
    - Ollama (local API)

    Usage:
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
        response = wrapper.generate("What is 2+2?", max_tokens=100)
    """

    VALID_PROVIDERS = ["claude", "ollama"]

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT
    ):
        """
        Initialize LLM wrapper for a specific provider.

        Args:
            provider: Provider name ("claude" or "ollama")
            model: Model identifier
            api_key: API key (optional for Claude, not needed for Ollama)
            timeout: Request timeout in seconds

        Raises:
            ValueError: If provider is invalid or API key is missing for Claude
        """
        # Validate provider
        if provider not in self.VALID_PROVIDERS:
            raise ValueError(f"Invalid provider: {provider}. Must be one of {self.VALID_PROVIDERS}")

        self.provider = provider
        self.model = model
        self.timeout = timeout

        # Handle API key
        if provider == "claude":
            if api_key is None:
                # Try to load from config file
                api_key = self._load_api_key_from_config()
                if api_key is None:
                    raise ValueError("API key required for Claude provider")
            self.api_key = api_key
        else:
            # Ollama doesn't need an API key
            self.api_key = None

    def _load_api_key_from_config(self) -> Optional[str]:
        """
        Load API key from config file.

        Returns:
            API key string or None if not found
        """
        if not os.path.exists(CONFIG_PATH):
            return None

        try:
            with open(CONFIG_PATH, 'r') as f:
                config = json.load(f)
                return config.get("anthropic", {}).get("api_key")
        except (json.JSONDecodeError, IOError):
            return None

    def generate(
        self,
        prompt: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE
    ) -> Dict[str, Any]:
        """
        Generate text response from LLM.

        Args:
            prompt: Input prompt text
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)

        Returns:
            Normalized response dict with:
            - text: Generated text
            - provider: Provider name
            - model: Model used
            - tokens: Token usage dict (input/output)
            - metadata: Provider-specific extras

        Raises:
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
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _generate_claude(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float
    ) -> Dict[str, Any]:
        """
        Generate response using Claude API.

        Args:
            prompt: Input prompt
            max_tokens: Max tokens
            temperature: Temperature

        Returns:
            Normalized response dict
        """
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
                data=json.dumps(payload),
                timeout=self.timeout
            )

            # Handle HTTP errors
            if response.status_code == 401:
                raise AuthenticationError("Invalid API key or authentication failed")
            elif response.status_code >= 500:
                raise APIError(f"API error: {response.status_code} - Server error")
            elif response.status_code != 200:
                raise APIError(f"API error: {response.status_code}")

            response_data = response.json()
            return self._normalize_claude_response(response_data)

        except requests.Timeout:
            raise TimeoutError("Request timed out")
        except requests.ConnectionError as e:
            raise ConnectionError(f"Network error: {str(e)}")

    def _generate_ollama(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float
    ) -> Dict[str, Any]:
        """
        Generate response using Ollama API.

        Args:
            prompt: Input prompt
            max_tokens: Max tokens
            temperature: Temperature

        Returns:
            Normalized response dict
        """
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

            # Handle HTTP errors
            if response.status_code >= 500:
                raise APIError(f"API error: {response.status_code} - Server error")
            elif response.status_code != 200:
                raise APIError(f"API error: {response.status_code}")

            response_data = response.json()
            return self._normalize_ollama_response(response_data)

        except requests.Timeout:
            raise TimeoutError("Request timed out")
        except requests.ConnectionError as e:
            raise ConnectionError(f"Network error: {str(e)}")

    def _normalize_claude_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize Claude API response to standard format.

        Args:
            response: Raw Claude API response

        Returns:
            Normalized response dict
        """
        # Extract text from content array
        text = ""
        if "content" in response and len(response["content"]) > 0:
            text = response["content"][0].get("text", "")

        # Extract token usage
        usage = response.get("usage", {})
        tokens = {
            "input": usage.get("input_tokens", 0),
            "output": usage.get("output_tokens", 0)
        }

        return {
            "text": text,
            "provider": self.provider,
            "model": self.model,
            "tokens": tokens,
            "metadata": {
                "id": response.get("id"),
                "type": response.get("type"),
                "role": response.get("role")
            }
        }

    def _normalize_ollama_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize Ollama API response to standard format.

        Args:
            response: Raw Ollama API response

        Returns:
            Normalized response dict
        """
        # Extract text
        text = response.get("response", "")

        # Extract token counts (Ollama provides these)
        tokens = {
            "input": response.get("prompt_eval_count", 0),
            "output": response.get("eval_count", 0)
        }

        return {
            "text": text,
            "provider": self.provider,
            "model": self.model,
            "tokens": tokens,
            "metadata": {
                "created_at": response.get("created_at"),
                "done": response.get("done"),
                "total_duration": response.get("total_duration"),
                "load_duration": response.get("load_duration")
            }
        }
