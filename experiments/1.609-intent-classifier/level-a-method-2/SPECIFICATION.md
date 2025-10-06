# Intent Classifier - Level A (Baseline) - Specification Document

## 1. Overview

This document provides a comprehensive specification for the Intent Classifier system using baseline/minimal LLM prompts (Level A). The system classifies user natural language queries into predefined intent categories using the Ollama LLM service.

## 2. Architecture

### 2.1 System Components

```
┌─────────────────┐
│  Client Code    │
└────────┬────────┘
         │
         v
┌─────────────────────────┐
│  classify_intent()      │
│  - Input validation     │
│  - Prompt construction  │
│  - LLM invocation       │
│  - Response parsing     │
│  - Intent validation    │
└────────┬────────────────┘
         │
         v
┌─────────────────────────┐
│  LLM Client Interface   │
│  (Ollama llama3.2)      │
└─────────────────────────┘
```

### 2.2 Component Responsibilities

#### 2.2.1 Main Function (`classify_intent`)
- Validates input parameters
- Constructs baseline LLM prompt
- Invokes LLM through client interface
- Parses LLM response
- Validates returned intent against provided list
- Returns structured result

#### 2.2.2 LLM Client Interface
- Abstracts communication with Ollama service
- Supports dependency injection for testing
- Handles network/service communication

#### 2.2.3 Data Models
- `IntentResult`: Structured output containing intent, confidence, entities, reasoning

## 3. Data Structures

### 3.1 IntentResult Class

```python
@dataclass
class IntentResult:
    intent: str              # Classified intent (from provided list)
    confidence: float        # Confidence score (0.0 to 1.0)
    entities: Dict[str, str] # Extracted entities (optional)
    reasoning: str           # Brief explanation (optional)
```

**Field Specifications:**
- `intent`: Required, non-empty string, must match one item from input intents list
- `confidence`: Required, float between 0.0 and 1.0 inclusive
- `entities`: Optional dictionary mapping entity names to values
- `reasoning`: Optional string explaining classification decision

### 3.2 Function Signature

```python
def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult
```

**Parameters:**
- `query`: User's natural language query (string)
- `intents`: List of valid intent categories (List[str])
- `llm_client`: Optional LLM client for dependency injection (defaults to Ollama)

**Returns:**
- `IntentResult` object with classification results

## 4. LLM Integration - Level A (Baseline)

### 4.1 Prompt Strategy

Use minimal, straightforward prompts focused on basic functionality.

**Baseline Prompt Template:**
```
Classify this query into one of these intents: {intents}

Query: {query}

Return only the intent name.
```

### 4.2 LLM Configuration
- Model: `llama3.2` via Ollama
- Temperature: 0.0 (deterministic)
- Max tokens: 100 (short response expected)

### 4.3 Response Parsing
- Extract intent from LLM response
- Handle whitespace and formatting variations
- Default confidence: 0.8 for baseline implementation
- Entities: Empty dict for baseline (not extracted)
- Reasoning: Not provided in baseline

## 5. Error Handling

### 5.1 Input Validation Errors

| Error Condition | Validation | Exception Type | Message |
|----------------|------------|----------------|---------|
| Empty query | `len(query.strip()) == 0` | `ValueError` | "Query cannot be empty" |
| Empty intents list | `len(intents) == 0` | `ValueError` | "Intents list cannot be empty" |
| Invalid intents | Any intent is empty string | `ValueError` | "All intents must be non-empty strings" |

### 5.2 LLM Service Errors

| Error Condition | Detection | Exception Type | Message |
|----------------|-----------|----------------|---------|
| LLM unavailable | Connection failure | `ConnectionError` | "Failed to connect to LLM service" |
| Timeout | Request exceeds timeout | `TimeoutError` | "LLM request timed out" |
| Empty response | LLM returns empty/null | `ValueError` | "LLM returned empty response" |

### 5.3 Response Validation Errors

| Error Condition | Detection | Handling Strategy |
|----------------|-----------|-------------------|
| Intent not in list | Returned intent not in provided list | Return first intent with confidence 0.3 |
| Malformed response | Cannot parse LLM output | Return first intent with confidence 0.2 |
| Multiple intents returned | Response contains multiple values | Use first matching intent |

## 6. Edge Cases

### 6.1 Ambiguous Queries
- **Example**: "Set something for tomorrow"
- **Handling**: Return best-match intent with lower confidence (0.5-0.7)

### 6.2 Single Intent
- **Scenario**: Only one intent in list
- **Handling**: Return that intent with high confidence (0.9)

### 6.3 Whitespace Variations
- Leading/trailing whitespace in query: Strip before processing
- Extra whitespace in intents: Strip each intent
- Empty lines in LLM response: Ignore and extract content

### 6.4 Case Sensitivity
- Intent matching: Case-insensitive comparison
- Return intent: Use exact case from provided list

## 7. Testing Strategy

### 7.1 Unit Tests (Mocked LLM)

#### 7.1.1 Happy Path Tests
- Test correct intent classification
- Test confidence score presence
- Test IntentResult structure

#### 7.1.2 Input Validation Tests
- Empty query string → ValueError
- Empty intents list → ValueError
- Whitespace-only query → ValueError
- None values → ValueError

#### 7.1.3 Error Handling Tests
- LLM connection failure → ConnectionError
- LLM timeout → TimeoutError
- Empty LLM response → ValueError

#### 7.1.4 Response Parsing Tests
- Intent not in list → Returns fallback
- Malformed response → Returns fallback
- Extra whitespace in response → Handles correctly
- Case variations → Matches correctly

#### 7.1.5 Edge Case Tests
- Single intent in list → Returns that intent
- Very long query → Handles gracefully
- Special characters in query → Processes correctly
- Ambiguous queries → Returns reasonable result

### 7.2 Mock Strategy

**Mock LLM Response Format:**
```python
class MockLLMClient:
    def generate(self, prompt: str) -> Dict[str, str]:
        return {"response": "mocked_intent"}
```

**Test Categories:**
1. Direct mocking: Return exact intent names
2. Format variations: Test whitespace/case handling
3. Error simulation: Raise exceptions for error paths
4. Edge cases: Return unexpected formats

### 7.3 Integration Tests (Real Dataset)

Load test_dataset.json and verify:
- Classification accuracy across domains
- Confidence scores are reasonable
- Entity extraction structure (even if empty)
- Performance within acceptable bounds

## 8. Implementation Plan

### Phase 1: Data Models (2 minutes)
1. Define IntentResult dataclass
2. Add type hints and documentation

### Phase 2: Core Function (5 minutes)
1. Implement input validation
2. Create baseline prompt template
3. Integrate with Ollama client
4. Parse and validate response
5. Handle error cases

### Phase 3: LLM Client (2 minutes)
1. Create default Ollama client
2. Support dependency injection
3. Configure model parameters

### Phase 4: Testing (8 minutes)
1. Create mock LLM client
2. Write unit tests for all paths
3. Write error handling tests
4. Write edge case tests
5. Verify test coverage

### Phase 5: Validation (3 minutes)
1. Test with real dataset
2. Verify output format
3. Document findings

**Total Estimated Time: 20 minutes**

## 9. Performance Requirements

- Response time: < 5 seconds per classification (network dependent)
- Memory: < 100MB for classifier code (excluding LLM)
- Concurrent requests: Not required for baseline

## 10. Dependencies

```
ollama (Python client)
pytest
typing (built-in)
dataclasses (built-in)
```

## 11. Success Criteria

1. All unit tests pass (>95% code coverage)
2. Handles all error cases gracefully
3. Returns valid IntentResult for all valid inputs
4. Intent is always from provided list (or fallback)
5. Confidence score is always between 0.0 and 1.0
6. Code is readable and documented

## 12. Future Enhancements (Out of Scope for Level A)

- Entity extraction from query
- Reasoning explanation generation
- Confidence score from LLM
- Multi-intent classification
- Prompt optimization (Level B)
- Few-shot examples (Level C)

## 13. API Examples

### Example 1: Basic Weather Query
```python
result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)
# Expected:
# IntentResult(
#     intent="weather",
#     confidence=0.8,
#     entities={},
#     reasoning=""
# )
```

### Example 2: Task Management
```python
result = classify_intent(
    query="Add buy milk to my todo list",
    intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"]
)
# Expected:
# IntentResult(
#     intent="todo_add",
#     confidence=0.8,
#     entities={},
#     reasoning=""
# )
```

### Example 3: Error Case
```python
try:
    result = classify_intent(
        query="",
        intents=["weather", "news"]
    )
except ValueError as e:
    print(e)  # "Query cannot be empty"
```

## 14. Implementation Notes

- Use simple string formatting for prompts (no templates)
- Keep LLM interaction minimal and direct
- Focus on correctness over optimization
- Prioritize error handling and validation
- Make testing easy through dependency injection
