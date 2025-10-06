# Intent Classifier - Level A, Method 1

## Method: Immediate Implementation

This implementation follows Method 1 approach: starting coding immediately without extensive planning, focusing on getting working functionality quickly.

## Implementation Details

### Core Functionality
- **Function**: `classify_intent(query, intents, llm_client=None)`
- **LLM Model**: llama3.2 via Ollama
- **Prompt Strategy**: Level A - Baseline/minimal prompts

### Baseline Prompt Structure
```python
prompt = f"""Classify this query into one of these intents: {', '.join(intents)}

Query: {query}

Return only the intent name."""
```

Simple and direct, without advanced prompt engineering techniques.

### Key Features
1. Input validation (empty query, empty intents)
2. Dependency injection for testing (llm_client parameter)
3. Case-insensitive intent matching
4. Robust response parsing (handles punctuation, extra text)
5. Partial matching fallback for imperfect LLM responses
6. Comprehensive error handling

### Error Handling
- Empty query → `ValueError`
- Empty intents list → `ValueError`
- LLM service unavailable → `RuntimeError`
- Invalid intent response → `RuntimeError` (with partial match fallback)

## Testing

### Test Coverage
- 15 unit tests covering:
  - Basic classification scenarios
  - All error cases
  - Edge cases (case sensitivity, punctuation)
  - Response parsing and validation
  - Prompt structure verification

### Running Tests
```bash
source venv/bin/activate
python -m pytest test_intent_classifier.py -v
```

### Test Results
All 15 tests pass:
- test_basic_classification ✓
- test_todo_add_classification ✓
- test_empty_query_raises_error ✓
- test_whitespace_only_query_raises_error ✓
- test_empty_intents_raises_error ✓
- test_llm_service_unavailable ✓
- test_llm_returns_invalid_intent ✓
- test_case_insensitive_matching ✓
- test_intent_with_punctuation_cleaned ✓
- test_partial_match_fallback ✓
- test_confidence_score_in_range ✓
- test_multiple_intents ✓
- test_result_structure ✓
- test_llm_prompt_contains_query ✓
- test_llm_prompt_contains_intents ✓

## Files Created
1. `intent_classifier.py` - Main implementation (123 lines)
2. `test_intent_classifier.py` - Pytest tests (236 lines)
3. `requirements.txt` - Dependencies
4. `README.md` - Documentation
5. `venv/` - Virtual environment

## Usage Example

```python
from intent_classifier import classify_intent

result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)

print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
```

## Implementation Notes

### Approach Characteristics (Method 1)
- Started coding immediately after reading spec
- Implemented straightforward solutions
- Tested incrementally
- Made practical decisions without over-engineering
- Focused on getting working code quickly

### Design Decisions
1. **Fixed confidence score (0.85)**: Baseline approach doesn't extract confidence from LLM
2. **Case-insensitive matching**: More robust intent validation
3. **Partial match fallback**: Handles verbose LLM responses
4. **No entity extraction**: Level A focuses on basic classification
5. **No reasoning capture**: Kept simple per baseline approach

### Potential Improvements (for higher levels)
- Dynamic confidence scoring based on LLM response
- Entity extraction from query
- Reasoning capture
- Multi-turn clarification for ambiguous queries
- Confidence thresholds and fallback handling
- Caching for repeated queries
