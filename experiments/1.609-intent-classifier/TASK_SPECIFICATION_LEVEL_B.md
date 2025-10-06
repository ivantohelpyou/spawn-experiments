# Task: Intent Classifier - Level B (Optimized Prompts)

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

## LLM Prompt Guidance - LEVEL B: OPTIMIZED

**Use enhanced prompt engineering techniques for better classification accuracy.**

Apply these prompt optimization principles:

### 1. Clear Structure
Organize the prompt with explicit sections and rules:
- System role definition
- Available intents with descriptions
- Classification rules
- Output format specification

### 2. Multiple Diverse Examples
Include 3+ examples from different domains:
- Weather queries
- Task management
- Calendar/time
- Include an ambiguous query example

### 3. Meta-Structure Example
Show the transformation pattern:
```
Query: [Any user input about X]
Intents: [List including Y]
Result: intent=Y (best match), confidence=C, entities={from X}
```

### 4. Quality Criteria
Define what makes a good classification:
- Choose single best matching intent
- Realistic confidence scores (not always 0.99)
- Extract key entities mentioned
- For ambiguous queries, choose most likely

### 5. Error Handling in Prompt
Address edge cases:
- Ambiguous queries → lower confidence
- Multiple possible intents → choose most likely
- Unclear queries → indicate in reasoning

## Example Optimized Prompt Structure

```python
prompt = f"""
You are an intent classification system. Classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{format_intents_with_descriptions(intents)}

CLASSIFICATION RULES:
- Choose the single best matching intent
- Return confidence score (0.0-1.0)
- Extract key entities mentioned
- For ambiguous queries, choose most likely intent

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: intent=weather, confidence=0.95, entities={{"time": "today"}}

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: intent=todo_add, confidence=0.98, entities={{"task": "buy milk"}}

Example 3 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=reminder, confidence=0.70, entities={{"time": "tomorrow"}}

META-STRUCTURE:
Query: [Any user input about X]
Intents: [List of possible intents including Y]
Result: intent=Y (best match), confidence=C (0.0-1.0), entities={{extracted from X}}

USER QUERY: {query}
AVAILABLE INTENTS: {intents}

OUTPUT FORMAT (JSON):
{{
  "intent": "chosen_intent",
  "confidence": 0.0-1.0,
  "entities": {{}},
  "reasoning": "brief explanation"
}}
"""
```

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

## Prompt Engineering Notes

The optimized prompts should result in:
- Better classification accuracy
- More realistic confidence scores
- Better entity extraction
- Better handling of ambiguous queries

This is part of a research study testing whether prompt engineering principles generalize from creative tasks (haiku) to analytical tasks (classification).
