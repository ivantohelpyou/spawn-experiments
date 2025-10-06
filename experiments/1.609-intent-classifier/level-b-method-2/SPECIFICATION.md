# Intent Classifier Specification - Level B (Optimized Prompts)

## Overview

This document specifies the design and implementation of an intent classification system that uses optimized LLM prompts to classify user queries into predefined intent categories. This is part of Level B testing, which focuses on applying advanced prompt engineering techniques to improve classification accuracy.

## Objectives

1. Create a robust intent classification function that uses optimized prompts
2. Support dependency injection for testability
3. Provide comprehensive error handling
4. Enable realistic confidence scoring and entity extraction
5. Handle ambiguous queries gracefully

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                   classify_intent()                         │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │  1. Input Validation                                │   │
│  │     - Check query is non-empty                      │   │
│  │     - Check intents list is non-empty               │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  2. Prompt Construction (OPTIMIZED)                 │   │
│  │     - Build structured prompt with:                 │   │
│  │       * System role definition                      │   │
│  │       * Intent descriptions                         │   │
│  │       * Classification rules                        │   │
│  │       * Multiple diverse examples                   │   │
│  │       * Meta-structure pattern                      │   │
│  │       * Quality criteria                            │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  3. LLM Invocation                                  │   │
│  │     - Call Ollama with llama3.2                     │   │
│  │     - Handle timeouts and errors                    │   │
│  │     - Get JSON response                             │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  4. Response Processing                             │   │
│  │     - Parse JSON response                           │   │
│  │     - Validate intent is in provided list           │   │
│  │     - Normalize confidence to 0.0-1.0               │   │
│  │     - Extract entities and reasoning                │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  5. Return IntentResult                             │   │
│  └────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Data Models

#### IntentResult
```python
@dataclass
class IntentResult:
    intent: str              # Must be from provided intents list
    confidence: float        # Range: 0.0 to 1.0
    entities: Dict[str, Any] # Extracted entities (default: {})
    reasoning: str           # Brief explanation (default: "")
```

#### Function Signature
```python
def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Callable] = None
) -> IntentResult
```

## Optimized Prompt Engineering (Level B)

### Key Optimization Techniques

1. **Clear Structure**
   - Explicit system role definition
   - Clearly formatted intent list
   - Numbered classification rules
   - Structured output format specification

2. **Multiple Diverse Examples** (minimum 3)
   - Weather domain example
   - Task management example
   - Ambiguous query example
   - Show different confidence levels
   - Include entity extraction patterns

3. **Meta-Structure Pattern**
   - Abstract template showing general transformation
   - Helps LLM understand the pattern beyond specific examples
   - Format: Query → Intents → Result with intent, confidence, entities

4. **Quality Criteria**
   - Single best intent selection
   - Realistic confidence scores (not always 0.99)
   - Entity extraction from query
   - Handling of ambiguous cases

5. **Error Handling Guidance**
   - Instructions for ambiguous queries
   - How to handle multiple possible intents
   - Confidence scoring for unclear cases

### Prompt Template Structure

```
[System Role Definition]
You are an intent classification system...

[Available Intents Section]
AVAILABLE INTENTS:
- intent_1
- intent_2
...

[Classification Rules]
CLASSIFICATION RULES:
1. Choose single best matching intent
2. Return confidence score 0.0-1.0
3. Extract key entities
4. For ambiguous queries, choose most likely

[Diverse Examples]
EXAMPLES:

Example 1 - [Domain]:
Query: "..."
Intents: [...]
Result: intent=X, confidence=Y, entities={...}

Example 2 - [Different Domain]:
...

Example 3 - [Ambiguous Case]:
...

[Meta-Structure]
META-STRUCTURE:
Query: [Any user input about X]
Intents: [List including Y]
Result: intent=Y, confidence=C, entities={...}

[User Input]
USER QUERY: {query}
AVAILABLE INTENTS: {intents}

[Output Format]
OUTPUT FORMAT (JSON):
{
  "intent": "chosen_intent",
  "confidence": 0.0-1.0,
  "entities": {},
  "reasoning": "brief explanation"
}
```

## Error Handling

### Error Cases and Responses

| Error Case | Detection | Response |
|------------|-----------|----------|
| Empty query | `not query or not query.strip()` | Raise `ValueError("Query cannot be empty")` |
| Empty intents | `not intents or len(intents) == 0` | Raise `ValueError("Intents list cannot be empty")` |
| LLM timeout | Exception from LLM client | Raise `RuntimeError("LLM service timeout")` |
| LLM unavailable | Connection error | Raise `RuntimeError("LLM service unavailable")` |
| Malformed JSON | JSON parse error | Raise `ValueError("Invalid LLM response format")` |
| Invalid intent | Intent not in list | Map to closest match or raise `ValueError("Invalid intent returned")` |

### Error Handling Strategy

1. **Validation Phase**: Check inputs before LLM call
2. **LLM Call Phase**: Wrap in try-except for network/service errors
3. **Parsing Phase**: Validate JSON structure and content
4. **Post-Processing Phase**: Verify intent validity, normalize confidence

## Interface Specifications

### Primary Function

```python
def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Callable] = None
) -> IntentResult
```

**Parameters:**
- `query`: Non-empty string containing user's natural language input
- `intents`: Non-empty list of strings representing valid intent categories
- `llm_client`: Optional callable for dependency injection (testing)
  - If None, uses default Ollama client
  - If provided, called as: `llm_client(prompt: str) -> str`

**Returns:**
- `IntentResult` object with validated intent, confidence, entities, reasoning

**Raises:**
- `ValueError`: For invalid inputs or malformed responses
- `RuntimeError`: For LLM service errors

### Helper Functions

```python
def _create_optimized_prompt(query: str, intents: List[str]) -> str
    """Build optimized prompt with examples and meta-structure."""

def _parse_llm_response(response: str) -> Dict[str, Any]
    """Parse and validate JSON response from LLM."""

def _validate_intent(intent: str, valid_intents: List[str]) -> str
    """Ensure intent is from valid list, raise error if not."""

def _normalize_confidence(confidence: float) -> float
    """Ensure confidence is in range 0.0-1.0."""
```

## Test Plan

### Unit Tests

#### 1. Basic Functionality Tests
- Test successful classification with clear queries
- Test confidence scores are in valid range
- Test entity extraction works
- Test reasoning is provided

#### 2. Input Validation Tests
- Test empty query raises ValueError
- Test empty intents list raises ValueError
- Test whitespace-only query raises ValueError

#### 3. LLM Response Tests
- Test malformed JSON response handling
- Test invalid intent returned (not in list)
- Test missing required fields in response
- Test confidence out of range

#### 4. Error Handling Tests
- Test LLM timeout exception
- Test LLM connection error
- Test service unavailable scenario

#### 5. Edge Case Tests
- Test single-intent list
- Test very long query
- Test ambiguous query (lower confidence expected)
- Test special characters in query

#### 6. Integration Tests (with mocks)
- Test with weather domain queries
- Test with task management queries
- Test with calendar/time queries
- Test with search queries

### Test Data

Use queries from `/home/ivanadamin/spawn-experiments/experiments/1.609-intent-classifier/test_dataset.json`:
- Weather queries (IDs 1-4)
- Task management queries (IDs 5-8)
- Calendar/time queries (IDs 9-12)
- Search queries (IDs 13-16)
- Ambiguous queries (IDs 17-19)
- Edge cases (ID 20)

### Mock Strategy

```python
class MockLLMClient:
    def __init__(self, responses: Dict[str, str]):
        self.responses = responses
        self.call_count = 0

    def __call__(self, prompt: str) -> str:
        self.call_count += 1
        # Return predefined response based on prompt content
        # or raise exceptions for error testing
        return self.responses.get(prompt, default_response)
```

## Implementation Notes

### Dependencies
- Python 3.8+
- `ollama` library for LLM interaction
- `pytest` for testing
- `dataclasses` for IntentResult
- `json` for response parsing
- `typing` for type hints

### Performance Considerations
- LLM call is the bottleneck (typically 1-3 seconds)
- Prompt optimization aims to improve accuracy, not speed
- Caching could be added for identical queries (not in scope)

### Quality Metrics
- Classification accuracy on test dataset
- Confidence score realism (not always 0.99)
- Entity extraction success rate
- Error handling coverage

## Comparison to Level A

Level B improves upon Level A (basic prompts) by:

1. **Structured Prompting**: Clear sections vs. simple instruction
2. **Multiple Examples**: 3+ diverse examples vs. 0-1 examples
3. **Meta-Structure**: Abstract pattern shown explicitly
4. **Quality Criteria**: Explicit guidance on good classification
5. **Error Handling in Prompt**: Instructions for ambiguous cases

Expected improvements:
- Higher classification accuracy
- More realistic confidence scores
- Better entity extraction
- Improved handling of ambiguous queries

## Success Criteria

1. All unit tests pass
2. Error cases handled gracefully
3. Returned intent always from provided list
4. Confidence scores in range 0.0-1.0
5. Entities extracted when present
6. Reasoning provided for decisions

## Time Tracking

- Specification phase: Document architecture and design
- Implementation phase: Write code based on specification
- Testing phase: Create and run comprehensive tests

Estimated time:
- Specification: 2-3 minutes
- Implementation: 3-4 minutes
- Testing: 2-3 minutes
- Total: 7-10 minutes
