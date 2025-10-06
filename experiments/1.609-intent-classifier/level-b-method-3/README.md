# Intent Classifier - Level B, Method 3 (TDD)

## Overview
This implementation uses **Test-Driven Development (TDD)** methodology with **Level B optimized prompts** for intent classification.

## Method: Test-Driven Development (TDD)

### TDD Philosophy
- Write tests FIRST
- Then write minimal code to pass tests
- Refactor while keeping tests green
- Red-Green-Refactor cycle

### Implementation Approach
1. **RED**: Write failing tests first
2. **GREEN**: Write minimal implementation to pass tests
3. **REFACTOR**: Improve code quality while keeping tests passing

## Files

### Core Implementation
- **`intent_classifier.py`** - Main implementation with optimized prompts
  - `IntentResult` dataclass
  - `classify_intent()` function
  - Helper functions for validation, LLM calls, and parsing

### Tests
- **`test_intent_classifier.py`** - Complete test suite (15 tests)
- **`run_tests.py`** - Custom test runner (no pytest dependency)

### Documentation
- **`TDD_NOTES.md`** - Detailed TDD process notes
- **`README.md`** - This file

## Level B Optimizations

This implementation uses **optimized prompts** with:

1. **Clear Structure**
   - Explicit sections (INTENTS, RULES, EXAMPLES, etc.)
   - System role definition
   - Output format specification

2. **Multiple Diverse Examples**
   - Weather domain example
   - Task management example
   - Calendar/time example
   - Ambiguous query example

3. **Meta-Structure Pattern**
   - Abstract transformation pattern shown
   - Helps LLM understand general approach

4. **Quality Criteria**
   - Realistic confidence scores
   - Entity extraction guidance
   - Reasoning explanation
   - Ambiguity handling

5. **Error Handling Guidance**
   - Confidence ranges for different scenarios
   - Clear vs ambiguous query handling

## Usage

```python
from intent_classifier import classify_intent

# Example 1: Weather query
result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
print(f"Entities: {result.entities}")
print(f"Reasoning: {result.reasoning}")

# Example 2: With custom LLM client (for testing)
mock_llm = Mock()
mock_llm.chat = Mock(return_value={...})
result = classify_intent(
    query="Add buy milk",
    intents=["todo_add", "todo_list"],
    llm_client=mock_llm
)
```

## Running Tests

```bash
# Run all tests
python3 run_tests.py

# Output shows:
# - Test name and result for each test
# - Summary with pass/fail counts
# - Details of any failures
```

## Test Coverage

### 15 Tests Total
- ✓ 3 Functionality tests
- ✓ 2 Validation tests
- ✓ 6 Error handling tests
- ✓ 2 Output format tests
- ✓ 2 Dependency injection tests

### Test Categories

**Functionality Tests**
- Weather query classification
- Todo add query classification
- Ambiguous query handling

**Validation Tests**
- Intent must be from provided list
- Confidence score range validation

**Error Handling Tests**
- Empty query
- Empty intents list
- LLM timeout
- Malformed JSON response
- Missing required fields
- LLM service unavailable

**Output Format Tests**
- IntentResult structure
- Empty entities handling

**Dependency Injection Tests**
- Custom LLM client acceptance
- Prompt formatting verification

## TDD Benefits Demonstrated

1. **Tests written FIRST** - Strict TDD discipline followed
2. **Design clarity** - Tests guided interface decisions
3. **Comprehensive coverage** - All edge cases considered upfront
4. **Refactoring safety** - Could improve code with confidence
5. **Documentation** - Tests serve as usage examples

## Time Tracking

- **Start**: 2025-10-06 08:01:52
- **End**: 2025-10-06 08:05:30
- **Duration**: ~3 minutes 38 seconds

## Code Quality

### Clean Code Principles
- Single Responsibility Principle
- Clear naming conventions
- Comprehensive docstrings
- Type hints throughout
- Helper functions for reusability
- Separation of concerns

### Modular Design
```
_validate_inputs()         # Input validation
_call_llm()               # LLM interaction
_validate_classified_intent()  # Output validation
_build_optimized_prompt()  # Prompt construction
_parse_llm_response()      # Response parsing
```

## Error Handling

The implementation handles:
- Empty query strings
- Empty intent lists
- LLM service unavailable
- LLM request timeouts
- Malformed JSON responses
- Missing required fields
- Intent not in provided list

## Requirements

### Python Packages
- `ollama` (optional - only for production use, not for tests)
- Standard library: `json`, `dataclasses`, `typing`, `unittest.mock`

### External Services
- Ollama with `llama3.2` model (for production use)
- Not required for running tests (uses mocks)

## Integration with Experiment

This implementation is part of Experiment 1.609 Intent Classifier:
- **Level**: B (Optimized Prompts)
- **Method**: 3 (Test-Driven Development)
- **Purpose**: Test if prompt optimization principles generalize from creative tasks to analytical tasks

## Next Steps

For production deployment:
1. Install ollama Python package
2. Ensure Ollama service is running
3. Pull llama3.2 model
4. Run integration tests with real LLM
5. Validate against test_dataset.json
6. Add logging and monitoring
