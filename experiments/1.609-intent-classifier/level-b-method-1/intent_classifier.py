"""
Intent Classifier - Level B (Optimized Prompts)
Method 1: Immediate Implementation

Classifies user intent from natural language queries using LLM with optimized prompts.
"""

import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass


@dataclass
class IntentResult:
    """Result of intent classification."""
    intent: str
    confidence: float
    entities: Dict[str, Any] = None
    reasoning: str = ""

    def __post_init__(self):
        if self.entities is None:
            self.entities = {}


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult:
    """
    Classify user intent from natural language query.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client for testing (uses Ollama by default)

    Returns:
        IntentResult with classified intent, confidence, entities, and reasoning

    Raises:
        ValueError: If query is empty or intents list is empty
        RuntimeError: If LLM service is unavailable or returns invalid response
    """
    # Input validation
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if not intents:
        raise ValueError("Intents list cannot be empty")

    # Build optimized prompt
    prompt = _build_optimized_prompt(query, intents)

    # Get LLM response
    if llm_client is None:
        # Use real Ollama client
        import requests
        try:
            response = requests.post(
                'http://localhost:11434/api/generate',
                json={
                    'model': 'llama3.2',
                    'prompt': prompt,
                    'stream': False
                },
                timeout=30
            )
            response.raise_for_status()
            llm_output = response.json()['response']
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"LLM service unavailable: {e}")
    else:
        # Use injected client (for testing)
        try:
            llm_output = llm_client.generate(prompt)
        except Exception as e:
            raise RuntimeError(f"LLM client error: {e}")

    # Parse LLM response
    result = _parse_llm_response(llm_output, intents)

    return result


def _build_optimized_prompt(query: str, intents: List[str]) -> str:
    """
    Build optimized prompt using Level B prompt engineering techniques.

    Uses:
    - Clear structure with explicit sections
    - Multiple diverse examples
    - Meta-structure patterns
    - Quality criteria
    - Error handling guidance
    """
    intents_str = ", ".join(intents)

    prompt = f"""You are an intent classification system. Classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{intents_str}

CLASSIFICATION RULES:
- Choose the single best matching intent from the available list
- Return confidence score between 0.0 and 1.0
- Extract key entities mentioned in the query
- For ambiguous queries, choose the most likely intent with lower confidence (0.6-0.8)
- For clear queries, use higher confidence (0.85-0.98)
- Never use perfect 1.0 confidence unless absolutely certain

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: intent=weather, confidence=0.95, entities={{"time": "today"}}, reasoning="Clear weather query with specific time reference"

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: intent=todo_add, confidence=0.98, entities={{"task": "buy milk"}}, reasoning="Explicit add action with specific task item"

Example 3 - Calendar/time:
Query: "Set an alarm for 7am"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=alarm, confidence=0.97, entities={{"time": "7am"}}, reasoning="Clear alarm setting request with specific time"

Example 4 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=reminder, confidence=0.70, entities={{"time": "tomorrow"}}, reasoning="Ambiguous request - reminder is most general option for unspecified 'something'"

Example 5 - Search query:
Query: "How do I make pasta?"
Intents: [search, chat, recipe, cooking]
Result: intent=search, confidence=0.92, entities={{"topic": "make pasta", "type": "how-to"}}, reasoning="Information seeking query requiring search"

META-STRUCTURE:
Query: [Any user input about X]
Intents: [List of possible intents including Y]
Result: intent=Y (best match from list), confidence=C (0.0-1.0, realistic), entities={{extracted from X}}, reasoning="brief explanation"

QUALITY CRITERIA FOR CLASSIFICATION:
- Intent MUST be exactly one of the provided intents (critical!)
- Confidence should reflect actual certainty (not always high)
- Entities should capture key information from query
- Reasoning should briefly explain the choice

USER QUERY: {query}
AVAILABLE INTENTS: {intents_str}

OUTPUT FORMAT (JSON only, no other text):
{{
  "intent": "chosen_intent",
  "confidence": 0.85,
  "entities": {{}},
  "reasoning": "brief explanation"
}}"""

    return prompt


def _parse_llm_response(llm_output: str, intents: List[str]) -> IntentResult:
    """
    Parse LLM response and validate intent is from provided list.

    Args:
        llm_output: Raw LLM response text
        intents: List of valid intents

    Returns:
        IntentResult object

    Raises:
        RuntimeError: If response is malformed or invalid
    """
    try:
        # Extract JSON from response (LLM might include extra text)
        json_start = llm_output.find('{')
        json_end = llm_output.rfind('}') + 1

        if json_start == -1 or json_end == 0:
            raise ValueError("No JSON found in response")

        json_str = llm_output[json_start:json_end]
        data = json.loads(json_str)

        # Validate required fields
        if 'intent' not in data:
            raise ValueError("Missing 'intent' field in response")

        if 'confidence' not in data:
            raise ValueError("Missing 'confidence' field in response")

        intent = data['intent']
        confidence = float(data['confidence'])
        entities = data.get('entities', {})
        reasoning = data.get('reasoning', '')

        # Validate intent is from provided list
        if intent not in intents:
            # Try to find closest match (case-insensitive)
            intent_lower = intent.lower()
            for valid_intent in intents:
                if valid_intent.lower() == intent_lower:
                    intent = valid_intent
                    break
            else:
                raise ValueError(
                    f"LLM returned intent '{intent}' not in provided list: {intents}"
                )

        # Validate confidence range
        if not (0.0 <= confidence <= 1.0):
            raise ValueError(f"Confidence {confidence} out of range [0.0, 1.0]")

        return IntentResult(
            intent=intent,
            confidence=confidence,
            entities=entities,
            reasoning=reasoning
        )

    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse LLM response as JSON: {e}")
    except (ValueError, KeyError) as e:
        raise RuntimeError(f"Invalid LLM response format: {e}")
