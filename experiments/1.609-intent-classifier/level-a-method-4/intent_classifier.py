"""Intent Classifier - Level A (Baseline Prompts)

Method 4: Adaptive TDD implementation with strategic test coverage.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Any
import json
import re


@dataclass
class IntentResult:
    """Result of intent classification."""
    intent: str
    confidence: float
    entities: Optional[Dict[str, Any]] = None
    reasoning: Optional[str] = None


class IntentClassificationError(Exception):
    """Base exception for intent classification errors."""
    pass


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult:
    """Classify user intent from natural language query.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client for dependency injection (default: Ollama)

    Returns:
        IntentResult with classified intent and metadata

    Raises:
        IntentClassificationError: For validation errors or LLM failures
    """
    # Input validation
    if not query or not query.strip():
        raise IntentClassificationError("Query cannot be empty")

    if not intents:
        raise IntentClassificationError("Intents list cannot be empty")

    # Initialize LLM client if not provided
    if llm_client is None:
        try:
            import ollama
            llm_client = ollama
        except ImportError:
            raise IntentClassificationError("Ollama not installed and no LLM client provided")

    # Build baseline prompt (Level A)
    intents_str = ", ".join(intents)
    prompt = f"""Classify this query into one of these intents: {intents_str}

Query: {query}

Return only the intent name."""

    # Call LLM
    try:
        response = llm_client.generate(
            model='llama3.2',
            prompt=prompt,
            options={'temperature': 0.1}  # Low temperature for consistent classification
        )

        if not response or 'response' not in response:
            raise IntentClassificationError("Invalid LLM response format")

        llm_output = response['response'].strip()

    except Exception as e:
        if "connection" in str(e).lower() or "timeout" in str(e).lower():
            raise IntentClassificationError(f"LLM service unavailable: {e}")
        raise IntentClassificationError(f"LLM error: {e}")

    # Parse and validate response
    classified_intent = _extract_intent(llm_output, intents)

    if classified_intent not in intents:
        raise IntentClassificationError(
            f"LLM returned invalid intent: {classified_intent}. Must be one of: {intents}"
        )

    # Calculate simple confidence (can be enhanced in higher levels)
    confidence = _calculate_confidence(llm_output, classified_intent)

    return IntentResult(
        intent=classified_intent,
        confidence=confidence,
        entities={},
        reasoning=None
    )


def _extract_intent(llm_output: str, intents: List[str]) -> str:
    """Extract intent from LLM output with fuzzy matching.

    Args:
        llm_output: Raw LLM response
        intents: List of valid intents

    Returns:
        Extracted intent string
    """
    # Try exact match first (case insensitive)
    output_lower = llm_output.lower().strip()

    for intent in intents:
        if intent.lower() == output_lower:
            return intent

    # Try to find intent in output (may have extra text)
    for intent in intents:
        if intent.lower() in output_lower:
            return intent

    # Try to extract first word/phrase
    # Remove common prefixes
    cleaned = re.sub(r'^(the\s+intent\s+is:?\s*|intent:\s*|classification:\s*)',
                     '', output_lower, flags=re.IGNORECASE)
    cleaned = cleaned.strip().split()[0] if cleaned.split() else ""

    for intent in intents:
        if intent.lower() == cleaned:
            return intent

    # Last resort: return first intent in list (fallback)
    # This will trigger validation error if LLM gave garbage
    return llm_output.strip().split()[0] if llm_output.strip() else intents[0]


def _calculate_confidence(llm_output: str, classified_intent: str) -> float:
    """Calculate confidence score based on LLM output clarity.

    Simple heuristic:
    - Exact match with no extra text: 0.95
    - Intent found in output: 0.85
    - Had to parse/clean: 0.75

    Args:
        llm_output: Raw LLM response
        classified_intent: Extracted intent

    Returns:
        Confidence score between 0.0 and 1.0
    """
    output_lower = llm_output.lower().strip()
    intent_lower = classified_intent.lower()

    # Exact match
    if output_lower == intent_lower:
        return 0.95

    # Intent is in output but with extra text
    if intent_lower in output_lower:
        # Check if it's the main content
        if output_lower.startswith(intent_lower):
            return 0.90
        return 0.85

    # Had to do fuzzy matching
    return 0.75
