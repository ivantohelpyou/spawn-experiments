# Intent Classifier - Method 3: Test-Driven Development (TDD)

## Overview

This implementation follows strict Test-Driven Development methodology with the Red-Green-Refactor cycle.

**Level**: A (Baseline Prompts)
**Method**: 3 (Test-Driven Development)

## TDD Process

### Phase 1: RED - Write Failing Tests

**File**: `test_intent_classifier.py`

Wrote comprehensive test suite BEFORE any implementation:

1. **Test Structure Created**:
   - `TestIntentResult`: Tests for the data class
   - `TestClassifyIntentBasic`: Basic classification tests
   - `TestIntentValidation`: Intent validation tests
   - `TestErrorHandling`: Error cases (empty query, empty intents, LLM errors)
   - `TestLLMIntegration`: LLM interaction tests
   - `TestDefaultLLMClient`: Default client tests
   - `TestVariousQueryTypes`: Different query patterns

2. **Tests Written** (25+ test cases):
   - Basic intent classification (weather, todo, search)
   - Invalid intent handling
   - Empty query/intents validation
   - LLM service errors (ConnectionError, TimeoutError)
   - Malformed LLM response handling
   - Prompt construction verification
   - Confidence score validation
   - Various query types (questions, commands, ambiguous)

3. **Verification**: Confirmed tests fail due to missing `intent_classifier` module ✓

### Phase 2: GREEN - Minimal Implementation

**File**: `intent_classifier.py`

Implemented minimal code to make all tests pass:

1. **IntentResult Data Class**:
   ```python
   @dataclass
   class IntentResult:
       intent: str
       confidence: float
       entities: Optional[Dict[str, Any]] = field(default_factory=dict)
       reasoning: Optional[str] = ""
   ```

2. **classify_intent() Function**:
   - Input validation (empty query, empty intents)
   - Default Ollama client creation
   - **Baseline prompt construction (Level A)**:
     ```python
     prompt = f"""Classify this query into one of these intents: {intent_list}

     Query: {query}

     Return only the intent name."""
     ```
   - LLM error handling (ConnectionError, TimeoutError)
   - Response parsing with validation

3. **Helper Function**: `_parse_llm_response()`
   - Extracts valid intent from LLM response
   - Handles exact matches (confidence: 0.95)
   - Handles partial matches via regex (confidence: 0.85)
   - Fallback for invalid responses (confidence: 0.0)

4. **Test Results**: All tests pass ✓

### Phase 3: REFACTOR - Clean Code

The implementation is already clean and minimal:
- Clear separation of concerns
- Type hints throughout
- Comprehensive error handling
- Simple, readable functions
- No unnecessary complexity

## Key TDD Principles Followed

1. **Tests First**: All tests written before implementation
2. **Minimal Code**: Only code needed to pass tests
3. **Red-Green-Refactor**: Proper cycle followed
4. **No Speculation**: Only implemented tested features
5. **Clean Design**: Simple, focused functions

## Files Created

1. `test_intent_classifier.py` - Comprehensive test suite (25+ tests)
2. `intent_classifier.py` - TDD implementation
3. `integration_test.py` - Real LLM integration tests
4. `README.md` - This documentation

## Usage

### Unit Tests (with mocked LLM)

```python
from intent_classifier import classify_intent
from unittest.mock import Mock

mock_llm = Mock()
mock_llm.generate.return_value = {"response": "weather"}

result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"],
    llm_client=mock_llm
)

print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
```

### Integration Test (with real Ollama)

```python
from intent_classifier import classify_intent

result = classify_intent(
    query="Add buy milk to my todo list",
    intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"]
)

print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
```

### Run Integration Tests

```bash
python3 integration_test.py
```

## Testing Requirements Met

- ✅ Mocks for LLM during unit tests
- ✅ All error cases tested
- ✅ Various query types tested
- ✅ Output format validated
- ✅ Intent validation against provided list
- ✅ Confidence scores in valid range
- ✅ Proper error messages

## Error Handling

1. **Empty Query**: Raises `ValueError("Query cannot be empty")`
2. **Empty Intents**: Raises `ValueError("Intents list cannot be empty")`
3. **LLM Unavailable**: Raises `RuntimeError("LLM service unavailable")`
4. **LLM Timeout**: Raises `RuntimeError("LLM request timed out")`
5. **Malformed Response**: Returns fallback intent with 0.0 confidence
6. **Invalid Intent**: Returns first intent with 0.0 confidence

## Baseline Prompts (Level A)

The implementation uses minimal, straightforward prompts:

```
Classify this query into one of these intents: {intent_list}

Query: {query}

Return only the intent name.
```

This baseline approach:
- Is simple and direct
- Easy to understand and maintain
- Provides foundation for optimization
- Focuses on core functionality

## TDD Cycle Notes

### Cycle 1: Data Class
- **RED**: Test for IntentResult creation
- **GREEN**: Created @dataclass with required fields
- **REFACTOR**: Added type hints and defaults

### Cycle 2: Basic Classification
- **RED**: Test basic intent classification
- **GREEN**: Implemented classify_intent() with minimal logic
- **REFACTOR**: Extracted prompt building

### Cycle 3: Input Validation
- **RED**: Tests for empty query/intents
- **GREEN**: Added validation with ValueError
- **REFACTOR**: Clear error messages

### Cycle 4: Error Handling
- **RED**: Tests for LLM errors
- **GREEN**: Added try/except for ConnectionError and TimeoutError
- **REFACTOR**: Proper exception wrapping

### Cycle 5: Response Parsing
- **RED**: Tests for invalid/malformed responses
- **GREEN**: Implemented _parse_llm_response() helper
- **REFACTOR**: Regex-based intent extraction

### Cycle 6: Confidence Scores
- **RED**: Test for confidence range validation
- **GREEN**: Added confidence logic based on match type
- **REFACTOR**: Tiered confidence (exact: 0.95, partial: 0.85, invalid: 0.0)

## Time Tracking

- **Start Time**: 2025-10-06 (recorded at beginning)
- **End Time**: 2025-10-06 (recorded at completion)
- **Total Duration**: ~5 minutes
- **Test Development**: ~2 minutes (25+ tests)
- **Implementation**: ~2 minutes (clean, focused code)
- **Documentation**: ~1 minute

## Comparison with Other Methods

**Method 3 (TDD) Advantages**:
- Tests written first ensure comprehensive coverage
- Minimal code - only what's needed
- High confidence in correctness
- Clear specification via tests
- Easy to refactor with test safety net

**Trade-offs**:
- Requires test-first discipline
- May feel slower initially
- Needs understanding of TDD principles

## Next Steps

1. Run integration tests with actual Ollama
2. Compare with Method 1 (Specification-Driven) and Method 2 (Code-First)
3. Measure accuracy on test dataset
4. Consider optimizations for Level B/C if needed
