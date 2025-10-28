#!/usr/bin/env python3
"""
Comprehensive test suite for data_extractor.py

Tests follow SPECIFICATION.md test strategy:
- Unit tests for utilities and components
- Integration tests with mocked LLM
- Edge case tests
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

from data_extractor import (
    # Data structures
    ExtractionResult,
    # Errors
    ExtractionError,
    TimeoutError,
    ConnectionError,
    OllamaError,
    JSONDecodeError,
    # Utilities
    validate_date_format,
    float_equal,
    check_required_fields,
    clean_json_response,
    safe_json_parse,
    # Components
    OllamaClient,
    BaseExtractor,
    InvoiceExtractor,
    JSONExtractor,
    NERExtractor,
    ExtractorFactory,
)


# ============================================================================
# Test Utilities
# ============================================================================

class MockOllamaClient:
    """Mock Ollama client with predefined responses."""

    def __init__(self, response: str):
        self.response = response
        self.model = "llama3.2"
        self.timeout = 30

    def generate(self, prompt: str) -> str:
        """Return predefined response."""
        return self.response

    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON using real implementation."""
        result = safe_json_parse(response)
        if result is None:
            raise JSONDecodeError(f"Failed to parse JSON from response")
        return result


# ============================================================================
# Test Validation Utilities
# ============================================================================

class TestValidationUtilities:
    """Tests for validation utility functions."""

    def test_validate_date_format_valid(self):
        """Test valid date formats."""
        assert validate_date_format("2024-01-15") is True
        assert validate_date_format("2024-12-31") is True
        assert validate_date_format("2023-06-01") is True

    def test_validate_date_format_invalid(self):
        """Test invalid date formats."""
        assert validate_date_format("2024/01/15") is False
        assert validate_date_format("01-15-2024") is False
        assert validate_date_format("2024-13-01") is False  # Invalid month
        assert validate_date_format("2024-02-30") is False  # Invalid day
        assert validate_date_format("not-a-date") is False
        assert validate_date_format("") is False
        assert validate_date_format(None) is False
        assert validate_date_format(20240115) is False

    def test_float_equal_within_tolerance(self):
        """Test float comparison within tolerance."""
        assert float_equal(10.0, 10.01, tolerance=0.01) is True
        assert float_equal(10.0, 10.005, tolerance=0.01) is True
        assert float_equal(100.0, 100.01, tolerance=0.01) is True

    def test_float_equal_outside_tolerance(self):
        """Test float comparison outside tolerance."""
        assert float_equal(10.0, 10.02, tolerance=0.01) is False
        assert float_equal(10.0, 10.1, tolerance=0.01) is False
        assert float_equal(100.0, 100.02, tolerance=0.01) is False

    def test_float_equal_with_none(self):
        """Test float comparison with None values."""
        assert float_equal(None, None) is True
        assert float_equal(10.0, None) is False
        assert float_equal(None, 10.0) is False

    def test_check_required_fields_all_present(self):
        """Test when all required fields are present."""
        data = {"name": "John", "age": 30, "email": "john@example.com"}
        required = ["name", "age", "email"]
        missing = check_required_fields(data, required)
        assert missing == []

    def test_check_required_fields_some_missing(self):
        """Test when some required fields are missing."""
        data = {"name": "John"}
        required = ["name", "age", "email"]
        missing = check_required_fields(data, required)
        assert set(missing) == {"age", "email"}

    def test_check_required_fields_null_values(self):
        """Test when fields exist but are null."""
        data = {"name": "John", "age": None, "email": None}
        required = ["name", "age", "email"]
        missing = check_required_fields(data, required)
        assert set(missing) == {"age", "email"}


# ============================================================================
# Test JSON Parsing Utilities
# ============================================================================

class TestJSONParsingUtilities:
    """Tests for JSON parsing utility functions."""

    def test_clean_json_response_pure(self):
        """Test cleaning pure JSON."""
        response = '{"key": "value"}'
        cleaned = clean_json_response(response)
        assert cleaned == '{"key": "value"}'

    def test_clean_json_response_with_markdown(self):
        """Test cleaning JSON with markdown code blocks."""
        response = '```json\n{"key": "value"}\n```'
        cleaned = clean_json_response(response)
        assert cleaned == '{"key": "value"}'

    def test_clean_json_response_with_preamble(self):
        """Test cleaning JSON with preamble text."""
        response = 'Here is the JSON:\n{"key": "value"}\nThat is all.'
        cleaned = clean_json_response(response)
        assert cleaned == '{"key": "value"}'

    def test_clean_json_response_with_array(self):
        """Test cleaning JSON array."""
        response = 'Some text [{"a": 1}, {"b": 2}] more text'
        cleaned = clean_json_response(response)
        assert cleaned == '[{"a": 1}, {"b": 2}]'

    def test_safe_json_parse_clean(self):
        """Test parsing clean JSON."""
        response = '{"key": "value"}'
        result = safe_json_parse(response)
        assert result == {"key": "value"}

    def test_safe_json_parse_with_markdown(self):
        """Test parsing JSON with markdown blocks."""
        response = '```json\n{"key": "value"}\n```'
        result = safe_json_parse(response)
        assert result == {"key": "value"}

    def test_safe_json_parse_with_preamble(self):
        """Test parsing JSON with preamble."""
        response = 'Here you go:\n{"key": "value"}\nDone!'
        result = safe_json_parse(response)
        assert result == {"key": "value"}

    def test_safe_json_parse_invalid(self):
        """Test parsing completely invalid JSON."""
        response = 'This is not JSON at all'
        result = safe_json_parse(response)
        assert result is None

    def test_safe_json_parse_complex(self):
        """Test parsing complex nested JSON."""
        response = '{"a": {"b": [1, 2, {"c": 3}]}, "d": null}'
        result = safe_json_parse(response)
        assert result == {"a": {"b": [1, 2, {"c": 3}]}, "d": None}


# ============================================================================
# Test Ollama Client
# ============================================================================

class TestOllamaClient:
    """Tests for OllamaClient."""

    @patch('data_extractor.requests.post')
    def test_generate_success(self, mock_post):
        """Test successful generation."""
        mock_response = Mock()
        mock_response.json.return_value = {"response": "test output"}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        client = OllamaClient(model="llama3.2", timeout=30)
        result = client.generate("test prompt")

        assert result == "test output"
        mock_post.assert_called_once()

    @patch('data_extractor.requests.post')
    def test_generate_timeout(self, mock_post):
        """Test timeout error."""
        import requests as req
        mock_post.side_effect = req.exceptions.Timeout()

        client = OllamaClient(model="llama3.2", timeout=30)

        with pytest.raises(TimeoutError) as exc_info:
            client.generate("test prompt")

        assert "timeout" in str(exc_info.value).lower()

    @patch('data_extractor.requests.post')
    def test_generate_connection_error(self, mock_post):
        """Test connection error."""
        import requests as req
        mock_post.side_effect = req.exceptions.ConnectionError()

        client = OllamaClient(model="llama3.2", timeout=30)

        with pytest.raises(ConnectionError) as exc_info:
            client.generate("test prompt")

        assert "connect" in str(exc_info.value).lower()

    @patch('data_extractor.requests.post')
    def test_generate_api_error(self, mock_post):
        """Test other API errors."""
        import requests as req
        mock_post.side_effect = req.exceptions.RequestException("API Error")

        client = OllamaClient(model="llama3.2", timeout=30)

        with pytest.raises(OllamaError) as exc_info:
            client.generate("test prompt")

        assert "API Error" in str(exc_info.value)

    def test_parse_json_response_success(self):
        """Test parsing valid JSON response."""
        client = OllamaClient(model="llama3.2")
        response = '{"key": "value"}'
        result = client.parse_json_response(response)
        assert result == {"key": "value"}

    def test_parse_json_response_failure(self):
        """Test parsing invalid JSON response."""
        client = OllamaClient(model="llama3.2")
        response = 'not valid json'

        with pytest.raises(JSONDecodeError):
            client.parse_json_response(response)


# ============================================================================
# Test Invoice Extractor
# ============================================================================

class TestInvoiceExtractor:
    """Tests for InvoiceExtractor."""

    def test_invoice_extraction_complete(self):
        """Test extracting complete invoice data."""
        mock_response = json.dumps({
            "vendor_name": "Acme Inc",
            "vendor_address": "123 Main St",
            "vendor_phone": "555-1234",
            "invoice_number": "INV-001",
            "invoice_date": "2024-01-15",
            "items": [
                {"name": "Widget", "quantity": 2, "unit_price": 10.0, "total": 20.0},
                {"name": "Gadget", "quantity": 1, "unit_price": 15.0, "total": 15.0}
            ],
            "subtotal": 35.0,
            "tax": 3.5,
            "total": 38.5
        })

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Invoice from Acme Inc...")

        assert result.success is True
        assert result.validation_passed is True
        assert result.data["vendor_name"] == "Acme Inc"
        assert len(result.data["items"]) == 2
        assert result.data["total"] == 38.5
        assert len(result.errors) == 0

    def test_invoice_extraction_partial(self):
        """Test extracting invoice with missing optional fields."""
        mock_response = json.dumps({
            "vendor_name": "Acme Inc",
            "vendor_address": None,
            "vendor_phone": None,
            "invoice_number": None,
            "invoice_date": None,
            "items": [
                {"name": "Widget", "quantity": 1, "unit_price": 10.0, "total": 10.0}
            ],
            "subtotal": None,
            "tax": None,
            "total": None
        })

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Simple receipt...")

        assert result.success is True
        assert result.validation_passed is True
        assert result.data["vendor_name"] == "Acme Inc"
        assert result.data["vendor_address"] is None
        assert len(result.warnings) > 0  # Missing optional fields

    def test_invoice_validation_math_mismatch(self):
        """Test invoice with incorrect totals (warning)."""
        data = {
            "items": [
                {"name": "Widget", "quantity": 2, "unit_price": 10.0, "total": 20.0}
            ],
            "subtotal": 25.0,  # Wrong!
            "tax": 2.5,
            "total": 27.5
        }

        extractor = InvoiceExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is True  # Still valid
        assert len(errors) == 0
        assert len(warnings) > 0  # Math mismatch warning
        assert any("subtotal" in w.lower() for w in warnings)

    def test_invoice_validation_missing_items(self):
        """Test invoice without items (error)."""
        data = {
            "vendor_name": "Acme Inc",
            "subtotal": 100.0,
            "tax": 10.0,
            "total": 110.0
        }

        extractor = InvoiceExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("items" in e.lower() for e in errors)

    def test_invoice_validation_invalid_date(self):
        """Test invoice with invalid date format."""
        data = {
            "invoice_date": "01/15/2024",  # Wrong format
            "items": [
                {"name": "Widget", "quantity": 1, "unit_price": 10.0, "total": 10.0}
            ]
        }

        extractor = InvoiceExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("date" in e.lower() for e in errors)

    def test_invoice_validation_item_math_error(self):
        """Test item with incorrect math."""
        data = {
            "items": [
                {"name": "Widget", "quantity": 2, "unit_price": 10.0, "total": 25.0}  # Wrong!
            ],
            "subtotal": None,
            "tax": None,
            "total": None
        }

        extractor = InvoiceExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is True
        assert len(warnings) > 0
        assert any("widget" in w.lower() for w in warnings)


# ============================================================================
# Test JSON Extractor
# ============================================================================

class TestJSONExtractor:
    """Tests for JSONExtractor."""

    def test_json_extraction_simple_schema(self):
        """Test extracting with simple schema."""
        schema = {
            "name": {"type": "string", "required": True, "description": "Person name"},
            "age": {"type": "number", "required": False, "description": "Person age"}
        }

        mock_response = json.dumps({
            "name": "John Doe",
            "age": 30
        })

        extractor = JSONExtractor(schema=schema)
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("John Doe is 30 years old")

        assert result.success is True
        assert result.validation_passed is True
        assert result.data["name"] == "John Doe"
        assert result.data["age"] == 30

    def test_json_extraction_missing_optional(self):
        """Test extracting with missing optional fields."""
        schema = {
            "name": {"type": "string", "required": True},
            "age": {"type": "number", "required": False}
        }

        mock_response = json.dumps({
            "name": "John Doe"
        })

        extractor = JSONExtractor(schema=schema)
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("John Doe")

        assert result.success is True
        assert result.validation_passed is True
        assert result.data["name"] == "John Doe"
        assert "age" not in result.data

    def test_json_validation_required_fields(self):
        """Test JSON with missing required fields."""
        schema = {
            "name": {"type": "string", "required": True},
            "email": {"type": "string", "required": True}
        }

        data = {
            "name": "John Doe"
            # Missing email
        }

        extractor = JSONExtractor(schema=schema)
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("email" in e.lower() for e in errors)

    def test_json_validation_type_mismatch(self):
        """Test JSON with wrong field types."""
        schema = {
            "name": {"type": "string", "required": True},
            "age": {"type": "number", "required": True}
        }

        data = {
            "name": "John Doe",
            "age": "thirty"  # Should be number
        }

        extractor = JSONExtractor(schema=schema)
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("age" in e.lower() for e in errors)

    def test_json_validation_unexpected_fields(self):
        """Test JSON with unexpected extra fields."""
        schema = {
            "name": {"type": "string", "required": True}
        }

        data = {
            "name": "John Doe",
            "extra_field": "unexpected"
        }

        extractor = JSONExtractor(schema=schema)
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is True
        assert len(warnings) > 0
        assert any("unexpected" in w.lower() for w in warnings)

    def test_json_extraction_array_fields(self):
        """Test extracting array fields."""
        schema = {
            "tags": {"type": "array", "required": True}
        }

        mock_response = json.dumps({
            "tags": ["python", "testing", "automation"]
        })

        extractor = JSONExtractor(schema=schema)
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Tags: python, testing, automation")

        assert result.success is True
        assert result.validation_passed is True
        assert len(result.data["tags"]) == 3


# ============================================================================
# Test NER Extractor
# ============================================================================

class TestNERExtractor:
    """Tests for NERExtractor."""

    def test_ner_extraction_all_types(self):
        """Test extracting all entity types."""
        mock_response = json.dumps({
            "entities": [
                {"text": "John Doe", "type": "PERSON", "start": 0, "end": 8},
                {"text": "Acme Corp", "type": "ORG", "start": 18, "end": 27},
                {"text": "New York", "type": "LOCATION", "start": 31, "end": 39}
            ]
        })

        extractor = NERExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("John Doe works at Acme Corp in New York")

        assert result.success is True
        assert result.validation_passed is True
        assert len(result.data["entities"]) == 3

    def test_ner_extraction_specific_types(self):
        """Test extracting only specified types."""
        mock_response = json.dumps({
            "entities": [
                {"text": "John Doe", "type": "PERSON", "start": 0, "end": 8}
            ]
        })

        extractor = NERExtractor(entity_types=["PERSON"])
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("John Doe works at Acme Corp")

        assert result.success is True
        assert result.validation_passed is True
        assert len(result.data["entities"]) == 1
        assert result.data["entities"][0]["type"] == "PERSON"

    def test_ner_extraction_empty_text(self):
        """Test extracting from text with no entities."""
        mock_response = json.dumps({
            "entities": []
        })

        extractor = NERExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("This text has no entities.")

        assert result.success is True
        assert result.validation_passed is True
        assert len(result.data["entities"]) == 0

    def test_ner_validation_positions(self):
        """Test NER with invalid positions."""
        data = {
            "entities": [
                {"text": "Test", "type": "PERSON", "start": 10, "end": 5}  # start > end
            ]
        }

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("position" in e.lower() for e in errors)

    def test_ner_validation_negative_position(self):
        """Test NER with negative position."""
        data = {
            "entities": [
                {"text": "Test", "type": "PERSON", "start": -1, "end": 4}
            ]
        }

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("negative" in e.lower() for e in errors)

    def test_ner_validation_unexpected_type(self):
        """Test NER with unexpected entity type."""
        data = {
            "entities": [
                {"text": "Test", "type": "UNKNOWN", "start": 0, "end": 4}
            ]
        }

        extractor = NERExtractor(entity_types=["PERSON", "ORG"])
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is True  # Just a warning
        assert len(warnings) > 0
        assert any("unexpected" in w.lower() for w in warnings)

    def test_ner_validation_duplicates(self):
        """Test NER with duplicate entities."""
        data = {
            "entities": [
                {"text": "John", "type": "PERSON", "start": 0, "end": 4},
                {"text": "John", "type": "PERSON", "start": 0, "end": 4}  # Duplicate
            ]
        }

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is True
        assert len(warnings) > 0
        assert any("duplicate" in w.lower() for w in warnings)

    def test_ner_validate_against_text_hallucination(self):
        """Test NER hallucination detection."""
        entities = [
            {"text": "Fake Entity", "type": "PERSON", "start": 0, "end": 11}
        ]
        text = "Real text here"

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate_against_text(entities, text)

        assert is_valid is False
        assert any("hallucination" in e.lower() for e in errors)

    def test_ner_validate_against_text_out_of_bounds(self):
        """Test NER with position out of bounds."""
        entities = [
            {"text": "Test", "type": "PERSON", "start": 0, "end": 100}
        ]
        text = "Short text"

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate_against_text(entities, text)

        assert is_valid is False
        assert any("exceed" in e.lower() for e in errors)


# ============================================================================
# Test Extractor Factory
# ============================================================================

class TestExtractorFactory:
    """Tests for ExtractorFactory."""

    def test_factory_create_invoice(self):
        """Test creating invoice extractor."""
        extractor = ExtractorFactory.create("invoice")
        assert isinstance(extractor, InvoiceExtractor)
        assert extractor.model == "llama3.2"

    def test_factory_create_json(self):
        """Test creating JSON extractor."""
        schema = {"name": {"type": "string", "required": True}}
        extractor = ExtractorFactory.create("json", schema=schema)
        assert isinstance(extractor, JSONExtractor)
        assert extractor.schema == schema

    def test_factory_create_ner(self):
        """Test creating NER extractor."""
        entity_types = ["PERSON", "ORG"]
        extractor = ExtractorFactory.create("ner", entity_types=entity_types)
        assert isinstance(extractor, NERExtractor)
        assert extractor.entity_types == entity_types

    def test_factory_create_invalid_type(self):
        """Test creating extractor with invalid type."""
        with pytest.raises(ValueError) as exc_info:
            ExtractorFactory.create("invalid_type")

        assert "invalid" in str(exc_info.value).lower()

    def test_factory_create_with_custom_params(self):
        """Test creating extractor with custom parameters."""
        extractor = ExtractorFactory.create(
            "invoice",
            model="custom-model",
            timeout=60
        )
        assert isinstance(extractor, InvoiceExtractor)
        assert extractor.model == "custom-model"
        assert extractor.timeout == 60


# ============================================================================
# Test Edge Cases
# ============================================================================

class TestEdgeCases:
    """Edge case tests across all extractors."""

    def test_empty_input_invoice(self):
        """Test invoice extraction with empty input."""
        mock_response = json.dumps({
            "vendor_name": None,
            "items": [],
            "subtotal": None,
            "tax": None,
            "total": None
        })

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("")

        assert result.success is True
        # Validation should fail due to empty items
        assert result.validation_passed is False

    def test_empty_input_json(self):
        """Test JSON extraction with empty input."""
        schema = {
            "name": {"type": "string", "required": False}
        }
        mock_response = json.dumps({})

        extractor = JSONExtractor(schema=schema)
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("")

        assert result.success is True
        assert result.validation_passed is True

    def test_empty_input_ner(self):
        """Test NER extraction with empty input."""
        mock_response = json.dumps({"entities": []})

        extractor = NERExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("")

        assert result.success is True
        assert result.validation_passed is True
        assert len(result.data["entities"]) == 0

    def test_very_long_input(self):
        """Test extraction with large text."""
        long_text = "Lorem ipsum " * 1000  # ~12k characters

        mock_response = json.dumps({
            "vendor_name": "Test",
            "items": [{"name": "Item", "quantity": 1, "unit_price": 10, "total": 10}]
        })

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract(long_text)

        assert result.success is True

    def test_special_characters_in_text(self):
        """Test extraction with unicode and special characters."""
        text = "Café François: €100.50 (München) 日本語 🎉"

        mock_response = json.dumps({
            "entities": [
                {"text": "François", "type": "PERSON", "start": 5, "end": 13}
            ]
        })

        extractor = NERExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract(text)

        assert result.success is True

    def test_malformed_json_response(self):
        """Test handling of completely malformed JSON."""
        mock_response = "This is not JSON at all!"

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Some invoice text")

        assert result.success is False
        assert len(result.errors) > 0
        assert any("json" in e.lower() for e in result.errors)

    def test_json_with_extra_markdown(self):
        """Test handling JSON wrapped in markdown and preamble."""
        mock_response = """
        Sure! Here's the extracted data:

        ```json
        {
            "vendor_name": "Acme Inc",
            "items": [
                {"name": "Widget", "quantity": 1, "unit_price": 10.0, "total": 10.0}
            ]
        }
        ```

        Let me know if you need anything else!
        """

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Invoice text")

        assert result.success is True
        assert result.data["vendor_name"] == "Acme Inc"

    def test_missing_required_entity_fields(self):
        """Test NER with missing required entity fields."""
        data = {
            "entities": [
                {"text": "John", "type": "PERSON"}  # Missing start/end
            ]
        }

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert len(errors) > 0

    def test_non_numeric_positions_ner(self):
        """Test NER with non-numeric positions."""
        data = {
            "entities": [
                {"text": "Test", "type": "PERSON", "start": "0", "end": "4"}
            ]
        }

        extractor = NERExtractor()
        is_valid, errors, warnings = extractor.validate(data)

        assert is_valid is False
        assert any("non-integer" in e.lower() for e in errors)


# ============================================================================
# Test Error Handling
# ============================================================================

class TestErrorHandling:
    """Test error handling scenarios."""

    @patch('data_extractor.requests.post')
    def test_timeout_returns_result_with_error(self, mock_post):
        """Test that timeout returns ExtractionResult with error."""
        import requests as req
        mock_post.side_effect = req.exceptions.Timeout()

        extractor = InvoiceExtractor()
        result = extractor.extract("Invoice text")

        assert result.success is False
        assert len(result.errors) > 0
        assert any("timeout" in e.lower() for e in result.errors)

    @patch('data_extractor.requests.post')
    def test_connection_error_returns_result(self, mock_post):
        """Test that connection error returns ExtractionResult."""
        import requests as req
        mock_post.side_effect = req.exceptions.ConnectionError()

        extractor = InvoiceExtractor()
        result = extractor.extract("Invoice text")

        assert result.success is False
        assert len(result.errors) > 0
        assert any("connect" in e.lower() for e in result.errors)

    def test_invalid_json_returns_result(self):
        """Test that invalid JSON returns ExtractionResult with error."""
        mock_response = "Not valid JSON"

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Invoice text")

        assert result.success is False
        assert len(result.errors) > 0

    def test_validation_errors_in_result(self):
        """Test that validation errors appear in result."""
        mock_response = json.dumps({
            "vendor_name": "Test",
            "invoice_date": "invalid-date",  # Invalid
            "items": []  # Missing
        })

        extractor = InvoiceExtractor()
        extractor.ollama_client = MockOllamaClient(mock_response)

        result = extractor.extract("Invoice text")

        assert result.success is True  # Extraction succeeded
        assert result.validation_passed is False  # Validation failed
        assert len(result.errors) > 0


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
