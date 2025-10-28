"""
Test suite for Data Extractor - Adaptive TDD Implementation

STRATEGIC TEST FOCUS:
1. High-risk: LLM failures (timeout, invalid JSON, malformed responses)
2. High-risk: Math validation (invoice calculations)
3. High-risk: Schema compliance (missing fields, type errors)
4. Medium-risk: Entity classification edge cases
5. Low-risk: Basic happy path (minimal tests)
"""

import unittest
from unittest.mock import patch, MagicMock
import json
from data_extractor import (
    OllamaClient,
    InvoiceExtractor,
    JSONFieldExtractor,
    NamedEntityExtractor,
    DataExtractor
)


class TestOllamaClient(unittest.TestCase):
    """Tests for Ollama client - HIGH RISK: LLM failures"""

    @patch('subprocess.run')
    def test_timeout_handling(self, mock_run):
        """HIGH RISK: Test LLM timeout returns None"""
        from subprocess import TimeoutExpired
        mock_run.side_effect = TimeoutExpired("cmd", 30)
        client = OllamaClient()
        result = client.generate("test prompt")
        self.assertIsNone(result)

    @patch('subprocess.run')
    def test_invalid_json_response(self, mock_run):
        """HIGH RISK: Test handling of non-JSON response"""
        mock_run.return_value = MagicMock(stdout="This is not JSON at all\n")
        client = OllamaClient()
        result = client.generate_json("test prompt")
        self.assertIsNone(result)

    @patch('subprocess.run')
    def test_malformed_json_response(self, mock_run):
        """HIGH RISK: Test handling of malformed JSON"""
        mock_run.return_value = MagicMock(stdout='{"incomplete": \n')
        client = OllamaClient()
        result = client.generate_json("test prompt")
        self.assertIsNone(result)

    @patch('subprocess.run')
    def test_valid_json_response(self, mock_run):
        """Test successful JSON parsing"""
        mock_run.return_value = MagicMock(stdout='{"key": "value"}\n')
        client = OllamaClient()
        result = client.generate_json("test prompt")
        self.assertEqual(result, {"key": "value"})

    @patch('subprocess.run')
    def test_json_with_markdown_wrapper(self, mock_run):
        """HIGH RISK: Test JSON wrapped in markdown code blocks"""
        mock_run.return_value = MagicMock(stdout='```json\n{"key": "value"}\n```\n')
        client = OllamaClient()
        result = client.generate_json("test prompt")
        self.assertEqual(result, {"key": "value"})


class TestInvoiceExtractor(unittest.TestCase):
    """Tests for invoice extraction - HIGH RISK: Math validation"""

    def setUp(self):
        self.extractor = InvoiceExtractor()

    def test_validate_invoice_math_correct(self):
        """HIGH RISK: Test invoice math validation with correct values"""
        invoice = {
            "subtotal": 100.00,
            "tax": 10.00,
            "total": 110.00,
            "items": []
        }
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertTrue(is_valid)
        self.assertIsNone(error)

    def test_validate_invoice_math_incorrect(self):
        """HIGH RISK: Test invoice math validation detects errors"""
        invoice = {
            "subtotal": 100.00,
            "tax": 10.00,
            "total": 115.00,  # Wrong!
            "items": []
        }
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
        self.assertIn("total", error.lower())

    def test_validate_invoice_math_missing_fields(self):
        """HIGH RISK: Test validation handles missing required fields"""
        invoice = {"subtotal": 100.00}  # Missing tax and total
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)

    def test_validate_invoice_math_rounding(self):
        """HIGH RISK: Test math validation handles floating point precision"""
        invoice = {
            "subtotal": 10.01,
            "tax": 0.80,
            "total": 10.81,
            "items": []
        }
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertTrue(is_valid)

    def test_validate_items_sum(self):
        """HIGH RISK: Test that items sum to subtotal"""
        invoice = {
            "subtotal": 30.00,
            "tax": 3.00,
            "total": 33.00,
            "items": [
                {"name": "Item 1", "price": 10.00},
                {"name": "Item 2", "price": 20.00}
            ]
        }
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertTrue(is_valid)

    def test_validate_items_sum_mismatch(self):
        """HIGH RISK: Test detection of items not matching subtotal"""
        invoice = {
            "subtotal": 50.00,  # Doesn't match items!
            "tax": 5.00,
            "total": 55.00,
            "items": [
                {"name": "Item 1", "price": 10.00},
                {"name": "Item 2", "price": 20.00}
            ]
        }
        is_valid, error = self.extractor.validate_invoice_math(invoice)
        self.assertFalse(is_valid)
        self.assertIn("items", error.lower())

    @patch.object(OllamaClient, 'generate_json')
    def test_extract_with_llm_failure(self, mock_generate):
        """HIGH RISK: Test handling of LLM failure during extraction"""
        mock_generate.return_value = None  # LLM timeout/failure
        result = self.extractor.extract("Some invoice text")
        self.assertIsNone(result)

    @patch.object(OllamaClient, 'generate_json')
    def test_extract_with_invalid_math(self, mock_generate):
        """HIGH RISK: Test that invalid math is rejected"""
        mock_generate.return_value = {
            "subtotal": 100.00,
            "tax": 10.00,
            "total": 999.00,  # Wrong!
            "items": []
        }
        result = self.extractor.extract("Some invoice text")
        self.assertIsNone(result)  # Should reject invalid data


class TestJSONFieldExtractor(unittest.TestCase):
    """Tests for JSON field extraction - HIGH RISK: Schema compliance"""

    def setUp(self):
        self.schema = {
            "required": ["name", "age"],
            "types": {"name": str, "age": int}
        }
        self.extractor = JSONFieldExtractor(self.schema)

    def test_validate_schema_all_present(self):
        """HIGH RISK: Test validation when all required fields present"""
        data = {"name": "John", "age": 30}
        is_valid, missing = self.extractor.validate_schema(data)
        self.assertTrue(is_valid)
        self.assertEqual(missing, [])

    def test_validate_schema_missing_fields(self):
        """HIGH RISK: Test detection of missing required fields"""
        data = {"name": "John"}  # Missing age
        is_valid, missing = self.extractor.validate_schema(data)
        self.assertFalse(is_valid)
        self.assertIn("age", missing)

    def test_validate_schema_all_missing(self):
        """HIGH RISK: Test when all fields are missing"""
        data = {}
        is_valid, missing = self.extractor.validate_schema(data)
        self.assertFalse(is_valid)
        self.assertEqual(set(missing), {"name", "age"})

    def test_validate_types_correct(self):
        """HIGH RISK: Test type validation with correct types"""
        data = {"name": "John", "age": 30}
        is_valid, errors = self.extractor.validate_types(data)
        self.assertTrue(is_valid)
        self.assertEqual(errors, [])

    def test_validate_types_incorrect(self):
        """HIGH RISK: Test detection of type mismatches"""
        data = {"name": "John", "age": "thirty"}  # age should be int
        is_valid, errors = self.extractor.validate_types(data)
        self.assertFalse(is_valid)
        self.assertIn("age", errors[0])

    def test_validate_types_multiple_errors(self):
        """HIGH RISK: Test multiple type errors"""
        data = {"name": 123, "age": "thirty"}
        is_valid, errors = self.extractor.validate_types(data)
        self.assertFalse(is_valid)
        self.assertEqual(len(errors), 2)

    @patch.object(OllamaClient, 'generate_json')
    def test_extract_with_missing_fields(self, mock_generate):
        """HIGH RISK: Test extraction rejects incomplete data"""
        mock_generate.return_value = {"name": "John"}  # Missing age
        result = self.extractor.extract("Some text")
        self.assertIsNone(result)

    @patch.object(OllamaClient, 'generate_json')
    def test_extract_with_type_errors(self, mock_generate):
        """HIGH RISK: Test extraction rejects wrong types"""
        mock_generate.return_value = {"name": "John", "age": "thirty"}
        result = self.extractor.extract("Some text")
        self.assertIsNone(result)


class TestNamedEntityExtractor(unittest.TestCase):
    """Tests for NER - MEDIUM RISK: Entity classification edge cases"""

    def setUp(self):
        self.extractor = NamedEntityExtractor()

    def test_classify_entity_types(self):
        """Test basic entity type classification"""
        entities = [
            {"text": "John", "type": "PERSON"},
            {"text": "Google", "type": "ORGANIZATION"}
        ]
        classified = self.extractor.classify_entities(entities)
        self.assertEqual(len(classified["PERSON"]), 1)
        self.assertEqual(len(classified["ORGANIZATION"]), 1)

    def test_classify_entity_unknown_type(self):
        """MEDIUM RISK: Test handling of unknown entity types"""
        entities = [{"text": "Something", "type": "UNKNOWN"}]
        classified = self.extractor.classify_entities(entities)
        self.assertIn("UNKNOWN", classified)

    def test_filter_low_confidence(self):
        """MEDIUM RISK: Test filtering entities below confidence threshold"""
        entities = [
            {"text": "John", "type": "PERSON", "confidence": 0.9},
            {"text": "Maybe", "type": "PERSON", "confidence": 0.3}
        ]
        filtered = self.extractor.filter_by_confidence(entities, threshold=0.5)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["text"], "John")

    def test_deduplicate_entities(self):
        """MEDIUM RISK: Test deduplication of repeated entities"""
        entities = [
            {"text": "John", "type": "PERSON"},
            {"text": "John", "type": "PERSON"},
            {"text": "Jane", "type": "PERSON"}
        ]
        deduped = self.extractor.deduplicate_entities(entities)
        self.assertEqual(len(deduped), 2)

    @patch.object(OllamaClient, 'generate_json')
    def test_extract_with_ambiguous_entities(self, mock_generate):
        """MEDIUM RISK: Test handling of ambiguous entity classifications"""
        mock_generate.return_value = {
            "entities": [
                {"text": "Apple", "type": "ORGANIZATION", "confidence": 0.6},
                {"text": "apple", "type": "PRODUCT", "confidence": 0.4}
            ]
        }
        result = self.extractor.extract("Text about Apple")
        self.assertIsNotNone(result)
        # Should handle ambiguity gracefully


class TestDataExtractor(unittest.TestCase):
    """Integration tests - LOW RISK: Basic functionality"""

    def test_initialization(self):
        """Test DataExtractor initializes correctly"""
        extractor = DataExtractor()
        self.assertIsNotNone(extractor.invoice_extractor)
        # json_extractor is created on demand with schema
        self.assertIsNotNone(extractor.ner_extractor)

    def test_extract_invoice_route(self):
        """Basic test for invoice extraction routing"""
        extractor = DataExtractor()
        # Just verify the method exists and is callable
        self.assertTrue(hasattr(extractor, 'extract_invoice'))

    def test_extract_json_route(self):
        """Basic test for JSON extraction routing"""
        extractor = DataExtractor()
        self.assertTrue(hasattr(extractor, 'extract_json'))

    def test_extract_entities_route(self):
        """Basic test for entity extraction routing"""
        extractor = DataExtractor()
        self.assertTrue(hasattr(extractor, 'extract_entities'))


if __name__ == '__main__':
    unittest.main()
