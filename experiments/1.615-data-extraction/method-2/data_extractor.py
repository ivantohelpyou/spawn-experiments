#!/usr/bin/env python3
"""
Data Extraction Tool - Specification-Driven Implementation

Supports three extraction types using Ollama/llama3.2:
1. Invoice/Receipt Parsing
2. JSON Field Extraction
3. Named Entity Recognition

Implementation follows SPECIFICATION.md with clean architecture and comprehensive error handling.
"""

import json
import re
import requests
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Tuple, Optional


# ============================================================================
# Error Hierarchy
# ============================================================================

class ExtractionError(Exception):
    """Base exception for extraction errors."""
    pass


class TimeoutError(ExtractionError):
    """LLM request timeout."""
    pass


class ConnectionError(ExtractionError):
    """Cannot connect to Ollama."""
    pass


class OllamaError(ExtractionError):
    """Ollama API error."""
    pass


class ValidationError(ExtractionError):
    """Data validation failed."""
    pass


class JSONDecodeError(ExtractionError):
    """Cannot parse JSON response."""
    pass


# ============================================================================
# Data Structures
# ============================================================================

@dataclass
class ExtractionResult:
    """Result of an extraction operation."""
    success: bool
    data: Dict[str, Any]
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    validation_passed: bool = True
    extraction_type: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


# ============================================================================
# Validation Utilities
# ============================================================================

def validate_date_format(date_str: str) -> bool:
    """Check if date is YYYY-MM-DD format."""
    if not isinstance(date_str, str):
        return False
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(pattern, date_str):
        return False
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def float_equal(a: Optional[float], b: Optional[float], tolerance: float = 0.01) -> bool:
    """Compare floats with tolerance."""
    if a is None or b is None:
        return a == b
    return abs(a - b) <= tolerance


def check_required_fields(data: Dict, required: List[str]) -> List[str]:
    """Return list of missing required fields."""
    missing = []
    for field in required:
        if field not in data or data[field] is None:
            missing.append(field)
    return missing


# ============================================================================
# JSON Parsing Utilities
# ============================================================================

def clean_json_response(response: str) -> str:
    """Remove markdown, preambles, postambles."""
    # Remove markdown code blocks
    response = re.sub(r'```json\s*', '', response)
    response = re.sub(r'```\s*', '', response)

    # Find first { or [ and last } or ]
    first_brace = response.find('{')
    first_bracket = response.find('[')

    # Determine which comes first
    if first_brace == -1 and first_bracket == -1:
        return response.strip()
    elif first_brace == -1:
        start = first_bracket
        end_char = ']'
    elif first_bracket == -1:
        start = first_brace
        end_char = '}'
    else:
        start = min(first_brace, first_bracket)
        end_char = '}' if start == first_brace else ']'

    # Find matching closing character
    end = response.rfind(end_char)

    if start != -1 and end != -1 and end > start:
        response = response[start:end + 1]

    return response.strip()


def safe_json_parse(response: str) -> Optional[Dict[str, Any]]:
    """Parse JSON with fallback strategies."""
    # Strategy 1: Parse as-is
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        pass

    # Strategy 2: Clean and parse
    try:
        cleaned = clean_json_response(response)
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Strategy 3: More aggressive cleaning
    try:
        # Remove all non-JSON text before first { or [
        cleaned = re.sub(r'^[^{\[]*', '', response)
        # Remove all non-JSON text after last } or ]
        cleaned = re.sub(r'[^}\]]*$', '', cleaned)
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    return None


# ============================================================================
# Ollama Client
# ============================================================================

class OllamaClient:
    """Handle communication with Ollama API."""

    def __init__(self, model: str, timeout: int = 30):
        self.model = model
        self.timeout = timeout
        self.base_url = "http://localhost:11434"

    def generate(self, prompt: str) -> str:
        """
        Send prompt to Ollama and return response.

        Raises:
            TimeoutError: If request exceeds timeout
            ConnectionError: If cannot connect to Ollama
            OllamaError: For other API errors
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request timeout after {self.timeout} seconds")
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Is Ollama running? Start with: ollama serve"
            )
        except requests.exceptions.RequestException as e:
            raise OllamaError(f"Ollama API error: {str(e)}")

    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response, handling common issues.

        Raises:
            JSONDecodeError: If cannot parse valid JSON
        """
        result = safe_json_parse(response)
        if result is None:
            raise JSONDecodeError(
                f"Failed to parse JSON from response. "
                f"Response preview: {response[:200]}..."
            )
        return result


# ============================================================================
# Base Extractor (Abstract)
# ============================================================================

class BaseExtractor(ABC):
    """Abstract base class for all extractors."""

    def __init__(self, model: str = "llama3.2", timeout: int = 30):
        self.model = model
        self.timeout = timeout
        self.ollama_client = OllamaClient(model, timeout)

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract structured data from text.

        Template method that defines the extraction workflow.
        """
        errors = []
        warnings = []
        data = {}
        success = False

        try:
            # Build prompt
            prompt = self._build_prompt(text)

            # Call LLM
            response = self.ollama_client.generate(prompt)

            # Parse JSON response
            data = self.ollama_client.parse_json_response(response)
            success = True

        except TimeoutError as e:
            errors.append(f"Timeout: {str(e)}")
        except ConnectionError as e:
            errors.append(f"Connection: {str(e)}")
        except JSONDecodeError as e:
            errors.append(f"JSON Parse: {str(e)}")
        except Exception as e:
            errors.append(f"Unexpected error: {str(e)}")

        # Validate extracted data
        validation_passed = True
        if success and data:
            validation_passed, val_errors, val_warnings = self.validate(data)
            errors.extend(val_errors)
            warnings.extend(val_warnings)

        return ExtractionResult(
            success=success,
            data=data,
            errors=errors,
            warnings=warnings,
            validation_passed=validation_passed,
            extraction_type=self.__class__.__name__.replace("Extractor", "").lower()
        )

    @abstractmethod
    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate extracted data.

        Returns:
            (is_valid, errors, warnings)
        """
        pass

    @abstractmethod
    def _build_prompt(self, text: str) -> str:
        """Build extraction prompt for LLM."""
        pass


# ============================================================================
# Invoice Extractor
# ============================================================================

class InvoiceExtractor(BaseExtractor):
    """Extract invoice/receipt data with math validation."""

    PROMPT_TEMPLATE = """Extract invoice data from the following text and return ONLY a JSON object.

OUTPUT ONLY THE JSON OBJECT. DO NOT include explanations, preambles, or markdown code blocks.
START your response with {{ and END with }}

Required JSON format:
{{
  "vendor_name": "string or null",
  "vendor_address": "string or null",
  "vendor_phone": "string or null",
  "invoice_number": "string or null",
  "invoice_date": "YYYY-MM-DD or null",
  "items": [
    {{
      "name": "string",
      "quantity": number,
      "unit_price": number,
      "total": number
    }}
  ],
  "subtotal": number or null,
  "tax": number or null,
  "total": number or null
}}

Rules:
1. Use null for missing values
2. Dates must be YYYY-MM-DD format
3. Numbers must be numeric (not strings)
4. Calculate item totals as quantity * unit_price
5. If subtotal/tax not found, set to null

Text to extract from:
{text}

JSON:"""

    def _build_prompt(self, text: str) -> str:
        """Build invoice extraction prompt."""
        return self.PROMPT_TEMPLATE.format(text=text)

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate invoice data:
        - Math checks: sum(item totals) == subtotal
        - Math checks: subtotal + tax == total
        - Date format validation
        - Required field presence
        """
        errors = []
        warnings = []

        # Check required fields
        if "items" not in data or not isinstance(data.get("items"), list):
            errors.append("Missing or invalid 'items' array")
            return False, errors, warnings

        items = data["items"]

        # Validate each item structure
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"Item {i} is not a dictionary")
                continue

            required_item_fields = ["name", "quantity", "unit_price", "total"]
            missing = check_required_fields(item, required_item_fields)
            if missing:
                errors.append(f"Item {i} missing fields: {', '.join(missing)}")
                continue

            # Validate item math: quantity * unit_price == total
            expected_total = item.get("quantity", 0) * item.get("unit_price", 0)
            actual_total = item.get("total", 0)
            if not float_equal(expected_total, actual_total):
                warnings.append(
                    f"Item {i} '{item.get('name')}': "
                    f"quantity({item.get('quantity')}) * "
                    f"unit_price({item.get('unit_price')}) = {expected_total}, "
                    f"but total is {actual_total}"
                )

        # Validate date format
        if data.get("invoice_date") is not None:
            if not validate_date_format(data["invoice_date"]):
                errors.append(
                    f"Invalid date format: {data['invoice_date']}. "
                    "Expected YYYY-MM-DD"
                )

        # Math validation: sum(item totals) == subtotal
        if items and data.get("subtotal") is not None:
            calculated_subtotal = sum(
                item.get("total", 0) for item in items
                if isinstance(item, dict)
            )
            actual_subtotal = data["subtotal"]
            if not float_equal(calculated_subtotal, actual_subtotal):
                warnings.append(
                    f"Subtotal mismatch: sum of items = {calculated_subtotal}, "
                    f"but subtotal = {actual_subtotal}"
                )

        # Math validation: subtotal + tax == total
        subtotal = data.get("subtotal")
        tax = data.get("tax")
        total = data.get("total")

        if subtotal is not None and tax is not None and total is not None:
            expected_total = subtotal + tax
            if not float_equal(expected_total, total):
                warnings.append(
                    f"Total mismatch: subtotal({subtotal}) + tax({tax}) = "
                    f"{expected_total}, but total = {total}"
                )

        # Check for missing optional vendor info
        if not data.get("vendor_name"):
            warnings.append("Missing vendor_name")
        if not data.get("invoice_number"):
            warnings.append("Missing invoice_number")

        is_valid = len(errors) == 0
        return is_valid, errors, warnings


# ============================================================================
# JSON Extractor
# ============================================================================

class JSONExtractor(BaseExtractor):
    """Extract specified fields from text into JSON structure."""

    PROMPT_TEMPLATE = """Extract the specified fields from the text and return ONLY a JSON object.

OUTPUT ONLY THE JSON OBJECT. DO NOT include explanations, preambles, or markdown code blocks.
START your response with {{ and END with }}

Schema specification:
{schema_description}

Rules:
1. Extract only the fields defined in the schema
2. Use null for missing required fields
3. Omit optional fields if not found
4. Match the type exactly (string/number/boolean/array)
5. For arrays, return empty array [] if no values found

Text to extract from:
{text}

JSON:"""

    def __init__(self, schema: Dict[str, Any], **kwargs):
        """
        Args:
            schema: JSON schema defining fields to extract.
                   Format: {"field_name": {"type": "string|number|boolean|array",
                                           "required": True|False,
                                           "description": "..."}}
        """
        super().__init__(**kwargs)
        self.schema = schema

    def _build_prompt(self, text: str) -> str:
        """Build JSON extraction prompt with schema."""
        schema_desc = self._format_schema_description()
        return self.PROMPT_TEMPLATE.format(
            schema_description=schema_desc,
            text=text
        )

    def _format_schema_description(self) -> str:
        """Format schema into human-readable description."""
        lines = []
        for field_name, field_spec in self.schema.items():
            field_type = field_spec.get("type", "string")
            required = field_spec.get("required", False)
            description = field_spec.get("description", "")
            req_str = "REQUIRED" if required else "optional"
            lines.append(
                f"  - {field_name}: {field_type} ({req_str}) - {description}"
            )
        return "\n".join(lines)

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate against schema:
        - Required fields present
        - Type checking
        - Value constraints
        """
        errors = []
        warnings = []

        # Check required fields
        for field_name, field_spec in self.schema.items():
            if field_spec.get("required", False):
                if field_name not in data or data[field_name] is None:
                    errors.append(f"Missing required field: {field_name}")

        # Type checking
        for field_name, value in data.items():
            if field_name not in self.schema:
                warnings.append(f"Unexpected field: {field_name}")
                continue

            if value is None:
                continue

            field_spec = self.schema[field_name]
            expected_type = field_spec.get("type", "string")

            type_valid = self._check_type(value, expected_type)
            if not type_valid:
                errors.append(
                    f"Field '{field_name}': expected {expected_type}, "
                    f"got {type(value).__name__}"
                )

        is_valid = len(errors) == 0
        return is_valid, errors, warnings

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type."""
        type_map = {
            "string": str,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict
        }

        expected = type_map.get(expected_type)
        if expected is None:
            return True  # Unknown type, pass

        return isinstance(value, expected)


# ============================================================================
# NER Extractor
# ============================================================================

class NERExtractor(BaseExtractor):
    """Extract named entities (PERSON, ORG, LOCATION, DATE, MONEY, etc.)."""

    PROMPT_TEMPLATE = """Extract named entities from the text and return ONLY a JSON object.

OUTPUT ONLY THE JSON OBJECT. DO NOT include explanations, preambles, or markdown code blocks.
START your response with {{ and END with }}

Entity types to extract: {entity_types}

Required JSON format:
{{
  "entities": [
    {{
      "text": "exact entity text",
      "type": "entity type (PERSON/ORG/LOCATION/DATE/MONEY)",
      "start": character_position,
      "end": character_position
    }}
  ]
}}

Rules:
1. Extract ALL occurrences of each entity type
2. Include exact character positions (start/end)
3. Use standard entity type names (PERSON, ORG, LOCATION, DATE, MONEY)
4. Do not create entities that don't exist in the text
5. Return empty array if no entities found

Text to analyze:
{text}

JSON:"""

    def __init__(
        self,
        entity_types: Optional[List[str]] = None,
        **kwargs
    ):
        """
        Args:
            entity_types: List of entity types to extract.
                         Default: ["PERSON", "ORG", "LOCATION", "DATE", "MONEY"]
        """
        super().__init__(**kwargs)
        self.entity_types = entity_types or [
            "PERSON", "ORG", "LOCATION", "DATE", "MONEY"
        ]

    def _build_prompt(self, text: str) -> str:
        """Build NER extraction prompt."""
        entity_types_str = ", ".join(self.entity_types)
        return self.PROMPT_TEMPLATE.format(
            entity_types=entity_types_str,
            text=text
        )

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate entities:
        - Entity types match requested types
        - Position boundaries are valid
        - No duplicate entities
        """
        errors = []
        warnings = []

        # Check entities array exists
        if "entities" not in data:
            errors.append("Missing 'entities' array")
            return False, errors, warnings

        entities = data["entities"]
        if not isinstance(entities, list):
            errors.append("'entities' must be an array")
            return False, errors, warnings

        seen_entities = set()

        # Validate each entity
        for i, entity in enumerate(entities):
            if not isinstance(entity, dict):
                errors.append(f"Entity {i} is not a dictionary")
                continue

            # Check required fields
            required_fields = ["text", "type", "start", "end"]
            missing = check_required_fields(entity, required_fields)
            if missing:
                errors.append(
                    f"Entity {i} missing fields: {', '.join(missing)}"
                )
                continue

            entity_type = entity.get("type")
            entity_text = entity.get("text")
            start = entity.get("start")
            end = entity.get("end")

            # Check entity type
            if entity_type not in self.entity_types:
                warnings.append(
                    f"Entity {i} has unexpected type: {entity_type}"
                )

            # Check positions
            if not isinstance(start, int) or not isinstance(end, int):
                errors.append(
                    f"Entity {i} has non-integer positions: "
                    f"start={start}, end={end}"
                )
                continue

            if start >= end:
                errors.append(
                    f"Entity {i} has invalid positions: "
                    f"start({start}) >= end({end})"
                )

            if start < 0:
                errors.append(f"Entity {i} has negative start position: {start}")

            # Check for duplicates
            entity_sig = (entity_text, entity_type, start, end)
            if entity_sig in seen_entities:
                warnings.append(
                    f"Duplicate entity at position {start}: {entity_text}"
                )
            seen_entities.add(entity_sig)

        is_valid = len(errors) == 0
        return is_valid, errors, warnings

    def validate_against_text(
        self,
        entities: List[Dict[str, Any]],
        text: str
    ) -> Tuple[bool, List[str], List[str]]:
        """
        Additional validation against source text (hallucination detection).

        Validates:
        - Positions within text bounds
        - Entity text matches text[start:end]
        """
        errors = []
        warnings = []

        text_len = len(text)

        for i, entity in enumerate(entities):
            start = entity.get("start")
            end = entity.get("end")
            entity_text = entity.get("text")

            if start is None or end is None or entity_text is None:
                continue

            # Check bounds
            if end > text_len:
                errors.append(
                    f"Entity {i} end position ({end}) exceeds text length "
                    f"({text_len})"
                )
                continue

            # Hallucination check
            actual_text = text[start:end]
            if actual_text != entity_text:
                errors.append(
                    f"Entity {i} hallucination detected: "
                    f"entity.text='{entity_text}' but text[{start}:{end}]='{actual_text}'"
                )

        is_valid = len(errors) == 0
        return is_valid, errors, warnings


# ============================================================================
# Extractor Factory
# ============================================================================

class ExtractorFactory:
    """Factory for creating extractors."""

    @staticmethod
    def create(extraction_type: str, **kwargs) -> BaseExtractor:
        """
        Create extractor instance.

        Args:
            extraction_type: "invoice", "json", or "ner"
            **kwargs: Type-specific arguments (schema for json, entity_types for ner)
                     Common: model (default "llama3.2"), timeout (default 30)

        Returns:
            Configured extractor instance

        Raises:
            ValueError: If extraction_type is invalid
        """
        extractors = {
            "invoice": InvoiceExtractor,
            "json": JSONExtractor,
            "ner": NERExtractor
        }

        extractor_class = extractors.get(extraction_type.lower())
        if extractor_class is None:
            raise ValueError(
                f"Invalid extraction_type: {extraction_type}. "
                f"Valid options: {', '.join(extractors.keys())}"
            )

        return extractor_class(**kwargs)


# ============================================================================
# Main / CLI
# ============================================================================

def main():
    """Simple CLI for testing extractors."""
    import sys

    if len(sys.argv) < 3:
        print("Usage: python data_extractor.py <type> <text>")
        print("Types: invoice, json, ner")
        print("\nExample:")
        print('  python data_extractor.py invoice "Invoice from Acme Inc..."')
        sys.exit(1)

    extraction_type = sys.argv[1]
    text = sys.argv[2]

    # Create extractor
    if extraction_type == "json":
        # Example schema for testing
        schema = {
            "name": {"type": "string", "required": True, "description": "Person name"},
            "age": {"type": "number", "required": False, "description": "Person age"}
        }
        extractor = ExtractorFactory.create("json", schema=schema)
    else:
        extractor = ExtractorFactory.create(extraction_type)

    # Extract
    print(f"Extracting {extraction_type} data...")
    result = extractor.extract(text)

    # Print results
    print(f"\nSuccess: {result.success}")
    print(f"Validation Passed: {result.validation_passed}")
    print(f"\nData:")
    print(json.dumps(result.data, indent=2))

    if result.errors:
        print(f"\nErrors:")
        for error in result.errors:
            print(f"  - {error}")

    if result.warnings:
        print(f"\nWarnings:")
        for warning in result.warnings:
            print(f"  - {warning}")


if __name__ == "__main__":
    main()
