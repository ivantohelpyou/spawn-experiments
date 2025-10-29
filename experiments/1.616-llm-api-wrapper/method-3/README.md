# LLM API Wrapper - Method 3 (Classic TDD)

**Experiment**: 1.616
**Method**: Classic TDD (Test-Driven Development)
**Date**: 2025-10-28

## Overview

This implementation was built using **Classic TDD** (RED-GREEN-REFACTOR):

1. **RED**: Write all tests first (ALL fail)
2. **GREEN**: Write minimal code to make tests pass
3. **REFACTOR**: Clean up while keeping tests green (optional)

## TDD Process

### Phase 1: RED - Write All Tests First (20 min)

Wrote complete test suite BEFORE any implementation:
- 18 unit tests (mocked)
- 3 integration tests (real API)
- Total: 21 tests

All tests initially failed with `ModuleNotFoundError` - this is expected!

**Test Coverage**:
- Provider initialization (6 tests)
- Error handling (6 tests)
- Response normalization (3 tests)
- Integration tests (3 tests)
- Edge cases (3 tests)

### Phase 2: GREEN - Make Tests Pass (20 min)

Implemented `llm_wrapper.py` to satisfy the test requirements:
- Core `LLMWrapper` class
- Claude API integration
- Ollama API integration
- Error handling (TimeoutError, AuthenticationError, APIError)
- Response normalization
- Config file loading

Result: 18/18 unit tests passing, 2/3 integration tests passing

### Phase 3: REFACTOR (optional)

Code was clean from the start due to test-driven design.
No major refactoring needed.

## Architecture

### Design Driven by Tests

The test suite drove the following design decisions:

1. **Simple class-based design** (not over-abstracted)
   - Tests required a single `LLMWrapper` class
   - Provider logic encapsulated in private methods

2. **Custom exception types**
   - Tests expected specific exceptions
   - Created: `AuthenticationError`, `APIError`

3. **Response normalization**
   - Tests defined the normalized format
   - Consistent structure across providers

4. **Config file loading**
   - Tests required automatic API key loading
   - Implemented fallback mechanism

## Files

```
method-3/
├── llm_wrapper.py          # Implementation (326 LOC)
├── test_llm_wrapper.py     # Test suite (402 LOC)
├── demo.py                 # Demo script
└── README.md               # This file
```

## Usage

### Basic Usage

```python
from llm_wrapper import LLMWrapper

# Claude (with explicit API key)
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514",
    api_key="your-key-here"
)

response = wrapper.generate(
    prompt="What is 2+2?",
    max_tokens=100,
    temperature=0.7
)

print(response["text"])
```

### Auto-load API Key from Config

```python
# Automatically loads from api-keys.json
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514"
    # No api_key parameter - loads automatically
)

response = wrapper.generate("What is 2+2?")
```

### Switch Providers

```python
# Switch to Ollama (local)
wrapper = LLMWrapper(
    provider="ollama",
    model="llama3.2"
)

response = wrapper.generate("What is 2+2?")
```

### Response Format

All responses normalized to:

```python
{
    "text": "The answer is 4.",
    "provider": "claude",
    "model": "claude-sonnet-4-20250514",
    "tokens": {
        "input": 10,
        "output": 5
    },
    "metadata": {
        # Provider-specific extras
    }
}
```

## Testing

### Run All Tests (excluding integration)

```bash
pytest test_llm_wrapper.py -v -m "not integration"
```

### Run Integration Tests (Real API calls - costs money!)

```bash
pytest test_llm_wrapper.py -v -m "integration"
```

### Run All Tests

```bash
pytest test_llm_wrapper.py -v
```

## Test Results

**Unit Tests**: 18/18 passed (100%)
**Integration Tests**: 2/3 passed (Ollama skipped if not available)
**Total**: 20/21 passed

**Cost**: ~$0.006 (2 Claude API calls with ~10-20 tokens each)

## TDD Benefits Observed

1. **Tests drove the API design**
   - Clear interface requirements upfront
   - No over-engineering

2. **Confidence in implementation**
   - Every feature has a test
   - Safe to refactor

3. **Documentation through tests**
   - Tests show exactly how to use the API
   - Clear examples of error cases

4. **Fast feedback loop**
   - Know immediately when something breaks
   - Incremental progress

## Key Design Decisions

### 1. No Provider Base Class

**Why**: Tests didn't require abstraction. Simple if/else logic was sufficient.

```python
def generate(self, prompt, max_tokens, temperature):
    if self.provider == "claude":
        return self._generate_claude(...)
    elif self.provider == "ollama":
        return self._generate_ollama(...)
```

**Trade-off**: Less extensible, but simpler and more readable.

### 2. Custom Exception Types

**Why**: Tests expected specific exception types for different error scenarios.

```python
class AuthenticationError(Exception): pass
class APIError(Exception): pass
```

### 3. Response Normalization

**Why**: Tests defined a consistent format for all providers.

```python
{
    "text": str,
    "provider": str,
    "model": str,
    "tokens": {"input": int, "output": int},
    "metadata": dict
}
```

## Error Handling

The implementation handles:

- **TimeoutError**: Request timeout (default 30s)
- **AuthenticationError**: Invalid API key (401)
- **APIError**: Server errors (500, 503)
- **ConnectionError**: Network failures
- **ValueError**: Invalid provider or missing config

## Comparison to Other Methods

**Method 3 (Classic TDD)** characteristics:

- **Tests first, ALL of them**: Complete test suite before any code
- **Design by tests**: API emerges from test requirements
- **No upfront architecture**: Simple design, no over-engineering
- **Fast implementation**: Tests guide every step

**vs Method 1 (Prototype)**: More structured, better test coverage
**vs Method 2 (TLD)**: Less upfront design, more incremental
**vs Method 4 (Architecture-First)**: Simpler design, less abstraction

## Metrics

- **Test LOC**: 402 lines
- **Implementation LOC**: 326 lines
- **Test-to-Code Ratio**: 1.23:1
- **Test Count**: 21 tests
- **Test Pass Rate**: 95.2% (20/21)
- **API Cost**: ~$0.006
- **Time**: ~45 minutes

## Conclusion

Classic TDD produced a clean, well-tested implementation with:
- Clear API design driven by tests
- High confidence through comprehensive testing
- Simple, maintainable code
- No over-engineering

The test-first approach ensured every feature was testable and clearly specified before implementation.
