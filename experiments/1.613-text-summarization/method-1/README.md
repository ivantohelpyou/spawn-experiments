# Text Summarizer - Method 1 (Immediate Implementation)

Fast, functional text summarization using llama3.2 via ollama.

## Overview

This is a **Method 1** implementation: immediate coding with focus on getting it working quickly. Basic error handling, simple tests, functional over perfection.

## Features

- Summarize text using local LLM (llama3.2)
- Three summarization styles: concise, detailed, bullet_points
- Configurable output length (10-1000 words)
- Temperature control for creativity
- Basic error handling
- Returns structured results with metrics

## Installation

```bash
# Install ollama Python client
pip install ollama

# Make sure ollama service is running
ollama serve

# Pull the model if not already available
ollama pull llama3.2
```

## Usage

### Basic Example

```python
from text_summarizer import TextSummarizer

# Initialize
summarizer = TextSummarizer(model="llama3.2")

# Summarize text
text = """
Artificial intelligence has made remarkable progress in recent years.
Machine learning algorithms can now perform tasks that were once thought
to require human intelligence, such as image recognition, natural language
processing, and game playing. Deep learning, a subset of machine learning,
has been particularly successful. However, challenges remain, including
the need for large amounts of training data, computational resources,
and concerns about bias and interpretability.
"""

result = summarizer.summarize(text, max_words=50)

print(result["summary"])
print(f"Words: {result['word_count']}")
print(f"Compression: {result['compression_ratio']:.2%}")
```

### Different Styles

```python
# Concise summary (default)
concise = summarizer.summarize(text, max_words=40, style="concise")

# Detailed summary
detailed = summarizer.summarize(text, max_words=100, style="detailed")

# Bullet points
bullets = summarizer.summarize(text, max_words=60, style="bullet_points")
```

### Temperature Control

```python
# More factual (low temperature)
factual = summarizer.summarize(text, max_words=50, temperature=0.1)

# More creative (high temperature)
creative = summarizer.summarize(text, max_words=50, temperature=0.8)
```

## API Reference

### `TextSummarizer(model="llama3.2")`

Initialize the summarizer.

**Parameters:**
- `model` (str): LLM model to use (default: "llama3.2")

**Raises:**
- `RuntimeError`: If ollama is not running or model not available

### `summarize(text, max_words=100, style="concise", temperature=0.3)`

Summarize the given text.

**Parameters:**
- `text` (str): Text to summarize (required)
- `max_words` (int): Maximum summary length in words (10-1000, default: 100)
- `style` (str): Summary style - "concise", "detailed", or "bullet_points" (default: "concise")
- `temperature` (float): LLM creativity (0.0-1.0, default: 0.3)

**Returns:**
Dictionary with:
- `summary` (str): The generated summary
- `word_count` (int): Actual words in summary
- `compression_ratio` (float): summary_words / original_words
- `model` (str): Model used
- `style` (str): Style used

**Raises:**
- `ValueError`: If text is empty or parameters are invalid
- `RuntimeError`: If LLM fails to generate summary
- `TimeoutError`: If LLM takes too long

## Running Tests

```bash
# Run all tests
pytest test_text_summarizer.py -v

# Run specific test
pytest test_text_summarizer.py::TestTextSummarizer::test_basic_summarization -v
```

## Error Handling

The summarizer handles common error cases:

- **Empty text**: Raises `ValueError`
- **Invalid parameters**: Raises `ValueError` with clear message
- **Ollama not running**: Raises `RuntimeError` with setup instructions
- **Model not available**: Raises `RuntimeError` with pull command
- **LLM failures**: Raises `RuntimeError` with error details
- **Short text**: Returns original text with minimal processing

## Design Decisions (Method 1)

1. **Simple and direct**: No over-engineering, just get it working
2. **Basic validation**: Cover essential error cases
3. **Minimal abstractions**: Single class, straightforward methods
4. **Quick testing**: Basic test coverage for core functionality
5. **Pragmatic prompts**: Simple, effective prompt templates

## Limitations

- Basic timeout handling (relies on ollama defaults)
- Simple prompt templates (not heavily optimized)
- Minimal retry logic
- No advanced features (caching, batching, etc.)

## Method 1 Characteristics

- **Speed**: Fast to implement (~15 minutes)
- **Quality**: 70-80/100 expected
- **Approach**: Code first, iterate later
- **Focus**: Functionality over robustness

## Next Steps

For production use, consider:
- Add retry logic for transient failures
- Implement response caching
- Add batch processing support
- Optimize prompts for better quality
- Add more comprehensive logging
- Implement timeout customization

## License

Part of spawn-experiments research project.
