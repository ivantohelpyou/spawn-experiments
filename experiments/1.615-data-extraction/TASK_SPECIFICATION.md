# Task Specification: Multi-Format Data Extraction Tool

**Experiment**: 1.615
**Date**: 2025-10-27
**Framework**: V4 (4 methodologies in parallel)

---

## Problem Statement

Build a Python data extraction tool that uses LLMs (Ollama/llama3.2) to extract structured data from unstructured text across **three extraction types**:

1. **Invoice/Receipt Parsing** (analytical - deterministic validation)
2. **JSON Field Extraction** (balanced - some judgment required)
3. **Named Entity Recognition** (creative - classification judgment)

**Research Goal**: Test if "analytical" LLM tasks exist, or if ALL LLM tasks are creative (prompt engineering dominated).

**Analogous to**: Library wrapper experiments (1.610-1.612) which tested multiple related functions from same library.

---

## Core Requirements

### Functional Requirements

1. **Three extraction capabilities**:
   - Invoice parsing with math validation
   - JSON field extraction from unstructured text
   - Named entity recognition with classification

2. **LLM Integration**:
   - Use Ollama with **llama3.2 model** (controlled variable)
   - All methods MUST use same model (no model variation)
   - Structured JSON output from LLM

3. **Error Handling**:
   - Invalid JSON responses
   - Missing fields in extraction
   - Timeout handling
   - Malformed input text
   - Math validation failures (invoice totals)

4. **Testability**:
   - Dependency injection for LLM calls (testing without Ollama)
   - Clear separation: prompt generation, LLM call, response parsing, validation

5. **Validation**:
   - Invoice: Math checks (items + tax = total, within tolerance)
   - JSON: Required fields present, format validation
   - NER: Valid entity types, complete entity extraction

---

## API Specification

### 1. Invoice/Receipt Parsing

**Function**: `extract_invoice(text: str) -> InvoiceData`

**Input**: Plain text invoice/receipt (formatted or semi-structured)

**Output**: Structured invoice data
```python
{
    "vendor": str,           # Company name
    "date": str,             # ISO format YYYY-MM-DD
    "items": [               # Line items
        {
            "name": str,
            "price": float
        }
    ],
    "subtotal": float,       # Sum of items (optional)
    "tax": float,            # Tax amount
    "total": float,          # Final total
    "validation": {
        "math_correct": bool,     # items + tax ≈ total
        "tolerance": float        # Acceptable variance (e.g., 0.01)
    }
}
```

**Validation Rules**:
- Date must be valid ISO format
- Total = sum(items) + tax (within $0.01 tolerance)
- All prices must be positive numbers
- Vendor and items must be present

**Test Cases** (10 total):

**TC1: Standard Invoice**
```
Input:
INVOICE
Acme Supplies Inc.
Date: 10/15/2024
Item: Office Chair - $299.99
Item: Desk Lamp - $49.99
Tax: $35.00
TOTAL: $384.98

Expected:
{
  "vendor": "Acme Supplies Inc.",
  "date": "2024-10-15",
  "items": [
    {"name": "Office Chair", "price": 299.99},
    {"name": "Desk Lamp", "price": 49.99}
  ],
  "tax": 35.00,
  "total": 384.98,
  "validation": {"math_correct": true}
}
```

**TC2: Receipt Format**
```
Input:
*** RECEIPT ***
Target Store #1234
11/20/2024

Groceries           $45.67
Household Items     $23.45
Electronics         $89.99

Subtotal:  $159.11
Tax:       $15.91
TOTAL:     $175.02

Expected:
{
  "vendor": "Target Store #1234",
  "date": "2024-11-20",
  "items": [
    {"name": "Groceries", "price": 45.67},
    {"name": "Household Items", "price": 23.45},
    {"name": "Electronics", "price": 89.99}
  ],
  "subtotal": 159.11,
  "tax": 15.91,
  "total": 175.02,
  "validation": {"math_correct": true}
}
```

**TC3: Missing Tax (edge case)**
```
Input:
INVOICE - Smith & Co
Date: 2024-09-01
Item: Consulting Services - $1500.00
TOTAL: $1500.00

Expected:
{
  "vendor": "Smith & Co",
  "date": "2024-09-01",
  "items": [{"name": "Consulting Services", "price": 1500.00}],
  "tax": 0.00,
  "total": 1500.00,
  "validation": {"math_correct": true}
}
```

**TC4: Invalid Total (error case)**
```
Input:
RECEIPT
Bob's Hardware
Date: 10/10/2024
Item: Hammer - $25.00
Item: Nails - $5.00
Tax: $3.00
TOTAL: $50.00  (WRONG!)

Expected:
{
  "vendor": "Bob's Hardware",
  "date": "2024-10-10",
  "items": [
    {"name": "Hammer", "price": 25.00},
    {"name": "Nails", "price": 5.00}
  ],
  "tax": 3.00,
  "total": 50.00,
  "validation": {
    "math_correct": false,
    "expected_total": 33.00,
    "actual_total": 50.00
  }
}
```

**TC5-TC10**: Additional variations (format changes, multiple items, missing dates, etc.)

---

### 2. JSON Field Extraction

**Function**: `extract_json_fields(text: str, schema: dict) -> dict`

**Input**:
- Unstructured text (bio, article, description)
- Schema defining fields to extract

**Output**: JSON with extracted fields
```python
{
    "fields": {
        "field_name": "extracted_value",
        ...
    },
    "confidence": {
        "field_name": "high" | "medium" | "low",
        ...
    },
    "missing_fields": ["field_name", ...]
}
```

**Validation Rules**:
- All required fields attempted
- Null/empty for missing data (don't hallucinate!)
- Format validation (dates, emails, phones)
- Confidence scores for ambiguous extractions

**Test Cases** (10 total):

**TC1: Professional Bio**
```
Input text:
"Dr. Sarah Johnson joined TechCorp as Chief Technology Officer on
January 15, 2024. She previously worked at MegaSoft for 10 years.
The company is headquartered in San Francisco, CA.
Contact: sarah.j@techcorp.com"

Schema:
{
  "person": "string",
  "company": "string",
  "role": "string",
  "start_date": "ISO date",
  "location": "string",
  "email": "email format"
}

Expected:
{
  "fields": {
    "person": "Dr. Sarah Johnson",
    "company": "TechCorp",
    "role": "Chief Technology Officer",
    "start_date": "2024-01-15",
    "location": "San Francisco, CA",
    "email": "sarah.j@techcorp.com"
  },
  "confidence": {
    "person": "high",
    "company": "high",
    "role": "high",
    "start_date": "high",
    "location": "high",
    "email": "high"
  },
  "missing_fields": []
}
```

**TC2: Product Description**
```
Input text:
"The UltraWidget Pro is our flagship product, priced at $299.99.
Features include wireless connectivity, 10-hour battery life, and
waterproof design (IP67). Available in black, silver, and red.
Weight: 1.2 lbs."

Schema:
{
  "product_name": "string",
  "price": "float",
  "features": "list",
  "colors": "list",
  "weight": "string"
}

Expected:
{
  "fields": {
    "product_name": "UltraWidget Pro",
    "price": 299.99,
    "features": ["wireless connectivity", "10-hour battery", "waterproof IP67"],
    "colors": ["black", "silver", "red"],
    "weight": "1.2 lbs"
  },
  "confidence": {...},
  "missing_fields": []
}
```

**TC3: Missing Fields (edge case)**
```
Input text:
"John started a new job last month. Really excited about it!"

Schema:
{
  "person": "string",
  "company": "string",
  "role": "string",
  "start_date": "ISO date"
}

Expected:
{
  "fields": {
    "person": "John",
    "company": null,
    "role": null,
    "start_date": null  // "last month" too vague
  },
  "confidence": {
    "person": "medium",  // Just first name
    "company": "low",
    "role": "low",
    "start_date": "low"
  },
  "missing_fields": ["company", "role", "start_date"]
}
```

**TC4-TC10**: Job postings, event details, contact info, mixed formats, etc.

---

### 3. Named Entity Recognition (NER)

**Function**: `extract_entities(text: str) -> EntityList`

**Input**: Plain text with mixed entities

**Output**: Categorized entities
```python
{
    "entities": [
        {
            "text": "extracted text",
            "type": "PERSON" | "ORGANIZATION" | "LOCATION" | "DATE" | "PRODUCT" | "MONEY",
            "confidence": "high" | "medium" | "low",
            "context": "surrounding words for disambiguation"
        }
    ],
    "entity_counts": {
        "PERSON": int,
        "ORGANIZATION": int,
        ...
    }
}
```

**Validation Rules**:
- Valid entity types only
- No duplicates (same text + type)
- Confidence scores for ambiguous entities
- Context provided for disambiguation

**Test Cases** (10 total):

**TC1: News Article**
```
Input:
"Apple announced the iPhone 15 in Cupertino on September 12, 2023.
CEO Tim Cook presented the new features to a crowd of journalists."

Expected:
{
  "entities": [
    {"text": "Apple", "type": "ORGANIZATION", "confidence": "high"},
    {"text": "iPhone 15", "type": "PRODUCT", "confidence": "high"},
    {"text": "Cupertino", "type": "LOCATION", "confidence": "high"},
    {"text": "September 12, 2023", "type": "DATE", "confidence": "high"},
    {"text": "Tim Cook", "type": "PERSON", "confidence": "high"}
  ],
  "entity_counts": {
    "PERSON": 1,
    "ORGANIZATION": 1,
    "LOCATION": 1,
    "DATE": 1,
    "PRODUCT": 1
  }
}
```

**TC2: Ambiguous Entities**
```
Input:
"Jordan visited Jordan last summer. They met with Jordan Smith,
who works for Jordan Capital."

Expected:
{
  "entities": [
    {"text": "Jordan", "type": "PERSON", "confidence": "medium",
     "context": "subject of sentence"},
    {"text": "Jordan", "type": "LOCATION", "confidence": "high",
     "context": "visited [location]"},
    {"text": "last summer", "type": "DATE", "confidence": "high"},
    {"text": "Jordan Smith", "type": "PERSON", "confidence": "high"},
    {"text": "Jordan Capital", "type": "ORGANIZATION", "confidence": "high"}
  ],
  "entity_counts": {
    "PERSON": 2,
    "ORGANIZATION": 1,
    "LOCATION": 1,
    "DATE": 1
  }
}
```

**TC3: Financial Text**
```
Input:
"Microsoft acquired GitHub for $7.5 billion in October 2018.
The deal was announced by Satya Nadella in Redmond."

Expected:
{
  "entities": [
    {"text": "Microsoft", "type": "ORGANIZATION", "confidence": "high"},
    {"text": "GitHub", "type": "ORGANIZATION", "confidence": "high"},
    {"text": "$7.5 billion", "type": "MONEY", "confidence": "high"},
    {"text": "October 2018", "type": "DATE", "confidence": "high"},
    {"text": "Satya Nadella", "type": "PERSON", "confidence": "high"},
    {"text": "Redmond", "type": "LOCATION", "confidence": "high"}
  ],
  "entity_counts": {
    "PERSON": 1,
    "ORGANIZATION": 2,
    "LOCATION": 1,
    "DATE": 1,
    "MONEY": 1
  }
}
```

**TC4-TC10**: Multiple entities, edge cases, mixed languages, abbreviations, etc.

---

## Implementation Requirements

### Required Components

1. **LLM Client Abstraction**
   ```python
   class LLMClient:
       def generate(self, model: str, prompt: str) -> dict:
           """Call Ollama API, return parsed response"""
   ```

2. **Prompt Engineering**
   - Anti-preamble techniques (no "Sure, I'll help...")
   - Explicit JSON format requirements
   - Edge case handling instructions
   - Confidence scoring guidance

3. **Response Parser**
   ```python
   def parse_llm_response(response: str) -> dict:
       """Parse JSON from LLM response, handle malformed JSON"""
   ```

4. **Validators**
   - Invoice math validator
   - JSON schema validator
   - Entity type validator

5. **Error Handling**
   - Timeout: LLM doesn't respond in 30s
   - Invalid JSON: LLM returns malformed JSON
   - Missing fields: LLM omits required fields
   - Hallucination detection: LLM invents data

### Testing Requirements

**Minimum test coverage**:
- Unit tests for each extraction type (30 tests total from test cases)
- Error handling tests (timeout, invalid JSON, missing fields)
- Validation tests (math check, schema validation, entity types)
- Integration tests with mocked LLM (dependency injection)

**Optional tests**:
- Real Ollama integration tests (slower, marked as integration)
- Performance tests (extraction time)
- Prompt engineering A/B tests

---

## Evaluation Rubric (100 points)

### Extraction Accuracy (45 points)
- **Invoice extraction**: 15 points (10 test cases, math validation)
- **JSON extraction**: 15 points (10 test cases, schema compliance)
- **NER extraction**: 15 points (10 test cases, entity classification)

**Scoring per test case**:
- 1.5 pts: Exact match on all fields
- 1.0 pts: Partial match (≥80% fields correct)
- 0.5 pts: Extraction attempted but inaccurate
- 0.0 pts: Extraction failed or crashed

### Code Quality (25 points)
- **Abstraction/DRY**: 10 points
  - Shared LLM client? Reusable prompt patterns? Base extractor class?
- **Architecture**: 8 points
  - Clear separation of concerns? Dependency injection?
- **Documentation**: 7 points
  - API docs, docstrings, usage examples

### Error Handling (15 points)
- **Edge cases**: 8 points
  - Missing fields, invalid data, format variations
- **LLM failures**: 7 points
  - Timeout handling, invalid JSON, hallucination detection

### Test Coverage (15 points)
- **Test quantity**: 8 points
  - Unit tests for all three types? Error tests?
- **Test quality**: 7 points
  - Mocked LLM? Clear assertions? Edge cases covered?

---

## Success Criteria

**Minimum Viable Product**:
- ✅ All 3 extraction types implemented
- ✅ Uses llama3.2 model (controlled)
- ✅ JSON output for all extractions
- ✅ Basic error handling (timeouts, invalid JSON)
- ✅ At least 20/30 test cases pass
- ✅ Math validation for invoices

**High-Quality Implementation**:
- ✅ Shared abstractions across extraction types
- ✅ Comprehensive error handling
- ✅ 25+ test cases pass
- ✅ Confidence scoring for ambiguous extractions
- ✅ Clean architecture with dependency injection

**Exceptional Implementation**:
- ✅ All 30 test cases pass
- ✅ Elegant abstraction (BaseExtractor class or similar)
- ✅ Sophisticated prompt engineering (anti-preamble, edge case guidance)
- ✅ Hallucination detection
- ✅ Performance optimization

---

## Pre-Execution Checklist

**Environment Setup**:
- [ ] Ollama installed and running (`ollama serve`)
- [ ] llama3.2 model pulled (`ollama pull llama3.2`)
- [ ] Python environment with ollama package (`pip install ollama`)
- [ ] Test Ollama responds: `ollama run llama3.2 "test"`

**Documentation Ready**:
- [x] TASK_SPECIFICATION.md (this file)
- [ ] PREDICTIONS.md (pre-experiment predictions)
- [ ] EXECUTION_PLAN.md (4-method execution steps)

**Execution Ready**:
- [ ] All 4 method directories created
- [ ] Test data files prepared (30 test cases)
- [ ] Evaluation script prepared
- [ ] Timeline blocked (3-4 hours)

---

## Design Notes

### Why Three Extraction Types?

**Analogous to library wrappers** (1.610-1.612):
- Library wrappers tested multiple related functions (15 for numpy-financial)
- This tests multiple related extraction capabilities
- Both test: "How do methodologies handle abstraction and code reuse?"

**Tests different levels of analytical vs creative**:
- Invoice: Most analytical (math validation, deterministic)
- JSON: Balanced (some judgment on field mapping)
- NER: Most creative (entity classification requires judgment)

**Reveals methodology differences**:
- Method 1: Likely copy-paste code for each type
- Method 2: Likely clean abstraction upfront (BaseExtractor)
- Method 3: Tests for each type, might miss shared patterns
- Method 4: Might adaptively refactor when adding 2nd/3rd type

### Controlled Variables

**MUST be same across all 4 methods**:
- ✅ Model: llama3.2 (no variation)
- ✅ Test cases: Same 30 test cases
- ✅ Evaluation: Same rubric

**Can vary (what we're testing)**:
- ❌ Prompt engineering approach
- ❌ Code architecture
- ❌ Error handling sophistication
- ❌ Test coverage
- ❌ Development process

---

## Related Experiments

- **1.608-1.613**: LLM Creative pattern (N=4, Method 2 wins 88-96/100)
- **1.610-1.612**: Library wrappers (N=4, Method 4 wins 92-98/100)
- **1.504**: Date validator (Method 4 wins analytical tasks)

**Research Question**: Does extraction follow library wrapper pattern (analytical → M4) or LLM creative pattern (creative → M2)?

---

**Next**: Write PREDICTIONS.md with hypothesis before execution!
