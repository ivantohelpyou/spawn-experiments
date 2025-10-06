"""
Intent Classifier - Level A (Baseline Prompts)

This module provides intent classification functionality using baseline LLM prompts.
It classifies user queries into predefined intent categories using Ollama's llama3.2 model.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import ollama


@dataclass
class IntentResult:
    """
    Result of intent classification.

    Attributes:
        intent: The classified intent (must be from provided list)
        confidence: Confidence score between 0.0 and 1.0
        entities: Dictionary of extracted entities (optional)
        reasoning: Brief explanation of classification (optional)
    """
    intent: str
    confidence: float
    entities: Dict[str, str] = field(default_factory=dict)
    reasoning: str = ""


class DefaultOllamaClient:
    """Default Ollama client implementation."""

    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def generate(self, prompt: str) -> Dict[str, Any]:
        """
        Generate response from Ollama.

        Args:
            prompt: The prompt to send to the LLM

        Returns:
            Response dictionary with 'response' key

        Raises:
            ConnectionError: If cannot connect to Ollama service
            TimeoutError: If request times out
        """
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "temperature": 0.0,
                    "num_predict": 100
                }
            )
            return response
        except Exception as e:
            if "connection" in str(e).lower():
                raise ConnectionError("Failed to connect to LLM service") from e
            elif "timeout" in str(e).lower():
                raise TimeoutError("LLM request timed out") from e
            else:
                raise


def classify_intent(
    query: str,
    intents: List[str],
    llm_client: Optional[Any] = None
) -> IntentResult:
    """
    Classify user intent from natural language query.

    Uses baseline/minimal LLM prompts (Level A) to classify the query
    into one of the provided intent categories.

    Args:
        query: Natural language user query
        intents: List of possible intent categories
        llm_client: Optional LLM client for dependency injection (for testing)

    Returns:
        IntentResult object with classification results

    Raises:
        ValueError: If query is empty, intents list is empty, or invalid inputs
        ConnectionError: If cannot connect to LLM service
        TimeoutError: If LLM request times out

    Examples:
        >>> result = classify_intent(
        ...     query="What's the weather like today?",
        ...     intents=["weather", "news", "calendar"]
        ... )
        >>> result.intent
        'weather'
    """
    # Input validation
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if not intents or len(intents) == 0:
        raise ValueError("Intents list cannot be empty")

    # Validate all intents are non-empty strings
    for intent in intents:
        if not intent or not isinstance(intent, str) or not intent.strip():
            raise ValueError("All intents must be non-empty strings")

    # Clean inputs
    query = query.strip()
    intents = [intent.strip() for intent in intents]

    # Create LLM client if not provided
    if llm_client is None:
        llm_client = DefaultOllamaClient()

    # Construct baseline prompt (Level A - minimal/straightforward)
    prompt = f"""Classify this query into one of these intents: {', '.join(intents)}

Query: {query}

Return only the intent name."""

    # Invoke LLM
    try:
        response = llm_client.generate(prompt)
    except (ConnectionError, TimeoutError):
        # Re-raise these specific errors
        raise
    except Exception as e:
        # Wrap other exceptions
        raise ConnectionError(f"Failed to connect to LLM service: {e}") from e

    # Parse response
    if not response or "response" not in response:
        raise ValueError("LLM returned empty response")

    llm_output = response["response"]

    if not llm_output or not llm_output.strip():
        raise ValueError("LLM returned empty response")

    # Extract intent from response (handle whitespace and case variations)
    predicted_intent = llm_output.strip().lower()

    # Validate that returned intent is in the provided list
    # Create case-insensitive mapping
    intent_map = {intent.lower(): intent for intent in intents}

    if predicted_intent in intent_map:
        # Found exact match (case-insensitive)
        matched_intent = intent_map[predicted_intent]
        confidence = 0.8  # Baseline confidence for valid match
    else:
        # Intent not in list - try partial matching
        matched = False
        for intent_lower, intent_original in intent_map.items():
            if intent_lower in predicted_intent or predicted_intent in intent_lower:
                matched_intent = intent_original
                confidence = 0.5  # Lower confidence for partial match
                matched = True
                break

        if not matched:
            # No match found - return first intent as fallback
            matched_intent = intents[0]
            confidence = 0.3  # Low confidence for fallback

    # Create result
    result = IntentResult(
        intent=matched_intent,
        confidence=confidence,
        entities={},  # Not extracted in baseline
        reasoning=""  # Not provided in baseline
    )

    return result
