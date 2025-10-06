"""
Intent Classifier - Level A (Baseline Prompts)
Method 1: Immediate Implementation

Classifies user intent from natural language queries using local LLM.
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
        llm_client: Optional LLM client for dependency injection (for testing)

    Returns:
        IntentResult with classified intent and metadata

    Raises:
        ValueError: If query is empty or intents list is empty
        RuntimeError: If LLM service is unavailable or returns invalid response
    """
    # Validate inputs
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if not intents:
        raise ValueError("Intents list cannot be empty")

    # Create LLM client if not provided
    if llm_client is None:
        try:
            import ollama
            llm_client = ollama
        except ImportError:
            raise RuntimeError("Ollama not available. Install with: pip install ollama")

    # Build baseline prompt (Level A: minimal, straightforward)
    prompt = f"""Classify this query into one of these intents: {', '.join(intents)}

Query: {query}

Return only the intent name."""

    # Call LLM
    try:
        response = llm_client.chat(
            model='llama3.2',
            messages=[{'role': 'user', 'content': prompt}]
        )

        # Extract response text
        response_text = response['message']['content'].strip()

    except Exception as e:
        raise RuntimeError(f"LLM service unavailable: {str(e)}")

    # Parse response
    predicted_intent = response_text.strip().lower()

    # Clean up response - remove quotes, periods, extra whitespace
    predicted_intent = predicted_intent.strip('"\'.,!? ')

    # Validate that returned intent is in the provided list
    intents_lower = [i.lower() for i in intents]

    if predicted_intent not in intents_lower:
        # Try to find best match
        for intent in intents_lower:
            if intent in predicted_intent or predicted_intent in intent:
                predicted_intent = intent
                break
        else:
            raise RuntimeError(
                f"LLM returned intent '{predicted_intent}' not in provided list: {intents}"
            )

    # Map back to original casing
    intent_index = intents_lower.index(predicted_intent)
    final_intent = intents[intent_index]

    # Set confidence (baseline: high confidence for now)
    confidence = 0.85

    return IntentResult(
        intent=final_intent,
        confidence=confidence,
        entities=None,
        reasoning=None
    )
