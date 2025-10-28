"""
Data Extraction Tool - Implementation driven by TDD
Implements invoice parsing, JSON field extraction, and NER.

This code was developed using strict TDD:
- Tests were written FIRST
- Implementation written to make tests pass (minimal)
- Then refactored while keeping tests green
"""

import json
import ollama
from typing import Dict, List, Any, Optional
from datetime import datetime


# =============================================================================
# LLM CLIENT
# =============================================================================

class LLMClient:
    """Abstraction for LLM API calls with dependency injection support."""

    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def generate(self, model: str, prompt: str) -> dict:
        """
        Call Ollama API and return parsed JSON response.

        Args:
            model: Model name (e.g., 'llama3.2')
            prompt: Prompt text

        Returns:
            Parsed JSON response as dict

        Raises:
            ValueError: If response is not valid JSON
        """
        try:
            response = ollama.generate(model=model, prompt=prompt)
            response_text = response["response"].strip()

            # Try to extract JSON from response (may have preamble)
            if "{" in response_text:
                json_start = response_text.find("{")
                json_end = response_text.rfind("}") + 1
                response_text = response_text[json_start:json_end]

            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            raise ValueError(f"LLM error: {e}")


# =============================================================================
# VALIDATION HELPERS
# =============================================================================

def validate_invoice_math(items: List[Dict], tax: float, total: float,
                         tolerance: float = 0.01) -> Dict[str, Any]:
    """
    Validate invoice math: items + tax = total.

    Args:
        items: List of items with prices
        tax: Tax amount
        total: Total amount
        tolerance: Acceptable rounding variance

    Returns:
        Dict with validation results
    """
    items_sum = sum(item["price"] for item in items)
    expected_total = items_sum + tax

    is_correct = abs(expected_total - total) <= tolerance

    if is_correct:
        return {"math_correct": True}
    else:
        return {
            "math_correct": False,
            "expected_total": expected_total,
            "actual_total": total
        }


# =============================================================================
# INVOICE EXTRACTION
# =============================================================================

def extract_invoice(text: str, llm_client: Optional[LLMClient] = None) -> Dict[str, Any]:
    """
    Extract structured invoice data from unstructured text.

    Args:
        text: Invoice or receipt text
        llm_client: Optional LLM client for dependency injection (testing)

    Returns:
        Structured invoice data with validation

    Raises:
        ValueError: If input is empty or invalid
        KeyError: If LLM response missing required fields
    """
    if not text or not text.strip():
        raise ValueError("Empty input text")

    # Use injected client or create new one
    if llm_client is None:
        llm_client = LLMClient()

    # Build prompt for LLM
    prompt = f"""Extract invoice data from the following text and return ONLY valid JSON with no preamble.

TEXT:
{text}

Return JSON in this exact format:
{{
    "vendor": "company name",
    "date": "YYYY-MM-DD",
    "items": [
        {{"name": "item name", "price": 0.00}}
    ],
    "subtotal": 0.00,
    "tax": 0.00,
    "total": 0.00
}}

Rules:
- Date MUST be in ISO format (YYYY-MM-DD)
- Convert dates like "10/15/2024" to "2024-10-15"
- If tax is missing, use 0.00
- If subtotal is missing, calculate it
- All prices must be numbers, not strings
- Return ONLY the JSON, no explanation

JSON:"""

    # Call LLM
    try:
        response = llm_client.generate("llama3.2", prompt)
    except TimeoutError:
        raise
    except Exception as e:
        if "Not valid JSON" in str(e):
            raise ValueError("Invalid JSON response from LLM")
        raise

    # Handle non-dict responses (invalid JSON from mock)
    if not isinstance(response, dict):
        raise ValueError("Invalid JSON response from LLM")

    # Validate response has required fields
    required_fields = ["vendor", "date", "items", "tax", "total"]
    for field in required_fields:
        if field not in response:
            raise KeyError(f"Missing required field: {field}")

    # Add math validation
    validation = validate_invoice_math(
        response["items"],
        response["tax"],
        response["total"]
    )
    response["validation"] = validation

    return response


# =============================================================================
# JSON FIELD EXTRACTION
# =============================================================================

def extract_json_fields(text: str, schema: Dict[str, str],
                       llm_client: Optional[LLMClient] = None) -> Dict[str, Any]:
    """
    Extract structured fields from unstructured text based on schema.

    Args:
        text: Unstructured text to extract from
        schema: Field definitions (field_name -> type)
        llm_client: Optional LLM client for dependency injection

    Returns:
        Dict with extracted fields, confidence scores, missing fields
    """
    if not text or not text.strip():
        raise ValueError("Empty input text")

    # Use injected client or create new one
    if llm_client is None:
        llm_client = LLMClient()

    # Build prompt
    schema_desc = "\n".join([f'  "{k}": {v}' for k, v in schema.items()])

    prompt = f"""Extract structured data from the text below. Return ONLY valid JSON with no preamble.

TEXT:
{text}

SCHEMA (extract these fields):
{schema_desc}

Return JSON in this exact format:
{{
    "fields": {{
        "field_name": "value or null if not found"
    }},
    "confidence": {{
        "field_name": "high" | "medium" | "low"
    }},
    "missing_fields": ["field_name", ...]
}}

Rules:
- Use null for fields that cannot be found (do NOT hallucinate)
- Convert dates to ISO format (YYYY-MM-DD)
- List types should return arrays
- Confidence: high = explicit mention, medium = inferred, low = not found
- missing_fields = list of fields that are null
- Return ONLY the JSON, no explanation

JSON:"""

    # Call LLM
    response = llm_client.generate("llama3.2", prompt)

    # Validate response structure
    if "fields" not in response:
        raise KeyError("Missing required field: fields")

    return response


# =============================================================================
# NAMED ENTITY RECOGNITION
# =============================================================================

def extract_entities(text: str, llm_client: Optional[LLMClient] = None) -> Dict[str, Any]:
    """
    Extract and classify named entities from text.

    Args:
        text: Text to extract entities from
        llm_client: Optional LLM client for dependency injection

    Returns:
        Dict with entities list and entity counts
    """
    if not text or not text.strip():
        raise ValueError("Empty input text")

    # Use injected client or create new one
    if llm_client is None:
        llm_client = LLMClient()

    # Build prompt
    prompt = f"""Extract named entities from the text below. Return ONLY valid JSON with no preamble.

TEXT:
{text}

Return JSON in this exact format:
{{
    "entities": [
        {{
            "text": "entity text",
            "type": "PERSON" | "ORGANIZATION" | "LOCATION" | "DATE" | "PRODUCT" | "MONEY",
            "confidence": "high" | "medium" | "low",
            "context": "optional surrounding words"
        }}
    ],
    "entity_counts": {{
        "PERSON": 0,
        "ORGANIZATION": 0,
        "LOCATION": 0,
        "DATE": 0,
        "PRODUCT": 0,
        "MONEY": 0
    }}
}}

Rules:
- Valid types: PERSON, ORGANIZATION, LOCATION, DATE, PRODUCT, MONEY
- No duplicates (same text + type combination)
- Confidence: high = certain, medium = likely, low = ambiguous
- Context helps disambiguate (e.g., "Jordan" as person vs location)
- entity_counts should sum up entities by type
- Return ONLY the JSON, no explanation

JSON:"""

    # Call LLM
    response = llm_client.generate("llama3.2", prompt)

    # Validate response structure
    if "entities" not in response:
        raise KeyError("Missing required field: entities")
    if "entity_counts" not in response:
        raise KeyError("Missing required field: entity_counts")

    return response
