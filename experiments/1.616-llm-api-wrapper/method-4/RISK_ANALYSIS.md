# Risk Analysis: LLM API Wrapper
# Method 4: Adaptive TDD / Strategic Testing
# Date: 2025-10-28

## Executive Summary

This risk analysis identifies high-impact areas requiring strategic test coverage for the LLM API wrapper. The analysis prioritizes testing effort based on risk probability and impact, ensuring maximum quality with minimal test count (~13-15 strategic tests).

**Risk-Based Test Allocation**:
- HIGH RISK: 75% of tests (9-11 tests)
- MEDIUM RISK: 20% of tests (2-3 tests)
- LOW RISK: 5% of tests (1-2 tests)

---

## HIGH RISK Areas (75% of test effort - 9-11 tests)

### 1. Error Handling (50% of project risk - 7 tests)

**Risk Score**: 25/30 points in evaluation rubric

**Why High Risk?**:
- External API dependencies (Claude, Ollama) can fail in multiple ways
- Network issues are common in production
- Poor error handling causes silent failures or unclear errors
- Authentication errors waste developer time debugging
- Timeout handling affects user experience significantly

**Failure Impact**:
- Production crashes
- Poor user experience
- Difficult debugging
- Silent failures
- Security issues (exposing API keys in errors)

**Test Coverage Required** (7 tests):

1. **test_timeout_handling**
   - Scenario: API call exceeds timeout threshold
   - Mock: requests.post() raises requests.Timeout
   - Expected: Raises TimeoutError with clear message
   - Risk: Users wait indefinitely for responses

2. **test_authentication_error_claude**
   - Scenario: Invalid API key for Claude
   - Mock: API returns 401 Unauthorized
   - Expected: Raises AuthenticationError with actionable message
   - Risk: Developers waste time debugging auth issues

3. **test_network_error**
   - Scenario: Connection to API server fails
   - Mock: requests.post() raises requests.ConnectionError
   - Expected: Raises ConnectionError with clear cause
   - Risk: App crashes on network issues

4. **test_api_error_500**
   - Scenario: Provider API returns 500 Internal Server Error
   - Mock: API returns 500 status code
   - Expected: Raises APIError with status code and message
   - Risk: Unclear why requests fail

5. **test_invalid_provider**
   - Scenario: User specifies unsupported provider name
   - Mock: No API call needed
   - Expected: Raises ValueError immediately in __init__
   - Risk: Late error detection causes confusion

6. **test_missing_api_key_claude**
   - Scenario: No API key provided and not in config
   - Mock: Config file doesn't exist or missing key
   - Expected: Raises ValueError with clear message
   - Risk: Silent failures or unclear errors

7. **test_connection_refused_ollama**
   - Scenario: Ollama server not running (connection refused)
   - Mock: requests.post() raises ConnectionRefusedError
   - Expected: Raises ConnectionError with helpful message
   - Risk: Users don't understand Ollama isn't running

**Testing Strategy**:
- All tests use mocking (no real API calls)
- Focus on clear, actionable error messages
- Test each error type independently
- Verify error information is preserved (status codes, etc.)

---

### 2. Response Normalization (15% of project risk - 3 tests)

**Risk Score**: 10/30 points in evaluation rubric

**Why High Risk?**:
- Different providers return completely different response formats
- Claude uses nested content structure, Ollama uses flat structure
- Token counting differs (Claude provides it, Ollama doesn't)
- Incorrect normalization breaks downstream code
- Field mapping errors cause silent data loss

**Failure Impact**:
- Downstream code breaks when switching providers
- Token usage tracking fails
- Metadata loss
- Silent data corruption

**Test Coverage Required** (3 tests):

8. **test_claude_response_normalization**
   - Scenario: Normalize Claude's nested response format
   - Mock: Claude API returns realistic response with content array
   - Expected: Normalized dict with text, provider, model, tokens
   - Risk: Wrong field mapping loses data

9. **test_ollama_response_normalization**
   - Scenario: Normalize Ollama's flat response format
   - Mock: Ollama API returns realistic response
   - Expected: Normalized dict with text, provider, model, tokens=None
   - Risk: Different format breaks expectations

10. **test_token_counting_accuracy**
    - Scenario: Token counts correctly extracted for Claude, None for Ollama
    - Mock: Both provider responses
    - Expected: Claude returns {input: X, output: Y}, Ollama returns None
    - Risk: Incorrect token tracking affects cost management

**Testing Strategy**:
- Use realistic mock responses from actual API docs
- Test both happy path and edge cases (empty responses, missing fields)
- Verify all required fields in normalized output
- Ensure token counting is accurate or None (not wrong numbers)

---

### 3. Configuration Loading (10% of project risk - 1 test)

**Risk Score**: 5/30 points in evaluation rubric

**Why High Risk?**:
- API keys are security-sensitive
- Wrong path breaks all authentication
- JSON parsing errors are common
- Missing keys cause silent failures

**Failure Impact**:
- All Claude API calls fail
- Security issues if keys logged in errors
- Poor developer experience

**Test Coverage Required** (1 test):

11. **test_config_file_loading**
    - Scenario: Load API keys from config file
    - Mock: Mock json.load() to return test config
    - Expected: API key loaded correctly, used in requests
    - Risk: Wrong path or parsing breaks auth

**Testing Strategy**:
- Mock file system operations
- Test with realistic config structure
- Verify keys not exposed in error messages
- Test fallback behavior (explicit key parameter overrides config)

---

## MEDIUM RISK Areas (20% of test effort - 2-3 tests)

### 4. Provider Abstraction (10% of project risk - 2 tests)

**Risk Score**: 10/25 points in code quality rubric

**Why Medium Risk?**:
- Architecture decision affects maintainability
- Poor abstraction makes adding providers hard
- Over-engineering wastes time
- Under-engineering creates tight coupling

**Failure Impact**:
- Hard to add new providers
- Code duplication
- Complex maintenance

**Test Coverage Required** (2 tests):

12. **test_provider_switching**
    - Scenario: Create wrappers for different providers, verify independence
    - Mock: Both provider APIs
    - Expected: Both work correctly, no state leakage
    - Risk: Shared state causes bugs

13. **test_model_parameter_passed_correctly**
    - Scenario: Different models for same provider
    - Mock: API calls
    - Expected: Correct model name sent to API
    - Risk: Wrong model used silently

**Testing Strategy**:
- Test that architecture supports clean provider switching
- Verify no global state issues
- Confirm model parameter flows through correctly

---

### 5. Parameter Handling (5% of project risk - 1 test)

**Why Medium Risk?**:
- Max tokens, temperature must be passed correctly
- Wrong defaults affect all calls
- Type conversion errors possible

**Test Coverage Required** (1 test):

14. **test_parameter_passing**
    - Scenario: Verify max_tokens and temperature passed to API
    - Mock: API calls
    - Expected: Parameters appear in API request
    - Risk: Parameters ignored silently

---

## LOW RISK Areas (5% of test effort - 1-2 tests)

### 6. Basic API Calls (5% of project risk - 2 tests)

**Why Low Risk?**:
- Straightforward HTTP requests
- Well-documented APIs
- Most risk already covered by HIGH RISK tests

**Test Coverage Required** (2 tests):

15. **test_claude_basic_generate**
    - Scenario: Simple Claude API call
    - Mock: Claude API returns success
    - Expected: Response returned and normalized
    - Risk: Basic functionality broken

**Testing Strategy**:
- Minimal tests since HIGH RISK tests cover edge cases
- Focus on happy path only
- Combined with normalization testing

---

## Risk Mitigation Strategy

### Test Execution Order (TDD)

1. **Write HIGH RISK tests first** (error handling + normalization)
   - Forces robust error handling from start
   - Drives clean architecture decisions
   - Ensures edge cases handled

2. **Write MEDIUM RISK tests** (provider abstraction)
   - Validates architecture choices
   - Ensures flexibility

3. **Write LOW RISK tests last** (basic functionality)
   - Quick validation of happy path
   - Integration smoke test

### Architecture Implications

**Risk Analysis Drives Design**:

1. **Error Handling Priority** → Custom exception hierarchy
   - TimeoutError
   - AuthenticationError
   - ConnectionError
   - APIError

2. **Response Normalization Priority** → Dedicated normalization methods
   - _normalize_claude_response()
   - _normalize_ollama_response()
   - Clear separation of concerns

3. **Provider Abstraction** → Likely BaseProvider pattern
   - Clean interface for adding providers
   - Encapsulates provider-specific logic
   - Testable independently

4. **Config Loading** → Separate config management
   - load_api_keys() function
   - Fallback to explicit parameters
   - Security-conscious error messages

---

## Test Suite Summary

**Total Tests**: 15 strategic tests

**Breakdown**:
- Error Handling: 7 tests (47%)
- Response Normalization: 3 tests (20%)
- Config Loading: 1 test (7%)
- Provider Abstraction: 2 tests (13%)
- Parameter Handling: 1 test (7%)
- Basic Functionality: 1 test (7%)

**Mocking Strategy**:
- All 15 tests use mocking
- 0 real API calls during unit tests
- 1-2 integration tests separately (if time allows)

**Expected Outcomes**:
- 100% test pass rate (mocked tests should always pass)
- API cost: $0.00 for unit tests
- API cost: ~$0.01 for integration tests (optional)
- Total cost: <$0.01

---

## Risk Scoring Matrix

| Risk Area | Probability | Impact | Risk Score | Test Count |
|-----------|-------------|--------|------------|------------|
| Error Handling | High (80%) | Critical (5) | 25 | 7 |
| Response Normalization | Medium (60%) | High (4) | 15 | 3 |
| Config Loading | Medium (50%) | Medium (3) | 10 | 1 |
| Provider Abstraction | Low (30%) | High (4) | 10 | 2 |
| Parameter Handling | Low (40%) | Medium (3) | 5 | 1 |
| Basic API Calls | Low (20%) | Medium (3) | 5 | 1 |

**Total Risk Score**: 70 points
**Total Tests**: 15 strategic tests

---

## Success Criteria

**Test Coverage Goals**:
- Error handling: 100% coverage (all error types tested)
- Response normalization: 100% coverage (both providers tested)
- Config loading: 100% coverage (file loading tested)
- Provider abstraction: 90% coverage (switching tested)
- Parameter handling: 80% coverage (main params tested)
- Basic functionality: 80% coverage (happy path tested)

**Quality Gates**:
- All 15 tests must pass
- All tests must use mocking (no real API calls)
- Error messages must be clear and actionable
- Response normalization must preserve all data
- No security issues (API keys not logged)

**Time Allocation**:
- Risk Analysis: 5 minutes (DONE)
- Test Writing: 15-20 minutes
- Implementation: 15-20 minutes
- Total: ~40-45 minutes

---

## Lessons from Risk Analysis

**Key Insights**:

1. **Error handling is 50% of project risk** → Invest heavily in robust error handling
2. **Response normalization is critical** → Different formats are a major pain point
3. **Config loading is higher risk than expected** → Security + usability concerns
4. **Provider abstraction is medium risk** → Balance flexibility with simplicity
5. **Basic functionality is low risk** → Don't over-test happy path

**Architecture Decisions Driven by Risk**:

1. Custom exception hierarchy (HIGH RISK error handling)
2. Dedicated normalization methods (HIGH RISK response normalization)
3. Separate config loader (HIGH RISK config loading)
4. BaseProvider pattern likely (MEDIUM RISK abstraction)
5. Simple parameter passing (LOW RISK, don't over-engineer)

**Test Strategy**:
- Focus 75% of effort on HIGH RISK areas
- Use mocking exclusively for cost control
- Write tests before implementation (TDD)
- Let tests drive architecture decisions

---

**Status**: Risk Analysis Complete
**Next Step**: Phase 2 - Write Strategic Test Suite (test_llm_wrapper.py)
