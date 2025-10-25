# Text Summarization Wrapper - Specification

**Method**: Method 2 (Specification-Driven Development)
**Experiment**: 1.613
**Date**: 2025-10-25
**Model**: llama3.2 via ollama

---

## Overview

This specification defines a production-ready text summarization wrapper that uses llama3.2 through the ollama API. The design prioritizes comprehensive error handling, sophisticated prompt engineering, and clean API abstractions suitable for production use.

---

## 1. Architecture Overview

### 1.1 Core Components

```
TextSummarizer
├── __init__(model)          # Initialize and validate connection
├── summarize(...)           # Main API method
├── _validate_inputs(...)    # Input validation
├── _build_prompt(...)       # Prompt construction
├── _call_llm(...)          # LLM interaction
├── _process_response(...)   # Response parsing
└── _calculate_metrics(...) # Metrics computation
```

### 1.2 Design Principles

1. **Fail Fast**: Validate all inputs before LLM calls
2. **Clear Errors**: Every failure mode has specific error message
3. **Separation of Concerns**: Distinct methods for validation, prompting, LLM calls, processing
4. **Testability**: Each component independently testable
5. **Production-Ready**: Timeouts, retries, comprehensive error handling

---

## 2. API Specification

### 2.1 Class: TextSummarizer

```python
class TextSummarizer:
    """
    Production-ready text summarization using llama3.2 via ollama.

    Provides multiple summarization styles with comprehensive error handling
    and sophisticated prompt engineering.
    """

    def __init__(self, model: str = "llama3.2", timeout: int = 30):
        """
        Initialize the text summarizer.

        Args:
            model: LLM model name (default: "llama3.2")
            timeout: Request timeout in seconds (default: 30)

        Raises:
            RuntimeError: If ollama service is not running
            RuntimeError: If specified model is not available
            ValueError: If timeout < 1 or > 300
        """
```

### 2.2 Method: summarize

```python
def summarize(
    self,
    text: str,
    max_words: int = 100,
    style: str = "concise",
    temperature: float = 0.3
) -> dict:
    """
    Summarize the given text.

    Args:
        text: Text to summarize (required, min 1 word)
        max_words: Maximum summary length in words (10-1000)
        style: Summary style - "concise", "detailed", or "bullet_points"
        temperature: LLM creativity (0.0-1.0, default: 0.3)

    Returns:
        {
            "summary": str,              # Generated summary
            "word_count": int,           # Actual words in summary
            "compression_ratio": float,  # summary_words / original_words
            "model": str,                # Model used
            "style": str,                # Style used
            "temperature": float         # Temperature used
        }

    Raises:
        ValueError: If text is None, empty, or only whitespace
        ValueError: If max_words not in range [10, 1000]
        ValueError: If style not in ["concise", "detailed", "bullet_points"]
        ValueError: If temperature not in range [0.0, 1.0]
        RuntimeError: If LLM fails to generate valid summary
        TimeoutError: If LLM generation exceeds timeout
        ConnectionError: If cannot connect to ollama service
    """
```

---

## 3. Prompt Engineering Strategy

### 3.1 Prompt Template Architecture

Each style has a carefully engineered prompt that:
1. Sets clear role/context
2. Specifies exact word limit
3. Defines output format
4. Requests direct response (no preamble)
5. Handles edge cases (very short text)

### 3.2 Concise Style Prompt

```python
CONCISE_TEMPLATE = """You are a professional summarizer. Your task is to create a concise summary.

INSTRUCTIONS:
- Summarize the text below in EXACTLY {max_words} words or fewer
- Focus only on the most critical information
- Use clear, direct language
- Preserve factual accuracy
- Do NOT include any preamble like "Here is a summary" or "The text discusses"
- Start directly with the summary content

TEXT TO SUMMARIZE:
{text}

CONCISE SUMMARY:"""
```

**Design rationale**:
- Clear role: "professional summarizer"
- Explicit word limit with emphasis (EXACTLY, or fewer)
- Anti-preamble instruction (LLMs often add unnecessary intro)
- Direct output format: "CONCISE SUMMARY:"

### 3.3 Detailed Style Prompt

```python
DETAILED_TEMPLATE = """You are a professional summarizer. Your task is to create a detailed summary.

INSTRUCTIONS:
- Summarize the text below in EXACTLY {max_words} words or fewer
- Include key points, main arguments, and important details
- Maintain logical flow and coherence
- Preserve factual accuracy and nuance
- Do NOT include any preamble like "Here is a summary" or "The text discusses"
- Start directly with the summary content

TEXT TO SUMMARIZE:
{text}

DETAILED SUMMARY:"""
```

**Design rationale**:
- Emphasizes "key points, main arguments, and important details"
- Requests "logical flow and coherence"
- Higher word count allows more nuance

### 3.4 Bullet Points Style Prompt

```python
BULLET_POINTS_TEMPLATE = """You are a professional summarizer. Your task is to create a bullet-point summary.

INSTRUCTIONS:
- Summarize the text below as bullet points
- Use EXACTLY {max_words} words or fewer in TOTAL across all bullets
- Start each bullet with "•" (bullet character)
- Each bullet should be concise and focused on one key point
- Use 3-7 bullets depending on complexity
- Do NOT include any preamble like "Here is a summary" or "Key points:"
- Start directly with the first bullet point

TEXT TO SUMMARIZE:
{text}

BULLET-POINT SUMMARY:"""
```

**Design rationale**:
- Specifies bullet character ("•")
- Clarifies total word count (not per bullet)
- Suggests optimal range (3-7 bullets)
- Each bullet = one key point

### 3.5 Edge Case Handling in Prompts

**Very short text** (< 20 words):
```python
SHORT_TEXT_TEMPLATE = """The following text is very short. Provide a minimal summary or paraphrase in {max_words} words or fewer.

TEXT:
{text}

SUMMARY:"""
```

**Very long text** (> 5000 words):
- Truncate to first 5000 words
- Add note: "[Text truncated for processing]"

---

## 4. Error Handling Strategy

### 4.1 The 7+ LLM Failure Modes

Based on production LLM integration experience, we must handle:

#### 1. Service Not Running
```python
# Detection: Connection refused on initial request
# Error: ConnectionError
# Message: "Ollama service not running. Start with: ollama serve"
# Recovery: None (user must start service)
```

#### 2. Model Not Available
```python
# Detection: Model not in ollama.list()
# Error: RuntimeError
# Message: "Model 'llama3.2' not found. Pull with: ollama pull llama3.2"
# Recovery: None (user must pull model)
```

#### 3. Request Timeout
```python
# Detection: Request exceeds timeout parameter
# Error: TimeoutError
# Message: "LLM generation timed out after {timeout} seconds"
# Recovery: None (suggest increasing timeout or using smaller text)
```

#### 4. Empty Response
```python
# Detection: LLM returns empty string or only whitespace
# Error: RuntimeError
# Message: "LLM returned empty summary. Try different temperature or text."
# Recovery: Suggest retry with different parameters
```

#### 5. Malformed Response
```python
# Detection: Response doesn't contain expected content
# Error: RuntimeError
# Message: "LLM returned malformed response. Raw: {response[:100]}"
# Recovery: None (suggest retry)
```

#### 6. Network Errors
```python
# Detection: Network failures, DNS issues, etc.
# Error: ConnectionError
# Message: "Failed to connect to ollama: {error}"
# Recovery: None (user must fix network)
```

#### 7. Invalid JSON Response
```python
# Detection: ollama returns non-JSON or corrupt JSON
# Error: RuntimeError
# Message: "Failed to parse LLM response: {error}"
# Recovery: None (suggest retry)
```

#### 8. Context Length Exceeded
```python
# Detection: Text too long for model's context window
# Error: RuntimeError
# Message: "Text exceeds model context length ({length} tokens). Try shorter text."
# Recovery: Automatic truncation with warning
```

#### 9. Rate Limiting (future-proofing)
```python
# Detection: 429 status or rate limit error
# Error: RuntimeError
# Message: "Rate limit exceeded. Wait before retrying."
# Recovery: Exponential backoff (optional)
```

### 4.2 Input Validation Strategy

Validate BEFORE making LLM call to fail fast:

```python
def _validate_inputs(self, text, max_words, style, temperature):
    """
    Comprehensive input validation.

    Validates:
    1. text: not None, not empty, not just whitespace
    2. max_words: in range [10, 1000]
    3. style: in ["concise", "detailed", "bullet_points"]
    4. temperature: in range [0.0, 1.0]

    Raises specific ValueError for each case with helpful message.
    """

    # Text validation
    if text is None:
        raise ValueError("Text cannot be None")
    if not isinstance(text, str):
        raise ValueError(f"Text must be string, got {type(text).__name__}")
    if not text.strip():
        raise ValueError("Text cannot be empty or only whitespace")

    # max_words validation
    if not isinstance(max_words, int):
        raise ValueError(f"max_words must be int, got {type(max_words).__name__}")
    if max_words < 10 or max_words > 1000:
        raise ValueError(f"max_words must be in range [10, 1000], got {max_words}")

    # style validation
    valid_styles = ["concise", "detailed", "bullet_points"]
    if style not in valid_styles:
        raise ValueError(f"style must be one of {valid_styles}, got '{style}'")

    # temperature validation
    if not isinstance(temperature, (int, float)):
        raise ValueError(f"temperature must be numeric, got {type(temperature).__name__}")
    if temperature < 0.0 or temperature > 1.0:
        raise ValueError(f"temperature must be in range [0.0, 1.0], got {temperature}")
```

### 4.3 Error Message Design

All error messages follow this pattern:

```
[WHAT FAILED] [WHY IT FAILED] [HOW TO FIX]
```

Examples:
- "Ollama service not running. Connection refused on localhost:11434. Start with: ollama serve"
- "Model 'llama3.2' not found. Available models: [llama3.1, ...]. Pull with: ollama pull llama3.2"
- "Text cannot be empty or only whitespace. Provide at least one word."

---

## 5. Response Processing

### 5.1 Extraction Strategy

```python
def _process_response(self, response: dict, style: str) -> str:
    """
    Extract summary from LLM response.

    Handles:
    1. Navigate nested response structure
    2. Extract message content
    3. Strip preambles (if LLM ignores instructions)
    4. Clean whitespace
    5. Validate non-empty

    Returns: Clean summary text
    Raises: RuntimeError if extraction fails
    """

    # Navigate response structure
    try:
        content = response['message']['content']
    except (KeyError, TypeError) as e:
        raise RuntimeError(f"Failed to extract content from response: {e}")

    # Validate non-empty
    if not content or not content.strip():
        raise RuntimeError("LLM returned empty summary")

    # Clean content
    summary = content.strip()

    # Remove common preambles (LLMs sometimes add despite instructions)
    preambles = [
        "Here is a summary:",
        "Here's a summary:",
        "Summary:",
        "The text discusses:",
        "The text is about:",
        "This text is about:"
    ]
    for preamble in preambles:
        if summary.lower().startswith(preamble.lower()):
            summary = summary[len(preamble):].strip()

    return summary
```

### 5.2 Word Counting

```python
def _count_words(self, text: str) -> int:
    """
    Count words accurately.

    Handles:
    - Multiple spaces
    - Newlines
    - Punctuation
    - Bullet points

    Returns: Word count
    """
    # Split on whitespace, filter empty strings
    words = text.split()
    # Filter out standalone bullet points
    words = [w for w in words if w not in ['•', '-', '*']]
    return len(words)
```

### 5.3 Metrics Calculation

```python
def _calculate_metrics(self, original_text: str, summary: str,
                      model: str, style: str, temperature: float) -> dict:
    """
    Calculate comprehensive metrics.

    Returns:
        {
            "summary": str,
            "word_count": int,
            "compression_ratio": float,
            "model": str,
            "style": str,
            "temperature": float
        }
    """
    original_words = self._count_words(original_text)
    summary_words = self._count_words(summary)

    # Compression ratio (0.0 = complete compression, 1.0 = no compression)
    compression_ratio = summary_words / original_words if original_words > 0 else 0.0

    return {
        "summary": summary,
        "word_count": summary_words,
        "compression_ratio": round(compression_ratio, 3),
        "model": model,
        "style": style,
        "temperature": temperature
    }
```

---

## 6. Clean API Abstraction Design

### 6.1 Separation of Concerns

```python
class TextSummarizer:
    """Main class with clear responsibility separation."""

    def __init__(self, model, timeout):
        # Initialization and validation
        self._validate_connection()
        self._validate_model()

    def summarize(self, text, max_words, style, temperature):
        # Orchestration method
        self._validate_inputs(text, max_words, style, temperature)
        prompt = self._build_prompt(text, max_words, style)
        response = self._call_llm(prompt, temperature)
        summary = self._process_response(response, style)
        return self._calculate_metrics(text, summary, self.model, style, temperature)

    # Private methods - implementation details
    def _validate_connection(self): ...
    def _validate_model(self): ...
    def _validate_inputs(self, ...): ...
    def _build_prompt(self, ...): ...
    def _call_llm(self, ...): ...
    def _process_response(self, ...): ...
    def _calculate_metrics(self, ...): ...
```

### 6.2 Method Responsibilities

| Method | Responsibility | Returns | Raises |
|--------|---------------|---------|--------|
| `__init__` | Initialize, validate connection & model | None | RuntimeError, ValueError |
| `summarize` | Orchestrate entire process | dict | ValueError, RuntimeError, TimeoutError |
| `_validate_connection` | Check ollama is running | None | ConnectionError |
| `_validate_model` | Verify model available | None | RuntimeError |
| `_validate_inputs` | Validate all parameters | None | ValueError |
| `_build_prompt` | Construct style-specific prompt | str | None |
| `_call_llm` | Execute LLM request with timeout | dict | RuntimeError, TimeoutError |
| `_process_response` | Extract and clean summary | str | RuntimeError |
| `_calculate_metrics` | Compute all metrics | dict | None |

---

## 7. Testing Strategy

### 7.1 Test Categories

1. **Input Validation Tests** (13 tests)
   - Empty text, None text, whitespace-only text
   - max_words: below min, above max, non-integer
   - style: invalid, wrong type
   - temperature: below 0, above 1, non-numeric

2. **Connection Tests** (3 tests)
   - Ollama not running
   - Model not available
   - Network errors

3. **Functional Tests** (9 tests)
   - Basic summarization (concise)
   - Detailed style
   - Bullet points style
   - Very short text (< 20 words)
   - Very long text (> 5000 words)
   - Different temperatures (0.1, 0.5, 0.9)
   - Word count compliance
   - Compression ratio calculation
   - Metadata accuracy

4. **Error Handling Tests** (7 tests)
   - LLM timeout
   - Empty LLM response
   - Malformed response
   - Context length exceeded
   - Connection errors during generation
   - Invalid model response structure
   - Network interruption during request

5. **Edge Case Tests** (5 tests)
   - Text with special characters
   - Text with code blocks
   - Text with URLs
   - Text with multiple languages
   - Extremely short max_words (10)

### 7.2 Test Implementation Pattern

```python
import pytest
from text_summarizer import TextSummarizer

class TestInputValidation:
    """Test all input validation logic."""

    def test_empty_text_raises_error(self):
        summarizer = TextSummarizer()
        with pytest.raises(ValueError, match="cannot be empty"):
            summarizer.summarize("")

    def test_none_text_raises_error(self):
        summarizer = TextSummarizer()
        with pytest.raises(ValueError, match="cannot be None"):
            summarizer.summarize(None)

    # ... more validation tests

class TestSummarization:
    """Test actual summarization functionality."""

    @pytest.fixture
    def summarizer(self):
        return TextSummarizer()

    @pytest.fixture
    def sample_text(self):
        return """
        Artificial intelligence has made remarkable progress...
        [Full test text]
        """

    def test_concise_summary(self, summarizer, sample_text):
        result = summarizer.summarize(sample_text, max_words=50, style="concise")

        assert "summary" in result
        assert result["word_count"] <= 50
        assert 0 < result["compression_ratio"] < 1
        assert result["model"] == "llama3.2"
        assert result["style"] == "concise"

    # ... more functional tests

class TestErrorHandling:
    """Test all error handling paths."""

    # Mock ollama to simulate errors
    # ... error tests
```

---

## 8. Performance Considerations

### 8.1 Timeout Strategy

```python
# Default timeout: 30 seconds
# Rationale:
# - Short texts (< 500 words): 3-5 seconds
# - Medium texts (500-2000 words): 5-15 seconds
# - Long texts (2000-5000 words): 15-30 seconds
# 30s provides buffer for slower systems

# Allow customization:
summarizer = TextSummarizer(timeout=60)  # For very long texts
```

### 8.2 Text Truncation

```python
MAX_TEXT_LENGTH = 5000  # words

def _prepare_text(self, text: str) -> tuple[str, bool]:
    """
    Prepare text for summarization, truncate if needed.

    Returns: (prepared_text, was_truncated)
    """
    word_count = self._count_words(text)

    if word_count > MAX_TEXT_LENGTH:
        words = text.split()[:MAX_TEXT_LENGTH]
        truncated_text = " ".join(words)
        return truncated_text, True

    return text, False
```

### 8.3 Caching Considerations (Future)

Not implemented in v1, but design allows:
```python
# Could add response caching
# Key: hash(text + max_words + style + temperature + model)
# Value: result dict
# TTL: 1 hour
```

---

## 9. Usage Examples

### 9.1 Basic Usage

```python
from text_summarizer import TextSummarizer

# Initialize
summarizer = TextSummarizer()

# Summarize
text = "Your long text here..."
result = summarizer.summarize(text, max_words=100)

print(result["summary"])
print(f"Compressed to {result['compression_ratio']:.1%}")
```

### 9.2 Different Styles

```python
# Concise (default)
concise = summarizer.summarize(text, max_words=50, style="concise")

# Detailed
detailed = summarizer.summarize(text, max_words=200, style="detailed")

# Bullet points
bullets = summarizer.summarize(text, max_words=100, style="bullet_points")
```

### 9.3 Temperature Control

```python
# Very factual (low creativity)
factual = summarizer.summarize(text, max_words=100, temperature=0.1)

# Balanced
balanced = summarizer.summarize(text, max_words=100, temperature=0.3)

# More creative
creative = summarizer.summarize(text, max_words=100, temperature=0.7)
```

### 9.4 Error Handling

```python
try:
    result = summarizer.summarize(text, max_words=100)
except ValueError as e:
    print(f"Invalid input: {e}")
except ConnectionError as e:
    print(f"Connection failed: {e}")
except TimeoutError as e:
    print(f"Request timed out: {e}")
except RuntimeError as e:
    print(f"LLM error: {e}")
```

---

## 10. Implementation Checklist

- [ ] Define all prompt templates (3 styles + edge cases)
- [ ] Implement `__init__` with connection validation
- [ ] Implement `_validate_connection` method
- [ ] Implement `_validate_model` method
- [ ] Implement `_validate_inputs` with all checks
- [ ] Implement `_build_prompt` with style selection
- [ ] Implement `_call_llm` with timeout and error handling
- [ ] Implement `_process_response` with preamble removal
- [ ] Implement `_count_words` accurately
- [ ] Implement `_calculate_metrics` with all fields
- [ ] Implement `summarize` orchestration method
- [ ] Add comprehensive docstrings
- [ ] Add type hints throughout
- [ ] Test all error paths
- [ ] Test all success paths
- [ ] Test edge cases
- [ ] Write README with examples

---

## 11. Quality Targets

Based on Method 2 (Specification-Driven) expectations:

### 11.1 Expected Score: 88-92/100

**Strengths**:
- Comprehensive prompt engineering (23-25/25)
- Excellent error handling (23-25/25)
- Clean API design (18-20/20)
- Good documentation (15-17/15)
- Comprehensive testing (12-15/15)

**Potential weaknesses**:
- May be over-engineered for simple use case (-2)
- Extensive upfront design may slow iteration (-1)

### 11.2 Comparison to Other Methods

| Method | Expected Score | Key Advantage | Key Weakness |
|--------|---------------|---------------|--------------|
| Method 1 | 70-80 | Fast to implement | Minimal error handling |
| Method 2 | 88-92 | Comprehensive design | May be over-engineered |
| Method 3 | 82-88 | Well-tested | Test-first overhead |
| Method 4 | 92-96 | Strategic balance | Requires experience |

---

## 12. Success Criteria

### 12.1 Functional Requirements

- [ ] Successfully summarizes text in all 3 styles
- [ ] Respects max_words limit (within 10% tolerance)
- [ ] Returns all required metrics
- [ ] Handles empty/short/long text appropriately
- [ ] Completes in < 30 seconds for typical text

### 12.2 Non-Functional Requirements

- [ ] Validates all inputs before LLM call
- [ ] Handles all 7+ error modes gracefully
- [ ] Provides clear, actionable error messages
- [ ] Clean, maintainable code structure
- [ ] Comprehensive test coverage (>85%)
- [ ] Complete documentation (API + usage)

### 12.3 Quality Metrics

- **Prompt Quality**: Clear, specific, anti-preamble
- **Error Coverage**: All failure modes handled
- **Code Structure**: Single Responsibility Principle
- **Documentation**: Complete API docs + examples
- **Test Coverage**: All paths tested

---

## Specification Status

**Version**: 1.0
**Status**: Complete
**Next Step**: Implement according to this specification
**Expected Implementation Time**: 2-3 hours for comprehensive implementation + tests

---

## References

- Task Specification: `../TASK_SPECIFICATION.md`
- Ollama Python API: https://github.com/ollama/ollama-python
- LLM Integration Patterns: `../../findings/11-llm-integration-specification-advantage.md`
