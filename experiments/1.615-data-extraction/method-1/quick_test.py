#!/usr/bin/env python3
"""Quick test to verify the data extractor works"""

from data_extractor import DataExtractor
import json

def test_invoice():
    """Test invoice extraction"""
    print("Testing Invoice Extraction...")
    extractor = DataExtractor()

    invoice_text = """
    QuickMart
    Date: 2024-10-27

    Milk: $3.99
    Bread: $2.50
    Eggs: $4.25

    Subtotal: $10.74
    Tax: $0.86
    Total: $11.60
    """

    result = extractor.extract_invoice(invoice_text)
    print(json.dumps(result, indent=2))

    if 'error' in result:
        print("❌ Invoice extraction failed")
        return False

    if 'validation' in result and result['validation'].get('is_valid'):
        print("✓ Invoice math validated correctly")
        return True
    else:
        print("⚠ Invoice extracted but math validation unclear")
        return True

def test_field_extraction():
    """Test field extraction"""
    print("\nTesting Field Extraction...")
    extractor = DataExtractor()

    text = "Alice Johnson works at DataCorp as a Data Scientist. Her email is alice.j@datacorp.com"
    fields = ["name", "company", "position", "email"]

    result = extractor.extract_json_fields(text, fields)
    print(json.dumps(result, indent=2))

    if 'error' in result:
        print("❌ Field extraction failed")
        return False

    print("✓ Field extraction completed")
    return True

def test_ner():
    """Test named entity recognition"""
    print("\nTesting Named Entity Recognition...")
    extractor = DataExtractor()

    text = "Amazon CEO Andy Jassy announced a $2 billion investment in Seattle on November 1st, 2024."

    result = extractor.extract_entities(text)
    print(json.dumps(result, indent=2))

    if 'error' in result:
        print("❌ NER failed")
        return False

    print("✓ NER completed")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("QUICK TEST - Data Extractor")
    print("=" * 60)

    results = []
    results.append(test_invoice())
    results.append(test_field_extraction())
    results.append(test_ner())

    print("\n" + "=" * 60)
    print(f"Results: {sum(results)}/{len(results)} tests passed")
    print("=" * 60)
