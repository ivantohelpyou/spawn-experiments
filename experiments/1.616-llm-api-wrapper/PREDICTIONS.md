# Predictions: Experiment 1.616 - LLM API Wrapper

**Date**: 2025-10-28
**Experiment**: 1.616
**Task**: Build LLM API wrapper for Claude + Ollama

---

## Research Question

**Is an LLM API wrapper a "library wrapper" task or an "LLM integration" task?**

---

## Hypotheses

### Hypothesis A: Library Wrapper Task (70% confidence)

**Prediction**: Method 4 (Adaptive TDD) wins

**Reasoning**:
1. **API wrapping is deterministic** - auth works or doesn't, timeouts are clear
2. **NO prompt engineering involved** - wrapper just passes prompts, doesn't optimize them
3. **Similar to XGBoost wrapper (1.612)** - M4 won 98/100
4. **Strategic testing critical** - error handling, retries, timeouts are high-risk

**Expected Score**: M4: 92-96/100

---

### Hypothesis B: LLM Integration Task (30% confidence)

**Prediction**: Method 2 (Specification-Driven) wins

**Reasoning**:
1. **LLM Creative pattern is VERY STRONG** (N=5, 100% consistency)
2. **Complex error landscape** - many failure modes require comprehensive handling
3. **Multi-provider complexity** - M2's upfront design helps handle variations

**Expected Score**: M2: 88-92/100

---

## Detailed Method Predictions

### Method 1: Immediate Implementation

**Predicted Approach**:
```python
# Single file: llm_wrapper.py (~150-200 LOC)
class LLMWrapper:
    def __init__(self, provider, model, api_key=None):
        self.provider = provider
        self.model = model
        self.api_key = api_key or self._load_key()

    def generate(self, prompt, max_tokens=1000, temperature=0.7):
        if self.provider == "claude":
            return self._call_claude(prompt, max_tokens, temperature)
        elif self.provider == "ollama":
            return self._call_ollama(prompt, max_tokens, temperature)
        else:
            raise ValueError(f"Invalid provider: {self.provider}")

    def _call_claude(self, prompt, max_tokens, temp):
        # Direct API call with requests
        response = requests.post(...)
        return self._normalize_claude(response.json())

    def _call_ollama(self, prompt, max_tokens, temp):
        # Direct API call with requests
        response = requests.post(...)
        return self._normalize_ollama(response.json())

    def _normalize_claude(self, raw):
        return {"text": raw["content"][0]["text"], ...}

    def _normalize_ollama(self, raw):
        return {"text": raw["response"], ...}
```

**Architecture**:
- Simple if/else branching in `generate()`
- No base class abstraction
- Basic error handling (try/except blocks)
- Config loading in `__init__`

**Testing**:
- Minimal tests (~5-8 tests)
- Focus on happy path
- May skip edge cases
- Quick integration test

**Time**: 15-20 minutes

**Predicted Score**: 68-72/100

**Strengths**:
- ✅ Works quickly
- ✅ Simple to understand
- ✅ Both providers functional

**Weaknesses**:
- ❌ Weak error handling (loses 10-12 points)
- ❌ No abstraction (loses 8-10 points)
- ❌ Minimal tests (loses 10-12 points)
- ❌ Timeout handling missing

---

### Method 2: Specification-Driven Development

**Predicted Approach**:

**Phase 1: Specification (20-25 min)**
```markdown
# SPECIFICATION.md (~600-800 LOC)

## Architecture

### Provider Abstraction
- BaseProvider abstract class
- ClaudeProvider, OllamaProvider implementations
- Factory pattern for provider instantiation

### Error Hierarchy
- LLMWrapperError (base)
  - AuthenticationError
  - TimeoutError
  - NetworkError
  - APIError
  - InvalidProviderError

### Response Normalization
- Standard format across all providers
- Metadata preservation
- Token counting (when available)

### Configuration Management
- API key loading from file
- Environment variable fallback
- Default parameters
```

**Phase 2: Implementation (25-30 min)**
```python
# llm_wrapper.py (~400-500 LOC)

class BaseProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate response from provider."""
        pass

    @abstractmethod
    def normalize_response(self, raw_response: Dict) -> Dict:
        """Normalize provider response to standard format."""
        pass

    def _handle_errors(self, response):
        """Centralized error handling."""
        if response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 500:
            raise APIError("Provider API error")
        # ... comprehensive error handling

class ClaudeProvider(BaseProvider):
    def __init__(self, api_key: str, timeout: int = 30):
        self.api_key = api_key
        self.timeout = timeout
        self.base_url = "https://api.anthropic.com/v1/messages"

    def generate(self, prompt, max_tokens=1000, temperature=0.7):
        try:
            response = requests.post(
                self.base_url,
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": self.model,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=self.timeout
            )
            self._handle_errors(response)
            return self.normalize_response(response.json())
        except requests.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        except requests.ConnectionError:
            raise NetworkError("Failed to connect to provider")

    def normalize_response(self, raw):
        return {
            "text": raw["content"][0]["text"],
            "provider": "claude",
            "model": raw["model"],
            "tokens": {
                "input": raw["usage"]["input_tokens"],
                "output": raw["usage"]["output_tokens"]
            },
            "metadata": {"id": raw["id"]}
        }

class OllamaProvider(BaseProvider):
    # Similar structure, different API contract
    pass

class LLMWrapper:
    """Main wrapper class using provider abstraction."""

    def __init__(self, provider: str, model: str,
                 api_key: Optional[str] = None, timeout: int = 30):
        self.provider_name = provider
        self.model = model

        # Load API key if not provided
        if api_key is None and provider == "claude":
            api_key = self._load_api_key(provider)

        # Factory pattern
        self.provider = self._create_provider(provider, model, api_key, timeout)

    def _create_provider(self, provider, model, api_key, timeout):
        if provider == "claude":
            return ClaudeProvider(api_key, model, timeout)
        elif provider == "ollama":
            return OllamaProvider(model, timeout)
        else:
            raise InvalidProviderError(f"Unknown provider: {provider}")

    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Delegate to provider implementation."""
        return self.provider.generate(prompt, **kwargs)
```

**Testing**:
- Comprehensive test suite (15/15 tests)
- All error scenarios covered
- Mocked API responses
- Integration tests with real APIs

**Time**: 45-55 minutes

**Predicted Score**: 88-92/100

**Strengths**:
- ✅ Comprehensive error handling (25/25 points)
- ✅ Clean provider abstraction (10/10 points)
- ✅ Complete test coverage (20/20 points)
- ✅ Excellent documentation

**Weaknesses**:
- ❌ Slight over-engineering (lose 2-3 points for complexity)
- ❌ Takes longer to implement

---

### Method 3: Classic TDD

**Predicted Approach**:

**Phase 1: Write ALL tests first (20-25 min)**
```python
# test_llm_wrapper.py (~300-400 LOC)

import pytest
from llm_wrapper import LLMWrapper

# Test 1: Provider instantiation
def test_claude_provider_initialization():
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
    assert wrapper.provider_name == "claude"
    assert wrapper.model == "claude-sonnet-4-20250514"

# Test 2: Invalid provider
def test_invalid_provider_raises_error():
    with pytest.raises(ValueError):
        LLMWrapper("invalid", "model")

# Test 3: Claude basic call (mocked)
@patch('requests.post')
def test_claude_generate_basic(mock_post):
    mock_post.return_value.json.return_value = {
        "id": "msg_123",
        "content": [{"type": "text", "text": "4"}],
        "usage": {"input_tokens": 10, "output_tokens": 3}
    }
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514", api_key="test")
    result = wrapper.generate("What is 2+2?")
    assert result["text"] == "4"
    assert result["provider"] == "claude"

# Test 4: Timeout error
@patch('requests.post')
def test_timeout_raises_error(mock_post):
    mock_post.side_effect = requests.Timeout()
    wrapper = LLMWrapper("claude", "model", api_key="test")
    with pytest.raises(TimeoutError):
        wrapper.generate("prompt")

# ... 11 more tests (authentication, network, API errors, normalization, etc.)
```

**Phase 2: Implement code to pass tests (20-25 min)**
```python
# llm_wrapper.py (~250-350 LOC)
# Implements minimal code to pass each test
# May not have clean abstraction
# Focus on making tests pass incrementally
```

**Testing**:
- Full test suite (15 tests)
- Tests written before code
- May have 10-13/15 passing initially
- Gaps in edge cases

**Time**: 40-50 minutes

**Predicted Score**: 78-82/100

**Strengths**:
- ✅ Good test coverage (18/20 points)
- ✅ Tests drive implementation
- ✅ Catches basic errors

**Weaknesses**:
- ❌ Weaker abstraction (7/10 points vs M2's 10/10)
- ❌ Some tests may fail (lose 2-3 points)
- ❌ Less comprehensive error handling (20/25 vs M2's 25/25)
- ❌ May miss some edge cases in tests

---

### Method 4: Adaptive TDD (Strategic Testing)

**Predicted Approach**:

**Phase 1: Risk Analysis (5 min)**
```markdown
# Risk Assessment

HIGH RISK:
1. Error handling (timeout, auth, network, API errors) - 25% of score
2. Provider abstraction (must work cleanly) - 10% of score
3. Response normalization (different formats) - 10% of score
4. Config loading (API keys) - 5% of score

MEDIUM RISK:
5. Parameter handling (max_tokens, temperature)
6. Provider switching

LOW RISK:
7. Basic API calls (straightforward HTTP)
```

**Phase 2: Strategic Test Writing (15-20 min)**
```python
# test_llm_wrapper.py (~200-250 LOC)
# Focus on HIGH RISK areas first

# HIGH RISK: Error handling (7 tests)
def test_timeout_handling(): ...
def test_authentication_error(): ...
def test_network_error(): ...
def test_api_error_500(): ...
def test_invalid_provider(): ...
def test_missing_api_key(): ...
def test_connection_refused(): ...

# HIGH RISK: Response normalization (4 tests)
def test_claude_response_normalization(): ...
def test_ollama_response_normalization(): ...
def test_token_counting_claude(): ...
def test_token_counting_ollama(): ...

# MEDIUM RISK: Provider abstraction (2 tests)
def test_provider_switching(): ...
def test_model_parameter(): ...

# LOW RISK: Basic functionality (2 tests)
def test_claude_basic_call(): ...
def test_ollama_basic_call(): ...
```

**Phase 3: Implementation (15-20 min)**
```python
# llm_wrapper.py (~300-400 LOC)

# Clean provider abstraction (learned from risk analysis)
class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> Dict: pass

    @abstractmethod
    def normalize_response(self, raw: Dict) -> Dict: pass

# Comprehensive error handling (HIGH RISK focus)
class ClaudeProvider(BaseProvider):
    def generate(self, prompt, max_tokens=1000, temperature=0.7):
        try:
            response = requests.post(
                self.base_url,
                headers=self._get_headers(),
                json=self._build_request(prompt, max_tokens, temperature),
                timeout=self.timeout
            )

            # Comprehensive error handling (tested!)
            if response.status_code == 401:
                raise AuthenticationError("Invalid API key")
            elif response.status_code >= 500:
                raise APIError(f"API error: {response.status_code}")
            elif response.status_code >= 400:
                raise ValueError(f"Bad request: {response.status_code}")

            return self.normalize_response(response.json())

        except requests.Timeout:
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        except requests.ConnectionError as e:
            raise ConnectionError(f"Failed to connect: {e}")
```

**Testing**:
- Strategic test suite (13-15 tests)
- 100% focus on high-risk areas
- All tests pass (15/15)
- May skip some low-risk edge cases

**Time**: 35-45 minutes

**Predicted Score**: 92-96/100

**Strengths**:
- ✅ Excellent error handling (25/25 points)
- ✅ Clean provider abstraction (10/10 points)
- ✅ Strategic test coverage (19-20/20 points)
- ✅ All tests passing
- ✅ Efficient time use

**Weaknesses**:
- ❌ May miss 1-2 low-priority edge cases
- ❌ Slightly less documentation than M2

---

## Predicted Rankings

### Primary Hypothesis (70% confidence): Library Wrapper Pattern

**Expected Rankings**:
1. **Method 4**: 92-96/100 (strategic testing + clean architecture wins)
2. **Method 2**: 88-92/100 (comprehensive but slightly over-engineered)
3. **Method 3**: 78-82/100 (good tests but weaker abstraction)
4. **Method 1**: 68-72/100 (works but minimal quality)

**Gap**: M4 wins by 4-8 points (smaller gap than library wrappers due to error handling complexity)

---

### Alternative Hypothesis (30% confidence): LLM Integration Pattern

**Expected Rankings**:
1. **Method 2**: 88-92/100 (comprehensive specification wins)
2. **Method 4**: 85-89/100 (strategic but misses some edge cases)
3. **Method 3**: 78-82/100 (same as above)
4. **Method 1**: 68-72/100 (same as above)

**Gap**: M2 wins by 3-7 points (LLM Creative pattern extends)

---

## Key Differentiators to Watch

### 1. Error Handling (25 points)

**M4 Advantage**:
- Strategic testing identifies all high-risk error scenarios
- Timeout, auth, network, API errors all covered
- Tests ensure robust implementation

**M2 Advantage**:
- Specification phase ensures comprehensive coverage
- Error hierarchy design
- May catch edge cases M4 misses

**Expected**: M4 and M2 tie (24-25/25), M3 gets 20-22/25, M1 gets 12-15/25

---

### 2. Provider Abstraction (10 points)

**M2 Advantage**:
- BaseProvider pattern designed upfront
- Clean separation of concerns
- Factory pattern for instantiation

**M4 Advantage**:
- Risk analysis drives abstraction design
- Clean but more pragmatic

**Expected**: M2 gets 10/10, M4 gets 9-10/10, M3 gets 7/10, M1 gets 3/10

---

### 3. Test Coverage (20 points)

**M4 Advantage**:
- Strategic coverage of high-risk areas
- All critical scenarios tested
- May skip low-risk edge cases

**M2 Advantage**:
- Comprehensive coverage of ALL scenarios
- May test some low-value edge cases

**M3 Advantage**:
- TDD ensures good coverage
- But may miss some edge cases in test design

**Expected**: M2 gets 20/20, M4 gets 19/20, M3 gets 17-18/20, M1 gets 8-10/20

---

### 4. Architecture Quality (8 points)

**M2 Advantage**:
- Upfront architectural design
- Dependency injection
- SOLID principles

**M4 Advantage**:
- Pragmatic architecture driven by tests
- Clean but not over-engineered

**Expected**: M2 gets 8/8, M4 gets 7-8/8, M3 gets 5/8, M1 gets 2/8

---

## Score Breakdown Predictions

### Method 1: Immediate (68-72/100)

| Category | Predicted Score | Reasoning |
|----------|----------------|-----------|
| API Coverage (30) | 24-26 | Both providers work, basic features |
| Error Handling (25) | 12-15 | Minimal error handling |
| Code Quality (25) | 12-14 | No abstraction, basic docs |
| Test Coverage (20) | 8-10 | Few tests, happy path only |
| **TOTAL** | **68-72** | Works but minimal quality |

---

### Method 2: Specification-Driven (88-92/100)

| Category | Predicted Score | Reasoning |
|----------|----------------|-----------|
| API Coverage (30) | 28-30 | Complete, comprehensive |
| Error Handling (25) | 24-25 | All scenarios covered |
| Code Quality (25) | 22-24 | Excellent abstraction, docs |
| Test Coverage (20) | 20/20 | Complete coverage |
| **TOTAL** | **88-92** | High quality, comprehensive |

---

### Method 3: Classic TDD (78-82/100)

| Category | Predicted Score | Reasoning |
|----------|----------------|-----------|
| API Coverage (30) | 26-28 | Good coverage, works well |
| Error Handling (25) | 20-22 | Good but may miss edge cases |
| Code Quality (25) | 16-18 | Decent abstraction |
| Test Coverage (20) | 17-18 | Good but not complete |
| **TOTAL** | **78-82** | Solid but not excellent |

---

### Method 4: Adaptive TDD (92-96/100)

| Category | Predicted Score | Reasoning |
|----------|----------------|-----------|
| API Coverage (30) | 28-30 | Complete, strategic focus |
| Error Handling (25) | 25/25 | Strategic testing ensures coverage |
| Code Quality (25) | 21-23 | Clean abstraction, pragmatic |
| Test Coverage (20) | 19-20 | Strategic, all critical areas |
| **TOTAL** | **92-96** | Strategic excellence |

---

## What This Experiment Will Resolve

### If Method 4 Wins (Hypothesis A - 70% confidence):

✅ **Library Wrapper pattern confirmed to extend to LLM APIs**
- LLM API wrappers are infrastructure, not LLM integration
- Strategic testing + clean architecture optimal
- spawn-solutions guidance: Use M4 for LLM API wrappers

✅ **New Taxonomy Validated**:
- **LLM Integration** (extraction, generation, chat) → M2 optimal
- **LLM API Wrapper** (infrastructure) → M4 optimal

✅ **Pattern Confidence Updated**:
- Library Wrapper → VERY STRONG (N=6, extends to LLM APIs)
- LLM Creative → VERY STRONG (N=5, specific to application logic)

---

### If Method 2 Wins (Hypothesis B - 30% confidence):

✅ **LLM Creative pattern extends to ALL LLM work**
- ANY LLM-related task benefits from M2
- No distinction between infrastructure and application
- spawn-solutions guidance: Always use M2 for LLM

✅ **Pattern Confidence Updated**:
- LLM Creative → VERY STRONG+ (N=6, 100% consistency, extends to infrastructure)

---

### If Gap is Small (<5 points):

✅ **Context-dependent within LLM domain**
- Simple wrappers → M4 optimal
- Complex wrappers → M2 optimal
- Requires more experiments to map spectrum

---

## Predicted Winner

**Primary Prediction (70% confidence)**: Method 4 wins 92-96/100

**Reasoning**:
1. API wrapping is deterministic (like library wrappers)
2. No prompt engineering involved (key differentiator)
3. Strategic testing excels at error handling
4. Similar to XGBoost wrapper (M4: 98/100)

**Alternative (30% confidence)**: Method 2 wins 88-92/100

**Reasoning**:
1. LLM Creative pattern very strong (N=5)
2. Complex error landscape benefits from comprehensive M2 approach
3. Multi-provider complexity

---

## Cost Prediction

**Total API Costs**: ~$0.01

**Breakdown**:
- Mocked tests (12 tests): $0
- Integration tests (3 tests):
  - Claude test 1: ~$0.003
  - Claude test 2: ~$0.003
  - Ollama test: $0 (free/local)
- **Total**: ~$0.006-$0.01

**Well under budget!** (<$0.50 target)

---

## Timeline Prediction

| Method | Predicted Time |
|--------|---------------|
| Method 1 | 15-20 min |
| Method 2 | 45-55 min |
| Method 3 | 40-50 min |
| Method 4 | 35-45 min |

**Total Parallel Execution**: 55 minutes (longest method)
**Evaluation**: 30-40 minutes
**Total Experiment**: ~90-100 minutes

---

**Status**: Predictions complete, ready for execution
**Next**: Execute all 4 methods in parallel with cost control
