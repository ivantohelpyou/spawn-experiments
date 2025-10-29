# LLM API Wrapper - Comprehensive Specification

**Date**: 2025-10-28
**Method**: Method 2 (Specification-Driven Development)
**Experiment**: 1.616

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Class Specifications](#class-specifications)
4. [Error Handling](#error-handling)
5. [Response Normalization](#response-normalization)
6. [Configuration Management](#configuration-management)
7. [API Endpoints](#api-endpoints)
8. [Testing Strategy](#testing-strategy)
9. [Implementation Plan](#implementation-plan)

---

## 1. Overview

### 1.1 Purpose

Build a unified Python wrapper for multiple LLM API providers that:
- Abstracts away provider-specific implementation details
- Provides a consistent interface regardless of provider
- Handles errors comprehensively
- Normalizes responses into a common format
- Manages configuration and API keys

### 1.2 Providers Supported

1. **Anthropic Claude** (API-based, requires key)
2. **Ollama** (Local, no key required)

### 1.3 Design Principles

- **Abstraction**: Use abstract base class for provider independence
- **Normalization**: Convert all responses to unified format
- **Error Handling**: Custom exception hierarchy for all error types
- **Configuration**: Centralized config loading from api-keys.json
- **Testability**: Design for easy mocking and testing
- **Extensibility**: Easy to add new providers

### 1.4 Out of Scope

- Prompt engineering or validation
- Response content parsing (JSON extraction, etc.)
- Rate limiting and retry logic (nice-to-have)
- Streaming support
- Caching

---

## 2. Architecture

### 2.1 Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        LLMWrapper                           │
│  - Factory pattern for provider creation                    │
│  - Delegates to provider instances                          │
│  - Loads configuration                                      │
└───────────────┬─────────────────────────────────────────────┘
                │
                │ creates
                ▼
┌───────────────────────────────────────────────────────────┐
│                   BaseProvider (ABC)                       │
│  + generate(prompt, **kwargs) -> Dict                     │
│  + normalize_response(raw: Dict) -> Dict                  │
│  + _handle_api_call() -> Dict                             │
└─────────────────┬──────────────────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
┌──────────────────┐  ┌──────────────────┐
│ ClaudeProvider   │  │ OllamaProvider   │
│  - API key auth  │  │  - No auth       │
│  - HTTP API      │  │  - HTTP API      │
│  - Token usage   │  │  - No tokens     │
└──────────────────┘  └──────────────────┘

┌──────────────────────────────────────────────────────────┐
│              Custom Exception Hierarchy                   │
│  LLMWrapperError                                         │
│    ├── AuthenticationError                               │
│    ├── TimeoutError                                      │
│    ├── NetworkError                                      │
│    ├── APIError                                          │
│    └── InvalidProviderError                              │
└──────────────────────────────────────────────────────────┘
```

### 2.2 Design Patterns

1. **Abstract Factory Pattern**: LLMWrapper creates appropriate provider
2. **Strategy Pattern**: BaseProvider defines interface, providers implement
3. **Template Method**: Common API call flow in BaseProvider
4. **Dependency Injection**: Provider instance injected into LLMWrapper

### 2.3 Data Flow

```
User Code
    │
    ▼
LLMWrapper.generate(prompt, **kwargs)
    │
    ▼
provider.generate(prompt, **kwargs)
    │
    ├─► _handle_api_call() ──► HTTP Request ──► Provider API
    │                              │
    │                              ▼
    │                         Raw Response
    │                              │
    └─► normalize_response(raw) ◄─┘
              │
              ▼
        Normalized Dict
              │
              ▼
          User Code
```

---

## 3. Class Specifications

### 3.1 BaseProvider (Abstract Base Class)

**Purpose**: Define common interface for all LLM providers

**File**: `llm_wrapper.py`

**Class Definition**:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseProvider(ABC):
    """
    Abstract base class for LLM providers.

    All providers must implement:
    - generate(): Main API call method
    - normalize_response(): Convert provider-specific response to unified format
    - _handle_api_call(): Execute HTTP request with error handling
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
```

**Design Decisions**:
- Abstract methods enforce implementation in subclasses
- Common initialization in `__init__` reduces code duplication
- `_handle_api_call` provides template for HTTP error handling
- Type hints for all parameters and returns

---

### 3.2 ClaudeProvider

**Purpose**: Implement Anthropic Claude API integration

**Inherits**: BaseProvider

**Claude API Details**:
- **Endpoint**: `https://api.anthropic.com/v1/messages`
- **Authentication**: `x-api-key` header
- **API Version**: `anthropic-version: 2023-06-01` header
- **Request Format**:
  ```json
  {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1000,
    "temperature": 0.7,
    "messages": [
      {"role": "user", "content": "prompt text"}
    ]
  }
  ```
- **Response Format**:
  ```json
  {
    "id": "msg_01...",
    "type": "message",
    "role": "assistant",
    "content": [
      {"type": "text", "text": "response text"}
    ],
    "model": "claude-sonnet-4-20250514",
    "usage": {
      "input_tokens": 10,
      "output_tokens": 25
    }
  }
  ```

**Class Definition**:

```python
class ClaudeProvider(BaseProvider):
    """
    Anthropic Claude API provider implementation.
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

        Implementation:
        1. Build request headers with API key and version
        2. Build request payload with messages format
        3. Call _handle_api_call() to execute request
        4. Normalize response and return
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
        """
        import requests
        import json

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
```

---

### 3.3 OllamaProvider

**Purpose**: Implement Ollama local API integration

**Inherits**: BaseProvider

**Ollama API Details**:
- **Endpoint**: `http://localhost:11434/api/generate`
- **Authentication**: None required
- **Request Format**:
  ```json
  {
    "model": "llama3.2",
    "prompt": "prompt text",
    "stream": false,
    "options": {
      "temperature": 0.7,
      "num_predict": 1000
    }
  }
  ```
- **Response Format**:
  ```json
  {
    "model": "llama3.2",
    "response": "response text",
    "done": true,
    "total_duration": 123456,
    "eval_count": 25
  }
  ```

**Class Definition**:

```python
class OllamaProvider(BaseProvider):
    """
    Ollama local API provider implementation.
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

        Implementation:
        1. Build request headers (minimal)
        2. Build request payload with Ollama format
        3. Call _handle_api_call() to execute request
        4. Normalize response and return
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
        - 500 errors: APIError
        """
        import requests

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
```

---

### 3.4 LLMWrapper

**Purpose**: Main facade class that users interact with

**File**: `llm_wrapper.py`

**Class Definition**:

```python
class LLMWrapper:
    """
    Unified interface for multiple LLM providers.

    Usage:
        # With explicit API key
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514",
                            api_key="sk-...")

        # Load API key from config file
        wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

        # Generate text
        response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
        print(response["text"])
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
        import json
        import os

        # Default config path
        if self.config_path:
            config_path = self.config_path
        else:
            # Look for api-keys.json in project root
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up to experiments dir, then to root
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
```

---

## 4. Error Handling

### 4.1 Exception Hierarchy

**Purpose**: Custom exceptions for specific error scenarios

**Base Exception**:

```python
class LLMWrapperError(Exception):
    """
    Base exception for all LLM wrapper errors.

    All custom exceptions inherit from this.
    """
    pass
```

**Specific Exceptions**:

```python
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
```

### 4.2 Error Handling Strategy

**In _handle_api_call()**:

1. **Try-Except Block**: Wrap requests.request()
2. **HTTP Status Codes**:
   - 401 → AuthenticationError
   - 408, 504 → TimeoutError
   - 500, 503 → APIError
   - 404 → APIError (model not found)
   - Other non-200 → APIError
3. **Request Exceptions**:
   - requests.exceptions.Timeout → TimeoutError
   - requests.exceptions.ConnectionError → NetworkError
   - Other RequestException → APIError

**In LLMWrapper.__init__()**:

1. **Provider Validation**: Check if provider in SUPPORTED_PROVIDERS
2. **API Key Validation**: Ensure Claude has API key (from param or config)

**Error Messages**:
- Include context (provider, model, status code)
- Suggest solutions where possible
- Include original error message

---

## 5. Response Normalization

### 5.1 Normalized Response Schema

**Purpose**: Consistent response format regardless of provider

**Schema**:

```python
{
    "text": str,              # Generated text
    "provider": str,          # Provider name ("claude", "ollama")
    "model": str,             # Model used
    "tokens": Optional[Dict], # Token usage (None for Ollama)
    "metadata": Dict          # Provider-specific extras
}
```

**Token Format** (when available):

```python
{
    "input": int,   # Input tokens consumed
    "output": int   # Output tokens generated
}
```

### 5.2 Provider-Specific Normalization

**Claude Normalization**:

```python
# Raw Claude response:
{
    "id": "msg_01XYZ",
    "content": [{"type": "text", "text": "The answer is 4."}],
    "model": "claude-sonnet-4-20250514",
    "usage": {"input_tokens": 10, "output_tokens": 5},
    "role": "assistant",
    "stop_reason": "end_turn"
}

# Normalized:
{
    "text": "The answer is 4.",
    "provider": "claude",
    "model": "claude-sonnet-4-20250514",
    "tokens": {"input": 10, "output": 5},
    "metadata": {
        "id": "msg_01XYZ",
        "role": "assistant",
        "stop_reason": "end_turn",
        "raw_response": {...}
    }
}
```

**Ollama Normalization**:

```python
# Raw Ollama response:
{
    "model": "llama3.2",
    "response": "The answer is 4.",
    "done": true,
    "total_duration": 234567890,
    "eval_count": 5
}

# Normalized:
{
    "text": "The answer is 4.",
    "provider": "ollama",
    "model": "llama3.2",
    "tokens": None,  # Ollama doesn't provide token counts
    "metadata": {
        "total_duration": 234567890,
        "eval_count": 5,
        "done": true,
        "raw_response": {...}
    }
}
```

### 5.3 Edge Cases

**Empty Response**:
- text = "" (empty string, not None)
- tokens = None if not provided
- metadata includes raw_response for debugging

**Missing Fields**:
- Use .get() with defaults
- Never crash on missing optional fields
- Log warnings for unexpected structure

---

## 6. Configuration Management

### 6.1 Config File Format

**File**: `api-keys.json` (in project root)

**Structure**:

```json
{
    "anthropic": {
        "api_key": "sk-ant-...",
        "default_model": "claude-sonnet-4-20250514",
        "api_version": "2023-06-01",
        "base_url": "https://api.anthropic.com/v1/messages"
    },
    "ollama": {
        "api_key": null,
        "default_model": "llama3.2",
        "base_url": "http://localhost:11434"
    }
}
```

### 6.2 Config Loading Logic

**Priority Order**:

1. **Explicit parameter**: `api_key` parameter in constructor
2. **Config file**: Load from api-keys.json
3. **Error**: Raise ValueError if not found

**Implementation**:

```python
def _load_config(self) -> Dict[str, Any]:
    """
    Load from config_path if provided, else default location.

    Default location: ../../../api-keys.json (relative to llm_wrapper.py)
    """
    # Determine path
    if self.config_path:
        config_path = self.config_path
    else:
        # Navigate from experiments/1.616-llm-api-wrapper/method-2/
        # to spawn-experiments/api-keys.json
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, "..", "..", "..", "api-keys.json")
        config_path = os.path.abspath(config_path)

    # Load and parse
    with open(config_path, 'r') as f:
        return json.load(f)
```

### 6.3 Configuration Usage

**In LLMWrapper._create_provider()**:

```python
if provider == "claude":
    if not api_key:
        config = self._load_config()
        api_key = config.get("anthropic", {}).get("api_key")

    if not api_key:
        raise ValueError("Claude requires API key")
```

---

## 7. API Endpoints

### 7.1 Claude API

**Endpoint**: `https://api.anthropic.com/v1/messages`

**Method**: POST

**Headers**:
```python
{
    "x-api-key": "sk-ant-...",
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}
```

**Request Body**:
```json
{
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1000,
    "temperature": 0.7,
    "messages": [
        {"role": "user", "content": "What is 2+2?"}
    ]
}
```

**Response** (200 OK):
```json
{
    "id": "msg_01...",
    "type": "message",
    "role": "assistant",
    "content": [
        {"type": "text", "text": "2+2 equals 4."}
    ],
    "model": "claude-sonnet-4-20250514",
    "stop_reason": "end_turn",
    "usage": {
        "input_tokens": 10,
        "output_tokens": 6
    }
}
```

**Error Response** (401):
```json
{
    "type": "error",
    "error": {
        "type": "authentication_error",
        "message": "invalid x-api-key"
    }
}
```

### 7.2 Ollama API

**Endpoint**: `http://localhost:11434/api/generate`

**Method**: POST

**Headers**:
```python
{
    "content-type": "application/json"
}
```

**Request Body**:
```json
{
    "model": "llama3.2",
    "prompt": "What is 2+2?",
    "stream": false,
    "options": {
        "temperature": 0.7,
        "num_predict": 1000
    }
}
```

**Response** (200 OK):
```json
{
    "model": "llama3.2",
    "created_at": "2025-10-28T...",
    "response": "2 + 2 = 4",
    "done": true,
    "total_duration": 234567890,
    "load_duration": 12345,
    "eval_count": 5,
    "eval_duration": 123456
}
```

**Error Response** (404):
```json
{
    "error": "model 'llama3.2' not found"
}
```

---

## 8. Testing Strategy

### 8.1 Test Categories

**Total Tests**: 15

1. **Unit Tests (Mocked)**: 12 tests
   - Provider creation
   - Response normalization
   - Error handling
   - Config loading

2. **Integration Tests (Real API)**: 3 tests
   - Claude end-to-end
   - Ollama end-to-end
   - Config file loading

### 8.2 Mocking Strategy

**Use `unittest.mock.patch`**:

```python
from unittest.mock import patch, Mock
import pytest

@patch('requests.request')
def test_claude_basic_call(mock_request):
    """Test Claude API call with mocked response."""
    # Mock response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": "msg_test",
        "content": [{"type": "text", "text": "4"}],
        "model": "claude-sonnet-4-20250514",
        "usage": {"input_tokens": 10, "output_tokens": 1}
    }
    mock_request.return_value = mock_response

    # Test
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test-key")
    response = wrapper.generate("What is 2+2?")

    # Assertions
    assert response["text"] == "4"
    assert response["provider"] == "claude"
    assert response["tokens"]["input"] == 10
```

### 8.3 Test Cases Specification

**TC1: Claude basic call (mocked)**
- Setup: Mock requests.request to return valid Claude response
- Action: Create ClaudeProvider, call generate()
- Assert: Normalized response has correct text, provider, tokens

**TC2: Ollama basic call (mocked)**
- Setup: Mock requests.request to return valid Ollama response
- Action: Create OllamaProvider, call generate()
- Assert: Normalized response has correct text, provider, tokens=None

**TC3: Provider switching (mocked)**
- Setup: Mock both Claude and Ollama responses
- Action: Create two wrappers, call both
- Assert: Each returns provider-specific normalized response

**TC4: Model parameter (mocked)**
- Setup: Mock response with specific model name
- Action: Create wrapper with custom model
- Assert: Model name in normalized response matches

**TC5: Response normalization - Claude (unit test)**
- Setup: Create ClaudeProvider instance
- Action: Call normalize_response() with raw Claude response
- Assert: All fields correctly mapped to normalized format

**TC6: Response normalization - Ollama (unit test)**
- Setup: Create OllamaProvider instance
- Action: Call normalize_response() with raw Ollama response
- Assert: All fields correctly mapped, tokens=None

**TC7: Invalid provider (no mock needed)**
- Setup: None
- Action: Try to create LLMWrapper with "invalid" provider
- Assert: Raises InvalidProviderError

**TC8: Timeout error (mocked)**
- Setup: Mock requests.request to raise Timeout exception
- Action: Call generate()
- Assert: Raises TimeoutError with appropriate message

**TC9: Authentication error (mocked)**
- Setup: Mock requests.request to return 401 status
- Action: Call generate() with Claude
- Assert: Raises AuthenticationError

**TC10: Network error (mocked)**
- Setup: Mock requests.request to raise ConnectionError
- Action: Call generate()
- Assert: Raises NetworkError

**TC11: API error 500 (mocked)**
- Setup: Mock requests.request to return 500 status
- Action: Call generate()
- Assert: Raises APIError

**TC12: Missing API key (no mock needed)**
- Setup: Mock _load_config to return empty dict
- Action: Try to create Claude wrapper without api_key
- Assert: Raises ValueError

**TC13: Claude end-to-end (REAL API)**
- Setup: Load real API key from config
- Action: Create wrapper, call generate() with tiny prompt
- Assert: Returns valid response with text
- Cost: ~$0.003

**TC14: Ollama end-to-end (REAL API)**
- Setup: None (Ollama local)
- Action: Create wrapper, call generate() with tiny prompt
- Assert: Returns valid response with text
- Cost: $0 (local)

**TC15: Config file loading (REAL API)**
- Setup: Don't pass api_key parameter
- Action: Create Claude wrapper, call generate()
- Assert: Loads key from config, returns valid response
- Cost: ~$0.003

### 8.4 Test File Structure

**File**: `test_llm_wrapper.py`

```python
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

class TestProviderBasics:
    """Test basic provider functionality (mocked)."""

    @patch('requests.request')
    def test_claude_basic_call(self, mock_request):
        """TC1: Claude basic call"""
        pass

    @patch('requests.request')
    def test_ollama_basic_call(self, mock_request):
        """TC2: Ollama basic call"""
        pass

    # ... more tests


class TestResponseNormalization:
    """Test response normalization (unit tests)."""

    def test_claude_normalization(self):
        """TC5: Claude response normalization"""
        pass

    def test_ollama_normalization(self):
        """TC6: Ollama response normalization"""
        pass


class TestErrorHandling:
    """Test error scenarios (mocked)."""

    def test_invalid_provider(self):
        """TC7: Invalid provider"""
        pass

    @patch('requests.request')
    def test_timeout_error(self, mock_request):
        """TC8: Timeout error"""
        pass

    # ... more error tests


class TestIntegration:
    """Integration tests with real APIs."""

    @pytest.mark.integration
    def test_claude_end_to_end(self):
        """TC13: Claude real API call"""
        pass

    @pytest.mark.integration
    def test_ollama_end_to_end(self):
        """TC14: Ollama real API call"""
        pass

    @pytest.mark.integration
    def test_config_loading(self):
        """TC15: Config file loading"""
        pass
```

### 8.5 Running Tests

**All tests**:
```bash
pytest test_llm_wrapper.py -v
```

**Mocked tests only** (fast, $0):
```bash
pytest test_llm_wrapper.py -v -m "not integration"
```

**Integration tests only** (slow, costs money):
```bash
pytest test_llm_wrapper.py -v -m integration
```

---

## 9. Implementation Plan

### 9.1 Phase 1: Write This Specification (20-25 min)

**Tasks**:
1. Define architecture and design patterns
2. Specify all classes and methods
3. Document error hierarchy
4. Define response normalization schema
5. Plan configuration management
6. Specify all test cases

**Deliverable**: This document (SPECIFICATION.md)

**Success Criteria**:
- All classes fully specified
- All methods documented with signatures
- All error scenarios identified
- All test cases planned

### 9.2 Phase 2: Implementation (25-30 min)

**Step 1: Create exception hierarchy** (2 min)
- Define all exception classes
- Test with simple raises

**Step 2: Implement BaseProvider** (3 min)
- Define abstract methods
- Common __init__ logic

**Step 3: Implement ClaudeProvider** (8 min)
- __init__ with API key validation
- generate() with request building
- normalize_response() for Claude format
- _handle_api_call() with error mapping

**Step 4: Implement OllamaProvider** (6 min)
- __init__ without API key
- generate() with Ollama format
- normalize_response() for Ollama format
- _handle_api_call() with error mapping

**Step 5: Implement LLMWrapper** (5 min)
- __init__ with provider validation
- _create_provider() factory method
- _load_config() for API keys
- generate() delegation

**Step 6: Write tests** (10-12 min)
- Mocked tests first (12 tests)
- Integration tests last (3 tests)

**Step 7: Create demo.py** (2 min)
- Show both providers
- Demonstrate error handling
- Show config loading

**Step 8: Write README.md** (2 min)
- Installation instructions
- Usage examples
- API documentation

### 9.3 File Structure

```
method-2/
├── SPECIFICATION.md         (this file, ~800 LOC)
├── llm_wrapper.py          (~500 LOC)
├── test_llm_wrapper.py     (~400 LOC)
├── demo.py                 (~100 LOC)
└── README.md               (~150 LOC)
```

---

## 10. Implementation Details

### 10.1 Dependencies

**Required Packages**:
```bash
pip install anthropic requests pytest pytest-mock
```

**Import Structure**:
```python
# llm_wrapper.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import requests
import json
import os
```

### 10.2 Constants

```python
# Default values
DEFAULT_MAX_TOKENS = 1000
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TIMEOUT = 30

# Provider names
PROVIDER_CLAUDE = "claude"
PROVIDER_OLLAMA = "ollama"

# API versions
CLAUDE_API_VERSION = "2023-06-01"
```

### 10.3 Type Hints

Use type hints throughout:
- Function parameters: `def generate(self, prompt: str, ...) -> Dict[str, Any]:`
- Optional parameters: `Optional[str]`
- Return types: `-> Dict[str, Any]`
- Exceptions: Document in docstrings

---

## 11. Success Metrics

**Quantitative**:
- 15/15 tests passing
- ~500 LOC for implementation
- ~400 LOC for tests
- < $0.01 total API cost
- All providers working

**Qualitative**:
- Clean abstraction (BaseProvider pattern)
- Comprehensive error handling
- Good documentation
- Easy to extend (add new providers)
- Follows SOLID principles

---

## 12. Edge Cases and Considerations

### 12.1 Edge Cases to Handle

**Empty prompt**:
- Allow empty string (provider may handle it)
- Don't validate prompt content

**Very long prompt**:
- Let provider handle token limits
- Provider will return error if too long

**Invalid temperature**:
- Pass through to provider
- Let provider validate

**Missing model**:
- Ollama: 404 error → APIError
- Claude: API will return error

**Network timeout**:
- Use requests timeout parameter
- Catch Timeout exception

**Partial response**:
- Handle incomplete JSON
- Include in error message

### 12.2 Not Handling (Out of Scope)

- Retry logic
- Rate limiting
- Response streaming
- Async/await support
- Caching
- Prompt validation
- Token counting before API call

---

## 13. Code Quality Guidelines

### 13.1 Coding Standards

- **PEP 8**: Follow Python style guide
- **Docstrings**: All classes and public methods
- **Type Hints**: All function signatures
- **Error Messages**: Clear, actionable
- **Comments**: Explain why, not what

### 13.2 Documentation Requirements

**Class docstrings**:
```python
class ClaudeProvider(BaseProvider):
    """
    Anthropic Claude API provider implementation.

    Handles authentication, request formatting, and response
    normalization for Claude API.
    """
```

**Method docstrings**:
```python
def generate(self, prompt: str, ...) -> Dict[str, Any]:
    """
    Generate text using Claude API.

    Args:
        prompt: Input text prompt
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature (0.0-1.0)

    Returns:
        Normalized response dictionary

    Raises:
        AuthenticationError: Invalid API key
        TimeoutError: Request timed out
    """
```

### 13.3 Testing Standards

- **AAA Pattern**: Arrange, Act, Assert
- **One assertion per test**: Where possible
- **Descriptive names**: test_claude_basic_call_returns_normalized_response
- **Mock external calls**: Don't hit real APIs in unit tests
- **Integration tests marked**: Use @pytest.mark.integration

---

## 14. Appendix

### 14.1 Sample Usage

**Basic usage**:
```python
from llm_wrapper import LLMWrapper

# Claude
wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="sk-...")
response = wrapper.generate("What is 2+2?")
print(response["text"])

# Ollama
wrapper = LLMWrapper("ollama", "llama3.2")
response = wrapper.generate("What is 2+2?")
print(response["text"])
```

**With config file**:
```python
# API key loaded automatically
wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
response = wrapper.generate("What is 2+2?")
```

**Error handling**:
```python
from llm_wrapper import LLMWrapper, AuthenticationError, TimeoutError

try:
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
    response = wrapper.generate("What is 2+2?", timeout=5)
except AuthenticationError:
    print("Invalid API key")
except TimeoutError:
    print("Request timed out")
```

### 14.2 Extensibility

**Adding new provider**:

1. Create new provider class inheriting BaseProvider
2. Implement generate(), normalize_response(), _handle_api_call()
3. Add provider to SUPPORTED_PROVIDERS in LLMWrapper
4. Add case in _create_provider() factory method
5. Add config entry in api-keys.json
6. Write tests

**Example**:
```python
class GPTProvider(BaseProvider):
    PROVIDER_NAME = "openai"
    DEFAULT_BASE_URL = "https://api.openai.com/v1/chat/completions"

    def generate(self, prompt, **kwargs):
        # Implementation
        pass

    def normalize_response(self, raw):
        # Implementation
        pass

    def _handle_api_call(self, method, url, headers, data):
        # Implementation
        pass
```

---

**END OF SPECIFICATION**

This specification provides complete design for implementing the LLM API wrapper.
All implementation should follow this specification exactly.

Total sections: 14
Estimated specification length: ~800 lines
