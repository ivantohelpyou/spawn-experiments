# Task: Intent Classifier - Level A (Baseline Prompts)

## Objective

Create a Python function that classifies user intent from natural language queries using local LLM (Ollama).

## Function Signature

```python
def classify_intent(query: str, intents: List[str]) -> IntentResult
```

## Requirements

### Input
- `query`: Natural language user query (string)
- `intents`: List of possible intent categories (List[str])

### Output
Return `IntentResult` object with:
- `intent`: Classified intent (must be from the provided list)
- `confidence`: Confidence score (0.0-1.0 float)
- `entities`: Dictionary of extracted entities (optional)
- `reasoning`: Brief explanation (optional)

### Technical Requirements
1. Use Ollama with `llama3.2` model
2. Support dependency injection for testing (pass `llm_client` parameter)
3. Validate: returned intent must be from provided list
4. Error handling: empty query, empty intent list, LLM timeout
5. Include pytest tests with mocked LLM

## LLM Prompt Guidance - LEVEL A: BASELINE

**Use minimal, straightforward prompts for the LLM interaction.**

Example baseline prompt structure:
```python
prompt = f"""
Classify this query into one of these intents: {intents}

Query: {query}

Return only the intent name.
"""
```

Keep prompts simple and direct. Focus on getting the basic functionality working.

## Examples

```python
# Example 1
result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)
# Expected: IntentResult(intent="weather", confidence=0.9+)

# Example 2
result = classify_intent(
    query="Add buy milk to my todo list",
    intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"]
)
# Expected: IntentResult(intent="todo_add", confidence=0.9+)

# Example 3 - Ambiguous
result = classify_intent(
    query="Set something for tomorrow",
    intents=["alarm", "reminder", "calendar", "todo_add"]
)
# Expected: IntentResult(intent="reminder", confidence=0.6-0.8)
```

## Test Dataset

Use the test queries in `test_dataset.json` for validation.

## Error Cases to Handle

1. Empty query string
2. Empty intents list
3. LLM service unavailable
4. Malformed LLM response
5. LLM returns intent not in provided list

## Testing Requirements

- Use mocks for LLM during unit tests
- Test all error cases
- Test with various query types
- Validate output format

## Time Estimate

4-5 minutes for implementation

## Deliverables

1. `intent_classifier.py` - Main implementation
2. `test_intent_classifier.py` - Pytest tests
3. Working code that passes all tests
