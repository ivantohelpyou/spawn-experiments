#!/usr/bin/env python
"""
Demo script for Data Extraction Tool - Adaptive TDD Implementation

Demonstrates all three extraction types:
1. Invoice/Receipt Parsing
2. JSON Field Extraction
3. Named Entity Recognition
"""

import json
from data_extractor import DataExtractor


def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demo_invoice_extraction():
    """Demonstrate invoice extraction with math validation"""
    print_section("1. INVOICE EXTRACTION (Math Validation)")

    extractor = DataExtractor()

    # Example 1: Valid invoice
    print("\nExample 1: Valid invoice")
    invoice_text = """
    Coffee Shop Receipt
    -----------------
    Coffee: $4.50
    Muffin: $3.25
    Subtotal: $7.75
    Tax: $0.78
    Total: $8.53
    """

    result = extractor.extract_invoice(invoice_text)
    if result:
        print("✓ Extraction successful!")
        print(json.dumps(result, indent=2))
    else:
        print("✗ Extraction failed (validation or LLM error)")

    # Example 2: Invoice with invalid math (demonstrates validation)
    print("\n\nExample 2: Testing validation - invoice with incorrect total")
    bad_invoice = """
    Store Receipt
    Item A: $10.00
    Item B: $20.00
    Subtotal: $30.00
    Tax: $3.00
    Total: $50.00
    """

    result = extractor.extract_invoice(bad_invoice)
    if result:
        print("✓ Result:", json.dumps(result, indent=2))
    else:
        print("✗ Correctly rejected invalid invoice (math validation)")


def demo_json_extraction():
    """Demonstrate JSON field extraction with schema validation"""
    print_section("2. JSON FIELD EXTRACTION (Schema Validation)")

    extractor = DataExtractor()

    # Define schema
    schema = {
        "required": ["name", "age", "email"],
        "types": {"name": str, "age": int, "email": str}
    }

    print(f"\nSchema: {json.dumps(schema, indent=2)}")

    # Example 1: Valid data
    print("\n\nExample 1: Complete user profile")
    text = """
    User Profile:
    Name: Alice Johnson
    Age: 28
    Email: alice@example.com
    City: San Francisco
    """

    result = extractor.extract_json(text, schema)
    if result:
        print("✓ Extraction successful!")
        print(json.dumps(result, indent=2))
    else:
        print("✗ Extraction failed (missing fields or type errors)")

    # Example 2: Missing required field
    print("\n\nExample 2: Missing required field (age)")
    incomplete_text = """
    Name: Bob Smith
    Email: bob@example.com
    """

    result = extractor.extract_json(incomplete_text, schema)
    if result:
        print("✓ Result:", json.dumps(result, indent=2))
    else:
        print("✗ Correctly rejected (missing required field)")


def demo_entity_extraction():
    """Demonstrate named entity recognition with classification"""
    print_section("3. NAMED ENTITY RECOGNITION (Classification & Filtering)")

    extractor = DataExtractor()

    # Example 1: Business text
    print("\nExample 1: Business article")
    text = """
    Apple Inc. announced that Tim Cook will meet with Sundar Pichai from Google
    at their headquarters in Cupertino, California on March 15th, 2024. The
    meeting will focus on AI collaboration and privacy standards.
    Microsoft's Satya Nadella will join remotely from Seattle.
    """

    result = extractor.extract_entities(text, confidence_threshold=0.5)
    if result:
        print("✓ Extraction successful!")
        print(f"\nTotal entities found: {result['count']}")
        print("\nClassified by type:")
        for entity_type, entities in result['classified'].items():
            print(f"\n  {entity_type}:")
            for entity in entities:
                conf = entity.get('confidence', 1.0)
                print(f"    - {entity['text']} (confidence: {conf:.2f})")
    else:
        print("✗ Extraction failed")

    # Example 2: Higher confidence threshold
    print("\n\nExample 2: High confidence entities only (threshold=0.8)")
    result = extractor.extract_entities(text, confidence_threshold=0.8)
    if result:
        print(f"✓ Found {result['count']} high-confidence entities")
        for entity in result['entities']:
            print(f"  - {entity['text']} ({entity['type']}, {entity['confidence']:.2f})")


def main():
    """Run all demonstrations"""
    print("\n" + "=" * 70)
    print("  DATA EXTRACTION TOOL - ADAPTIVE TDD DEMONSTRATION")
    print("  Testing all three extraction types with real Ollama LLM")
    print("=" * 70)

    try:
        demo_invoice_extraction()
        demo_json_extraction()
        demo_entity_extraction()

        print("\n" + "=" * 70)
        print("  DEMONSTRATION COMPLETE")
        print("=" * 70)
        print("\nKey Features Demonstrated:")
        print("  ✓ Invoice math validation (subtotal + tax = total)")
        print("  ✓ Schema compliance checking (required fields, types)")
        print("  ✓ Entity classification and confidence filtering")
        print("  ✓ Robust LLM error handling (timeout, invalid JSON)")
        print("  ✓ Clean separation of concerns with refactored extractors")
        print()

    except RuntimeError as e:
        print(f"\n✗ Error: {e}")
        print("Make sure Ollama is installed and the llama3.2 model is available.")


if __name__ == '__main__':
    main()
