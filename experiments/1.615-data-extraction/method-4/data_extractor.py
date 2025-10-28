"""
Data Extraction Tool - Adaptive TDD Implementation

Supports three extraction types:
1. Invoice/Receipt Parsing - with math validation
2. JSON Field Extraction - with schema compliance
3. Named Entity Recognition - with classification and filtering

Built using Adaptive TDD methodology focusing on high-risk areas.
"""

import subprocess
import json
import re
from typing import Dict, List, Optional, Any, Tuple


class OllamaClient:
    """Client for interacting with Ollama LLM - handles failures gracefully"""

    def __init__(self, model="llama3.2"):
        self.model = model
        self.timeout = 30

    def generate(self, prompt: str) -> Optional[str]:
        """
        Generate text using Ollama.

        Returns None on failure (timeout, error, etc.)
        """
        try:
            result = subprocess.run(
                ["ollama", "run", self.model, prompt],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            return None
        except FileNotFoundError:
            raise RuntimeError("Ollama is not installed or not in PATH")
        except Exception:
            return None

    def generate_json(self, prompt: str) -> Optional[Dict]:
        """
        Generate JSON using Ollama with robust parsing.

        Returns None if:
        - LLM times out
        - Response is not valid JSON
        - JSON is malformed
        """
        response = self.generate(prompt)
        if response is None:
            return None

        # Try to extract JSON from response (might be wrapped in markdown)
        json_match = re.search(r'```(?:json)?\s*(\{.*\})\s*```', response, re.DOTALL)
        if json_match:
            response = json_match.group(1)

        # Try to parse JSON
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract first complete JSON object
            try:
                brace_count = 0
                start_idx = response.find('{')
                if start_idx == -1:
                    return None

                for i, char in enumerate(response[start_idx:], start=start_idx):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            return json.loads(response[start_idx:i+1])
            except (json.JSONDecodeError, ValueError):
                pass

            return None


class InvoiceExtractor:
    """Extracts structured data from invoices with math validation"""

    def __init__(self):
        self.ollama = OllamaClient()

    def validate_invoice_math(self, invoice: Dict) -> Tuple[bool, Optional[str]]:
        """
        Validate invoice math is correct.

        Checks:
        1. subtotal + tax = total (within rounding tolerance)
        2. items sum to subtotal (if items present)

        Returns: (is_valid, error_message)
        """
        # Check required fields
        required = ['subtotal', 'tax', 'total']
        for field in required:
            if field not in invoice:
                return False, f"Missing required field: {field}"

        try:
            subtotal = float(invoice['subtotal'])
            tax = float(invoice['tax'])
            total = float(invoice['total'])
        except (ValueError, TypeError):
            return False, "Invalid numeric values in invoice"

        # Check subtotal + tax = total (with 0.01 tolerance for rounding)
        expected_total = subtotal + tax
        if abs(expected_total - total) > 0.01:
            return False, f"Total mismatch: {subtotal} + {tax} = {expected_total}, but got {total}"

        # Check items sum to subtotal (if items present)
        if 'items' in invoice and invoice['items']:
            try:
                items_sum = sum(float(item.get('price', 0)) for item in invoice['items'])
                if abs(items_sum - subtotal) > 0.01:
                    return False, f"Items sum to {items_sum} but subtotal is {subtotal}"
            except (ValueError, TypeError, KeyError):
                return False, "Invalid item prices"

        return True, None

    def extract(self, text: str) -> Optional[Dict]:
        """
        Extract invoice data from text.

        Returns None if extraction fails or validation fails.
        """
        prompt = f"""Extract invoice data from the following text and return as JSON.

Required fields:
- subtotal: numeric value
- tax: numeric value
- total: numeric value
- items: list of items with "name" and "price"

Ensure math is correct: subtotal + tax = total

Text:
{text}

Return ONLY valid JSON with no additional text:"""

        result = self.ollama.generate_json(prompt)

        if result is None:
            return None

        # Validate the math before returning
        is_valid, error = self.validate_invoice_math(result)
        if not is_valid:
            return None

        return result


class JSONFieldExtractor:
    """Extracts specific fields from text with schema validation"""

    def __init__(self, schema: Dict):
        """
        Initialize with schema.

        Schema format:
        {
            "required": ["field1", "field2"],
            "types": {"field1": str, "field2": int}
        }
        """
        self.schema = schema
        self.ollama = OllamaClient()

    def validate_schema(self, data: Dict) -> Tuple[bool, List[str]]:
        """
        Check if all required fields are present.

        Returns: (is_valid, missing_fields)
        """
        required = self.schema.get('required', [])
        missing = [field for field in required if field not in data]
        return len(missing) == 0, missing

    def validate_types(self, data: Dict) -> Tuple[bool, List[str]]:
        """
        Check if fields have correct types.

        Returns: (is_valid, error_messages)
        """
        types = self.schema.get('types', {})
        errors = []

        for field, expected_type in types.items():
            if field in data:
                if not isinstance(data[field], expected_type):
                    actual_type = type(data[field]).__name__
                    expected_name = expected_type.__name__
                    errors.append(f"Field '{field}' has type {actual_type}, expected {expected_name}")

        return len(errors) == 0, errors

    def extract(self, text: str) -> Optional[Dict]:
        """
        Extract fields from text according to schema.

        Returns None if extraction fails or validation fails.
        """
        required_fields = self.schema.get('required', [])
        types_info = self.schema.get('types', {})

        # Build type descriptions for prompt
        type_desc = []
        for field, field_type in types_info.items():
            type_name = field_type.__name__
            type_desc.append(f"- {field}: {type_name}")

        prompt = f"""Extract the following fields from the text and return as JSON.

Required fields:
{chr(10).join(type_desc)}

Text:
{text}

Return ONLY valid JSON with no additional text:"""

        result = self.ollama.generate_json(prompt)

        if result is None:
            return None

        # Validate schema
        is_valid, missing = self.validate_schema(result)
        if not is_valid:
            return None

        # Validate types
        is_valid, errors = self.validate_types(result)
        if not is_valid:
            return None

        return result


class NamedEntityExtractor:
    """Extracts and classifies named entities from text"""

    def __init__(self):
        self.ollama = OllamaClient()

    def classify_entities(self, entities: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Group entities by type.

        Returns: {"PERSON": [...], "ORGANIZATION": [...], ...}
        """
        classified = {}
        for entity in entities:
            entity_type = entity.get('type', 'UNKNOWN')
            if entity_type not in classified:
                classified[entity_type] = []
            classified[entity_type].append(entity)
        return classified

    def filter_by_confidence(self, entities: List[Dict], threshold: float = 0.5) -> List[Dict]:
        """
        Filter entities by confidence threshold.

        Returns entities with confidence >= threshold.
        """
        return [e for e in entities if e.get('confidence', 1.0) >= threshold]

    def deduplicate_entities(self, entities: List[Dict]) -> List[Dict]:
        """
        Remove duplicate entities based on text and type.

        Returns deduplicated list.
        """
        seen = set()
        result = []

        for entity in entities:
            key = (entity.get('text', ''), entity.get('type', ''))
            if key not in seen:
                seen.add(key)
                result.append(entity)

        return result

    def extract(self, text: str, confidence_threshold: float = 0.5) -> Optional[Dict]:
        """
        Extract named entities from text.

        Returns structure with classified entities or None on failure.
        """
        prompt = f"""Extract named entities from the following text and return as JSON.

For each entity, provide:
- text: the entity text
- type: entity type (PERSON, ORGANIZATION, LOCATION, DATE, etc.)
- confidence: confidence score 0.0 to 1.0

Text:
{text}

Return as JSON with format:
{{"entities": [...]}}

Return ONLY valid JSON with no additional text:"""

        result = self.ollama.generate_json(prompt)

        if result is None:
            return None

        if 'entities' not in result:
            return None

        entities = result['entities']

        # Apply filtering and deduplication
        entities = self.filter_by_confidence(entities, confidence_threshold)
        entities = self.deduplicate_entities(entities)

        # Classify by type
        classified = self.classify_entities(entities)

        return {
            'entities': entities,
            'classified': classified,
            'count': len(entities)
        }


class DataExtractor:
    """Main interface for all extraction types"""

    def __init__(self):
        self.invoice_extractor = InvoiceExtractor()
        self.json_extractor = None  # Created on demand with schema
        self.ner_extractor = NamedEntityExtractor()

    def extract_invoice(self, text: str) -> Optional[Dict]:
        """Extract invoice data with math validation"""
        return self.invoice_extractor.extract(text)

    def extract_json(self, text: str, schema: Dict) -> Optional[Dict]:
        """Extract JSON fields with schema validation"""
        extractor = JSONFieldExtractor(schema)
        return extractor.extract(text)

    def extract_entities(self, text: str, confidence_threshold: float = 0.5) -> Optional[Dict]:
        """Extract named entities with classification"""
        return self.ner_extractor.extract(text, confidence_threshold)


def main():
    """Command-line interface for data extraction"""
    import sys

    if len(sys.argv) < 3:
        print("Usage: python data_extractor.py <type> <text>")
        print("Types: invoice, json, entities")
        print("\nExamples:")
        print("  python data_extractor.py invoice 'Invoice: Item $10, Tax $1, Total $11'")
        print("  python data_extractor.py entities 'John works at Google in California'")
        sys.exit(1)

    extraction_type = sys.argv[1]
    text = ' '.join(sys.argv[2:])

    extractor = DataExtractor()

    if extraction_type == 'invoice':
        result = extractor.extract_invoice(text)
        print("\nInvoice Extraction:")
        if result:
            print(json.dumps(result, indent=2))
        else:
            print("Extraction failed (timeout, validation error, or invalid response)")

    elif extraction_type == 'entities':
        result = extractor.extract_entities(text)
        print("\nEntity Extraction:")
        if result:
            print(json.dumps(result, indent=2))
        else:
            print("Extraction failed (timeout or invalid response)")

    elif extraction_type == 'json':
        print("JSON extraction requires schema definition in code")
        sys.exit(1)

    else:
        print(f"Unknown type: {extraction_type}")
        sys.exit(1)


if __name__ == '__main__':
    main()
