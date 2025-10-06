"""
Intent Classifier - Level B (Optimized Prompts)
Implemented using Test-Driven Development (TDD) approach
"""

import json
from dataclasses import dataclass
from typing import List, Dict, Optional, Any

# Optional import - ollama may not be installed in test environment
try:
    import ollama
except ImportError:
    ollama = None


@dataclass
class IntentResult:
    """Result of intent classification"""
    intent: str
    confidence: float
    entities: Dict[str, Any]
    reasoning: Optional[str] = None


def _validate_inputs(query: str, intents: List[str]) -> None:
    """
    Validate input parameters.

    Args:
        query: User query string
        intents: List of intent categories

    Raises:
        ValueError: If inputs are invalid
    """
    if not query or query.strip() == "":
        raise ValueError("Query cannot be empty")

    if not intents or len(intents) == 0:
        raise ValueError("Intents list cannot be empty")


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult:
    """
    Classify user intent from natural language query using optimized prompts.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client for dependency injection (for testing)

    Returns:
        IntentResult with classified intent, confidence, entities, and reasoning

    Raises:
        ValueError: If query is empty, intents list is empty, or validation fails
        RuntimeError: If LLM service is unavailable or times out
    """
    # Input validation
    _validate_inputs(query, intents)

    # Use injected client or default Ollama client
    if llm_client is None:
        if ollama is None:
            raise RuntimeError("Ollama module not installed and no client provided")
        client = ollama
    else:
        client = llm_client

    # Build optimized prompt (Level B - with examples, structure, meta-patterns)
    prompt = _build_optimized_prompt(query, intents)

    # Call LLM and parse response
    try:
        response = _call_llm(client, prompt)
        result_data = _parse_llm_response(response)
        _validate_classified_intent(result_data.get('intent'), intents)

        # Create IntentResult
        return IntentResult(
            intent=result_data['intent'],
            confidence=float(result_data.get('confidence', 0.0)),
            entities=result_data.get('entities', {}),
            reasoning=result_data.get('reasoning')
        )

    except (ValueError, RuntimeError):
        raise
    except TimeoutError as e:
        raise RuntimeError(f"LLM request timed out: {str(e)}")
    except ConnectionError as e:
        raise RuntimeError(f"LLM service unavailable: {str(e)}")
    except Exception as e:
        if "timed out" in str(e).lower():
            raise RuntimeError(f"LLM request timed out: {str(e)}")
        if "unavailable" in str(e).lower() or "connection" in str(e).lower():
            raise RuntimeError(f"LLM service unavailable: {str(e)}")
        raise


def _call_llm(client: Any, prompt: str) -> str:
    """
    Call LLM with the provided prompt.

    Args:
        client: LLM client
        prompt: Prompt text

    Returns:
        Response text from LLM

    Raises:
        Exception: If LLM call fails
    """
    response = client.chat(
        model='llama3.2',
        messages=[
            {
                'role': 'user',
                'content': prompt
            }
        ]
    )
    return response['message']['content']


def _validate_classified_intent(classified_intent: Optional[str], intents: List[str]) -> None:
    """
    Validate that the classified intent is in the provided list.

    Args:
        classified_intent: The intent returned by the LLM
        intents: List of valid intents

    Raises:
        ValueError: If intent is not in the provided list
    """
    if classified_intent not in intents:
        raise ValueError(f"Intent '{classified_intent}' not in provided list: {intents}")


def _build_optimized_prompt(query: str, intents: List[str]) -> str:
    """
    Build optimized prompt with Level B enhancements:
    - Clear structure with sections
    - Multiple diverse examples
    - Meta-structure pattern
    - Quality criteria
    - Error handling guidance
    """
    intents_formatted = ", ".join(intents)

    prompt = f"""You are an intent classification system. Classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{intents_formatted}

CLASSIFICATION RULES:
- Choose the single best matching intent from the list above
- Return confidence score between 0.0 and 1.0
- Extract key entities mentioned in the query
- For ambiguous queries, choose most likely intent with lower confidence (0.6-0.8)
- For clear queries, use higher confidence (0.9+)

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: intent=weather, confidence=0.95, entities={{"time": "today"}}, reasoning="Clear weather query about current conditions"

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: intent=todo_add, confidence=0.98, entities={{"task": "buy milk"}}, reasoning="User wants to add item to todo list"

Example 3 - Calendar/Time:
Query: "Set an alarm for 7am"
Intents: [alarm, reminder, calendar, time]
Result: intent=alarm, confidence=0.96, entities={{"time": "7am"}}, reasoning="Setting alarm for specific time"

Example 4 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=reminder, confidence=0.70, entities={{"time": "tomorrow"}}, reasoning="Ambiguous query - most likely a reminder but unclear"

META-STRUCTURE:
Query: [Any user input about X]
Intents: [List of possible intents including Y]
Result: intent=Y (best match), confidence=C (0.0-1.0), entities={{extracted key information from X}}, reasoning="brief explanation"

QUALITY CRITERIA:
- Use realistic confidence scores (not always 0.99)
- Extract entities that are actually mentioned in the query
- Provide brief reasoning for classification decision
- For unclear queries, acknowledge ambiguity in confidence score

USER QUERY: {query}
AVAILABLE INTENTS: {intents_formatted}

OUTPUT FORMAT (JSON only, no other text):
{{
  "intent": "chosen_intent",
  "confidence": 0.0-1.0,
  "entities": {{}},
  "reasoning": "brief explanation"
}}"""

    return prompt


def _parse_llm_response(response_text: str) -> Dict[str, Any]:
    """
    Parse LLM JSON response and validate required fields.

    Args:
        response_text: Raw text response from LLM

    Returns:
        Parsed JSON dictionary

    Raises:
        ValueError: If response is not valid JSON or missing required fields
    """
    try:
        # Try to extract JSON if there's extra text
        response_text = response_text.strip()

        # Find JSON object in response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1

        if start_idx == -1 or end_idx == 0:
            raise ValueError("No JSON object found in response")

        json_str = response_text[start_idx:end_idx]
        result = json.loads(json_str)

        # Validate required fields
        if 'intent' not in result:
            raise ValueError("Missing required field: 'intent'")
        if 'confidence' not in result:
            raise ValueError("Missing required field: 'confidence'")

        return result

    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")
    except Exception as e:
        if "Missing required field" in str(e):
            raise
        raise ValueError(f"Failed to parse LLM response: {str(e)}")
