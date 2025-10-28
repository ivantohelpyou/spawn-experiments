#!/usr/bin/env python3
"""
Data Extraction Tool using Ollama/llama3.2
Supports: Invoice/Receipt Parsing, JSON Field Extraction, Named Entity Recognition
"""

import json
import ollama
from typing import Dict, Any, List, Optional


class DataExtractor:
    """Extract structured data from unstructured text using llama3.2"""

    def __init__(self):
        self.model = 'llama3.2'

    def _call_llm(self, prompt: str) -> Dict[str, Any]:
        """Call Ollama LLM and parse JSON response"""
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }],
                options={'temperature': 0}  # More deterministic output
            )

            content = response['message']['content']

            # Try to extract JSON from response (may have markdown formatting)
            if '```json' in content:
                start = content.find('```json') + 7
                end = content.find('```', start)
                content = content[start:end].strip()
            elif '```' in content:
                start = content.find('```') + 3
                end = content.find('```', start)
                content = content[start:end].strip()

            # Try to fix incomplete JSON by adding closing braces
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Count opening and closing braces
                open_braces = content.count('{')
                close_braces = content.count('}')
                if open_braces > close_braces:
                    content += '}' * (open_braces - close_braces)
                return json.loads(content)

        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse JSON: {str(e)}", "raw_response": content}
        except Exception as e:
            return {"error": f"LLM call failed: {str(e)}"}

    def extract_invoice(self, text: str) -> Dict[str, Any]:
        """
        Extract invoice/receipt data
        Returns: vendor, date, items, prices, tax, total
        """
        prompt = f"""Extract invoice/receipt information from the following text and return ONLY valid JSON with this exact structure:

{{
  "vendor": "vendor name",
  "date": "date string",
  "items": [
    {{"name": "item name", "price": 0.00}}
  ],
  "tax": 0.00,
  "total": 0.00
}}

Text to extract from:
{text}

Return ONLY the JSON, no other text or explanation."""

        result = self._call_llm(prompt)

        # Validate math if extraction succeeded
        if 'error' not in result:
            result['validation'] = self._validate_invoice_math(result)

        return result

    def _validate_invoice_math(self, invoice: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that invoice math is correct"""
        try:
            items_total = sum(item.get('price', 0) for item in invoice.get('items', []))
            tax = invoice.get('tax', 0)
            stated_total = invoice.get('total', 0)
            calculated_total = items_total + tax

            is_valid = abs(calculated_total - stated_total) < 0.01  # Allow small floating point errors

            return {
                "is_valid": is_valid,
                "items_total": round(items_total, 2),
                "tax": round(tax, 2),
                "calculated_total": round(calculated_total, 2),
                "stated_total": round(stated_total, 2),
                "difference": round(stated_total - calculated_total, 2)
            }
        except Exception as e:
            return {"is_valid": False, "error": str(e)}

    def extract_json_fields(self, text: str, fields: List[str]) -> Dict[str, Any]:
        """
        Extract specific fields from unstructured text

        Args:
            text: Unstructured text to extract from
            fields: List of field names to extract

        Returns: Dictionary with requested fields
        """
        fields_str = ", ".join(fields)

        prompt = f"""Extract the following fields from the text and return ONLY valid JSON:

Fields to extract: {fields_str}

Return JSON with this structure:
{{
  "field_name_1": "extracted value or null if not found",
  "field_name_2": "extracted value or null if not found"
}}

Text to extract from:
{text}

Return ONLY the JSON, no other text or explanation."""

        return self._call_llm(prompt)

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Named Entity Recognition - extract and classify entities

        Returns: Dictionary with entities categorized by type (PERSON, ORG, LOCATION, DATE, etc.)
        """
        prompt = f"""Extract and classify named entities from the following text. Return ONLY valid JSON with this structure:

{{
  "PERSON": ["list of person names"],
  "ORGANIZATION": ["list of organization names"],
  "LOCATION": ["list of locations"],
  "DATE": ["list of dates"],
  "MONEY": ["list of monetary amounts"],
  "OTHER": ["other notable entities"]
}}

Text to extract from:
{text}

Return ONLY the JSON, no other text or explanation. If a category has no entities, use an empty list."""

        return self._call_llm(prompt)


# Example usage and testing
if __name__ == "__main__":
    extractor = DataExtractor()

    print("=" * 60)
    print("DATA EXTRACTION TOOL - Examples")
    print("=" * 60)

    # Example 1: Invoice Parsing
    print("\n1. INVOICE PARSING")
    print("-" * 60)
    invoice_text = """
    ABC Hardware Store
    123 Main Street
    Date: 2024-03-15

    Invoice #12345

    Items:
    - Hammer: $24.99
    - Nails (box): $8.50
    - Paint (gallon): $32.99

    Subtotal: $66.48
    Tax (8%): $5.32
    Total: $71.80

    Thank you for your business!
    """

    invoice_result = extractor.extract_invoice(invoice_text)
    print(json.dumps(invoice_result, indent=2))

    # Example 2: JSON Field Extraction
    print("\n\n2. JSON FIELD EXTRACTION")
    print("-" * 60)
    text = """
    John Smith is a software engineer at TechCorp Inc. He can be reached at
    john.smith@techcorp.com or by phone at (555) 123-4567. His employee ID is
    EMP-9876 and he started working on January 15, 2020. His annual salary is
    $95,000 and he works in the Engineering department.
    """

    fields = ["name", "company", "email", "phone", "employee_id", "start_date", "salary", "department"]
    field_result = extractor.extract_json_fields(text, fields)
    print(json.dumps(field_result, indent=2))

    # Example 3: Named Entity Recognition
    print("\n\n3. NAMED ENTITY RECOGNITION")
    print("-" * 60)
    ner_text = """
    Apple Inc. announced that Tim Cook will visit their new headquarters in
    Cupertino, California on March 20th, 2024. The company plans to invest
    $500 million in renewable energy projects across Europe. Microsoft and
    Google have also expressed interest in similar initiatives. The meeting
    will include representatives from Berlin, London, and Paris.
    """

    ner_result = extractor.extract_entities(ner_text)
    print(json.dumps(ner_result, indent=2))

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
