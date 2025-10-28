"""
Test-Driven Development for Data Extraction Tool
Tests written FIRST before any implementation.

This test suite drives the implementation through TDD:
1. RED: Write failing tests
2. GREEN: Implement minimal code to pass
3. REFACTOR: Improve code while keeping tests green
"""

import pytest
from unittest.mock import Mock, patch
from typing import Dict, Any


# =============================================================================
# TEST SUITE 1: INVOICE/RECEIPT PARSING
# =============================================================================

class TestInvoiceExtraction:
    """Test invoice/receipt parsing with math validation."""

    def test_standard_invoice(self):
        """TC1: Standard invoice with clear formatting."""
        from data_extractor import extract_invoice

        invoice_text = """
        INVOICE
        Acme Supplies Inc.
        Date: 10/15/2024
        Item: Office Chair - $299.99
        Item: Desk Lamp - $49.99
        Tax: $35.00
        TOTAL: $384.98
        """

        result = extract_invoice(invoice_text)

        assert result["vendor"] == "Acme Supplies Inc."
        assert result["date"] == "2024-10-15"
        assert len(result["items"]) == 2
        assert result["items"][0]["name"] == "Office Chair"
        assert result["items"][0]["price"] == 299.99
        assert result["items"][1]["name"] == "Desk Lamp"
        assert result["items"][1]["price"] == 49.99
        assert result["tax"] == 35.00
        assert result["total"] == 384.98
        assert result["validation"]["math_correct"] is True

    def test_receipt_format(self):
        """TC2: Receipt with different formatting."""
        from data_extractor import extract_invoice

        receipt_text = """
        *** RECEIPT ***
        Target Store #1234
        11/20/2024

        Groceries           $45.67
        Household Items     $23.45
        Electronics         $89.99

        Subtotal:  $159.11
        Tax:       $15.91
        TOTAL:     $175.02
        """

        result = extract_invoice(receipt_text)

        assert result["vendor"] == "Target Store #1234"
        assert result["date"] == "2024-11-20"
        assert len(result["items"]) == 3
        assert result["subtotal"] == 159.11
        assert result["tax"] == 15.91
        assert result["total"] == 175.02
        assert result["validation"]["math_correct"] is True

    def test_missing_tax(self):
        """TC3: Invoice with no tax (edge case)."""
        from data_extractor import extract_invoice

        invoice_text = """
        INVOICE - Smith & Co
        Date: 2024-09-01
        Item: Consulting Services - $1500.00
        TOTAL: $1500.00
        """

        result = extract_invoice(invoice_text)

        assert result["vendor"] == "Smith & Co"
        assert result["date"] == "2024-09-01"
        assert len(result["items"]) == 1
        assert result["items"][0]["name"] == "Consulting Services"
        assert result["items"][0]["price"] == 1500.00
        assert result["tax"] == 0.00
        assert result["total"] == 1500.00
        assert result["validation"]["math_correct"] is True

    def test_invalid_total(self):
        """TC4: Invoice with incorrect math (validation fails)."""
        from data_extractor import extract_invoice

        invoice_text = """
        RECEIPT
        Bob's Hardware
        Date: 10/10/2024
        Item: Hammer - $25.00
        Item: Nails - $5.00
        Tax: $3.00
        TOTAL: $50.00
        """

        result = extract_invoice(invoice_text)

        assert result["vendor"] == "Bob's Hardware"
        assert result["date"] == "2024-10-10"
        assert len(result["items"]) == 2
        assert result["tax"] == 3.00
        assert result["total"] == 50.00
        assert result["validation"]["math_correct"] is False
        assert "expected_total" in result["validation"]
        assert result["validation"]["expected_total"] == 33.00

    def test_invoice_with_mock_llm(self):
        """Test invoice extraction with mocked LLM response."""
        from data_extractor import extract_invoice, LLMClient

        mock_response = {
            "vendor": "Test Corp",
            "date": "2024-10-27",
            "items": [{"name": "Product A", "price": 100.00}],
            "tax": 10.00,
            "total": 110.00
        }

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.return_value = mock_response

        invoice_text = "Sample invoice text"
        result = extract_invoice(invoice_text, llm_client=mock_client)

        assert result["vendor"] == "Test Corp"
        assert result["validation"]["math_correct"] is True
        mock_client.generate.assert_called_once()


# =============================================================================
# TEST SUITE 2: JSON FIELD EXTRACTION
# =============================================================================

class TestJSONFieldExtraction:
    """Test extraction of structured fields from unstructured text."""

    def test_professional_bio(self):
        """TC1: Extract fields from professional bio."""
        from data_extractor import extract_json_fields

        bio_text = """
        Dr. Sarah Johnson joined TechCorp as Chief Technology Officer on
        January 15, 2024. She previously worked at MegaSoft for 10 years.
        The company is headquartered in San Francisco, CA.
        Contact: sarah.j@techcorp.com
        """

        schema = {
            "person": "string",
            "company": "string",
            "role": "string",
            "start_date": "ISO date",
            "location": "string",
            "email": "email format"
        }

        result = extract_json_fields(bio_text, schema)

        assert result["fields"]["person"] == "Dr. Sarah Johnson"
        assert result["fields"]["company"] == "TechCorp"
        assert result["fields"]["role"] == "Chief Technology Officer"
        assert result["fields"]["start_date"] == "2024-01-15"
        assert result["fields"]["location"] == "San Francisco, CA"
        assert result["fields"]["email"] == "sarah.j@techcorp.com"
        assert len(result["missing_fields"]) == 0

    def test_product_description(self):
        """TC2: Extract fields from product description."""
        from data_extractor import extract_json_fields

        product_text = """
        The UltraWidget Pro is our flagship product, priced at $299.99.
        Features include wireless connectivity, 10-hour battery life, and
        waterproof design (IP67). Available in black, silver, and red.
        Weight: 1.2 lbs.
        """

        schema = {
            "product_name": "string",
            "price": "float",
            "features": "list",
            "colors": "list",
            "weight": "string"
        }

        result = extract_json_fields(product_text, schema)

        assert result["fields"]["product_name"] == "UltraWidget Pro"
        assert result["fields"]["price"] == 299.99
        assert isinstance(result["fields"]["features"], list)
        assert len(result["fields"]["features"]) >= 3
        assert isinstance(result["fields"]["colors"], list)
        assert set(result["fields"]["colors"]) == {"black", "silver", "red"}
        assert "1.2 lbs" in result["fields"]["weight"]

    def test_missing_fields(self):
        """TC3: Handle text with missing information."""
        from data_extractor import extract_json_fields

        text = "John started a new job last month. Really excited about it!"

        schema = {
            "person": "string",
            "company": "string",
            "role": "string",
            "start_date": "ISO date"
        }

        result = extract_json_fields(text, schema)

        assert result["fields"]["person"] == "John"
        assert result["fields"]["company"] is None
        assert result["fields"]["role"] is None
        assert result["fields"]["start_date"] is None
        assert len(result["missing_fields"]) >= 3
        assert "company" in result["missing_fields"]

    def test_json_extraction_with_mock_llm(self):
        """Test JSON field extraction with mocked LLM."""
        from data_extractor import extract_json_fields, LLMClient

        mock_response = {
            "fields": {
                "name": "Alice",
                "age": 30
            },
            "confidence": {
                "name": "high",
                "age": "high"
            },
            "missing_fields": []
        }

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.return_value = mock_response

        text = "Sample text"
        schema = {"name": "string", "age": "int"}
        result = extract_json_fields(text, schema, llm_client=mock_client)

        assert result["fields"]["name"] == "Alice"
        assert result["fields"]["age"] == 30
        mock_client.generate.assert_called_once()


# =============================================================================
# TEST SUITE 3: NAMED ENTITY RECOGNITION (NER)
# =============================================================================

class TestNamedEntityRecognition:
    """Test entity extraction and classification."""

    def test_news_article(self):
        """TC1: Extract entities from news article."""
        from data_extractor import extract_entities

        text = """
        Apple announced the iPhone 15 in Cupertino on September 12, 2023.
        CEO Tim Cook presented the new features to a crowd of journalists.
        """

        result = extract_entities(text)

        entities = result["entities"]
        entity_texts = [e["text"] for e in entities]

        assert "Apple" in entity_texts
        assert "iPhone 15" in entity_texts
        assert "Cupertino" in entity_texts
        assert "September 12, 2023" in entity_texts or "September 12, 2023" in str(entities)
        assert "Tim Cook" in entity_texts

        # Check entity types
        apple_entity = next(e for e in entities if e["text"] == "Apple")
        assert apple_entity["type"] == "ORGANIZATION"

        tim_cook_entity = next(e for e in entities if e["text"] == "Tim Cook")
        assert tim_cook_entity["type"] == "PERSON"

        # Check counts
        assert result["entity_counts"]["PERSON"] >= 1
        assert result["entity_counts"]["ORGANIZATION"] >= 1
        assert result["entity_counts"]["LOCATION"] >= 1
        assert result["entity_counts"]["PRODUCT"] >= 1

    def test_ambiguous_entities(self):
        """TC2: Handle ambiguous entities (Jordan = person/location/org)."""
        from data_extractor import extract_entities

        text = """
        Jordan visited Jordan last summer. They met with Jordan Smith,
        who works for Jordan Capital.
        """

        result = extract_entities(text)

        entities = result["entities"]

        # Should identify multiple Jordans with different types
        jordan_entities = [e for e in entities if "Jordan" in e["text"]]
        assert len(jordan_entities) >= 3

        # Should have person, location, and organization
        types = [e["type"] for e in jordan_entities]
        assert "PERSON" in types
        assert "LOCATION" in types or "ORGANIZATION" in types

    def test_financial_text(self):
        """TC3: Extract entities from financial text."""
        from data_extractor import extract_entities

        text = """
        Microsoft acquired GitHub for $7.5 billion in October 2018.
        The deal was announced by Satya Nadella in Redmond.
        """

        result = extract_entities(text)

        entities = result["entities"]
        entity_texts = [e["text"] for e in entities]

        assert "Microsoft" in entity_texts
        assert "GitHub" in entity_texts
        assert "Satya Nadella" in entity_texts
        assert "Redmond" in entity_texts

        # Check for money entity
        money_entities = [e for e in entities if e["type"] == "MONEY"]
        assert len(money_entities) >= 1

        # Check counts
        assert result["entity_counts"]["ORGANIZATION"] >= 2
        assert result["entity_counts"]["PERSON"] >= 1
        assert result["entity_counts"]["MONEY"] >= 1

    def test_ner_with_mock_llm(self):
        """Test NER with mocked LLM."""
        from data_extractor import extract_entities, LLMClient

        mock_response = {
            "entities": [
                {"text": "Alice", "type": "PERSON", "confidence": "high"},
                {"text": "Google", "type": "ORGANIZATION", "confidence": "high"}
            ],
            "entity_counts": {
                "PERSON": 1,
                "ORGANIZATION": 1
            }
        }

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.return_value = mock_response

        text = "Sample text"
        result = extract_entities(text, llm_client=mock_client)

        assert len(result["entities"]) == 2
        assert result["entity_counts"]["PERSON"] == 1
        mock_client.generate.assert_called_once()


# =============================================================================
# TEST SUITE 4: ERROR HANDLING & EDGE CASES
# =============================================================================

class TestErrorHandling:
    """Test error handling for various edge cases."""

    def test_invalid_json_response(self):
        """Handle malformed JSON from LLM."""
        from data_extractor import extract_invoice, LLMClient

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.return_value = "Not valid JSON at all!"

        with pytest.raises(ValueError, match="Invalid JSON"):
            extract_invoice("test", llm_client=mock_client)

    def test_missing_required_fields(self):
        """Handle LLM response with missing required fields."""
        from data_extractor import extract_invoice, LLMClient

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.return_value = {"vendor": "Test"}  # Missing many fields

        with pytest.raises(KeyError, match="Missing required field"):
            extract_invoice("test", llm_client=mock_client)

    def test_timeout_handling(self):
        """Handle LLM timeout."""
        from data_extractor import extract_invoice, LLMClient
        import time

        mock_client = Mock(spec=LLMClient)
        mock_client.generate.side_effect = TimeoutError("LLM timeout")

        with pytest.raises(TimeoutError):
            extract_invoice("test", llm_client=mock_client)

    def test_empty_input(self):
        """Handle empty input text."""
        from data_extractor import extract_invoice

        with pytest.raises(ValueError, match="Empty input"):
            extract_invoice("")


# =============================================================================
# TEST SUITE 5: LLM CLIENT
# =============================================================================

class TestLLMClient:
    """Test LLM client abstraction."""

    def test_llm_client_interface(self):
        """LLM client should have generate method."""
        from data_extractor import LLMClient

        client = LLMClient()
        assert hasattr(client, "generate")
        assert callable(client.generate)

    @patch('ollama.generate')
    def test_llm_client_calls_ollama(self, mock_ollama):
        """LLM client should call Ollama API."""
        from data_extractor import LLMClient

        mock_ollama.return_value = {
            "response": '{"test": "value"}'
        }

        client = LLMClient()
        result = client.generate("llama3.2", "test prompt")

        mock_ollama.assert_called_once()
        assert result == {"test": "value"}

    def test_llm_client_handles_json_parsing(self):
        """LLM client should parse JSON responses."""
        from data_extractor import LLMClient

        with patch('ollama.generate') as mock_ollama:
            mock_ollama.return_value = {
                "response": '{"key": "value", "number": 42}'
            }

            client = LLMClient()
            result = client.generate("llama3.2", "test")

            assert isinstance(result, dict)
            assert result["key"] == "value"
            assert result["number"] == 42


# =============================================================================
# TEST SUITE 6: VALIDATION HELPERS
# =============================================================================

class TestValidation:
    """Test validation helper functions."""

    def test_invoice_math_validation_correct(self):
        """Test math validation for correct invoice."""
        from data_extractor import validate_invoice_math

        items = [
            {"name": "A", "price": 100.00},
            {"name": "B", "price": 50.00}
        ]
        tax = 15.00
        total = 165.00

        result = validate_invoice_math(items, tax, total)

        assert result["math_correct"] is True

    def test_invoice_math_validation_incorrect(self):
        """Test math validation for incorrect invoice."""
        from data_extractor import validate_invoice_math

        items = [
            {"name": "A", "price": 100.00},
            {"name": "B", "price": 50.00}
        ]
        tax = 15.00
        total = 200.00  # Wrong!

        result = validate_invoice_math(items, tax, total)

        assert result["math_correct"] is False
        assert result["expected_total"] == 165.00
        assert result["actual_total"] == 200.00

    def test_invoice_math_validation_with_tolerance(self):
        """Test math validation with rounding tolerance."""
        from data_extractor import validate_invoice_math

        items = [{"name": "A", "price": 33.33}]
        tax = 3.33
        total = 36.66  # Might be 36.66 or 36.67 depending on rounding

        result = validate_invoice_math(items, tax, total, tolerance=0.01)

        assert result["math_correct"] is True
