"""
Intent Classifier - Level A (Baseline Prompts)
Implemented using TDD approach with minimal, straightforward prompts.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import re


@dataclass
class IntentResult:
    """Result of intent classification."""
    intent: str
    confidence: float
    entities: Optional[Dict[str, Any]] = field(default_factory=dict)
    reasoning: Optional[str] = ""


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult:
    """
    Classify user intent from natural language query using LLM.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client (for testing/dependency injection)

    Returns:
        IntentResult with classified intent, confidence, entities, and reasoning

    Raises:
        ValueError: If query is empty or intents list is empty
        RuntimeError: If LLM service is unavailable or times out
    """
    # Input validation
    if not query or query.strip() == "":
        raise ValueError("Query cannot be empty")

    if not intents or len(intents) == 0:
        raise ValueError("Intents list cannot be empty")

    # Create default Ollama client if none provided
    if llm_client is None:
        try:
            from ollama import Client
            llm_client = Client()
        except ImportError:
            raise RuntimeError("Ollama library not available and no LLM client provided")

    # Build baseline prompt (Level A)
    intent_list = ", ".join(intents)
    prompt = f"""Classify this query into one of these intents: {intent_list}

Query: {query}

Return only the intent name."""

    # Call LLM
    try:
        response = llm_client.generate(
            model="llama3.2",
            prompt=prompt
        )
    except ConnectionError as e:
        raise RuntimeError("LLM service unavailable") from e
    except TimeoutError as e:
        raise RuntimeError("LLM request timed out") from e

    # Parse LLM response
    intent, confidence = _parse_llm_response(response, intents)

    return IntentResult(
        intent=intent,
        confidence=confidence,
        entities={},
        reasoning=""
    )


def _parse_llm_response(response: Dict[str, Any], intents: List[str]) -> tuple[str, float]:
    """
    Parse LLM response and extract intent with confidence.

    Args:
        response: LLM response dictionary
        intents: Valid intent list for validation

    Returns:
        Tuple of (intent, confidence)
    """
    # Handle malformed response
    if "response" not in response:
        return intents[0], 0.0

    llm_output = response["response"].strip()

    # Try to extract valid intent from response
    # The LLM might return just the intent name or with extra text
    matched_intent = None
    confidence = 0.0

    # Check for exact match first
    if llm_output in intents:
        matched_intent = llm_output
        confidence = 0.95
    else:
        # Try to find intent within the response text
        for intent in intents:
            # Case-insensitive search for intent in response
            if re.search(r'\b' + re.escape(intent) + r'\b', llm_output, re.IGNORECASE):
                matched_intent = intent
                confidence = 0.85
                break

    # Fallback if no valid intent found
    if matched_intent is None:
        matched_intent = intents[0]
        confidence = 0.0

    return matched_intent, confidence
