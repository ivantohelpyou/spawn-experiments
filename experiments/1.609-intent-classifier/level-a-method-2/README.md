# Intent Classifier - Level A - Method 2 (Specification-Driven)

## Overview

This implementation follows Method 2 (Specification-Driven Development) for the Intent Classifier experiment at Level A (Baseline Prompts).

## Method 2 Approach

Specification-Driven Development emphasizes:
1. Creating detailed specification BEFORE coding
2. Documenting architecture, components, and interfaces
3. Planning error handling and edge cases
4. Implementing based on the specification
5. Creating comprehensive tests

## Implementation Process

### Phase 1: Specification (SPECIFICATION.md)
- Documented system architecture and components
- Defined data structures and interfaces
- Specified error handling strategies
- Planned testing approach
- Created implementation plan

### Phase 2: Implementation
- Implemented `IntentResult` dataclass
- Implemented `classify_intent()` function with baseline prompts
- Created `DefaultOllamaClient` for LLM integration
- Added comprehensive input validation
- Added error handling for all edge cases

### Phase 3: Testing
- Created 33 comprehensive unit tests
- Implemented `MockLLMClient` for testing
- Tested all happy paths, error cases, and edge cases
- Achieved 100% test pass rate

## Files

- `SPECIFICATION.md` - Detailed technical specification
- `intent_classifier.py` - Main implementation
- `test_intent_classifier.py` - Comprehensive pytest tests
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Usage

### Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Basic Usage

```python
from intent_classifier import classify_intent

# Classify a query
result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)

print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
```

### Running Tests

```bash
source venv/bin/activate
pytest test_intent_classifier.py -v
```

## Level A: Baseline Prompts

This implementation uses minimal, straightforward prompts:

```python
prompt = f"""Classify this query into one of these intents: {intents}

Query: {query}

Return only the intent name."""
```

Key characteristics:
- Simple, direct prompt structure
- No examples or demonstrations
- No complex reasoning instructions
- Fixed confidence scores (not from LLM)
- No entity extraction
- No reasoning explanation

## Test Results

All 33 tests pass successfully:

- 4 happy path tests
- 5 input validation tests
- 4 error handling tests
- 5 response parsing tests
- 8 edge case tests
- 2 default client tests
- 3 integration-style tests
- 3 baseline features tests

## Error Handling

The implementation handles:
- Empty or whitespace-only queries
- Empty intents list
- Invalid intents (empty strings)
- LLM connection failures
- LLM timeouts
- Empty LLM responses
- Intent not in provided list (fallback to first intent with low confidence)
- Malformed responses (partial matching)

## Design Decisions

1. **Case-Insensitive Matching**: Intent matching is case-insensitive but preserves the original case from the intents list
2. **Fallback Strategy**: When LLM returns an intent not in the list, return the first intent with confidence 0.3
3. **Partial Matching**: If exact match fails, attempt partial matching with lower confidence
4. **Dependency Injection**: LLM client can be injected for testing
5. **Baseline Defaults**: Entities and reasoning are empty in Level A

## Time Tracking

- Specification Time: ~53 seconds
- Implementation Time: (tracked separately)
- Total Time: (calculated at completion)

## Next Steps

Future levels (B and C) will add:
- Level B: Optimized prompts with better instructions
- Level C: Few-shot examples and advanced techniques
