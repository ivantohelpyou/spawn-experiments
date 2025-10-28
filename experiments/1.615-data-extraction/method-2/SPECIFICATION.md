# Data Extraction Tool - Complete Specification

## 1. Overview

This specification defines a Python data extraction tool that uses LLMs (Ollama/llama3.2) to extract structured data from unstructured text. The tool supports three extraction types: Invoice/Receipt Parsing, JSON Field Extraction, and Named Entity Recognition.

**Design Philosophy**: Specification-driven development with clean architecture, comprehensive error handling, and validation-first approach.

---

## 2. API Design

### 2.1 Core Classes

#### 2.1.1 `ExtractionResult`
```python
@dataclass
class ExtractionResult:
    """Result of an extraction operation."""
    success: bool
    data: Dict[str, Any]
    errors: List[str]
    warnings: List[str]
    validation_passed: bool
    extraction_type: str
    timestamp: str
```

#### 2.1.2 `BaseExtractor` (Abstract)
```python
class BaseExtractor(ABC):
    """Abstract base class for all extractors."""

    def __init__(self, model: str = "llama3.2", timeout: int = 30):
        self.model = model
        self.timeout = timeout
        self.ollama_client = OllamaClient(model, timeout)

    @abstractmethod
    def extract(self, text: str) -> ExtractionResult:
        """Extract structured data from text."""
        pass

    @abstractmethod
    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """Validate extracted data. Returns (is_valid, errors, warnings)."""
        pass

    @abstractmethod
    def _build_prompt(self, text: str) -> str:
        """Build extraction prompt for LLM."""
        pass
```

#### 2.1.3 `InvoiceExtractor`
```python
class InvoiceExtractor(BaseExtractor):
    """Extract invoice/receipt data with math validation."""

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract invoice data including:
        - vendor_name, vendor_address, vendor_phone
        - invoice_number, invoice_date
        - items (name, quantity, unit_price, total)
        - subtotal, tax, total
        """
        pass

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate invoice data:
        - Math checks: sum(item totals) == subtotal
        - Math checks: subtotal + tax == total
        - Date format validation
        - Required field presence
        """
        pass
```

#### 2.1.4 `JSONExtractor`
```python
class JSONExtractor(BaseExtractor):
    """Extract specified fields from text into JSON structure."""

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

    def extract(self, text: str) -> ExtractionResult:
        """Extract fields according to schema."""
        pass

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate against schema:
        - Required fields present
        - Type checking
        - Value constraints
        """
        pass
```

#### 2.1.5 `NERExtractor`
```python
class NERExtractor(BaseExtractor):
    """Extract named entities (PERSON, ORG, LOCATION, DATE, MONEY, etc.)."""

    def __init__(self, entity_types: List[str] = None, **kwargs):
        """
        Args:
            entity_types: List of entity types to extract.
                         Default: ["PERSON", "ORG", "LOCATION", "DATE", "MONEY"]
        """
        super().__init__(**kwargs)
        self.entity_types = entity_types or ["PERSON", "ORG", "LOCATION", "DATE", "MONEY"]

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract entities as list of dicts:
        [{"text": "John Doe", "type": "PERSON", "start": 0, "end": 8}, ...]
        """
        pass

    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate entities:
        - Entity types match requested types
        - Position boundaries are valid
        - No duplicate entities
        """
        pass
```

#### 2.1.6 `OllamaClient`
```python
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
        pass

    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response, handling common issues:
        - Remove markdown code blocks
        - Strip preamble/postamble text
        - Handle malformed JSON

        Raises:
            JSONDecodeError: If cannot parse valid JSON
        """
        pass
```

### 2.2 Factory Pattern

```python
class ExtractorFactory:
    """Factory for creating extractors."""

    @staticmethod
    def create(extraction_type: str, **kwargs) -> BaseExtractor:
        """
        Create extractor instance.

        Args:
            extraction_type: "invoice", "json", or "ner"
            **kwargs: Type-specific arguments (schema for json, entity_types for ner)

        Returns:
            Configured extractor instance

        Raises:
            ValueError: If extraction_type is invalid
        """
        pass
```

---

## 3. Prompt Engineering Strategy

### 3.1 Anti-Preamble Technique

All prompts use explicit instructions to prevent LLM preambles:

```
OUTPUT ONLY THE JSON OBJECT. DO NOT include any explanations, preambles, or markdown formatting.
START your response with { and END with }
```

### 3.2 Invoice Extraction Prompt

```python
INVOICE_PROMPT_TEMPLATE = """Extract invoice data from the following text and return ONLY a JSON object.

OUTPUT ONLY THE JSON OBJECT. DO NOT include explanations, preambles, or markdown code blocks.
START your response with { and END with }

Required JSON format:
{
  "vendor_name": "string or null",
  "vendor_address": "string or null",
  "vendor_phone": "string or null",
  "invoice_number": "string or null",
  "invoice_date": "YYYY-MM-DD or null",
  "items": [
    {
      "name": "string",
      "quantity": number,
      "unit_price": number,
      "total": number
    }
  ],
  "subtotal": number or null,
  "tax": number or null,
  "total": number or null
}

Rules:
1. Use null for missing values
2. Dates must be YYYY-MM-DD format
3. Numbers must be numeric (not strings)
4. Calculate item totals as quantity * unit_price
5. If subtotal/tax not found, set to null

Text to extract from:
{text}

JSON:"""
```

### 3.3 JSON Field Extraction Prompt

```python
JSON_PROMPT_TEMPLATE = """Extract the specified fields from the text and return ONLY a JSON object.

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
```

### 3.4 NER Extraction Prompt

```python
NER_PROMPT_TEMPLATE = """Extract named entities from the text and return ONLY a JSON object.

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
```

### 3.5 Edge Case Handling in Prompts

- **Ambiguous data**: Use null instead of guessing
- **Multiple formats**: Normalize to specified format (e.g., dates to YYYY-MM-DD)
- **Missing information**: Explicitly handle with null or empty arrays
- **Hallucination prevention**: "Do not create entities that don't exist in the text"

---

## 4. Error Handling

### 4.1 Error Hierarchy

```python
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
```

### 4.2 Error Handling Scenarios

#### 4.2.1 Timeout Errors
- **Detection**: HTTP request exceeds timeout parameter
- **Handling**: Return ExtractionResult with success=False, error message
- **User action**: Increase timeout or simplify text

#### 4.2.2 Connection Errors
- **Detection**: Cannot connect to localhost:11434
- **Handling**: Check if Ollama is running, return clear error
- **User action**: Start Ollama service

#### 4.2.3 Invalid JSON
- **Detection**: JSON parsing fails after cleanup
- **Handling**: Attempt multiple cleanup strategies:
  1. Remove markdown code blocks (```json ... ```)
  2. Extract first {...} or [...] block
  3. Strip leading/trailing text
- **Fallback**: Return partial data if possible, or error

#### 4.2.4 Missing Required Fields
- **Detection**: Validation checks for required fields
- **Handling**: Add to errors list, validation_passed=False
- **Data**: Still return extracted data with errors flagged

#### 4.2.5 Math Validation Failures (Invoices)
- **Detection**: Sum of items != subtotal, or subtotal + tax != total
- **Handling**: Add to warnings (not errors - data might be from source)
- **Tolerance**: Allow 0.01 difference for floating point

#### 4.2.6 Hallucination Detection
- **Detection**: Entities with positions outside text bounds
- **Handling**: Filter out invalid entities, add warning
- **Validation**: Check entity text matches text[start:end]

### 4.3 Graceful Degradation

- Always return ExtractionResult (never raise exceptions to caller)
- Provide partial data when possible
- Clear error/warning messages for debugging
- Log errors internally for troubleshooting

---

## 5. Validation Logic

### 5.1 Invoice Validation

```python
def validate_invoice(data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
    """
    Validations:
    1. Math check: sum(item.total) == subtotal (within 0.01)
    2. Math check: subtotal + tax == total (within 0.01)
    3. Date format: YYYY-MM-DD if present
    4. Required fields: items array must exist
    5. Item structure: each item has name, quantity, unit_price, total
    6. Item math: quantity * unit_price == total (within 0.01)

    Returns:
        (is_valid, errors, warnings)
        - Errors: Critical failures (missing items, invalid structure)
        - Warnings: Math mismatches, missing optional fields
    """
    pass
```

### 5.2 JSON Schema Validation

```python
def validate_json_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
    """
    Validations:
    1. Required fields present
    2. Type matching:
       - string: isinstance(val, str)
       - number: isinstance(val, (int, float))
       - boolean: isinstance(val, bool)
       - array: isinstance(val, list)
    3. Constraints (if specified in schema):
       - min/max values
       - pattern matching
       - enum values

    Returns:
        (is_valid, errors, warnings)
        - Errors: Missing required fields, type mismatches
        - Warnings: Unexpected extra fields
    """
    pass
```

### 5.3 NER Validation

```python
def validate_entities(entities: List[Dict], text: str, expected_types: List[str]) -> Tuple[bool, List[str], List[str]]:
    """
    Validations:
    1. Entity type in expected_types
    2. start < end
    3. 0 <= start < len(text)
    4. 0 <= end <= len(text)
    5. text[start:end] == entity["text"] (hallucination check)
    6. No exact duplicates (same text, type, position)

    Returns:
        (is_valid, errors, warnings)
        - Errors: Invalid positions, hallucinations
        - Warnings: Unexpected entity types, possible duplicates
    """
    pass
```

---

## 6. Code Architecture

### 6.1 Module Structure

```
method-2/
├── data_extractor.py       # Main implementation
│   ├── ExtractionResult    # Data class
│   ├── BaseExtractor       # Abstract base
│   ├── InvoiceExtractor    # Invoice implementation
│   ├── JSONExtractor       # JSON implementation
│   ├── NERExtractor        # NER implementation
│   ├── OllamaClient        # API client
│   └── ExtractorFactory    # Factory pattern
├── test_extractor.py       # Comprehensive tests
├── SPECIFICATION.md        # This document
└── README.md              # Usage guide
```

### 6.2 Abstraction Layers

#### Layer 1: API Client (OllamaClient)
- Handle HTTP communication
- Parse responses
- Manage timeouts/errors

#### Layer 2: Base Extractor (BaseExtractor)
- Define interface contract
- Shared validation framework
- Error handling patterns

#### Layer 3: Specialized Extractors
- Type-specific prompt building
- Type-specific validation
- Type-specific data structures

#### Layer 4: Factory (ExtractorFactory)
- Simple creation interface
- Configuration management
- Type safety

### 6.3 Shared Components

#### 6.3.1 JSON Parsing Utilities
```python
def clean_json_response(response: str) -> str:
    """Remove markdown, preambles, postambles."""
    # 1. Remove ```json ... ``` blocks
    # 2. Find first { or [ and last } or ]
    # 3. Strip whitespace
    pass

def safe_json_parse(response: str) -> Dict[str, Any]:
    """Parse JSON with fallback strategies."""
    # Try multiple cleanup methods
    # Return None if all fail
    pass
```

#### 6.3.2 Validation Utilities
```python
def validate_date_format(date_str: str) -> bool:
    """Check if date is YYYY-MM-DD format."""
    pass

def float_equal(a: float, b: float, tolerance: float = 0.01) -> bool:
    """Compare floats with tolerance."""
    pass

def check_required_fields(data: Dict, required: List[str]) -> List[str]:
    """Return list of missing required fields."""
    pass
```

### 6.4 Design Patterns

- **Abstract Factory**: ExtractorFactory for type creation
- **Template Method**: BaseExtractor.extract() defines workflow
- **Strategy Pattern**: Different validators for different types
- **Dependency Injection**: Pass OllamaClient to extractors

---

## 7. Test Strategy

### 7.1 Unit Tests

#### 7.1.1 OllamaClient Tests
```python
def test_parse_json_response_clean():
    """Test parsing clean JSON response."""
    pass

def test_parse_json_response_with_markdown():
    """Test parsing JSON wrapped in markdown blocks."""
    pass

def test_parse_json_response_with_preamble():
    """Test parsing JSON with text before/after."""
    pass

def test_connection_error():
    """Test handling when Ollama is not running."""
    pass

def test_timeout_error():
    """Test handling of timeout scenarios."""
    pass
```

#### 7.1.2 Validation Tests
```python
def test_invoice_validation_perfect():
    """Test valid invoice with correct math."""
    pass

def test_invoice_validation_math_mismatch():
    """Test invoice with incorrect totals (warning)."""
    pass

def test_invoice_validation_missing_items():
    """Test invoice without items (error)."""
    pass

def test_json_validation_required_fields():
    """Test JSON with missing required fields."""
    pass

def test_json_validation_type_mismatch():
    """Test JSON with wrong field types."""
    pass

def test_ner_validation_positions():
    """Test NER with invalid positions."""
    pass

def test_ner_validation_hallucination():
    """Test NER with entity text not in source."""
    pass
```

### 7.2 Integration Tests (Mocked LLM)

```python
class MockOllamaClient:
    """Mock Ollama client with predefined responses."""

    def __init__(self, response: str):
        self.response = response

    def generate(self, prompt: str) -> str:
        return self.response
```

#### 7.2.1 Invoice Extraction Tests
```python
def test_invoice_extraction_complete():
    """Test extracting complete invoice data."""
    mock_response = '{"vendor_name": "Acme Inc", ...}'
    # Inject mock, test end-to-end
    pass

def test_invoice_extraction_partial():
    """Test extracting invoice with missing optional fields."""
    pass

def test_invoice_extraction_invalid_json():
    """Test handling malformed JSON response."""
    pass
```

#### 7.2.2 JSON Extraction Tests
```python
def test_json_extraction_simple_schema():
    """Test extracting with simple schema."""
    pass

def test_json_extraction_nested_schema():
    """Test extracting with nested objects."""
    pass

def test_json_extraction_array_fields():
    """Test extracting array fields."""
    pass
```

#### 7.2.3 NER Extraction Tests
```python
def test_ner_extraction_all_types():
    """Test extracting all entity types."""
    pass

def test_ner_extraction_specific_types():
    """Test extracting only specified types."""
    pass

def test_ner_extraction_empty_text():
    """Test extracting from empty/no-entity text."""
    pass
```

### 7.3 Edge Case Tests

```python
def test_empty_input():
    """Test with empty string input."""
    pass

def test_very_long_input():
    """Test with large text (>10k chars)."""
    pass

def test_special_characters():
    """Test with unicode, emojis, special chars."""
    pass

def test_malformed_invoice():
    """Test with text that's not an invoice."""
    pass

def test_json_with_invalid_schema():
    """Test JSON extractor with malformed schema."""
    pass
```

### 7.4 Test Organization

```python
# test_extractor.py structure:

class TestOllamaClient:
    """Tests for OllamaClient."""
    # Unit tests for API client
    pass

class TestValidation:
    """Tests for validation functions."""
    # Unit tests for validators
    pass

class TestInvoiceExtractor:
    """Tests for InvoiceExtractor."""
    # Integration tests with mocked LLM
    pass

class TestJSONExtractor:
    """Tests for JSONExtractor."""
    # Integration tests with mocked LLM
    pass

class TestNERExtractor:
    """Tests for NERExtractor."""
    # Integration tests with mocked LLM
    pass

class TestExtractorFactory:
    """Tests for ExtractorFactory."""
    # Factory creation tests
    pass

class TestEdgeCases:
    """Edge case tests across all extractors."""
    pass
```

### 7.5 Test Execution

- Use pytest for test runner
- Mock Ollama API calls (no real API calls in tests)
- Test coverage target: >90%
- Run tests with: `pytest test_extractor.py -v`

---

## 8. Implementation Checklist

### Phase 1: Foundation
- [ ] Create ExtractionResult dataclass
- [ ] Implement OllamaClient with error handling
- [ ] Implement JSON parsing utilities
- [ ] Write OllamaClient unit tests

### Phase 2: Base Architecture
- [ ] Implement BaseExtractor abstract class
- [ ] Implement validation utilities
- [ ] Implement ExtractorFactory
- [ ] Write factory tests

### Phase 3: Invoice Extractor
- [ ] Implement InvoiceExtractor.extract()
- [ ] Implement InvoiceExtractor.validate()
- [ ] Write invoice prompt template
- [ ] Write invoice tests (unit + integration)

### Phase 4: JSON Extractor
- [ ] Implement JSONExtractor.extract()
- [ ] Implement JSONExtractor.validate()
- [ ] Write JSON prompt template
- [ ] Write JSON tests (unit + integration)

### Phase 5: NER Extractor
- [ ] Implement NERExtractor.extract()
- [ ] Implement NERExtractor.validate()
- [ ] Write NER prompt template
- [ ] Write NER tests (unit + integration)

### Phase 6: Testing & Documentation
- [ ] Write edge case tests
- [ ] Verify test coverage
- [ ] Write README.md
- [ ] Manual testing with real Ollama

---

## 9. Success Criteria

1. **Functionality**: All three extraction types work correctly
2. **Error Handling**: Graceful handling of all error scenarios
3. **Validation**: Comprehensive validation with clear errors/warnings
4. **Code Quality**: Clean architecture with proper abstractions
5. **Test Coverage**: >90% code coverage, all edge cases tested
6. **Documentation**: Clear API documentation and usage examples
7. **LLM Integration**: Successful anti-preamble technique, reliable JSON parsing

---

## 10. Non-Functional Requirements

- **Performance**: <5 seconds per extraction (typical)
- **Reliability**: >95% successful JSON parsing from LLM
- **Maintainability**: Easy to add new extraction types
- **Usability**: Simple API for end users
- **Debuggability**: Clear error messages and logging

---

## Appendix A: Example Usage

```python
# Invoice extraction
extractor = ExtractorFactory.create("invoice", model="llama3.2")
result = extractor.extract(invoice_text)
if result.success:
    print(f"Total: ${result.data['total']}")
    if not result.validation_passed:
        print(f"Warnings: {result.warnings}")

# JSON extraction with schema
schema = {
    "name": {"type": "string", "required": True},
    "age": {"type": "number", "required": False},
    "email": {"type": "string", "required": True}
}
extractor = ExtractorFactory.create("json", schema=schema)
result = extractor.extract(user_text)

# NER extraction
extractor = ExtractorFactory.create("ner", entity_types=["PERSON", "ORG"])
result = extractor.extract(document_text)
for entity in result.data.get("entities", []):
    print(f"{entity['text']} ({entity['type']})")
```

---

## Appendix B: Error Recovery Strategies

1. **JSON Parsing Failures**:
   - Try 3 cleanup strategies
   - Log original response for debugging
   - Return partial data if any fields extracted

2. **Timeout Errors**:
   - Allow configurable timeout
   - Suggest shorter text or local model optimization

3. **Validation Failures**:
   - Distinguish errors (critical) from warnings (suspicious)
   - Always return data even if validation fails
   - User decides how to handle validation issues

4. **Connection Errors**:
   - Check Ollama status
   - Provide clear setup instructions
   - Suggest fallback options

---

**End of Specification**
