# Data Extraction Tool - Method 1 (Immediate Implementation)

A Python data extraction tool using Ollama/llama3.2 for extracting structured data from unstructured text.

## Features

Three extraction types:
1. **Invoice/Receipt Parsing** - Extract vendor, date, items, prices, tax, total (with math validation)
2. **JSON Field Extraction** - Extract specific fields from unstructured text
3. **Named Entity Recognition** - Extract and classify entities (PERSON, ORG, LOCATION, DATE, etc.)

## Prerequisites

- Python 3.7+
- Ollama installed and running
- llama3.2 model pulled (`ollama pull llama3.2`)

## Installation

```bash
# Install dependencies
pip install ollama

# Make sure Ollama is running and llama3.2 is available
ollama pull llama3.2
```

## Usage

### As a Library

```python
from data_extractor import DataExtractor

extractor = DataExtractor()

# 1. Invoice Parsing
invoice_text = """
ABC Store
Date: 2024-03-15
Hammer: $24.99
Nails: $8.50
Tax: $2.68
Total: $36.17
"""
result = extractor.extract_invoice(invoice_text)
print(result)

# 2. Field Extraction
text = "John Smith works at TechCorp. Email: john@tech.com"
fields = ["name", "company", "email"]
result = extractor.extract_json_fields(text, fields)
print(result)

# 3. Named Entity Recognition
text = "Apple Inc. CEO Tim Cook visited Cupertino on March 20th."
result = extractor.extract_entities(text)
print(result)
```

### Run Examples

```bash
python data_extractor.py
```

This will run all three extraction examples and display the results.

## API Reference

### `DataExtractor`

#### `extract_invoice(text: str) -> Dict[str, Any]`

Extract invoice/receipt information.

**Returns:**
```json
{
  "vendor": "vendor name",
  "date": "date string",
  "items": [
    {"name": "item name", "price": 0.00}
  ],
  "tax": 0.00,
  "total": 0.00,
  "validation": {
    "is_valid": true,
    "items_total": 0.00,
    "calculated_total": 0.00,
    "stated_total": 0.00
  }
}
```

#### `extract_json_fields(text: str, fields: List[str]) -> Dict[str, Any]`

Extract specific fields from unstructured text.

**Args:**
- `text`: Unstructured text to extract from
- `fields`: List of field names to extract

**Returns:** Dictionary with requested fields (null if not found)

#### `extract_entities(text: str) -> Dict[str, Any]`

Named Entity Recognition - extract and classify entities.

**Returns:**
```json
{
  "PERSON": ["names"],
  "ORGANIZATION": ["orgs"],
  "LOCATION": ["locations"],
  "DATE": ["dates"],
  "MONEY": ["amounts"],
  "OTHER": ["other entities"]
}
```

## Error Handling

All methods include basic error handling:
- Invalid JSON responses return `{"error": "message", "raw_response": "..."}`
- LLM call failures return `{"error": "message"}`
- Invoice math validation checks total = items + tax (within 1 cent tolerance)

## Implementation Details

- **Model:** llama3.2 (explicit)
- **Output:** Structured JSON for all extractions
- **Validation:** Math validation for invoice totals
- **Error Handling:** Basic JSON parsing and LLM error handling

## Method 1 Approach

This implementation follows the "Immediate Implementation" methodology:
- Write working code immediately
- Minimal testing
- Focus on getting it working quickly
- Basic but functional implementation

## Limitations

- Requires Ollama running locally
- JSON parsing assumes well-formatted LLM responses
- No advanced retry logic
- Limited validation beyond invoice math
- Performance depends on llama3.2 model capabilities

## License

Part of spawn-experiments research project.
