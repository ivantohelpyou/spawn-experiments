#!/usr/bin/env python3
"""
Intent Classifier - Level A+ (Enhanced Baseline)

Hybrid approach:
- Intent descriptions provide semantic context
- One example per intent demonstrates pattern matching
- Simple output format (no JSON parsing complexity)
- Target: 85-90% accuracy with 0 parsing errors

Design decisions:
- Descriptions explain what each intent means (fixes calendar/search confusion)
- Single example per intent keeps prompt concise
- Output expects just the intent name (robust parsing)
- Falls back gracefully on unclear responses
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class IntentResult:
    """Classification result with confidence and reasoning."""
    intent: str
    confidence: float
    reasoning: str


class IntentClassifier:
    """
    Enhanced baseline intent classifier using LLM.

    Improvements over Level A:
    - Intent descriptions for semantic understanding
    - One example per intent for pattern matching
    - Same simple output format for reliability
    """

    def __init__(self, llm_client=None):
        """
        Initialize classifier.

        Args:
            llm_client: Optional LLM client. If None, uses Ollama with llama3.2
        """
        self.llm = llm_client
        if self.llm is None:
            try:
                import ollama
                self.llm = ollama
            except ImportError:
                raise RuntimeError(
                    "Ollama not installed and no LLM client provided. "
                    "Install with: pip install ollama"
                )

    def _build_prompt(self, query: str, intents: List[str]) -> str:
        """
        Build enhanced prompt with descriptions and examples.

        Key improvements:
        - Descriptions clarify intent boundaries (calendar vs todo_list)
        - Examples demonstrate typical query patterns
        - Still outputs just the intent name (simple parsing)
        """
        # Define intent descriptions and examples
        intent_info = {
            "weather": {
                "description": "Questions about current or future weather conditions, temperature, or forecast",
                "example": "What's the temperature today?"
            },
            "todo_add": {
                "description": "Requests to create a task, reminder, or add something to a todo list",
                "example": "Remind me to buy milk"
            },
            "todo_list": {
                "description": "Requests to view, read, or show existing tasks or todo items",
                "example": "What's on my todo list?"
            },
            "calendar": {
                "description": "Questions about scheduled events, meetings, appointments, or calendar availability",
                "example": "Do I have any meetings today?"
            },
            "search": {
                "description": "Requests to find information, look up facts, or search for something",
                "example": "Find me a good restaurant nearby"
            },
            "chat": {
                "description": "General conversation, greetings, or questions not related to specific tasks",
                "example": "How are you doing?"
            }
        }

        # Build intent list with descriptions and examples
        intent_list = []
        for intent in intents:
            if intent in intent_info:
                info = intent_info[intent]
                intent_list.append(
                    f"- {intent}: {info['description']}\n  Example: \"{info['example']}\""
                )
            else:
                intent_list.append(f"- {intent}")

        prompt = f"""Classify the user's query into one of these intents:

{chr(10).join(intent_list)}

User query: "{query}"

Respond with just the intent name (e.g., "weather" or "search")."""

        return prompt

    def classify_intent(self, query: str, intents: List[str]) -> IntentResult:
        """
        Classify a user query into one of the provided intents.

        Args:
            query: User's natural language query
            intents: List of possible intent names

        Returns:
            IntentResult with classified intent, confidence, and reasoning
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if not intents:
            raise ValueError("Must provide at least one intent")

        # Build enhanced prompt
        prompt = self._build_prompt(query, intents)

        # Call LLM
        try:
            response = self.llm.chat(
                model="llama3.2",
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            raw_response = response['message']['content'].strip()

            # Parse response - expect just the intent name
            predicted_intent = raw_response.lower().strip()

            # Validate it's one of the allowed intents
            if predicted_intent not in [i.lower() for i in intents]:
                # Try to find intent name in response
                for intent in intents:
                    if intent.lower() in predicted_intent:
                        predicted_intent = intent.lower()
                        break
                else:
                    # Fallback: use first intent
                    predicted_intent = intents[0].lower()
                    return IntentResult(
                        intent=predicted_intent,
                        confidence=0.3,
                        reasoning=f"LLM response unclear: '{raw_response}'"
                    )

            # Calculate confidence based on response clarity
            confidence = self._calculate_confidence(predicted_intent, raw_response, query, intents)

            return IntentResult(
                intent=predicted_intent,
                confidence=confidence,
                reasoning=f"Matched intent: {predicted_intent}"
            )

        except Exception as e:
            # Graceful fallback
            return IntentResult(
                intent=intents[0],
                confidence=0.1,
                reasoning=f"Error during classification: {str(e)}"
            )

    def _calculate_confidence(
        self,
        predicted_intent: str,
        raw_response: str,
        query: str,
        intents: List[str]
    ) -> float:
        """
        Calculate confidence score based on response clarity.

        Heuristics:
        - Exact match to intent name: 0.95
        - Response contains only intent name: 0.90
        - Response is mostly the intent name: 0.85
        - Otherwise: 0.75
        """
        # Clean response for comparison
        response_clean = raw_response.lower().strip()

        # Exact match
        if response_clean == predicted_intent:
            return 0.95

        # Response is just the intent with punctuation/whitespace
        if response_clean.replace(".", "").replace("!", "").strip() == predicted_intent:
            return 0.90

        # Response contains intent as primary word
        words = response_clean.split()
        if words and words[0] == predicted_intent:
            return 0.85

        # Default
        return 0.75


def classify_intent(query: str, intents: List[str], llm_client=None) -> IntentResult:
    """
    Convenience function for quick classification.

    Args:
        query: User's natural language query
        intents: List of possible intent names
        llm_client: Optional LLM client

    Returns:
        IntentResult with classified intent, confidence, and reasoning
    """
    classifier = IntentClassifier(llm_client)
    return classifier.classify_intent(query, intents)
