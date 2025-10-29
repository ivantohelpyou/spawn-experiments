# Task Specification: LLM API Wrapper

**Experiment**: 1.616
**Date**: 2025-10-27
**Providers**: Claude (Anthropic) + Ollama (2 providers)
**Cost Control**: Mocked tests + minimal real API calls (<$0.50)

---

## Problem Statement

Build a Python LLM API wrapper that provides a unified interface for multiple LLM providers.

**Key Point**: Wrapper handles API mechanics ONLY, NOT prompt engineering!

**Scope**: Infrastructure layer, not application logic

---

## Core Requirements

### 1. Unified Interface

**Single API** regardless of provider:
```python
wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)

# Switch providers easily
wrapper = LLMWrapper(provider="ollama", model="llama3.2")
response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
```

---

### 2. Provider Support

**Required Providers** (2):
1. **Anthropic Claude** (API key from api-keys.json)
2. **Ollama** (local, no key)

**Features per Provider**:
- Authentication (API key for Claude, none for Ollama)
- API call handling
- Response parsing
- Error handling

---

### 3. Error Handling

**Required Error Scenarios**:
- Timeout (30s default)
- Authentication error (invalid API key)
- Network error (connection failed)
- API error (500, 503)
- Invalid provider name

**Nice-to-have** (if time):
- Rate limit (429) with retry
- Exponential backoff

---

### 4. Response Normalization

**Problem**: Different providers return different formats

**Claude Response**:
```json
{
  "id": "msg_xxx",
  "content": [{"type": "text", "text": "The answer is 4."}],
  "usage": {"input_tokens": 10, "output_tokens": 5}
}
```

**Ollama Response**:
```json
{
  "response": "The answer is 4.",
  "total_duration": 123456
}
```

**Normalized Output** (what wrapper returns):
```python
{
    "text": "The answer is 4.",
    "provider": "claude",
    "model": "claude-sonnet-4-20250514",
    "tokens": {"input": 10, "output": 5},  # None for Ollama
    "metadata": {...}  # Provider-specific extras
}
```

---

### 5. Configuration

**API Key Loading** (from file):
```python
# Load from /home/ivanadamin/spawn-experiments/api-keys.json
import json
with open("api-keys.json") as f:
    config = json.load(f)

claude_key = config["anthropic"]["api_key"]
```

**Default Parameters**:
```python
DEFAULT_MAX_TOKENS = 1000
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TIMEOUT = 30
```

---

## API Design

### Core Class

```python
class LLMWrapper:
    def __init__(self,
                 provider: str,
                 model: str,
                 api_key: Optional[str] = None,
                 timeout: int = 30):
        """
        Initialize wrapper for specific provider.

        Args:
            provider: "claude" or "ollama"
            model: Model name (e.g., "claude-sonnet-4-20250514", "llama3.2")
            api_key: API key (optional, loads from config if not provided)
            timeout: Request timeout in seconds
        """
        pass

    def generate(self,
                 prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7) -> dict:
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
        pass
```

---

### Provider Abstraction (Optional - Architecture Choice)

**Method 2/4 might create**:
```python
class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> dict:
        pass

    @abstractmethod
    def normalize_response(self, raw_response: dict) -> dict:
        pass

class ClaudeProvider(BaseProvider):
    def generate(self, prompt, **kwargs): ...
    def normalize_response(self, raw): ...

class OllamaProvider(BaseProvider):
    def generate(self, prompt, **kwargs): ...
    def normalize_response(self, raw): ...
```

**Method 1/3 might use**:
- Simple if/else in LLMWrapper.generate()
- No base class abstraction

---

## Test Cases (15 total)

### Provider Tests (6 tests)

**TC1: Claude basic call**
- Input: `LLMWrapper("claude", "claude-sonnet-4-20250514").generate("What is 2+2?")`
- Expected: Returns normalized response with text="4" (or similar)
- **Testing**: Mocked API response

**TC2: Ollama basic call**
- Input: `LLMWrapper("ollama", "llama3.2").generate("What is 2+2?")`
- Expected: Returns normalized response with text="4" (or similar)
- **Testing**: Real Ollama call (free)

**TC3: Provider switching**
- Input: Create both wrappers, call both
- Expected: Both work independently
- **Testing**: Mocked

**TC4: Model parameter**
- Input: Different models for same provider
- Expected: Model name passed correctly
- **Testing**: Mocked

**TC5: Response normalization (Claude)**
- Input: Claude raw response
- Expected: Normalized format
- **Testing**: Mocked

**TC6: Response normalization (Ollama)**
- Input: Ollama raw response
- Expected: Normalized format
- **Testing**: Mocked

---

### Error Handling Tests (6 tests)

**TC7: Invalid provider**
- Input: `LLMWrapper("invalid_provider", "model")`
- Expected: Raises ValueError
- **Testing**: No API call

**TC8: Timeout**
- Input: Mock slow API response
- Expected: Raises TimeoutError
- **Testing**: Mocked

**TC9: Authentication error (Claude)**
- Input: Invalid API key
- Expected: Raises AuthenticationError
- **Testing**: Mocked (don't waste real API call)

**TC10: Network error**
- Input: Mock connection failure
- Expected: Raises ConnectionError
- **Testing**: Mocked

**TC11: API error (500)**
- Input: Mock 500 response
- Expected: Raises APIError
- **Testing**: Mocked

**TC12: Missing API key (Claude)**
- Input: No key provided, no config file
- Expected: Raises ValueError or loads from config
- **Testing**: No API call

---

### Integration Tests (3 tests - REAL API CALLS)

**TC13: Claude end-to-end** 🔥
- Input: Real Claude API call with actual key
- Expected: Real response, normalized correctly
- **Testing**: **1 REAL API CALL** (~$0.003)

**TC14: Ollama end-to-end** 🔥
- Input: Real Ollama call
- Expected: Real response, normalized correctly
- **Testing**: **1 REAL API CALL** (free)

**TC15: Config file loading** 🔥
- Input: Load keys from api-keys.json, make call
- Expected: Works without explicit key parameter
- **Testing**: **1 REAL API CALL** (~$0.003)

**Total Real API Calls**: 3 (2 Claude + 1 Ollama)
**Total Cost**: ~$0.01 (well under budget!)

---

## Success Criteria

**Minimum Viable Product**:
- ✅ Support Claude + Ollama
- ✅ Unified interface works
- ✅ Error handling (timeout, auth, network)
- ✅ Response normalization
- ✅ Config file loading
- ✅ 12+ tests passing (mocked)
- ✅ 2-3 integration tests passing (real APIs)

**High-Quality Implementation**:
- ✅ Provider abstraction (BaseProvider pattern)
- ✅ All 15 tests passing
- ✅ Clean separation of concerns
- ✅ Comprehensive error handling
- ✅ Good documentation

---

## NOT in Scope

❌ Prompt engineering (user's responsibility)
❌ JSON parsing from LLM output (application logic)
❌ Validation of LLM responses (application logic)
❌ Retry logic (nice-to-have, not required)
❌ Rate limiting (nice-to-have, not required)
❌ Streaming support (future enhancement)
❌ Caching (future enhancement)

---

## Evaluation Rubric (100 points)

### API Coverage (30 points)
- Provider support (15): Both Claude + Ollama working?
- Features (15): generate(), error handling, normalization?

### Error Handling (25 points)
- Error scenarios (15): Timeout, auth, network, API error?
- Edge cases (10): Invalid provider, missing keys?

### Code Quality (25 points)
- Abstraction (10): BaseProvider pattern or clean if/else?
- Architecture (8): Separation of concerns, dependency injection?
- Documentation (7): Docstrings, examples?

### Test Coverage (20 points)
- Test quantity (10): 12+ tests?
- Test quality (10): Mocked + integration, strategic?

---

## Cost Control Summary

**Mocked Tests**: 12 tests, $0
**Real API Tests**: 3 tests, ~$0.01
**Total Cost**: ~$0.01 (under $0.50 target!)

**Why so cheap?**
- Most tests mocked (no API calls)
- Only 3 real API calls for critical validation
- Ollama is free (local)
- Claude calls are tiny (10-20 tokens each)

---

**Status**: Ready for execution
**Next**: Write PREDICTIONS.md, then execute all 4 methods in parallel!
