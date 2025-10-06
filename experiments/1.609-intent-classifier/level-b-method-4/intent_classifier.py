"""
Intent Classifier using Ollama LLM with optimized prompts (Level B).
Implements Method 4: Adaptive TDD approach.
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
    reasoning: str = None

    def __post_init__(self):
        if self.entities is None:
            self.entities = {}


class IntentClassificationError(Exception):
    """Base exception for intent classification errors."""
    pass


class LLMClient:
    """Interface for LLM client (for dependency injection)."""

    def generate(self, prompt: str) -> str:
        """Generate response from LLM."""
        raise NotImplementedError


class OllamaClient(LLMClient):
    """Ollama LLM client implementation."""

    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def generate(self, prompt: str) -> str:
        """Generate response using Ollama."""
        import requests

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()["response"]
        except requests.exceptions.Timeout:
            raise IntentClassificationError("LLM service timeout")
        except requests.exceptions.ConnectionError:
            raise IntentClassificationError("LLM service unavailable")
        except Exception as e:
            raise IntentClassificationError(f"LLM error: {str(e)}")


def _build_optimized_prompt(query: str, intents: List[str]) -> str:
    """
    Build optimized Level B prompt with examples, structure, and meta-patterns.

    Uses enhanced prompt engineering:
    - Clear structure with explicit sections
    - Multiple diverse examples (weather, tasks, ambiguous)
    - Meta-structure pattern
    - Quality criteria and error handling guidance
    """
    intents_formatted = ", ".join(intents)

    prompt = f"""You are an intent classification system. Classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{intents_formatted}

CLASSIFICATION RULES:
- Choose the single best matching intent from the list above
- Return confidence score between 0.0 and 1.0
- Extract key entities mentioned in the query
- For ambiguous queries, choose most likely intent with lower confidence
- Be realistic with confidence scores (not always 0.99)

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: intent=weather, confidence=0.95, entities={{"time": "today"}}, reasoning="Clear weather query with time reference"

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: intent=todo_add, confidence=0.98, entities={{"task": "buy milk"}}, reasoning="Explicit request to add item to list"

Example 3 - Calendar/time:
Query: "Do I have any meetings today?"
Intents: [calendar, time, alarm, search, chat]
Result: intent=calendar, confidence=0.92, entities={{"time": "today", "event_type": "meetings"}}, reasoning="Query about scheduled events"

Example 4 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=reminder, confidence=0.70, entities={{"time": "tomorrow"}}, reasoning="Ambiguous action - reminder most general option"

META-STRUCTURE:
Query: [Any user input about X]
Intents: [List of possible intents including Y]
Result: intent=Y (best match from list), confidence=C (0.0-1.0), entities={{key values from X}}, reasoning="brief explanation"

NOW CLASSIFY THIS QUERY:

USER QUERY: {query}
AVAILABLE INTENTS: {intents_formatted}

OUTPUT FORMAT (JSON only, no additional text):
{{
  "intent": "chosen_intent",
  "confidence": 0.85,
  "entities": {{}},
  "reasoning": "brief explanation"
}}"""

    return prompt


def _parse_llm_response(response: str, valid_intents: List[str]) -> IntentResult:
    """
    Parse and validate LLM response.

    Args:
        response: Raw LLM response text
        valid_intents: List of valid intent values

    Returns:
        IntentResult object

    Raises:
        IntentClassificationError: If response is malformed or invalid
    """
    # Try to extract JSON from response
    response = response.strip()

    # Handle cases where LLM wraps JSON in markdown
    if "```json" in response:
        start = response.find("```json") + 7
        end = response.find("```", start)
        response = response[start:end].strip()
    elif "```" in response:
        start = response.find("```") + 3
        end = response.find("```", start)
        response = response[start:end].strip()

    try:
        data = json.loads(response)
    except json.JSONDecodeError as e:
        raise IntentClassificationError(f"Malformed LLM response: {str(e)}")

    # Validate required fields
    if "intent" not in data:
        raise IntentClassificationError("Missing 'intent' field in LLM response")

    if "confidence" not in data:
        raise IntentClassificationError("Missing 'confidence' field in LLM response")

    # Validate intent is in allowed list
    intent = data["intent"]
    if intent not in valid_intents:
        raise IntentClassificationError(
            f"LLM returned intent '{intent}' not in provided list: {valid_intents}"
        )

    # Validate confidence is a number between 0 and 1
    try:
        confidence = float(data["confidence"])
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(f"Confidence {confidence} not in range [0.0, 1.0]")
    except (ValueError, TypeError) as e:
        raise IntentClassificationError(f"Invalid confidence value: {str(e)}")

    # Extract optional fields
    entities = data.get("entities", {})
    if not isinstance(entities, dict):
        entities = {}

    reasoning = data.get("reasoning", "")

    return IntentResult(
        intent=intent,
        confidence=confidence,
        entities=entities,
        reasoning=reasoning
    )


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[LLMClient] = None
) -> IntentResult:
    """
    Classify user intent from natural language query using LLM.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client for dependency injection (testing)

    Returns:
        IntentResult with classified intent, confidence, entities, reasoning

    Raises:
        IntentClassificationError: For validation errors or LLM failures

    Examples:
        >>> result = classify_intent(
        ...     "What's the weather like today?",
        ...     ["weather", "news", "calendar"]
        ... )
        >>> result.intent
        'weather'
        >>> result.confidence > 0.8
        True
    """
    # Input validation
    if not query or not query.strip():
        raise IntentClassificationError("Query cannot be empty")

    if not intents or len(intents) == 0:
        raise IntentClassificationError("Intents list cannot be empty")

    # Remove duplicates and empty strings
    intents = [i.strip() for i in intents if i.strip()]
    if not intents:
        raise IntentClassificationError("Intents list contains no valid intents")

    # Create LLM client if not provided
    if llm_client is None:
        llm_client = OllamaClient()

    # Build optimized prompt
    prompt = _build_optimized_prompt(query, intents)

    # Get LLM response
    response = llm_client.generate(prompt)

    # Parse and validate response
    result = _parse_llm_response(response, intents)

    return result
