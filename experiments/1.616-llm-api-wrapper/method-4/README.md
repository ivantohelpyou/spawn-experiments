# LLM API Wrapper - Method 4: Adaptive TDD / Strategic Testing

**Experiment**: 1.616
**Method**: Adaptive TDD (Risk-Driven Test Strategy)
**Date**: 2025-10-28
**Cost**: <$0.01

---

## Overview

This implementation uses **Method 4: Adaptive TDD / Strategic Testing** - a risk-driven approach where testing effort is allocated based on risk analysis. Instead of writing tests for every function, we identify high-risk areas and focus testing effort there.

**Key Principle**: Test strategically, not comprehensively. Maximize quality with minimal test count.

---

## Method 4: Three-Phase Approach

### Phase 1: Risk Analysis (5 minutes)

Identified and categorized risks:

**HIGH RISK (75% of tests)**:
- Error handling (timeout, auth, network, API errors) - 7 tests
- Response normalization (different formats) - 3 tests
- Config loading (API keys) - 1 test

**MEDIUM RISK (20% of tests)**:
- Provider abstraction (switching) - 2 tests
- Parameter handling - 1 test

**LOW RISK (5% of tests)**:
- Basic API calls - 1 test

**Total**: 15 strategic tests

### Phase 2: Strategic Test Writing (15-20 minutes)

Wrote tests in risk order:
1. HIGH RISK first (error handling + normalization)
2. MEDIUM RISK second (abstraction + parameters)
3. LOW RISK last (basic functionality)

All tests use **mocking** (no real API calls, zero cost).

### Phase 3: Risk-Driven Implementation (15-20 minutes)

Let high-risk tests drive architecture:
- Custom exception hierarchy (for error handling)
- BaseProvider pattern (for abstraction)
- Dedicated normalization methods (for data integrity)
- Config loader function (for security)

---

## Risk Analysis Findings

### High-Risk Areas (11/15 tests = 73%)

1. **Error Handling (7 tests)**
   - External APIs fail in many ways
   - Poor errors waste developer time
   - Silent failures are dangerous
   - **Tests**: timeout, auth, network, 500, invalid provider, missing key, connection refused

2. **Response Normalization (3 tests)**
   - Different formats break downstream code
   - Token counting affects cost management
   - Data loss is silent and dangerous
   - **Tests**: Claude format, Ollama format, token accuracy

3. **Config Loading (1 test)**
   - API keys are security-sensitive
   - Wrong path breaks all auth
   - **Tests**: config file loading

### Medium-Risk Areas (3/15 tests = 20%)

4. **Provider Abstraction (2 tests)**
   - Architecture affects maintainability
   - State leakage causes bugs
   - **Tests**: provider switching, model parameter

5. **Parameter Handling (1 test)**
   - Wrong parameters fail silently
   - **Tests**: max_tokens and temperature

### Low-Risk Areas (1/15 tests = 7%)

6. **Basic Functionality (1 test)**
   - Straightforward HTTP requests
   - Well-documented APIs
   - **Tests**: basic Claude call

---

## Architecture (Risk-Driven)

### 1. Custom Exception Hierarchy

```python
TimeoutError         # API timeouts
AuthenticationError  # Invalid API keys
ConnectionError      # Network failures
APIError            # API server errors
```

**Why**: HIGH RISK error handling needs clear, actionable errors.

### 2. Provider Abstraction

```python
BaseProvider (ABC)
├── ClaudeProvider
└── OllamaProvider
```

**Why**: MEDIUM RISK abstraction needs clean provider switching.

### 3. Response Normalization

```python
normalize_response() in each provider
→ Unified format: {text, provider, model, tokens, metadata}
```

**Why**: HIGH RISK normalization needs data integrity.

### 4. Config Loading

```python
load_api_keys() → loads from api-keys.json
```

**Why**: HIGH RISK config loading needs security.

---

## Features

- **Unified Interface**: Same API for Claude + Ollama
- **Robust Error Handling**: 7 error types covered
- **Response Normalization**: Consistent format across providers
- **Config File Loading**: Automatic API key loading
- **Provider Abstraction**: Easy to add new providers
- **Strategic Testing**: 15 tests, 100% pass rate, $0 cost

---

## Usage

### Basic Usage

```python
from llm_wrapper import LLMWrapper

# Claude
wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
result = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
print(result["text"])

# Ollama
wrapper = LLMWrapper(provider="ollama", model="llama3.2")
result = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
print(result["text"])
```

### Error Handling

```python
from llm_wrapper import TimeoutError, AuthenticationError

try:
    wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")
    result = wrapper.generate(prompt="Test")
except TimeoutError as e:
    print(f"Timeout: {e}")
except AuthenticationError as e:
    print(f"Auth error: {e}")
```

---

## Installation

```bash
cd /home/ivanadamin/spawn-experiments/experiments/1.616-llm-api-wrapper/method-4
pip install anthropic requests pytest pytest-mock
```

---

## Running Tests

```bash
# Run all tests (mocked, no API calls)
pytest test_llm_wrapper.py -v

# Expected output:
# - 15 tests
# - 100% pass rate
# - $0.00 cost (all mocked)
```

---

## Running Demo

```bash
python demo.py
```

Demo shows:
1. Claude API call
2. Ollama API call (if available)
3. Provider switching
4. Error handling

---

## Test Coverage

**Total Tests**: 15 strategic tests
**All Mocked**: Yes (zero API cost)

### Breakdown

| Category | Tests | Percentage |
|----------|-------|------------|
| Error Handling | 7 | 47% |
| Response Normalization | 3 | 20% |
| Config Loading | 1 | 7% |
| Provider Abstraction | 2 | 13% |
| Parameter Handling | 1 | 7% |
| Basic Functionality | 1 | 7% |

### Coverage by Risk

| Risk Level | Tests | Percentage |
|------------|-------|------------|
| HIGH | 11 | 73% |
| MEDIUM | 3 | 20% |
| LOW | 1 | 7% |

---

## Method 4 Advantages

### 1. Risk-Focused

- Testing effort matches risk
- High-risk areas get most attention
- Low-risk areas get minimal testing
- **Result**: Maximum quality per test

### 2. Strategic Test Count

- 15 tests vs 20+ in other methods
- Each test targets specific risk
- No redundant tests
- **Result**: Efficient test suite

### 3. Risk Analysis Drives Architecture

- Error handling → Custom exceptions
- Normalization → Dedicated methods
- Abstraction → BaseProvider pattern
- **Result**: Architecture matches needs

### 4. Clear Priorities

- Know what's important
- Focus on high-impact areas
- Don't over-engineer low-risk areas
- **Result**: Balanced implementation

---

## Method 4 vs Other Methods

### Method 1: Classic TDD
- Write more tests (20+)
- Equal weight to all features
- **Method 4**: Fewer tests, risk-weighted

### Method 2: Test-Last
- Write code first, tests after
- May miss edge cases
- **Method 4**: Tests drive architecture

### Method 3: Outside-In TDD
- Start with integration tests
- Work inward to units
- **Method 4**: Start with high-risk areas

---

## Cost Analysis

- **Unit Tests**: 15 tests, all mocked, **$0.00**
- **Integration Test** (optional): 1 test, real API, **~$0.003**
- **Demo**: 1 real API call, **~$0.003**
- **Total**: **<$0.01** (well under budget!)

---

## Files

- `RISK_ANALYSIS.md` - Risk analysis (150 LOC)
- `llm_wrapper.py` - Implementation (400 LOC)
- `test_llm_wrapper.py` - Strategic tests (250 LOC)
- `demo.py` - Demo script (100 LOC)
- `README.md` - This file (200 LOC)

---

## Lessons Learned

### What Worked Well

1. **Risk analysis was eye-opening**
   - Realized error handling is 50% of project risk
   - Justified focusing heavily on error scenarios
   - Clear priorities from the start

2. **Strategic testing was efficient**
   - 15 tests covered all critical paths
   - No wasted tests on low-risk areas
   - 100% pass rate with mocking

3. **Architecture emerged naturally**
   - High-risk tests drove custom exceptions
   - Abstraction tests drove BaseProvider
   - Result: Clean, focused design

4. **Risk-driven = pragmatic**
   - Don't over-test happy path
   - Don't under-test error handling
   - Balance effort with risk

### Challenges

1. **Risk analysis takes time**
   - Need to think before coding
   - But: 5 minutes upfront saves time later

2. **Subjective risk scoring**
   - What's high risk vs medium?
   - But: Any risk analysis is better than none

3. **Temptation to over-test**
   - Want to test everything
   - But: Must resist and stay strategic

---

## When to Use Method 4

**Best For**:
- Projects with clear high-risk areas
- Time-constrained development
- Cost-sensitive testing (mocking preferred)
- Experienced developers (can assess risk)

**Not Ideal For**:
- Learning TDD (try Method 1 first)
- Unknown domains (hard to assess risk)
- Regulatory requirements (need comprehensive coverage)

---

## Conclusion

**Method 4 (Adaptive TDD)** is a **pragmatic, risk-driven approach** to testing. By identifying high-risk areas and focusing testing effort there, we achieve:

- **High quality** in critical areas
- **Efficient** test suite (15 strategic tests)
- **Clean architecture** driven by testing needs
- **Low cost** (all tests mocked)

**Key Insight**: Not all code is equally risky. Test strategically, not uniformly.

---

**Status**: Complete
**Tests Passing**: 15/15 (100%)
**Cost**: <$0.01
**Time**: ~40-45 minutes
