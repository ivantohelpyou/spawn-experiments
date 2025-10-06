"""
Intent Classifier with Optimized Prompts (Level B)

This module implements an intent classification system using optimized prompt
engineering techniques for improved accuracy and reliability.
"""

import json
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable


@dataclass
class IntentResult:
    """Result of intent classification."""
    intent: str
    confidence: float
    entities: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Callable] = None
) -> IntentResult:
    """
    Classify user intent from natural language query using optimized LLM prompts.

    This function uses advanced prompt engineering techniques including:
    - Clear structured prompts
    - Multiple diverse examples
    - Meta-structure patterns
    - Quality criteria guidance
    - Error handling instructions

    Args:
        query: Natural language user query (non-empty string)
        intents: List of possible intent categories (non-empty list)
        llm_client: Optional callable for LLM interaction (for testing)
                   If None, uses default Ollama client
                   If provided, should accept prompt string and return response string

    Returns:
        IntentResult object containing:
        - intent: Classified intent (from provided list)
        - confidence: Confidence score (0.0-1.0)
        - entities: Dictionary of extracted entities
        - reasoning: Brief explanation of classification

    Raises:
        ValueError: If query is empty, intents list is empty, or response is invalid
        RuntimeError: If LLM service is unavailable or times out
    """
    # Validation phase
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if not intents or len(intents) == 0:
        raise ValueError("Intents list cannot be empty")

    # Create optimized prompt
    prompt = _create_optimized_prompt(query, intents)

    # LLM invocation phase
    try:
        if llm_client is None:
            response = _call_ollama(prompt)
        else:
            response = llm_client(prompt)
    except ConnectionError as e:
        raise RuntimeError(f"LLM service unavailable: {e}")
    except TimeoutError as e:
        raise RuntimeError(f"LLM service timeout: {e}")
    except Exception as e:
        raise RuntimeError(f"LLM service error: {e}")

    # Response parsing phase
    parsed = _parse_llm_response(response)

    # Validation phase
    validated_intent = _validate_intent(parsed.get("intent", ""), intents)
    normalized_confidence = _normalize_confidence(parsed.get("confidence", 0.0))
    entities = parsed.get("entities", {})
    reasoning = parsed.get("reasoning", "")

    return IntentResult(
        intent=validated_intent,
        confidence=normalized_confidence,
        entities=entities,
        reasoning=reasoning
    )


def _create_optimized_prompt(query: str, intents: List[str]) -> str:
    """
    Build optimized prompt with Level B enhancements.

    Includes:
    - Clear system role
    - Structured intent list
    - Classification rules
    - Multiple diverse examples
    - Meta-structure pattern
    - Quality criteria
    - Output format specification
    """
    intents_formatted = "\n".join([f"- {intent}" for intent in intents])

    prompt = f"""You are an intent classification system. Your task is to classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{intents_formatted}

CLASSIFICATION RULES:
1. Choose the single best matching intent from the list above
2. Return a confidence score between 0.0 and 1.0
3. Extract key entities mentioned in the query
4. For ambiguous queries, choose the most likely intent with lower confidence
5. For very unclear queries, choose the best available option but indicate in reasoning

QUALITY CRITERIA:
- Select the intent that best matches the user's goal
- Use realistic confidence scores (not always 0.99)
- Extract relevant entities like time, location, task names, topics
- Provide brief reasoning for your classification

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: {{"intent": "weather", "confidence": 0.95, "entities": {{"time": "today"}}, "reasoning": "Clear weather query with time reference"}}

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: {{"intent": "todo_add", "confidence": 0.98, "entities": {{"task": "buy milk"}}, "reasoning": "Explicit add action with task item"}}

Example 3 - Calendar/time:
Query: "Do I have any meetings today?"
Intents: [calendar, alarm, time, search]
Result: {{"intent": "calendar", "confidence": 0.92, "entities": {{"time": "today", "event_type": "meetings"}}, "reasoning": "Checking schedule for specific event type"}}

Example 4 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: {{"intent": "reminder", "confidence": 0.70, "entities": {{"time": "tomorrow"}}, "reasoning": "Ambiguous 'set something' - reminder most likely for general use"}}

META-STRUCTURE:
This shows the general pattern:
Query: [Any user input about topic X]
Intents: [List of possible intents including Y]
Result: {{"intent": "Y", "confidence": C (0.0-1.0), "entities": {{key entities from X}}, "reasoning": "why Y was chosen"}}

USER QUERY: {query}
AVAILABLE INTENTS: {intents}

OUTPUT FORMAT (JSON):
Return your response as valid JSON with this exact structure:
{{
  "intent": "chosen_intent",
  "confidence": 0.0,
  "entities": {{}},
  "reasoning": "brief explanation"
}}

Respond only with the JSON object, no additional text."""

    return prompt


def _parse_llm_response(response: str) -> Dict[str, Any]:
    """
    Parse and validate JSON response from LLM.

    Args:
        response: Raw string response from LLM

    Returns:
        Parsed dictionary with intent, confidence, entities, reasoning

    Raises:
        ValueError: If response is not valid JSON or missing required fields
    """
    # Try to extract JSON if there's extra text
    response = response.strip()

    # Find JSON object in response
    start = response.find('{')
    end = response.rfind('}')

    if start == -1 or end == -1:
        raise ValueError("Invalid LLM response format: No JSON object found")

    json_str = response[start:end+1]

    try:
        parsed = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid LLM response format: {e}")

    # Validate required fields
    if "intent" not in parsed:
        raise ValueError("Invalid LLM response: missing 'intent' field")

    if "confidence" not in parsed:
        raise ValueError("Invalid LLM response: missing 'confidence' field")

    return parsed


def _validate_intent(intent: str, valid_intents: List[str]) -> str:
    """
    Ensure intent is from the valid list.

    Args:
        intent: Intent returned by LLM
        valid_intents: List of valid intent categories

    Returns:
        Validated intent string

    Raises:
        ValueError: If intent is not in valid_intents list
    """
    if intent not in valid_intents:
        raise ValueError(
            f"Invalid intent returned: '{intent}' not in {valid_intents}"
        )

    return intent


def _normalize_confidence(confidence: float) -> float:
    """
    Ensure confidence is in valid range 0.0-1.0.

    Args:
        confidence: Confidence value from LLM

    Returns:
        Normalized confidence in range [0.0, 1.0]
    """
    if not isinstance(confidence, (int, float)):
        return 0.0

    # Clamp to valid range
    return max(0.0, min(1.0, float(confidence)))


def _call_ollama(prompt: str) -> str:
    """
    Call Ollama LLM service with the prompt.

    Args:
        prompt: Formatted prompt string

    Returns:
        Response string from LLM

    Raises:
        ConnectionError: If cannot connect to Ollama
        TimeoutError: If request times out
        RuntimeError: For other LLM service errors
    """
    try:
        import ollama
    except ImportError:
        raise RuntimeError(
            "Ollama library not installed. Install with: pip install ollama"
        )

    try:
        response = ollama.chat(
            model='llama3.2',
            messages=[
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
        )

        return response['message']['content']

    except Exception as e:
        # Map common exceptions
        error_msg = str(e).lower()
        if 'connection' in error_msg or 'connect' in error_msg:
            raise ConnectionError(f"Cannot connect to Ollama: {e}")
        elif 'timeout' in error_msg:
            raise TimeoutError(f"Ollama request timeout: {e}")
        else:
            raise RuntimeError(f"Ollama error: {e}")
